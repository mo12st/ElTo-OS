# ElTo OS

"Arch Linux, the way I want it." A personal Arch-based distribution:
curated packages, a distinctive KDE Plasma desktop (ElTo Plasma), a
minimalist snail identity, and a reliability plan built on Btrfs
snapshots. Close to upstream Arch; no forks, no new package ecosystem.

Status: **source prototype 0.1**. It has never been built into an ISO or
booted - the authoring environment has no Arch tooling. See
documentation/TESTING.md for exactly what is and is not verified.

## Layout (spec section 13)

```
archiso/          buildable archiso profile (generated packages file + airootfs)
packages/         curated package lists (masters) + rationale
configs/          system config masters mirrored into airootfs
plasma/           look-and-feel, color schemes, panel layout
themes/           SDDM, GRUB, Plymouth, Konsole themes
wallpapers/       ElTo Dark / ElTo Light masters
branding/         snail mascot, logo, wordmark, fastfetch identity
scripts/          build, asset sync, validation, offline package check
kernel/           kernel policy (linux default, linux-lts fallback)
installer/        Calamares evaluation + config skeleton
elto-welcome/     first-boot app (Phase 4 scaffold)
elto-updater/     update manager (Phase 4 scaffold; read-only checks work)
elto-control-center/  unified settings launcher (Phase 4 scaffold)
recovery/         recovery design pointer (Phase 5 comes later, on purpose)
documentation/    roadmap, design docs, testing
```

## Build (on an Arch host only)

```
sudo bash scripts/build.sh            # ISO into out/
sudo bash scripts/build.sh --plymouth # with the (untested) boot splash
```

## Honesty notes

- Snapshots: tooling is installed (Snapper, snap-pac, grub-btrfs) but
  AUTOMATIC rollback is deliberately absent until the mechanism in
  documentation/DESIGN-snapshots.md is prototyped and VM-tested.
- Installer: Calamares is evaluated and configured as a skeleton, but not
  shipped in the ISO until it has actually been launched once.
- The live ISO boots `linux`; `linux-lts` is added by the installer.
- No AUR packages, no binary blobs, no NVIDIA driver by default
  (optional install in ElTo Welcome).
