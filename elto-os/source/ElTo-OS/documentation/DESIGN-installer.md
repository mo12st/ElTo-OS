# ElTo installer evaluation (spec section 12)

Status: native3.4.3 welcome rendering verified in a disposable UEFI VM,
light/dark, using a separate visual-only build. No target disk or installation
was tested. The illustrated Qt prototype is a separate program. New install
drafts live in installer/calamares/vm-install with execution absent and a
separate partition/unpack/bootloader review ledger. See REVIEW.md there.

## Options considered

### Calamares (RECOMMENDED)
- Not in the official Arch package repository at the2026-11-24 check.
  AUR packaging exists, but requires source review and building. Upstream
  development moved to Codeberg; current release page lists3.4.3.
  Sources: https://archlinux.org/packages/search/json/?name=calamares
  https://aur.archlinux.org/packages/calamares
  https://codeberg.org/Calamares/calamares/releases/
- Covers every spec requirement with existing modules: UEFI, GPT, Btrfs
  with subvolume layout (the `partition` module + `fstab`, or a custom
  `mount` job), swap choice, bootloader install, user creation, LUKS
  encryption, locale/keyboard.
- Branding module takes our snail/identity (`branding.desc` skeleton
  included).
- Everything is configuration, no fork. Spec rule: do not reinvent.

### archinstall
- Official repos, terminal-based, scriptable with JSON profiles.
- Good as the EXPERT path and as an automated test install in CI.
- Not the friendly graphical installer the spec asks for as the default.
- Kept as a secondary supported path: `installer/archinstall/` later.

### Custom installer
- Rejected outright (spec rule: never reinvent infrastructure).

## Calamares plan for ElTo

1. Package `calamares` is NOT in the first ISO's package list yet. It gets
   added only after the config below is validated on an Arch host - an
   installer that was never launched is not a deliverable.
2. Btrfs install layout must match documentation/DESIGN-snapshots.md:
   subvolumes `@`, `@home`, `@snapshots`, `@var_log`; `/boot` inside `@`;
   ESP FAT32 mounted at `/efi` (NOT `/boot`, so kernels stay snapshotted).
   This needs either the `partition` module's Btrfs support plus a custom
   `mount`/`fstab` tweak, or a small documented `shellprocess` job. This
   is the one risky custom piece and must be VM-tested before release.
3. Post-install jobs (shellprocess, listed not yet written):
   - remove live-only files: `/etc/sddm.conf.d/20-elto-live-autologin.conf`,
     `/etc/sudoers.d/10-elto-live`
   - install `linux-lts` as the fallback kernel (spec section 2; the ISO
     ships one kernel, the installed system gets both)
   - create snapper configs for `@` and `@home`, enable
     `grub-btrfsd.service` ONLY there
   - first-boot: run ElTo Welcome
4. Optional encryption: Calamares LUKS1/LUKS2 support is standard; with
   GRUB the unlock happens in GRUB (slow but one prompt). Documented.
5. "Never overwrite the developer's existing system without explicit
   confirmation" (spec section 15): the `partition` module's default is
   manual/explicit choice; ElTo ships NO automated erase-and-install
   welcome-page default. Erase disk stays a deliberate user action behind
   Calamares' own confirmation.

## Skeleton shipped here

`installer/calamares/settings.conf` - module order skeleton.
`installer/calamares/branding/elto/branding.desc` - ElTo branding.
Both are starting points from upstream Calamares documentation, adjusted
for the module names above. They WILL need changes on a real host; that
is expected and documented, not hidden.


## Next runtime test boundary (2026-11-24)

The illustrated Qt journey is not Calamares. Before integrating an installer,
build a pinned upstream source release and verify its checksum/signature;
review dependencies instead of treating an AUR build recipe as trusted code.
First launch only welcome/locale/keyboard/summary pages with no execution
phase in a disposable VM, using a blank image file as the only writable disk.
Capture actual light/dark native Calamares pages and logs. Do not call a
branding launch a successful install. The existing install settings remain
incomplete: no partition, unpackfs or bootloader module configuration yet.
Full install/reboot tests must follow with explicit disposable-disk assertions.
Upstream testing reference: https://calamares.euroquis.nl/docs/test-guide/
