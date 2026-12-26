# ElTo-ISO

Private build repo for the clean ElTo live ISO. Nothing here is public. The ISO is a release asset of this repository.

- `iso/build.sh`: builds the live ISO with archiso inside an `archlinux` container from the ElTo-Session-open checkout (package lists and installers of that repo, stock Arch kernel, no kernel build). Clean rules: live user without sudo rights, root locked, no sshd, no getty autologin, no debug unit. The build fails if any of those is broken.
- `iso/boot-test.sh`: boots the ISO in QEMU (BIOS, Conroe CPU model) and takes screenshots over QMP.
- `.github/workflows/iso.yml`: manual dispatch only (`src_ref`, `publish`). Splits the ISO into parts under 1.9 GiB when it is larger than 2 GiB (release asset limit), writes SHA256SUMS and JOIN.txt.

Levels: a green run is L2 (QEMU, BIOS). Real hardware is L3 and unproven.
