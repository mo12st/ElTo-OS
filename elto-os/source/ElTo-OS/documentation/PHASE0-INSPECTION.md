# Phase 0 inspection (ecosystem roadmap, Foundations)

Status: INSPECTION ONLY. Nothing in Phase 0 is implemented by this document.
Scope approved by the owner (Telegram 15959911): Phase 0 only, no Phase 1.
Rules: no overwriting working features, incremental steps, VM evidence for each
step, no invented benchmarks, kernel work stays measurement-only.

## What Phase 0 contains (ecosystem doc, section 12)

1. Decide the filesystem: Btrfs with an `@` / `@home` layout in the ISO build.
2. Create a signed `elto` pacman repository (GitHub Pages) with packaging
   conventions (`elto-*` names, optional by default).
3. Ship Guardian (snapshots) in the base ISO and test snapshot and rollback in
   a VM, including pre-update hooks and GRUB rollback entries.

## What already exists (read from the repo, not assumed)

| Item | Current state | Source |
| --- | --- | --- |
| Filesystem for installed system | Btrfs chosen; subvolumes `@`, `@home`, `@snapshots`, `@var_log`; zstd:1 | installer/calamares/vm-install/modules/partition.conf, mount.conf |
| Live ISO | archiso, squashfs root, boot modes `bios.syslinux` + `uefi.grub` | archiso/profiledef.sh |
| Installed bootloader | GRUB (Calamares bootloader.conf: grub, EFI fallback on) | vm-install/modules/bootloader.conf |
| Snapshot tooling in the ISO package list | snapper, snap-pac, grub-btrfs, btrfs-assistant, btrfs-progs, grub | archiso/packages.x86_64 |
| Snapshot design | Snapper + snap-pac + grub-btrfs on GRUB, /boot inside `@`, boot counting designed, manual rollback first | documentation/DESIGN-snapshots.md |
| Installer | Calamares config skeleton exists; Calamares is NOT in the ISO | documentation/ROADMAP.md |
| Update Manager | scaffold; no snapshot or rollback wiring | elto-updater |
| Package signing | build-time pacman.conf uses official repos only; no `[elto]` repo | archiso/pacman.conf |

## Findings and conflicts

1. Layout: the ecosystem doc says `@` / `@home`. The repo already has four
   subvolumes. Snapper needs `@snapshots`, and `@var_log` keeps logs outside
   rollback. Resolution: keep the existing four. The doc is a subset, not a
   contradiction.
2. "Guardian in the base ISO": the packages are already in the live ISO, but a
   live overlay cannot be snapshotted (DESIGN-snapshots section 7). Guardian
   only does anything on an INSTALLED Btrfs root. So Phase 0 cannot be proven by
   booting the live ISO.
3. No installed system exists to test. Calamares is not in the ISO, so the
   snapshot and rollback tests need a scripted install in CI (disk image,
   same subvolume layout, pacstrap of a minimal system, same GRUB and Snapper
   packages) booted in QEMU UEFI. That tests Guardian, not the Calamares path.
   Calamares integration stays a later step.
4. Bootloader: ISO uses GRUB for UEFI and syslinux for BIOS. Installed system
   uses GRUB. grub-btrfs requires GRUB, so there is no bootloader conflict.
   Not touched: the ISO boot menu.
5. Signed repo hosting: the source repo is private. GitHub Pages for a private
   repository generally needs a paid plan, which I could not verify for this
   account (the API did not return a plan). Options: a second PUBLIC repo that
   holds only built packages and the signed database (no source), or release
   assets. The signing key is a custody decision for the owner.
6. Kernel: Guardian must not interact with the kernel profile. Stock `linux`
   stays primary; no kernel change is part of Phase 0.

## Proposed order (each step small, VM-tested, evidence logged)

- 0.1 Scripted Btrfs install test image in CI (layout from partition.conf).
- 0.2 Snapper config + snap-pac pre/post snapshots proven on that image
  (a pacman transaction creates a snapshot pair; file shows in snapshot).
- 0.3 grub-btrfs: snapshot submenu appears; boot a read-only snapshot in QEMU.
- 0.4 Forced-failure rollback test (broken update, boot an older snapshot,
  manual rollback), with `/home` untouched.
- 0.5 Packaging conventions document and an UNSIGNED local `elto` repo built in
  CI from one trivial package, to prove the mechanism.
- 0.6 Signing and hosting, only after the owner decides key custody and host.
- Boot counting and auto-rollback stay out of Phase 0 (design section 4 calls
  for a prototype; the ecosystem doc lists only snapshots and rollback entries).
