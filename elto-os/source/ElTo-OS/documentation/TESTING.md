# Testing ElTo OS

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
