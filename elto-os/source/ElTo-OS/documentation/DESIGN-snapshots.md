# ElTo Update Safety: bootable snapshots design

Status: DESIGN, researched 2026-11-23. Nothing in this document is
implemented beyond installing the tooling packages. Spec section 6 requires
choosing a technically reliable bootable snapshot mechanism BEFORE any
automatic rollback. This is that choice.

## 1. The actual problem

A Btrfs snapshot of `/` alone is not a bootable rollback. The failure modes:

1. **Kernels and initramfs live in `/boot`.** If `/boot` is a separate
   partition or a non-snapshotted subvolume, rolling back `/` after a kernel
   update leaves the NEW kernel in `/boot` with OLD modules in the rolled-back
   root. The system may not boot, or boots with broken drivers.
2. **The EFI system partition (ESP)** holds the bootloader. It is FAT32 and
   cannot be snapshotted by Btrfs. Bootloader entries that reference
   snapshotted paths must be managed explicitly.
3. **Bootloader integration is the hard part.** Snapshots must appear as boot
   entries, and boot entries must point at a kernel + initramfs that match the
   snapshot's modules.
4. **Automatic rollback needs failure detection.** "The boot failed" is not
   something userspace after a successful boot can know. You need boot
   counting: the bootloader assumes failure until userspace proves success.
5. **Non-critical failures must never trigger rollback** (spec section 6).
   A failed Bluetooth service is not a failed boot.
6. **User data must survive.** `/home` (and anything else the user owns)
   stays outside the rollback boundary, on its own subvolume.
7. **The last known-good state must never be auto-deleted.** Retention
   policy must pin it.

## 2. Subvolume and partition layout (chosen)

```
ESP (FAT32, ~1 GiB)          - EFI executables only: GRUB core, grub.cfg
/      -> subvolume @        - snapshotted root (includes /boot!)
       -> subvolume @home    - NEVER rolled back
       -> subvolume @snapshots (aka /.snapshots) - snapper data
       -> subvolume @var_log - logs outside rollback (audit trail)
swap   -> zram (default) or swapfile on @ with snapper exclusion
```

Key decision: **`/boot` lives inside the `@` root subvolume**, not on its
own partition and not on the ESP. GRUB reads Btrfs natively
(`insmod btrfs`), so it can load the kernel and initramfs from inside any
snapshot. This makes every snapshot self-contained: kernel, initramfs and
modules always match. This is the layout openSUSE and grub-btrfs assume.

Trade-offs accepted and documented:
- GRUB's Btrfs driver is read-only and supports no RAID5/6 and no
  compression it doesn't know (zstd is supported since GRUB 2.04; fine).
- With LUKS full-disk encryption including `/boot`, GRUB must decrypt
  (slow first unlock, single password prompt is acceptable). The installer
  must NOT place a second encrypted `/boot`.
- `grub-mkconfig` regenerating entries must not clobber snapshot entries:
  grub-btrfs manages them in a separate submenu file.

## 3. Mechanism candidates evaluated

### A. Snapper + snap-pac + grub-btrfs on GRUB  (RECOMMENDED)

- **snapper**: snapshot lifecycle, retention policies (number/timeline),
  cleanup. Official repos. Mature (openSUSE has shipped it for a decade).
- **snap-pac**: pacman hooks -> pre/post snapshots on every transaction.
  Official repos. This is exactly "automatic pre-update snapshots" from
  spec section 6 without writing our own hook.
- **grub-btrfs**: watches `/.snapshots` (inotify) and regenerates a GRUB
  submenu with one boot entry per snapshot. Official repos. Booting a
  snapshot entry gives you that root, read-only, with matching kernel.
- Rollback = pick a snapshot in the GRUB menu, boot it, then either keep
  it or make it permanent with `snapper rollback` (or manual subvolume
  swap in the recovery entry). Manual-first matches the spec.

Weaknesses: `snapper rollback` rewrites the default subvolume and is a
foot-gun with nested subvolumes; we will document the manual path and ship
automation only after VM testing. GRUB boot counting is not built in (see
section 4).

### B. systemd-boot + snapper

systemd-boot is cleaner and faster than GRUB, and it has REAL boot
counting (entry suffix `+3-1.tries` + `systemd-boot-check-no-failures`? -
see below). But: it cannot read Btrfs. Kernels must live on the ESP, which
breaks snapshot self-containment unless every snapshot creation also
copies kernels to the ESP and writes a loader entry (this is what
`sdboot-manage` and AUR tooling attempt; none is in official repos).
Rejected for Phase 5 core; may be revisited if we ship UKIs later.

