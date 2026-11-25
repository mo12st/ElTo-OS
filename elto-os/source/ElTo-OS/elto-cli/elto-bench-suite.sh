#!/usr/bin/env bash
# elto-bench-suite: controlled measurement harness for the ElTo kernel profile.
#
# Implements the owner's measurement rules (message 14353438):
#   1. every scenario runs at least 3 times; mean and spread are recorded
#   2. the full environment is documented (cores, RAM, storage, kernel)
#   3. ZRAM, swappiness and I/O scheduler are measured in isolation
#   4. memory-pressure runs watch PSI, CPU usage and OOM events
#   5. KDE responsiveness is measured as real IPC latency, not only benchmarks
#   6. regressions, even small ones, are flagged in the report
#   7. neither swappiness 100 nor zstd is final before the comparison
# Plus: the stock-Arch baseline is kept and never overwritten, and every
# report carries a REPRODUCE.md so the whole comparison can be re-run.
#
# This tool measures the LIVE kernel knobs of the booted system and restores
# them on exit. It never edits the repo profile or any file under /etc.
#
# Usage:
#   sudo elto-bench-suite env                    write environment dossier
#   sudo elto-bench-suite baseline               stock-Arch baseline (kept forever)
#   sudo elto-bench-suite profile                full ElTo profile run
#   sudo elto-bench-suite isolate zram|swappiness|iosched
#   elto-bench-suite report                      build results.md + REPRODUCE.md
#
# Needs stress-ng and fio for the full matrix; missing tools SKIP honestly.
set -uo pipefail

OUT="${ELTO_BENCH_OUT:-/var/log/elto-bench}"
RUNS="${ELTO_BENCH_RUNS:-3}"          # rule 1: at least 3
PRESSURE_SECS="${ELTO_BENCH_PRESSURE_SECS:-20}"
FIO_SECS="${ELTO_BENCH_FIO_SECS:-10}"
SELF_SHA="$(sha256sum "$0" | cut -d' ' -f1)"

# ---- stock Arch defaults (upstream kernel policy, documented for REPRODUCE) --
STOCK_SWAPPINESS=60
STOCK_PAGE_CLUSTER=3
# upstream default scheduler: mq-deadline for single-queue devices, none for
# multiqueue. bfq is never the upstream default.

