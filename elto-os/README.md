<div align="center">

<img src="branding/v2/banner.png" alt="ElTo OS - mint snail identity on charcoal" width="100%">

### Slow shell, fast system.

A personal Arch Linux + KDE Plasma remix with a mint-snail identity and Arabic-first goals.

**Private development preview · ISO build passed · Not a stable release**

</div>

## Visual identity

Quietly Different: calm, minimal, technical without cyberpunk cliches, personal without being childish. The mark is a geometric spiral-shell snail that stays readable at 16 px; a friendly snail mascot appears in welcome and notification surfaces. The palette is Shell Black `#0C1110`, Deep Charcoal `#151B1A` and Mist White `#E3ECE8`, with ElTo Mint `#73DCC0`, Soft Turquoise `#42BDAF` and Pistachio `#B6D69A` accents. Typography is Noto Sans with Noto Sans Arabic for Arabic-first text.

> Everything in this section is design mockup and concept art. It shows the intended look, not a running desktop. Real boot evidence is linked under **Project status** and is kept separate from artwork.

![Brand board: logo sizes, palette, typography, mascot and desktop modes](branding/v2/brandboard.png)

Two desktop modes are planned: **Classic** (light, familiar panel layout) and **ElTo Flow** (dark glass, minimal bar and dock).

| Classic (light) concept | ElTo Flow (glass) concept |
| :---: | :---: |
| ![Classic light desktop concept art with welcome app](branding/v2/mockup-desktop-classic.png) | ![ElTo Flow dark glass desktop concept art](branding/v2/mockup-desktop-flow.png) |

| Lock screen concept |
| :---: |
| ![Lock screen concept art: glass sign-in card over the shell wallpaper](branding/v2/mockup-lockscreen.png) |

Four wallpapers ship with the identity:

| The Shell | Flow |
| :---: | :---: |
| ![The Shell wallpaper: thin spiral shell lines on charcoal](branding/v2/wallpaper-shell.png) | ![Flow wallpaper: soft mint waves on charcoal](branding/v2/wallpaper-flow.png) |
| **Structure** | **Silence** |
| ![Structure wallpaper: geometric grid in mint and pistachio](branding/v2/wallpaper-structure.png) | ![Silence wallpaper: faint spiral on mist white](branding/v2/wallpaper-silence.png) |

## Theme concepts

Nine switchable system-wide packs are planned: ElTo Classic (default), ElTo Flow, Retro 95, 95, Aero, Retro Aero, Y2K, Mono and Unix. The visual target covers the logo, boot splash, login, colors, icons, wallpaper, window chrome and panels.

**All images below are concept art, not working themes or VM screenshots.** Flow and Classic are shown above. The revised retro-future studies below include the Aero glass v4 update. System-wide switching, reduced-motion controls and per-theme Zen Browser styling remain planned until implemented and VM-tested. Static frost artwork is not proof of live blur or equal performance on weaker hardware.

| Retro 95 concept | 95 concept |
| :---: | :---: |
| ![Retro 95 revised desktop concept](branding/themes/concept-v3/desktops/retro95-desktop-v3.png) | ![95 desktop concept](branding/themes/concept-v1/desktops/95-desktop.png) |
| Aero glass v4 concept | Retro Aero concept |
| ![Aero glass revised desktop concept](branding/themes/concept-v3/desktops/aero-desktop-v3.png) | ![Retro Aero revised desktop concept](branding/themes/concept-v3/desktops/retroaero-desktop-v3.png) |
| Y2K concept | Mono concept |
| ![Y2K revised desktop concept](branding/themes/concept-v3/desktops/y2k-desktop-v3.png) | ![Mono desktop concept](branding/themes/concept-v1/desktops/mono-desktop.png) |

### Latest concept studies, v5

Classic is the default ElTo identity; Flow is optional. Unix adds a terminal-inspired ninth planned pack. These are new design references, not installed themes or working UI.

| Classic default concept | Retro 95 revised concept |
| :---: | :---: |
| ![Classic default desktop concept v5](branding/themes/concept-v5/desktops/classic-desktop-v5.png) | ![Retro 95 desktop concept v5](branding/themes/concept-v5/desktops/retro95-desktop-v5.png) |

