# Native installer VM integration review

Status: DRAFT CONFIGURATION. No execution phase, no installation performed.
These files are not copied into airootfs by sync-assets.sh. They must never
be used against a physical disk. The separate full-module artifact now compiles with 22 modules, including
partition and Python jobs. That is compile evidence only, not an installation.

## Partition review

Grounded in pinned upstream 3.4.3 partition.conf and mount.conf. GPT/UEFI
only. ESP at /efi, 512 MiB recommended, minimum 300 MiB. Btrfs root with
@, @home, @snapshots and @var_log through upstream mount configuration.
The initial choice is none. No erase choice is silently selected. No swap
and no encryption in this first VM profile, so this is not production ready.
Kernels remain under /boot within @. No custom partition shell script.

Before enabling any execution:
- The VM host must create a NEW qcow2 file under its disposable work dir.
  QEMU must attach only that file as its one writable virtio disk, with an
  explicit ELTO-DISPOSABLE serial. Never pass a host /dev path or USB disk.
- Guest guard must require a live archiso command line, QEMU/KVM DMI,
  UEFI firmware, exactly one disk, the expected serial and size range,
  and no mounted child partition. All failures abort, not warn-and-continue.
- Calamares native summary and destructive confirmation must still be used.
  The guard does not replace the user's disk-selection confirmation.
- Capture the selection, summary, execution log, resulting partition table,
  Btrfs layout and first boot after removing ALL live CDs.

## Unpack review

Uses the ISO's immutable /run/archiso/bootmnt/elto/x86_64/airootfs.sfs,
not the writable live overlay. This path follows install_dir=elto and
arch=x86_64 but must be checked inside the actual booted ISO. Launch must
abort if it is missing. No test account or test passwords should be copied.

Open blocker: the raw ISO root includes live-only autologin, sudoers,
firstboot masking, live-user service and archiso initramfs configuration.
Copying it without fail-closed target cleanup is not a valid install.
Cleanup must affect the target root only, remove the empty-password live
account, restore installed firstboot defaults and validate the new account.
Upstream removeuser never fails on userdel errors, so it is insufficient
as the only proof the live account is gone.

## Bootloader review

Uses upstream bootloader module, GRUB UEFI, ID ElToVMTest, /efi from
partition global storage, fallback boot file enabled, no hybrid BIOS setup.

Open blockers: installed mkinitcpio hooks must replace archiso hooks; kernel
image and preset locations must be checked against the actual Arch package
layout before initcpio and grub-mkconfig. The ISO has one kernel, not the
planned LTS fallback. Secure Boot, encryption and snapshot recovery have
not been integrated. A bootloader command returning zero is not proof:
boot the resulting qcow2 without any live ISO and inspect the real screen.

## Build review

A separate pinned native build must enable Python job modules and KPMCore
partition support. Keep unsafe partition debug flags OFF. Verify the exact
module set and all ELF dependencies. Do not reuse the visual-only artifact
as if it could perform an install. No public release or spending allowed.

Upstream source: https://codeberg.org/Calamares/calamares/releases/
Pinned version: 3.4.3, SHA256 recorded in build-test/build-upstream.sh.

## Added guard and build preparation

The read-only guard rejects non-QEMU, non-live, non-UEFI, wrong serial/name/size,
multiple disks, mounted children and any existing partition. Ten pure tests
pass; running it locally refuses the environment. It is wired into a show-only test launcher draft but has not passed inside
a VM with a disposable disk. Target cleanup
is a dry-run plan only. The separate build-vm-installer.sh uses a narrow module
allowlist, enables Python/KPMCore requirements and disables unsafe partition
flags. The full native build completed in GitHub run 45347740820. Runtime dependency
and disk-module behavior remain unverified.

## Schema check caveat

All nine module drafts were checked against the shipped 3.4.3 JSON schemas.
This caught and fixed missing users.autologinGroup. The upstream partition
schema omits defaultPartitionTableType and requiredPartitionTableType even
though its example config documents them and its implementation reads them.
Those two keys were reviewed against the code separately; the remaining
partition object passes its schema. This is static evidence, not a runtime
partitioning test.

## Target audit draft

The new target-audit.py is read-only and not wired into settings.conf. Its
synthetic tests cover live-account rejection, password/locked-root checks,
live service and initramfs leftovers, kernel and preset existence, path
escapes and missing initramfs. It never logs password hashes. It does not prove
that an initramfs is correct or bootable. Runtime inspection with lsinitcpio,
bootloader inspection, and a boot without live media remain required.

ISO9's build log confirms linux.preset used /boot/vmlinuz-linux and
/boot/initramfs-linux.img during image creation. That does not establish that
those files remain inside the final squashfs after archiso cleanup. The
preflight must inspect the immutable source before implementation chooses
whether to copy the kernel from the ISO boot directory. Do not copy a live
archiso initramfs as the installed initramfs.

The pending preflight runner compares its disposable virtual disk with a
fresh blank reference after shutdown. Even a green workflow is insufficient
without that comparison, guard log, module-load log, and actual screenshot
inspection. The configuration still contains no execution phase.
