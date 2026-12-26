#!/usr/bin/env bash
# elto-bench: print the ElTo kernel-profile baseline for THIS boot.
# Read-only: it measures and reports, it changes nothing.
set -uo pipefail

echo '== ElTo kernel profile baseline =='
echo "kernel: $(uname -srmo)"
echo -n 'preemption: '
if [[ -r /proc/config.gz ]]; then
    zcat /proc/config.gz 2>/dev/null | grep -E '^CONFIG_PREEMPT(ION)?[_A-Z]*=' | tr '\n' ' '; echo
else
    echo '/proc/config.gz not readable'
fi
echo -n 'cmdline: '; cat /proc/cmdline
echo
echo '-- boot time (systemd-analyze) --'
systemd-analyze 2>/dev/null || true
echo
echo '-- memory after boot --'
free -m
echo
echo '-- zram --'
if [[ -e /dev/zram0 ]]; then
    cat /sys/block/zram0/comp_algorithm 2>/dev/null
    zramctl 2>/dev/null || true
    echo "swappiness: $(cat /proc/sys/vm/swappiness), page-cluster: $(cat /proc/sys/vm/page_cluster)"
else
    echo 'no zram device active'
fi
swapon --show 2>/dev/null || true
echo
echo '-- I/O schedulers --'
for d in /sys/block/*; do
    [[ -r "$d/queue/scheduler" ]] || continue
    echo "$(basename "$d"): $(cat "$d/queue/scheduler") (rotational=$(cat "$d/queue/rotational"))"
done
echo
echo '-- OOM handling --'
systemctl is-enabled systemd-oomd.service 2>/dev/null || echo 'systemd-oomd not enabled'
systemctl is-active systemd-oomd.service 2>/dev/null || true
echo
echo '-- CPU frequency --'
grep 'model name' /proc/cpuinfo | head -1
echo "scaling driver: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_driver 2>/dev/null || echo 'n/a')"
echo "governor: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo 'n/a')"