| Aero revised concept v5 | Retro Aero revised concept v5 |
| :---: | :---: |
| ![Aero desktop concept v5](branding/themes/concept-v5/desktops/aero-desktop-v5.png) | ![Retro Aero desktop concept v5](branding/themes/concept-v5/desktops/retroaero-desktop-v5.png) |

![Y2K desktop concept v5](branding/themes/concept-v5/desktops/y2k-desktop-v5.png)

![Unix terminal-inspired desktop concept v5](branding/themes/concept-v5/desktops/unix-desktop-v5.png)

![Nine lock-screen concept studies v5, not running lock screens](branding/themes/concept-v5/concepts/lock-studies-v5.jpg)

![Nine login concept studies v5, not running login screens](branding/themes/concept-v5/concepts/login-studies-v5.jpg)

[Unix preferences concept](branding/themes/concept-v5/interactions/unix-preferences-v5.png)

![Theme Manager v5 static concept with Classic default and nine theme choices](branding/themes/concept-v5/interactions/theme-manager-v5.png)

[Current v5 theme specification](branding/themes/concept-v5/THEME-SPEC-v5.md). This supersedes conflicting older concept rules, not their historical assets.

![Nine app identity concept boards v5, not running applications](branding/themes/concept-v5/apps-overview-v5.jpg)

[Application identity specification](branding/themes/concept-v5/APP-IDENTITY-v5.md) · [Editable v5 gallery](branding/themes/concept-v5/INDEX.html)

