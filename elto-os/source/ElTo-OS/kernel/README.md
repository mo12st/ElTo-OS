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
- OOM: `systemd-oomd` enabled with upstream defaults.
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

## Phase 3 - distribution strategy

- Primary: stock Arch `linux` (shipped in the ISO).
- LTS fallback: `linux-lts` is NOT in the live ISO yet (adds ~200 MB and
  boot-menu complexity - needs the owner's go-ahead). Documented path on an
  installed system: `sudo pacman -S linux-lts linux-lts-headers`, then
  re-generate boot entries; both kernels stay installed, the boot menu
  picks either. The installer skeleton does not automate this yet.
- Linux Zen: optional, not shipped. `sudo pacman -S linux-zen`; same
  coexistence rules. No ElTo opinion until `elto-bench` comparisons exist.
- No custom scheduler patches without measured evidence (his rule, kept).

## Phase 4 - testing

- Available to us: VMs only (no physical old hardware). Any "old dual-core"
  number would be simulated, so we do not quote one.
- Tooling: `/usr/local/bin/elto-bench` prints per-boot baseline: kernel,
  preemption config, boot time (systemd-analyze), RAM after boot, zram
  status + algorithm + swappiness, per-disk schedulers, oomd state, CPUFreq
  driver/governor. VM runs of this are the benchmark evidence; nothing is
  claimed before that output exists.
- VM limit: QEMU timing and I/O numbers are not physical-hardware numbers;
  they validate configuration and rough behavior, not absolute performance.

## Phase 5 - deliverables (current)

- Kernel: stock Arch `linux` (unchanged, intentionally).
- Configuration layer (this profile): zram, sysctl, I/O scheduler rules,
  systemd-oomd - all plain files, reproducible from this repo
  (`configs/`, wired by `scripts/sync-assets.sh`).
- Measurement tool: `elto-bench` (baseline comparisons vs. pre-profile
  boots come from running it before/after - the "before" baseline is a boot
  with the active files removed or renamed; recovery below).
- Recovery/fallback: every active piece is a single reversible file:
  - disable zram: `sudo rm /etc/systemd/zram-generator.conf` (+ reboot)
  - revert sysctl: `sudo rm /etc/sysctl.d/90-elto-memory.conf` (+ reboot)
  - revert schedulers: `sudo rm /etc/udev/rules.d/60-elto-iosched.rules` (+ reboot or `udevadm trigger`)
  - disable oomd: `sudo systemctl disable --now systemd-oomd`
  - broken boot: the GRUB/syslinux "basic graphics" entry and the live ISO
    remain untouched paths back in.

## Decisions left open (need his word)

1. Add `linux-lts` (+ headers) to the live ISO with boot-menu entries
   (real fallback everywhere; ISO grows ~200 MB) - or keep LTS a
   post-install step.
2. Ship `linux-zen` in the ISO as a third boot option (another ~200 MB) -
   or document-only.
3. Whether a custom-compiled ElTo kernel is ever justified: on the free
   Actions tier a full kernel build is slow and fragile, and his own rule
   says don't replace the working kernel without passing tests. Current
   stance: not justified until `elto-bench` evidence says the runtime
   profile is not enough.