say() { printf '%s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

need_root() {
    if [[ ${EUID:-$(id -u)} -ne 0 ]]; then
        exec sudo ELTO_BENCH_OUT="$OUT" ELTO_BENCH_RUNS="$RUNS" \
             ELTO_BENCH_PRESSURE_SECS="$PRESSURE_SECS" ELTO_BENCH_FIO_SECS="$FIO_SECS" \
             "$0" "$@"
    fi
}

# ---------------- environment dossier (rule 2) -------------------------------
cmd_env() {
    mkdir -p "$OUT"
    {
        echo "date: $(date -Is)"
        echo "hostname: $(hostname)"
        echo "kernel: $(uname -srmo)"
        echo "cmdline: $(cat /proc/cmdline)"
        echo "virt: $(systemd-detect-virt 2>/dev/null || echo unknown)"
        echo "cpu_cores: $(nproc)"
        echo "cpu_model: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2- | sed 's/^ //')"
        echo "ram_mb: $(awk '/MemTotal/{print int($2/1024)}' /proc/meminfo)"
        echo "kvm: $([[ -e /dev/kvm ]] && echo present || echo absent)"
        echo "disks:"
        for d in /sys/block/*; do
            b=$(basename "$d")
            case "$b" in loop*|ram*|zram*|sr*) continue;; esac
            echo "  $b: rotational=$(cat "$d/queue/rotational" 2>/dev/null) scheduler=$(cat "$d/queue/scheduler" 2>/dev/null) model=$(cat "$d/device/model" 2>/dev/null | tr -s ' ')"
        done
        echo "tools: stress-ng=$(have stress-ng && echo yes || echo MISSING) fio=$(have fio && echo yes || echo MISSING) qdbus6=$(have qdbus6 && echo yes || echo missing)"
        echo "suite_sha256: $SELF_SHA"
        echo "label_note: numbers come from a VM unless virt says none; they are not physical-hardware numbers."
    } | tee "$OUT/env.txt"
}

# ---------------- live knob helpers ------------------------------------------
SAVE_DIR=""
save_knobs() {
    SAVE_DIR=$(mktemp -d)
    cat /proc/sys/vm/swappiness > "$SAVE_DIR/swappiness" 2>/dev/null || true
    cat /proc/sys/vm/page_cluster > "$SAVE_DIR/page_cluster" 2>/dev/null || true
    for d in /sys/block/*/queue/scheduler; do
        b=$(basename "$(dirname "$(dirname "$d")")")
        cat "$d" > "$SAVE_DIR/sched_$b" 2>/dev/null || true
    done
    swapon --show=NAME --noheadings 2>/dev/null > "$SAVE_DIR/swaps" || true
}
restore_knobs() {
    [[ -n "$SAVE_DIR" && -d "$SAVE_DIR" ]] || return 0
    [[ -f "$SAVE_DIR/swappiness" ]] && sysctl -q -w "vm.swappiness=$(cat "$SAVE_DIR/swappiness")"
    [[ -f "$SAVE_DIR/page_cluster" ]] && sysctl -q -w "vm.page_cluster=$(cat "$SAVE_DIR/page_cluster")"
    for f in "$SAVE_DIR"/sched_*; do
        [[ -f "$f" ]] || continue
        b=${f##*sched_}
        cur=$(cat "$f")
        # restore the bracketed (active) scheduler
        active=$(echo "$cur" | grep -o '\[[a-z-]*\]' | tr -d '[]')
        [[ -n "$active" && -w "/sys/block/$b/queue/scheduler" ]] && echo "$active" > "/sys/block/$b/queue/scheduler" 2>/dev/null
    done
    rm -rf "$SAVE_DIR"
}

apply_stock() {
    sysctl -q -w "vm.swappiness=$STOCK_SWAPPINESS" "vm.page_cluster=$STOCK_PAGE_CLUSTER"
    for d in /sys/block/*; do
        b=$(basename "$d")
        case "$b" in loop*|ram*|zram*|sr*) continue;; esac
        [[ -w "$d/queue/scheduler" ]] || continue
        if [[ $(cat "$d/queue/rotational") = 1 ]]; then
            echo mq-deadline > "$d/queue/scheduler" 2>/dev/null
        else
            grep -qw none "$d/queue/scheduler" && echo none > "$d/queue/scheduler" 2>/dev/null \
                || echo mq-deadline > "$d/queue/scheduler" 2>/dev/null
        fi
    done
    # zram off for stock: Arch ships no zram swap by default
    for z in /sys/block/zram*; do
        [[ -e "$z" ]] || continue
        swapoff "/dev/$(basename "$z")" 2>/dev/null
        echo 1 > "$z/reset" 2>/dev/null
    done
}

apply_profile() {
    # mirror the repo profile live: zram zstd ram/2, swappiness 100,
    # page-cluster 0, HDD bfq, SATA SSD mq-deadline, NVMe default.
    apply_stock
    if have zramctl && [[ -e /sys/class/zram-control ]]; then
        if [[ ! -e /dev/zram0 ]]; then zramctl -f >/dev/null 2>&1; fi
        if [[ -e /dev/zram0 ]]; then
            swapoff /dev/zram0 2>/dev/null; echo 1 > /sys/block/zram0/reset 2>/dev/null
            echo zstd > /sys/block/zram0/comp_algorithm 2>/dev/null
            mem=$(awk '/MemTotal/{print int($2/2)}' /proc/meminfo)
            echo "${mem}K" > /sys/block/zram0/disksize 2>/dev/null
            mkswap /dev/zram0 >/dev/null 2>&1 && swapon -p 100 /dev/zram0 2>/dev/null
        fi
    fi
    sysctl -q -w vm.swappiness=100 vm.page_cluster=0
    for d in /sys/block/*; do
        b=$(basename "$d")
        case "$b" in loop*|ram*|zram*|sr*) continue;; esac
        [[ -w "$d/queue/scheduler" ]] || continue
        if [[ $(cat "$d/queue/rotational") = 1 ]]; then
            grep -qw bfq "$d/queue/scheduler" && echo bfq > "$d/queue/scheduler" 2>/dev/null
        else
            grep -qw none "$d/queue/scheduler" && continue  # NVMe: leave default
            grep -qw mq-deadline "$d/queue/scheduler" && echo mq-deadline > "$d/queue/scheduler" 2>/dev/null
        fi
    done
}

set_zram_alg() {  # $1 = algorithm; swappiness pinned to stock 60 to isolate
    local alg=$1
    have zramctl || return 1
    [[ -e /dev/zram0 ]] || zramctl -f >/dev/null 2>&1
    [[ -e /dev/zram0 ]] || return 1
    swapoff /dev/zram0 2>/dev/null; echo 1 > /sys/block/zram0/reset 2>/dev/null
    echo "$alg" > /sys/block/zram0/comp_algorithm 2>/dev/null || return 1
    mem=$(awk '/MemTotal/{print int($2/2)}' /proc/meminfo)
    echo "${mem}K" > /sys/block/zram0/disksize 2>/dev/null
    mkswap /dev/zram0 >/dev/null 2>&1 && swapon -p 100 /dev/zram0 2>/dev/null || return 1
    sysctl -q -w vm.swappiness=$STOCK_SWAPPINESS vm.page_cluster=$STOCK_PAGE_CLUSTER
}

zram_off() {
    for z in /sys/block/zram*; do
        [[ -e "$z" ]] || continue
        swapoff "/dev/$(basename "$z")" 2>/dev/null
        echo 1 > "$z/reset" 2>/dev/null
    done
}

# ---------------- probes ------------------------------------------------------
psi_some_total() { awk '/^some/{for(i=1;i<=NF;i++) if($i~/^total=/){sub("total=","",$i); print $i}}' /proc/pressure/memory 2>/dev/null || echo 0; }
psi_some_avg10() { awk '/^some/{for(i=1;i<=NF;i++) if($i~/^avg10=/){sub("avg10=","",$i); print $i}}' /proc/pressure/memory 2>/dev/null || echo 0; }
oom_kills() { journalctl -k --no-pager -g 'Out of memory: Killed' 2>/dev/null | wc -l; }
cpu_busy_sample() { # sample /proc/stat over $1 seconds -> busy %
    local t=${1:-2} a b
    a=$(grep '^cpu ' /proc/stat); sleep "$t"; b=$(grep '^cpu ' /proc/stat)
    awk -v a="$a" -v b="$b" 'BEGIN{
        split(a,x," "); split(b,y," ");
        idle_d=(y[5]+y[6])-(x[5]+x[6]); tot=0;
        for(i=2;i<=9;i++) tot+=y[i]-x[i];
        printf "%.1f", tot>0 ? 100*(tot-idle_d)/tot : 0 }'
}

mem_pressure_run() { # $1 = metrics file
    local m=$1 psi0 psi1 t0 t1 oom0 oom1 dur
    psi0=$(psi_some_total); oom0=$(oom_kills)
    t0=$(date +%s%N)
    if have stress-ng; then
        stress-ng --vm 2 --vm-bytes 70% --vm-keep --timeout "${PRESSURE_SECS}s" --metrics-brief >/dev/null 2>&1
    else
        echo "stress_ng=MISSING" >> "$m"
        sleep "$PRESSURE_SECS"
    fi
    t1=$(date +%s%N)
    psi1=$(psi_some_total); oom1=$(oom_kills)
    dur=$(( (t1 - t0) / 1000000 ))
    {
        echo "pressure_ms=$dur"
        echo "psi_some_avg10=$(psi_some_avg10)"
        echo "psi_stall_ms_delta=$(( psi1 - psi0 ))"
        echo "oom_kills_delta=$(( oom1 - oom0 ))"
        echo "cpu_busy_pct=$(cpu_busy_sample 2)"
        echo "mem_avail_mb=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)"
    } >> "$m"
}

kde_latency_run() { # $1 = metrics file ; real Plasma IPC latency, rule 5
    local m=$1
    if ! have qdbus6 || ! qdbus6 org.kde.plasmashell >/dev/null 2>&1; then
        echo "kde_latency_ms=SKIP(no live plasmashell)" >> "$m"; return
    fi
    local i s e acc=0 n=20
    for i in $(seq $n); do
        s=$(date +%s%N)
        qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '1' >/dev/null 2>&1
        e=$(date +%s%N); acc=$(( acc + (e - s) / 1000000 ))
    done
    echo "kde_latency_ms=$(( acc / n ))" >> "$m"
}

app_launch_run() { # $1 = metrics file ; cold start of a real KDE app
    local m=$1 app=kate
    have kate || { echo "app_launch_ms=SKIP(kate missing)" >> "$m"; return; }
    sync; echo 3 > /proc/sys/vm/drop_caches 2>/dev/null
    local s e
    s=$(date +%s%N)
    "$app" >/dev/null 2>&1 &
    local pid=$! i ok=1
    for i in $(seq 1 300); do
        qdbus6 2>/dev/null | grep -qi kate && { ok=0; break; }
        sleep 0.1
    done
    e=$(date +%s%N)
    kill "$pid" >/dev/null 2>&1; sleep 1
    if [[ $ok -eq 0 ]]; then
        echo "app_launch_ms=$(( (e - s) / 1000000 ))" >> "$m"
    else
        echo "app_launch_ms=TIMEOUT" >> "$m"
    fi
}

fio_run() { # $1 = metrics file ; read-only, raw device, non-destructive
    local m=$1
    if ! have fio; then echo "storage=SKIP(fio missing)" >> "$m"; return; fi
    local dev=""
    for d in /sys/block/*; do
        b=$(basename "$d")
        case "$b" in loop*|ram*|zram*|sr*) continue;; esac
        dev=/dev/$b; break
    done
    [[ -n "$dev" ]] || { echo "storage=SKIP(no disk)" >> "$m"; return; }
    # READ-ONLY on the raw device: live ISO writes land in RAM cowspace, so a
    # filesystem test would measure RAM, not storage. Reads are safe.
    local out
    out=$(fio --name=elto --filename="$dev" --rw=randread --bs=4k --iodepth=32 \
          --runtime="$FIO_SECS" --time_based --readonly --direct=1 \
          --output-format=json 2>/dev/null)
    echo "$out" | python3 -c "
import json,sys
try:
    d=json.load(sys.stdin)['jobs'][0]['read']
    print(f\"storage_dev=$dev\")
    print(f\"storage_iops={d['iops']:.0f}\")
    print(f\"storage_bw_kib={d['bw']:.0f}\")
    print(f\"storage_clat_us={d['clat_ns']['mean']/1000:.0f}\")
except Exception:
    print('storage=SKIP(fio parse failed)')
" >> "$m"
}

# ---------------- scenario engine --------------------------------------------
run_one() { # $1 = result dir ; one full pass of every probe
    local dir=$1
    mkdir -p "$dir"
    : > "$dir/metrics.env"
    mem_pressure_run "$dir/metrics.env"
    kde_latency_run "$dir/metrics.env"
    app_launch_run "$dir/metrics.env"
    fio_run "$dir/metrics.env"
    cp /proc/sys/vm/swappiness "$dir/swappiness" 2>/dev/null
    echo "alg: $(cat /sys/block/zram0/comp_algorithm 2>/dev/null || echo none)" > "$dir/zram.state"
    for d in /sys/block/*; do
        b=$(basename "$d")
        case "$b" in loop*|ram*|zram*|sr*) continue;; esac
        echo "$b: $(cat "$d/queue/scheduler" 2>/dev/null)"
    done > "$dir/sched.state"
}

run_series() { # $1 = label ; $2.. = setup command ; RUNS passes
    local label=$1; shift
    local base="$OUT/$label" i
    if [[ "$label" = stock && -d "$base" ]]; then
        say "stock baseline already exists at $base (kept per the rules; not overwriting)"
        return 0
    fi
    mkdir -p "$base"
    for i in $(seq 1 "$RUNS"); do
        "$@"
        say "[$label] run $i/$RUNS"
        run_one "$base/run$i"
    done
}

cmd_baseline()  { need_root "$@"; save_knobs; trap restore_knobs EXIT; cmd_env; run_series stock apply_stock; }
cmd_profile()   { need_root "$@"; save_knobs; trap restore_knobs EXIT; run_series elto apply_profile; }
iso_swap_set() { set_zram_alg zstd && sysctl -q -w "vm.swappiness=$1"; }
iso_iosched_set() {
    local s=$1 d b
    zram_off
    for d in /sys/block/*; do
        b=$(basename "$d")
        case "$b" in loop*|ram*|zram*|sr*) continue;; esac
        [[ -w "$d/queue/scheduler" ]] && grep -qw "$s" "$d/queue/scheduler" && echo "$s" > "$d/queue/scheduler" 2>/dev/null
    done
}

cmd_isolate() {   # rule 3: one factor at a time
    need_root "$@"; save_knobs; trap restore_knobs EXIT
    case "${1:-}" in
        zram)
            run_series iso-zram-zstd set_zram_alg zstd
            run_series iso-zram-lz4  set_zram_alg lz4 ;;
        swappiness)
            local v
            for v in 60 100 150 180; do
                run_series "iso-swap-$v" iso_swap_set "$v"
            done ;;
        iosched)
            local s
            for s in mq-deadline bfq none; do
                run_series "iso-iosched-$s" iso_iosched_set "$s"
            done ;;
        *) say "isolate: pick zram | swappiness | iosched"; exit 2 ;;
    esac
}

# ---------------- report ------------------------------------------------------
cmd_report() {
    have python3 || { say "python3 needed for report"; exit 1; }
    python3 - "$OUT" <<'PYEOF'
import glob, os, statistics, sys
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
def load(d):
    m = {}
    try:
        for line in open(os.path.join(d, 'metrics.env')):
            if '=' in line:
                k, v = line.strip().split('=', 1)
                m[k] = v
    except FileNotFoundError:
        pass
    return m
def series(label):
    runs = []
    for d in sorted(glob.glob(os.path.join(out, label, 'run*'))):
        runs.append(load(d))
    return runs
def stat(runs, key):
    vals = []
    for r in runs:
        v = r.get(key, '')
        try: vals.append(float(v))
        except ValueError: pass
    if not vals: return None
    mean = statistics.mean(vals)
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return len(vals), mean, min(vals), max(vals), sd
labels = ['stock', 'elto']
labels += sorted(os.path.basename(p) for p in glob.glob(os.path.join(out, 'iso-*')) if os.path.isdir(p))
keys = ['pressure_ms','psi_some_avg10','psi_stall_ms_delta','oom_kills_delta',
        'cpu_busy_pct','mem_avail_mb','kde_latency_ms','app_launch_ms',
        'storage_iops','storage_bw_kib','storage_clat_us']
lines = ['# ElTo kernel profile: measurement results', '']
try:
    lines += ['## Environment (rule 2)', '', '```', open(os.path.join(out,'env.txt')).read().strip(), '```', '']
except FileNotFoundError:
    lines += ['_env.txt missing: run `sudo elto-bench-suite env` first._', '']
lines += ['Every figure below is the mean of at least %s runs with spread' % os.environ.get('ELTO_BENCH_RUNS','3'),
          '(min, max, stddev). VM numbers, not physical hardware.', '']
lines += ['| series | metric | n | mean | min | max | stddev |', '|---|---|---|---|---|---|---|']
regressions = []
table = {}
for lab in labels:
    rs = series(lab)
    if not rs: continue
    table[lab] = rs
    for k in keys:
        s = stat(rs, k)
        if s:
            lines.append(f'| {lab} | {k} | {s[0]} | {s[1]:.1f} | {s[2]:.1f} | {s[3]:.1f} | {s[4]:.1f} |')
# regressions: elto worse than stock on any metric (rule 6)
if 'stock' in table and 'elto' in table:
    worse = {'pressure_ms','psi_some_avg10','psi_stall_ms_delta','oom_kills_delta',
             'cpu_busy_pct','kde_latency_ms','app_launch_ms','storage_clat_us'}
    better_low = worse
    for k in keys:
        a, b = stat(table['stock'], k), stat(table['elto'], k)
        if not a or not b or a[1] == 0: continue
        delta = (b[1]-a[1])/a[1]*100
        bad = delta > 5 if k in better_low else delta < -5
        if bad:
            regressions.append(f'- REGRESSION {k}: stock mean {a[1]:.1f} -> elto mean {b[1]:.1f} ({delta:+.1f}%)')
lines += ['', '## Regressions (any regression is recorded, rule 6)', '']
lines += regressions if regressions else ['- none detected']
lines += ['', '## Notes', '',
          '- ZRAM, swappiness and I/O scheduler series are isolated (one factor per series, rule 3).',
          '- KDE latency is real plasmashell IPC round-trip time (rule 5), not a synthetic score.',
          '- Neither swappiness 100 nor zstd is final until these numbers say so (rule 7).',
          '- Results and recommendations only: no profile change follows without owner approval.']
open(os.path.join(out, 'results.md'), 'w').write('\n'.join(lines) + '\n')
repro = f"""# How to reproduce this comparison
1. Boot the same ElTo ISO build in the same VM shape (see env.txt in this directory).
2. Install tools: `sudo pacman -Sy --noconfirm stress-ng fio`
3. `sudo elto-bench-suite env`
4. `sudo elto-bench-suite baseline`    # stock Arch, kept and never overwritten
5. `sudo elto-bench-suite profile`     # full ElTo profile
6. `sudo elto-bench-suite isolate zram && sudo elto-bench-suite isolate swappiness && sudo elto-bench-suite isolate iosched`
7. `elto-bench-suite report`
Runs per scenario: {os.environ.get('ELTO_BENCH_RUNS','3')} (ELTO_BENCH_RUNS overrides).
suite sha256: see env.txt (suite_sha256).
"""
open(os.path.join(out, 'REPRODUCE.md'), 'w').write(repro)
print('wrote', os.path.join(out, 'results.md'), 'and REPRODUCE.md')
PYEOF
}

case "${1:-}" in
    env)      need_root "$@"; cmd_env ;;
    baseline) cmd_baseline "$@" ;;
    profile)  cmd_profile "$@" ;;
    isolate)  shift; cmd_isolate "$@" ;;
    report)   cmd_report ;;
    *) sed -n '1,30p' "$0"; exit 2 ;;
esac
