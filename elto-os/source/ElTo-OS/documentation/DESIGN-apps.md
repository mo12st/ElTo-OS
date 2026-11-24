# ElTo apps: Welcome, Update Manager, Control Center (spec 7-9)

All three are PyQt6 (python-pyqt6, official repos), live in this repo,
and are installed to /usr/lib/elto/<app>/ by scripts/sync-assets.sh.

## ElTo Welcome (scaffold shipped)
Works now: window, live-session notice, real system information, theme
switch (lookandfeeltool / plasma-apply-colorscheme), optional-software
install buttons that call `pkexec pacman -S` only after an explicit
per-item confirmation. Placeholders (visible as placeholders in the UI):
gaming setup, snapshot configuration, update configuration, laptop/desktop
power tuning. Every tab is skippable; a "do not show again" checkbox
writes ~/.config/elto-welcome-done.

## ElTo Update Manager (scaffold shipped)
Works now: read-only update check (checkupdates + flatpak), pacman
transaction history. Disabled by design: applying updates, because spec
section 6 requires snapshot-protected updates and that needs Phase 5.
Final design:
- one global transaction state; while pacman runs, flatpak waits and
  vice versa; pacman's own db lock is the ultimate guard
- update flow = DESIGN-snapshots.md section 5
- history view reads /var/log/pacman.log; rollback history will read
  snapper list + /var/lib/elto/last-known-good
- errors shown verbatim from the tool, plus a one-line hint; never
  swallowed

## ElTo Control Center (launcher, Classic layout in source)
A launcher over KDE System Settings modules, per spec rule "use existing
interfaces". Sections map to kcms: appearance (lookandfeel, colors,
icons, cursors, fonts, wallpaper, kwin effects), system (autostart,
systemd via kcm_systemd, about), performance (powerdevil profiles,
plasma-systemmonitor), software (ElTo Update Manager, kcm_flatpak).
The Classic source-list layout follows the v7 board structure, with a narrow
section list and plain setting rows rather than the old wall of buttons.
KDE modules are checked against kcmshell6 --list before enabling launchers.
Python-tool paths must exist too. Missing or unverified tools and planned
pages stay disabled with a reason. Opening the window changes no setting.
This layout has local Qt navigation/availability tests and screenshots,
not a target-ISO runtime claim. Later phases can replace planned rows with
real pages only where no good upstream module exists.

## Not started
- Arabic localization of the apps (the user is Arabic-speaking; the
  system locale and fonts already support Arabic). Planned with Phase 4.

## ElTo Monitor Classic source layout

The process-first Classic layout now has a compact source list, real process
filter, selection identity, sidebar counters and pause/resume. The original
read-only Linux parsers remain in use. Overview and Storage are honest metric
views, not invented charts or disk inventory. Temperature stays unavailable
when no thermal zones can be read. No End Task action exists.

Local parser tests (12), Qt filter/navigation/pause smoke and pixel inspection
passed. These measurements are from the local test environment, not an ElTo
ISO performance benchmark. The new layout is not in ISO8 and needs target-VM
validation. Other theme structures and the Pulse notification backend remain
unimplemented.
