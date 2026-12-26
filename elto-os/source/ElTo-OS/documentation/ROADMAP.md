# ElTo OS roadmap (spec section 14) - status per phase

| Phase | Scope | Status in this drop |
| --- | --- | --- |
| 1 | Arch + Plasma + apps + drivers/audio + Btrfs/Snapper | Package lists and configs done; NOTHING installed or run on real hardware |
| 2 | Branding, Plasma customization, wallpapers, login/boot appearance | Snail mascot, logo, wallpapers (dark+light), color schemes, Konsole theme, SDDM theme, GRUB theme, Plymouth theme, look-and-feel package, fastfetch identity. Not yet done: full icon theme, cursor theme, GTK theme, system sounds, boot ANIMATION (static Plymouth only) |
| 3 | Archiso config + installer | archiso profile complete in source. Installer: Calamares chosen, skeleton config, NOT in ISO yet |
| 4 | Welcome, Update Manager, Control Center | Scaffolds that run; scope docs in DESIGN-apps.md |
| 5 | Bootable snapshots, health checks, recovery | DESIGN-snapshots.md picks Snapper + snap-pac + grub-btrfs + GRUB boot counting; nothing automated yet, by design |
| 6 | Custom kernel, stable ISOs | Not started; kernel/README.md records the policy |

Hard blockers before "release": an Arch build host, VM testing of the ISO
(documentation/TESTING.md), Calamares actually launched, Phase 5
prototype with forced-failure tests.
