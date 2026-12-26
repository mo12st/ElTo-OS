# ElTo OS development milestones

Status: private development preview. No public release or spending is authorized. A feature is complete only when its stated test evidence exists.

## M0. Bootable live image, desktop reached

- Build #3 produced an ISO, but the first no-disk QEMU/UEFI boot failed at the initramfs real-root mount.
- Build #4 adds the missing mkinitcpio-archiso target package, removes the obsolete kms hook, and fails publication on initramfs generation errors.
- Build #5 passes and test #3 reaches the Plasma desktop and ElTo Welcome at 90/180/300 seconds. Evidence: https://github.com/mo12st/ElTo-OS/actions/runs/45278535782/artifacts/14869830776 . Test #5 now verifies Meta opens the launcher at 180 seconds and Escape dismisses it. Later idle output wakes to lock/unlock UI. Evidence: https://github.com/mo12st/ElTo-OS/actions/runs/45287148405/artifacts/14874095189 . App launch, custom themes, installation and hardware remain separate unverified gates.
- Gate: checksum passes, inspect actual screenshots, reach and interact with Plasma. Keep the original failure evidence.

## M1. Maintainable source and release evidence

- Editable source import complete: all 164 original file entries match archive digests and executable bits under source/ElTo-OS; original archive retained for provenance. CI now copies this tree. Build5 compatibility fixes are now in editable masters/sync scripts as well; CI retains idempotent checks. Source checks pass, but the editable-source image needs a new build and VM proof.
- Record package manifest, tool versions, SHA256, changelog, build instructions and known issues.
- Keep Arch repositories and pacman behavior compatible. AUR is opt-in and reviewed, never unattended.
- No telemetry, forced updates or unnecessary background services.
- Automated VM evidence before any release claim. Reproducible builds and signed releases remain goals until demonstrated.

## M2. Identity, localization and onboarding

- Original mint/turquoise/charcoal snail identity, consistent logo, wallpapers and light/dark colors.
- Official tagline, selected by the user on 2026-11-24: "I'm El. ElTo... somewhere". Preserve exact wording and punctuation. Older slogans are retired. Approved additive v9 pack imported with nine-theme concepts and optional wallpaper variants. Exact tagline wired into runtime source Welcome/GRUB/SDDM/optional Plymouth; new ISO and VM verification pending. Custom per-theme UI layouts remain separate work.
- Egyptian Arabic and English selectable in ElTo apps through actual string catalogs and a language picker. Upstream KDE and third-party translation coverage is separate.
- Finish Welcome, repair dead controls, keep software installation explicit.
- Gentle optional Egyptian Arabic/English snail humor in normal welcome/update/loading states. Errors, disk warnings and recovery steps stay plain.
- Mint Plymouth snail loading screen with diagnostic fallback. Measure startup speed after boot works, do not claim unmeasured speed.
- Optional startup jingle with off switch. No voice feature claimed yet.
- Gate: real desktop screenshots in both ElTo languages, keyboard/RTL/mixed text test, no clipped controls at normal and HiDPI scaling.

## M3. Plasma desktop presets

