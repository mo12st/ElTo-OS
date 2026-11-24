# Needs-based setup prototype

Status: model and local PyQt questionnaire preview, plus generated **untested** Calamares dummy config. Not in ISO, not an installer. All optional bundles default off. No package, partition, service or user-setting writes. This is separate from the older unsafe-to-run production skeleton.

    python3 preview.py
    python3 ../../scripts/test-questionnaire.py

`catalog.json` is the reviewed candidate allowlist. Model validation rejects unknown IDs, modes, languages and unvalidated themes; summary reports offline inability rather than silently claiming success. Download/installed sizes are unknown until dependency resolution. Language/mode choices are recorded only, not applied. The preview UI is English; Arabic translations/RTL still need implementation and pixel tests.

`calamares-dummy/` shows the selection-to-packages route using the upstream dummy backend, database updates off, and no partition, mount, unpackfs, bootloader, shellprocess or contextualprocess module. Do not run Calamares against real disks, and do not replace the dummy backend. It has not been loaded in Calamares yet. Confirm pinned-version module paths/config semantics first in an isolated VM. Prototype UI is not proof the Calamares screen renders.

## Minimal target composition

Do not unsquash the current full live root and pretend unchecked apps disappear. Current ISO lists include development, gaming, Nix and media extras. Build a distinct minimal target package set, preserving boot/network/Plasma/audio/fonts/polkit/accessibility and maintenance needs. The candidate protected list is incomplete until browser and accessibility gates are settled; driver/firmware coverage also needs review. Resolve dependencies against one coherent Arch repository state, record exact package versions and signatures, and install optional bundles from a local signed/cache source or a declared online transaction without partial upgrades. Default browser: current live fallback is Firefox; reviewed Zen integration remains pending. Do not claim a finished minimal install.

Package choice is not service consent. No Docker, SSH, Bluetooth or other service enabled by this questionnaire. No AUR, remote install script, proprietary driver, zram activation or automatic cleanup. No disk deletion controls here. Nine theme choices appear only when functional packs pass their gates; Classic is the current candidate.

## Disposable-disk gates

1. Pin Calamares/build module availability, load dummy workflow, inspect English/Arabic, RTL, keyboard navigation,720p/HiDPI and review summary. Confirm no side effects.
2. Produce minimal target image/manifest and resolve selected dependency closure, sizes, offline availability and conflict handling. Add mandatory browser/accessibility coverage.
3. Only then build a real installer test image. Attach a newly created disposable virtual disk, no host disks. Test base-only and each bundle, offline interruption and install failures, correct package/service state, explicit disk/encryption confirmation, no silent fallback.
4. Reboot without ISO, verify desktop/network, remove live autologin/sudoers and installer-only tooling. Test4GiB/2CPU then2GiB/1CPU against the low-spec plan.

Calamares remains unshipped/unverified. No real installer transaction or virtual-disk installation has been run by this prototype.

Upstream inspected2026-11-24:
- https://github.com/calamares/calamares/blob/master/src/modules/packagechooser/packagechooser.conf
- https://github.com/calamares/calamares/blob/master/src/modules/packages/packages.conf
- https://raw.githubusercontent.com/calamares/calamares/master/settings.conf

## Classic styling

Approved Classic installer design imported under branding/installer/classic-v1 with tokens, OFL fonts and original transparent snail. Local preview uses real Qt controls, mint sidebar, Lora heading, Source Sans 3 medium body and exact tagline. Gaming and media remain separate unchecked choices. No fake installation/progress screen is used. Calamares dummy and old production skeleton branding now include the snail/tokens/fonts and upstream-cased Sidebar style keys, but have not been loaded in Calamares. Font installation/loading for actual Calamares remains a packaging gate. High-contrast, Arabic/RTL and200% scaling remain unverified.

Branding schema inspected: https://raw.githubusercontent.com/calamares/calamares/master/src/branding/default/branding.desc

Local Qt rendered variable Source Sans at its light default; fixed by generating licensed static500-weight instances for the preview and inspecting the result again. Original pack bytes stay unchanged. Calamares font setup remains pending.
