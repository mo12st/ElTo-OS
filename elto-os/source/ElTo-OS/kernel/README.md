# ElTo kernel profile

Status: honest baseline, active runtime profile on the STOCK Arch kernel.
No custom kernel is built or claimed. Nothing here is called "measured"
until `elto-bench` output from a real boot says so.

## Phase 1 - audit (current baseline)

- Kernel package: `linux` (stock Arch) + `linux-firmware`, plus `amd-ucode`
  and `intel-ucode`. No forked patches. x86-64 generic baseline; nothing
  requires x86-64-v2. Hardware support is whatever Arch's kernel ships
  (Intel iGPU, AMD GPU, NVIDIA via nouveau, Wi-Fi, Bluetooth, audio) and is
  NOT trimmed.
- Boot parameters: plain archiso (`archisobasedir`, `archisosearchuuid`);
  the GRUB/syslinux "basic graphics" entry adds `nomodeset`. No preemption
  or scheduler overrides on the cmdline.
- Initramfs: mkinitcpio, hooks `base udev microcode modconf archiso block
  filesystems` (Plymouth variant for the live boot splash). No ElTo modules.
- Before this profile: zram-generator was installed but NOT configured;
  no sysctl tuning; default I/O schedulers; systemd-oomd not enabled.
  Unnecessary overhead identified: none worth removing - the stock Arch
  kernel config is already a sensible desktop default; the wins are in
  runtime policy (swap, reclaim, schedulers, OOM), not in recompiling.

## Phase 2 - active runtime profile (this commit)

- Memory: zram swap is now ON by default (`/etc/systemd/zram-generator.conf`:
  size ram/2, algorithm zstd, priority 100). Paired sysctl
  (`/etc/sysctl.d/90-elto-memory.conf`): `vm.swappiness=100` (reclaim into
  cheap compressed-RAM swap over dropping page cache), `vm.page-cluster=0`
  (no swap readahead on a RAM device). Compression algorithm choice: zstd is
  the safe default; lz4 is the alternative for very old CPUs - switching is
  one line in the config, and the comparison belongs in `elto-bench` output,
  not in a claim here.
- OOM: `systemd-oomd` is deliberately NOT enabled. Enabling the service
  would arm whatever default kill policies the distro's systemd ships, and
  the owner's rule (14341875) is: no kill policies, default or aggressive,
  before they are tested. Phase 4 inspects the real drop-ins in the VM,
  then proposes a minimal policy with measurements.
- Desktop responsiveness: `CONFIG_PREEMPT_DYNAMIC` is an upstream Arch
  kernel decision; the profile does not override preemption on the cmdline.
  Actual config is read per-boot by `elto-bench` (`/proc/config.gz`) before
  any change is proposed.
- CPU: no governor forcing. `intel_pstate` / `amd_pstate` and the default
  governor are left to the kernel; `elto-bench` reports what is active.
- Storage: udev rules (`/etc/udev/rules.d/60-elto-iosched.rules`):
  rotational HDDs -> `bfq`, SATA SSDs -> `mq-deadline`, NVMe left on the
  kernel default (`none`). Rules are reversible by deleting the file.
- Hardware compatibility: untouched. No module blacklists, no firmware
  removal, no cmdline graphics forcing.

## Phase 3 - distribution strategy (decided 2026-11-25, message 14341875)

- Primary: stock Arch `linux` (shipped in the ISO). Unchanged.
- `linux-lts`: NOT in the ISO. It becomes an optional install offered by
  the Welcome Center after installation (that Welcome Center section is
  planned work, not built yet). Documented manual path meanwhile:
  `sudo pacman -S linux-lts linux-lts-headers`, then re-generate boot
  entries; both kernels stay installed and the boot menu picks either.
- `linux-zen`: same decision - optional post-install choice via the
  Welcome Center, not in the ISO. No ElTo opinion until `elto-bench`
  comparisons exist.
- Custom ElTo kernel: fully postponed until there is a technical
  justification and measurements proving superiority.
- No custom scheduler patches without measured evidence (his rule, kept).

## Phase 4 - testing (the next phase is review + measurement, no new changes)

Method (his rules, 14341875): every comparison is stock Arch configuration
vs. the ElTo profile, same VM, same resources, same conditions. Negative
results are recorded and reported alongside positive ones. Every number
carries the label "measured in a VM, not on physical hardware". Every
change stays one-file reversible to the stock Arch default.

His measurement rules (14353438), all enforced by `elto-bench-suite`:
1. Every scenario runs at least 3 times; the report records mean and
   spread (min, max, stddev).