- Plasma remains Plasma. Build a reversible "Hyprland-like" preset: keyboard-first shortcuts, minimal panel, tested KWin tiling integration, blur, rounded decorations and short animations.
- Review compatibility/licenses of any KWin script before including it. Keep an easy default reset and low-effects fallback.
- ElTo Flow visual target: dark glass top bar, floating bottom dock, rounded translucent windows, mint/turquoise on charcoal, Flow wallpaper and monochrome icons. Match the approved concept as closely as Plasma allows; do not promise pixel identity.
- Smooth, subtle window open/close and workspace-switch animations, with a visible reduce-motion option and a low-effects fallback.
- Matching glass application launcher with search, categories, keyboard navigation and clear focus states.
- Panel, launcher, widgets, SDDM, lock screen, terminal/GTK colors, icons and cursor should form one identity.
- Gate: compare real VM screenshots with the approved concept, then test animations, reduce motion and launcher interactions. All remain planned until that evidence exists.
- Optional real Hyprland session is separate future work, not a renamed Plasma shell.
- Test multi-monitor, scaling, keyboard navigation, accessibility and power behavior in their supported scope.
- Optional Dock and Desktop Presets live here, avoid forking upstream components.
- Classic is the default ElTo identity theme. Runtime source now includes a light mint palette, original snail wallpaper and upstream two-panel first-login layout. Fresh ISO/VM evidence is pending. Flow remains a planned optional preset.
- Theme Manager palette-preview source saves/restores the previous palette without overwriting unrelated config. Ten isolated state tests and a local Qt screenshot pass. Full theme switching remains planned; no VM functionality claim yet.
- Welcome source repairs optional-software scrolling, terminal fallback and the skip marker. The missing console font override is removed. VM recheck pending.
- Theme Manager: list available packs with previews and one-click apply across desktop, lock/login, boot, colors, icons, wallpaper and Zen chrome. Separate per-user changes from privileged system changes, request authentication only when needed, preserve prior configuration and provide a safe reset. No claim of atomic switching until failure/recovery tests pass.
- Application identity: plan matching styles for video and audio players, Zen, Dolphin and other safely customizable apps in every supported theme. Use supported toolkit colors, decorations, icons and app-specific options; custom app chrome is separate work. Preserve playback, navigation, accessibility, security UI and user settings. Apps that cannot safely follow must retain native behavior with the limitation stated.
- Application identity gate: actual VM screenshots and functional checks for each shipped app/theme combination, including RTL/HiDPI, restart needs, low-effects fallback and restore. Design boards are not implementation evidence.
- Theme Manager gate: disposable-VM proof for each supported pack, partial failure, cancel, restore, reboot/login consistency, reduced motion and low-effects mode; browser security and personal profiles remain intact.
- Later theme packs include Retro 95, 95, Mono, Aero, Retro Aero, Y2K and Unix (terminal-inspired, green/amber options). Each is system-wide and switchable, covering logo, boot splash, login, colors, icons and wallpaper. Design assets alone do not prove integration; verify each transition and reset in a disposable VM.

## M4. Diagnostics and applications

- Read-only Control Center, System Monitor and CLI first, using actual system state and honest unavailable states.
- Hardware detection must be read-only before any separately reviewed driver-management operation.
- Spectacle screenshot/recording shortcuts, tested under the actual Plasma session.
- Zen Browser replaces Firefox as the requested preinstalled default. Research official distribution options, review supply-chain/licensing and update paths, then verify launch and default-browser behavior in the VM. Match each theme through supported colors/chrome without disabling browser security. Planned, not shipped or verified.
- Verify selected app availability/licensing and package sources: Dolphin, Ark, Konsole, Neovim, Firefox, Chromium, Git/GCC/Clang/CMake/Qt, VLC/MPV/FFmpeg, Steam/Lutris/Bottles, MangoHud/GameMode, btop/Fastfetch and KDE Partition Manager.
- Wine + Winetricks setup is opt-in where appropriate. Claim compatibility only for tested applications.
- Flatpak/Nix, developer/gaming/laptop presets, theme/dotfiles management and software-center links remain optional and explicit.
- Guest mode requires isolated temporary storage and VM-tested cleanup that cannot target existing user homes.
- Harmless offline optional Easter Eggs are low priority. No data collection, surprise destructive actions or mandatory interruption.

### ElTo Pulse and ElTo Control, explicit theme coverage

- ElTo Pulse: user-defined notification bar/center, planned with no module shipped yet. Build on existing KDE notification infrastructure where possible, not a substitute system monitor or updater. Preserve notification actions, privacy, Do Not Disturb and accessibility. The separate performance monitor remains a distinct app requirement.
- ElTo Control: current ElTo Control Center is a PyQt6 settings-launcher scaffold, not the finished app.
- ElTo Monitor now has a read-only source foundation for CPU/RAM/root filesystem/thermal-zone/process metrics with explicit unavailable states. Twelve parser/live-read tests and a local offscreen Qt capture pass. It is not in build6 and is not VM-verified. Nine-theme layouts, localization and End Task remain pending. Integrate the requested task-manager process list and End Task controls here, without silently expanding read-only monitoring into actions. End Task needs an explicit per-process confirmation, identity recheck against PID reuse, same-user scope and clear unsaved-work warning; no automatic killing or privilege escalation.
- Pulse, Control and the separate Monitor/task-manager must adapt to all nine approved identities: Classic, Flow, Retro95, faithful95, Aero, Retro Aero, Y2K, Mono and Unix. Inherit supported theme tokens and preserve readable focus/error/security states. No fake controls or palette-only completion claim for custom layouts.
- Gate for each app/theme: real VM screenshot plus functional navigation, keyboard, RTL/mixed text, HiDPI, contrast, reduce-motion and restore tests. All nine adaptations are currently unverified.