### C. Limine + limine-snapper-sync / limine-mkinitcpio-hook

Limine has native Btrfs snapshot booting support and is the most elegant
design here. But the snapshot integration tools live in the AUR, not the
official repos, and the spec (section 15) says prefer reliable upstream
projects and avoid unnecessary dependencies. Also Limine on BIOS needs
extra setup. Rejected as default; listed as the first candidate if the
project ever leaves official-repos-only.

### D. Timeshift

rsync mode doesn't fit the Btrfs design; Btrfs mode has no pacman hook
integration and no bootloader integration of its own. Redundant with
snapper + snap-pac. Rejected.

### E. btrbk / snap-sync / custom scripts

Backup-oriented (send/receive to other disks), not boot-time rollback.
Complementary later for real backups; not this system.

## 4. Failure detection: boot counting

The chosen auto-recovery input is **boot counting**, the only mechanism
that detects "the graphical stack never came up" without false positives
from harmless service failures:

- GRUB side: a small `grubenv` counter and a custom but documented script
  block (inspiration: Ubuntu's and Fedora's GRUB boot counting). On each
  normal entry boot, GRUB increments `boot_counter` and clears the
  "boot succeeded" flag.
- Userspace side: `elto-boot-success.service` runs LATE in boot
  (after `graphical.target`, i.e. after SDDM is actually up) and, when it
  succeeds, resets the counter and records the current snapshot/subvolume
  as last-known-good in `/var/lib/elto/last-known-good`.
- Threshold: if the counter reaches 2 consecutive failed boots of the
  SAME default entry, GRUB shows the snapshot menu automatically and
  offers the last-known-good snapshot as the new default ON USER
  CONFIRMATION, never silently. Spec: never roll back because of a
  harmless failure; only a boot that never reached graphical target
  counts as failure.
- `systemd-boot-check-no-failures.service` is explicitly NOT used as a
  rollback trigger: it trips on any failed unit, including harmless ones.

Phase 5 will prototype this in a VM with forced failures (broken
initramfs, killed SDDM) before it ships. Until then, ElTo ships manual
rollback only: GRUB snapshot menu + documented recovery.

## 5. The ElTo Update Safety workflow (target, spec section 6)

1. Updater detects updates (checkupdates; no parallel package managers -
   one transaction lock via pacman's own db lock).
2. snap-pac creates the pre snapshot automatically during `pacman -Syu`.
3. Update runs; snap-pac creates the post snapshot.
4. If a reboot is needed (kernel, glibc, systemd, mesa changed), notify
   and suggest it; never force.
5. On next boot, `elto-boot-success.service` verifies graphical target
   reached + NetworkManager online-or-local + no kernel taint from Oops;
   only then marks the state good.
6. If boot fails twice, GRUB offers last-known-good snapshot on
   confirmation. Nothing is deleted automatically; retention keeps the
   pinned last-known-good forever until the user unpins it.

## 6. Retention policy (snapper config shipped to installed systems)

- timeline: off by default (avoid surprise disk growth)
- number cleanup: keep 8 important + last-known-good pinned (description
  `elto-last-known-good`, cleanup algorithm must skip pinned entries)
- space: `snapper setup-quota` optional, documented, default off

## 7. What is NOT done yet (honest list)

- No snapper config is created on the live ISO (a live overlay filesystem
  cannot be snapshotted; the installer must create configs on the
  installed Btrfs root).
- No `elto-boot-success.service`, no GRUB boot counting, no auto-rollback.
- `snapper rollback` is documented as dangerous-with-nested-subvolumes and
  not wired to any UI.
- grub-btrfs is installed but its path unit must only be enabled on the
  installed system by the installer/first-boot step, after snapper configs
  exist.
- No testing of any of this has happened: needs an Arch host + VM
  (documentation/TESTING.md).

## 8. Sources (upstream documentation, retrieved 2026-11-23)

- Snapper: http://snapper.io/ and Arch Wiki "Snapper"
- snap-pac: Arch Wiki "Snapper#Wrapping_pacman_transactions_in_snapshots"
- grub-btrfs: https://github.com/Antynea/grub-btrfs (README: boot into
  read-only snapshots, inotify regeneration)
- Arch Wiki: "Btrfs#Booting_into_snapshots", "GRUB#Btrfs",
  "Systemd-boot#Boot_counting", "Unified_kernel_image"
- openSUSE documentation: snapper rollback concepts

Note: these were verified from project documentation; the exact GRUB
boot-counting script block is the one piece that still needs a prototype
before it is claimed working.
