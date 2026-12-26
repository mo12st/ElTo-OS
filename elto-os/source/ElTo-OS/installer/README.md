# ElTo installer

Chosen path: Calamares (graphical, official repos) as the default,
archinstall (official repos) as the expert/CI path. Rationale and the
Btrfs/LUKS/linux-lts/snapper plan: ../documentation/DESIGN-installer.md.

Contents now: config SKELETONS only (calamares/settings.conf,
calamares/branding/elto/branding.desc). Calamares is deliberately not in
the ISO package list until this config has been launched once on a real
Arch host. See ../documentation/TESTING.md.

Post-install jobs still to write (tracked in the design doc):
- remove live-only autologin and sudoers files
- install linux-lts as fallback kernel
- create snapper configs and enable grub-btrfsd on the installed system