## M5. Safe updates and recovery

- Full-system native pacman workflow, one package transaction at a time, clear changes and explicit approval.
- Detect installed Btrfs/Snapper configuration, available space and live-session boundary before writes.
- Pre/post update snapshots via reviewed standard tooling. Failed snapshot blocks update. Preserve update history and logs.
- Snapshot cleanup never removes last known-good recovery point and is disabled until tested.
- Btrfs snapshots on the same disk are not backups. External backup is a separate feature.
- Bootable snapshots, LTS fallback kernel and offline manual recovery must work before automatic rollback can be considered.
- Define machine health signals after boot/update, not detection from user complaints. Automatic rollback needs explicit opt-in, boot-compatible snapshot topology, failure-loop protection and proof it does not silently roll back personal data.
- Gate: disposable-VM tests for healthy update, snapshot failure, low space, interruption, service failure, broken kernel, successful recovery and retained known-good path.

## M6. Installation and platform hardening

- Graphical ISO installer requested: simple, light and polished, with several approved ElTo appearance choices. Calamares is the user-confirmed installer choice (2026-11-24); it is not yet shipped or tested. Implement after core OS foundations and before/alongside full theme work.
- Calamares remains a configuration skeleton, not shipped in the first ISO. Keep appearance selection separate from partition/destructive confirmations. Theme choice must never hide disk, encryption or data-loss warnings.
- Test explicit partition selection, clear destructive confirmation, successful install, boot after ISO removal and removal of live-only privileges/autologin.
- Secure Boot, full-disk encryption, hardware-specific driver changes and broader hardware support stay planned until their own test coverage exists.
- No host disk or personal data is used for installation/recovery tests.
- Custom ElTo kernel is research only, no untested tuning or kernel fork planned for the first release.

## M7. Theme store, after core OS and theme validation

- Build core OS/apps and disposable-VM tests first, then nine system-wide theme packs, then a local/offline-first theme store.
- Private repository only, no payments or publishing. Imported packs need a reviewed manifest, license, scoped files, integrity checks, preview, explicit install, restore and failure handling. No arbitrary install scripts.
- A local catalog or design preview is not a working theme store.

## Delivery rule

Report milestones with commit/run/artifact evidence and a short known-issues list. Never convert a green build, installed package, mockup or scaffold into a claim that a feature works.

## Native code and low-spec acceptance

Rust is the user-selected direction for ElTo program logic. Stage1 adds a dependency-free metrics library and experimental CLI under source/ElTo-OS/rust, locally compiled/tested but not shipped in ISO or VM-verified. Keep existing Python scaffolds until parity and native Qt/Kirigami integration pass. No speed claim from language alone. See the Rust README and documentation/LOW-SPEC-TEST-PLAN.md for staged gates and proposed budgets. These are targets, not advertised minimum hardware requirements.

## Needs-based installer and small-tool follow-through

Needs-based setup has a non-installing local questionnaire/model prototype,10 tests and untested generated Calamares dummy config under installer/questionnaire. No packages, services or disks change. Minimal target composition, browser/accessibility coverage and dependency-size resolution remain open before real disposable-disk install tests. The current full live root is not a minimal target.

Main ElTo family remains Welcome, Control, Pulse notifications, Monitor/task manager and Theme Center/store. Do not replace these with the small-tool list. Candidate later utilities: Info reuses read-only CLI, Space scans chosen-folder usage without deletion, Quick reuses native settings, Capture reuses Spectacle. Notes waits for a missing workflow. No new always-running helpers or automatic cleaner.