2. The full VM setup is documented with the results: cores, RAM, storage
   type, kernel version (`env.txt` in the results directory).
3. ZRAM, I/O scheduler and swappiness are measured in isolation, one
   factor per series (`isolate` mode).
4. Memory-pressure runs monitor PSI, CPU usage and OOM events.
5. KDE responsiveness is compared as real plasmashell IPC latency and
   cold app-launch time, not only benchmark numbers.
6. Any regression, even a small one, is recorded and flagged in
   `results.md`.
7. Neither swappiness 100 nor zstd is adopted as final before the
   comparison.
The stock Arch baseline is kept and never overwritten (the suite refuses
to re-run over it), and every results directory carries `REPRODUCE.md` so
the comparison can be re-run exactly. After measurement: results and
recommendations only. No further change is applied without his approval.

Comparisons owed before the profile is called final:
1. ZRAM algorithm: zstd vs. lz4 - compression ratio, CPU cost, and
   compress/decompress speed under a controlled memory-pressure workload
   (swap a known working set, time it, read `zramctl` stats). The default
   stays zstd until the numbers say otherwise.
2. Swappiness: sweep several values (e.g. 60 / 100 / 150 / 180) under the
   same pressure workload; adopt the value that measures best, not a
   picked number. 100 is an interim default, not a verdict.
3. I/O schedulers: per storage type (rotational, SATA SSD, NVMe), compare
   the ElTo rule against the kernel default with `fio`; a rule survives
   only where it beats the default, otherwise it is deleted.
4. systemd-oomd: inspect which policies Arch's defaults would arm
   (drop-ins, ManagedOOM properties), then test a minimal policy under
   real memory pressure before anything is enabled.
5. Preemption / CPUFreq: read-only observation via `elto-bench`; no
   overrides without measured justification.

- Tooling: `/usr/local/bin/elto-bench` prints per-boot baseline: kernel,
  preemption config, boot time (systemd-analyze), RAM after boot, zram
  status + algorithm + swappiness, per-disk schedulers, oomd state, CPUFreq
  driver/governor. `/usr/local/bin/elto-bench-suite` is the controlled
  harness: `env`, `baseline` (stock), `profile` (ElTo), `isolate
  zram|swappiness|iosched`, `report` (results.md + REPRODUCE.md). It needs
  `stress-ng` and `fio` for the full matrix and says SKIP honestly when a
  tool is missing. Nothing is claimed as measured before this output
  exists.
- Workloads for the comparisons: memory pressure (controlled allocator),
  KDE responsiveness (plasmashell latency under load), app launch time,
  storage throughput/latency (`fio`), CPU use (mpstat/top samples).
- Available to us: VMs only (no physical old hardware). Any "old dual-core"
  number would be simulated, so we do not quote one.
- VM limit: QEMU timing and I/O numbers are not physical-hardware numbers;
  they validate configuration and rough behavior, not absolute performance.

## Phase 5 - deliverables (current)

- Kernel: stock Arch `linux` (unchanged, intentionally).
- Configuration layer (this profile): zram, sysctl, I/O scheduler rules -
  all plain files, reproducible from this repo (`configs/`, wired by
  `scripts/sync-assets.sh`). systemd-oomd is documented but intentionally
  not enabled (Phase 4 item 4).
- Measurement tool: `elto-bench` (baseline comparisons vs. pre-profile
  boots come from running it before/after - the "before" baseline is a boot
  with the active files removed or renamed; recovery below).
- Recovery/fallback: every active piece is a single reversible file:
  - disable zram: `sudo rm /etc/systemd/zram-generator.conf` (+ reboot)
  - revert sysctl: `sudo rm /etc/sysctl.d/90-elto-memory.conf` (+ reboot)
  - revert schedulers: `sudo rm /etc/udev/rules.d/60-elto-iosched.rules` (+ reboot or `udevadm trigger`)
  - oomd: nothing to revert (not enabled). If it ever is:
    `sudo systemctl disable --now systemd-oomd`
  - broken boot: the GRUB/syslinux "basic graphics" entry and the live ISO
    remain untouched paths back in.

## Decisions (his, 2026-11-25, message 14341875)

1. `linux-lts`: not in the ISO. Optional install from the Welcome Center
   after the system is installed.
2. `linux-zen`: same - optional post-install, not in the ISO.
3. Custom ElTo kernel: fully postponed until there is a technical
   justification and measurements proving superiority.
4. Before this profile is finalized: run the Phase 4 comparisons above
   (zstd vs. lz4, swappiness sweep, per-device scheduler checks, oomd
   review), keep only what measures better than the Arch default, and
   keep every change trivially reversible.
