# Testing ElTo OS

## Current private preview evidence, 2026-11-24

The original source-drop test list below is historical, not the current runtime status.

- Private ISO build7 succeeded from a015df4.
- Read-only UEFI/KVM boot of that ISO reached Plasma with 2 CPUs and 4 GiB RAM.
  Welcome, Dolphin, Konsole, read-only Monitor, palette-only Theme Manager and
  safe Installer Preview were visually inspected. This is not a performance test.
- Build7 has a warm Night Color tint. The source default is now off, but that
  change needs a fresh ISO/VM test before it can be called shipped.
- The separate local Qt installer preview has three working pages. Its
  1024x768 light/dark layout and 1600x1000 reference layout were inspected.
  Optional bundles remain off; Install remains disabled.
- Pinned native Calamares 3.4.3 compiled with welcome/summary only. Initial VM
  startup checks exposed dependency, branding lookup and descriptor gaps.
  Corrections passed native welcome-window rendering in both appearances in
  UEFI VM run45332632233. Summary/navigation was not exercised. These native
  windows do not match the separate Qt prototype exactly; no install claim.
- No target hard disk was attached. No installation, partitioning, bootloader
  setup, theme Apply/Restore, nine-world switching, RTL or hardware validation
  has been performed. Control Center is still a settings-launcher scaffold.

## What was tested in the build environment (honest list)
See TEST-RESULTS.txt for the run of this drop. In short: shell syntax,
Python syntax, profile variable checks, package-name existence against
fresh official repo metadata, asset presence, JSON/QML parse where
possible. NO ISO build, NO boot, NO runtime test: the build environment
has no pacman, no mkarchiso, no QEMU/KVM.

## What must be tested on an Arch host before anyone installs this
1. Build: `sudo bash scripts/build.sh` (optionally `--plymouth`).
2. Boot the ISO in a VM (UEFI and BIOS): VirtualBox or virt-manager.
   - GRUB theme renders; both live entries boot
   - SDDM autologin into Plasma (Wayland) works; X11 session also offered
   - Network (NM+iwd), audio (PipeWire), Bluetooth services up
   - ElTo Welcome starts; theme switch works; fastfetch shows the snail
3. `archinstall`-free manual install to a VM disk with the target Btrfs
   layout, then Calamares config bring-up (installer/README.md).
4. Phase 5 prototype: forced-failure VM tests for boot counting
   (broken initramfs, masked SDDM) BEFORE any auto-recovery ships.

## Rules
- Never test on a machine with data you care about (spec section 15).
- No destructive disk operation is ever scripted in this repo.