A Theme Manager is planned to list these packs and apply their supported desktop, lock/login, boot, color, icon, wallpaper and Zen settings. Completion requires VM tests, safe reset and partial-failure handling. See [milestone M3](MILESTONES.md#m3-plasma-desktop-presets).

### Boot and login studies

Earlier concept grids, preserved as design history. The revised per-theme studies are in [concept v3](branding/themes/concept-v3/concepts).

![Earlier boot splash concept grid, not a boot screenshot](branding/themes/concept-v1/concepts/boot-grid.png)

![Earlier login concept grid, not a running login screen](branding/themes/concept-v1/concepts/login-grid.png)

[Theme specification, Zen styling limits and Aero performance modes](branding/themes/concept-v3/THEME-SPEC-v3.md) · [Design archive and checksums](branding/themes/README.md)

## Project status

| Area | Current evidence |
| :--- | :--- |
| ISO build | [Build #5 passed](https://github.com/mo12st/ElTo-OS/actions/runs/45268957932) and produced a real ISO artifact. Build #4 repaired the archiso initramfs hook; build #5 adds live-session service initialization fixes. |
| Source checks | 37 source tests, source validation, and official-repository package-name checks passed in that build. |
| UEFI live boot | **Plasma reached.** [Test #3](https://github.com/mo12st/ElTo-OS/actions/runs/45278535782) booted build #5 in QEMU/OVMF with no hard disk. Actual screenshots show the Plasma panel and ElTo Welcome at 90, 180 and 300 seconds. [Verified screenshot archive](https://github.com/mo12st/ElTo-OS/actions/runs/45278535782/artifacts/14869830776). Later captures show inactive display output; wake/launcher interaction is not yet verified. The desktop still uses earlier styling, not the Flow concept above. |
| Physical hardware | Not tested. Graphics, Wi-Fi, Bluetooth, suspend and sound are not certified. |
| Installation | Calamares configuration skeleton only. Calamares is **not included in this first ISO**. No installation has been verified. |
| Recovery | Btrfs/Snapper/GRUB recovery design only. Bootable rollback is not implemented or verified. |
| ElTo apps | Welcome, Updater and Control Center are PyQt6 scaffolds, not finished system-management tools. |

> Use a disposable virtual machine first. Do not use this preview to replace a working system or put important files at risk. A green build is not a working-desktop, installer, or recovery guarantee.

![Actual VM boot failure after eleven minutes, initramfs emergency shell](https://github.com/user-attachments/assets/4142133f-8a51-40a6-8e63-86197e5010a7)

*Actual QEMU capture from test #1. The job succeeded as an evidence capture, but the OS boot failed. This is not a desktop success.*

### Boot-test history

Test #1 failed at the initramfs root mount. Build #4 fixed the missing archiso-hook dependency. Test #2 reached systemd but stopped at interactive timezone setup. Build #5 fixes live-service initialization and reaches Plasma in test #3. This is boot evidence only, not proof of all applications, stability or installation.

## What is in the source

The goal is a small, understandable layer over Arch, not a new package manager or a heavily patched desktop.

| Component | Purpose | Boundary |
| :--- | :--- | :--- |
| Archiso profile | Builds the live x86_64 image from upstream Arch packages. | Rolling repositories can change future builds. |
| KDE Plasma configuration | Supplies desktop, keyboard and appearance defaults. | Runtime behavior still needs VM and hardware testing. |
| ElTo artwork | Original snail mascot, light/dark wallpapers, colors, SDDM and GRUB theme assets. | Mockups must not be presented as boot evidence. |
| Package groups | Organizes desktop, fonts, networking, audio, apps, graphics and other selected software. | Inclusion does not mean every application was runtime-tested. |
| Arabic setup | Includes Arabic Firefox localization, Noto fonts and keyboard configuration. | Arabic typing, mixed-direction text and RTL layouts need end-to-end acceptance tests. |
| Networking and audio | Includes NetworkManager, iwd, BlueZ, PipeWire and WirePlumber packages. | Device support depends on real hardware and firmware. |
| ElTo Welcome | First-run entry point and links to setup/help. | Scaffold with explicit placeholders. |
| ElTo Updater | Planned clear interface around supported system updates. | No finished update engine or safe-rollback claim. |
| ElTo Control Center | Planned common settings and system information entry point. | Scaffold, not a replacement for KDE System Settings. |

The selected applications include Firefox, Dolphin, Konsole, Kate, Ark, Okular, Gwenview, Spectacle, KDE Connect, btop and fastfetch. The source keeps the full chosen package set rather than cutting features merely to fit the build runner.

## Build and download

1. Open **Actions**, select **Build ElTo OS ISO**, and choose **Run workflow** on `main`.
2. Wait for the run to finish. Check the final conclusion and artifact list.
3. Download the `elto-os-iso-*` artifact while signed in with repository access.
4. Extract it, then verify the ISO with `sha256sum -c SHA256SUMS` from the extracted directory.

[Successful build #5](https://github.com/mo12st/ElTo-OS/actions/runs/45268957932) · [ISO artifact](https://github.com/mo12st/ElTo-OS/actions/runs/45268957932/artifacts/14864333094) · [Build log artifact](https://github.com/mo12st/ElTo-OS/actions/runs/45268957932/artifacts/14864293197)

Artifacts expire after **3 days**. They are development outputs, not permanent release downloads. `SHA256SUMS` verifies the ISO inside the archive; the GitHub artifact ZIP has a different digest.

The manual workflow uses an isolated privileged Arch container on an Ubuntu runner. It restores the source, applies a documented CI compatibility patch to add the missing live-image initramfs hooks package and drop the obsolete kms hook, initializes the Arch keyring, installs current build tools, validates the source, and runs `mkarchiso`. It uploads the ISO and build logs as artifacts.

## Source map

The original 0.1 source is preserved in five files, `source-parts/part0.b64` through `part4.b64`. Together they form one compressed, content-addressed archive. The workflow restores **164 file entries** under `source/ElTo-OS/`, validates paths and SHA256 digests, and preserves executable permissions. This temporary import format keeps the complete source; expanding it into ordinary editable Git files is an upcoming maintenance task.

After restoration:

```text
ElTo-OS/
├── archiso/                 Live image profile
├── branding/                Logos, mascot and fastfetch assets
├── wallpapers/              Light and dark wallpapers
├── previews/                Artwork boards and theme mockups
├── configs/                 Desktop and live-session configuration
├── packages/                Curated package groups
├── scripts/                 Build, asset sync and source checks
├── elto-welcome/            Welcome scaffold
├── elto-updater/            Updater scaffold
├── elto-control-center/     Control Center scaffold
├── installer/               Installer evaluation/config skeleton
├── recovery/                Recovery design notes
└── documentation/           Design, test plan and roadmap
```

The original documentation and license notices remain in the archive. Review the component notices before redistribution; this private preview is not a licensing audit.

## Roadmap for review

The complete approved scope and test gates are organized in [development milestones](MILESTONES.md), including localization, recovery, the Plasma Hyprland-like preset, guest isolation, Wine, sounds and Easter Eggs. All remain planned until their own evidence is recorded.

The six discussed feature areas are approved for development, not implemented features. Changes that affect disks, updates or recovery need separate review and disposable-VM tests.

### Release gates

- [x] Produce an ISO and checksum through CI.
- [ ] Inspect UEFI boot evidence and reach an interactive Plasma desktop.
- [ ] Test Arabic and English input, fonts, RTL and mixed-direction text.
- [ ] Test a real installer in a disposable VM, then boot with the ISO removed.
- [ ] Test full-system updates, interruption handling and documented recovery.
- [ ] Review known issues, licenses and hardware coverage before a release candidate.

### Proposed features

| Priority | Proposal | Acceptance target |
| :--- | :--- | :--- |
| P0 | Arabic-first onboarding | Arabic/English switching, punctuation, fonts and RTL pass a written test checklist. |
| P0 | Safe update dashboard | Uses supported full-system Arch updates, shows changes before approval, no unattended AUR actions or surprise reboot. |
| P0 | Pre-update snapshots and recovery | Planned: create a verified Snapper pre-snapshot before full-system updates on a supported Btrfs layout. Block the update if the snapshot fails. Test recovery in a disposable VM. Same-disk snapshots are not backups. |
| Research | Health checks and automatic rollback | Not implemented. Define boot/service health signals, a known-good boot entry and an explicit opt-in policy. Start with manual recovery; automatic rollback stays disabled until failure-injection VM tests prove it safe. User complaints cannot reliably detect machine health. |
| P0 | Tested installation path | Explicit disk choices, clear confirmation, successful clean install and installed-system reboot. |
| P1 | Finished Welcome app | Bilingual help, setup links and honest status with no dead controls. |
| P1 | Friendly snail personality | Egyptian Arabic and English welcome/updater/loading strings, gentle optional humor, no teasing in errors, disk warnings or recovery instructions. No voice feature is shipped. |
| P1 | Read-only diagnostics | Shows actual kernel, filesystem and service state; works offline; no telemetry by default. |
| P1 | Maintainable artwork package | Consistent light/dark identity without replacing upstream application identities. |
| P1 | Clean mint-snail boot splash | Plymouth artwork and a quiet normal boot, with diagnostic fallback. Boot speed is currently unmeasured; no delays may be hidden as optimization. |
| Maintenance | Normal source tree and build metadata | Directly editable files, documented changes and captured versions; do not claim reproducible builds without proof. |

### Recovery safety design

Before enabling update writes, detect the actual root filesystem and Snapper configuration, verify free space, prevent concurrent package transactions, and distinguish live sessions from installed systems. A snapshot must include a boot-compatible kernel/modules state; data such as home directories must not be silently reverted. Never automatically erase or prune the last known-good snapshot. A failed update must preserve logs and a recovery route, not trigger a reboot loop.

VM acceptance must cover snapshot failure, low disk space, interrupted update, failed service, broken kernel boot, successful recovery and the normal healthy path. Encryption, bootloader and subvolume layouts need their own coverage. No automatic rollback or host disk changes are enabled in this preview.

## Contributing to this private preview

Keep changes small and explain their effect. Separate artwork, package selection, defaults and privileged actions. Add a test for behavior changes. Do not introduce automatic disk erasure, silent rollback, partial upgrades, or hidden telemetry. Record what was actually tested and what remains unknown.

Only manual workflow dispatch is enabled. Workflows do not change billing settings. Keep the Actions spending budget at zero to prevent paid overage. The repository remains private.
