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

## Illustrated journey, light and dark

Approved light v2 and dark v1 are imported unchanged under branding/installer. The local Qt prototype now has Welcome, Your setup and Review pages with real controls, a quiet top stepper and a scene that changes with the page. Appearance selection changes colors and artwork without resetting choices. This is not Calamares, a VM screenshot or an installation. No fake progress/finish is implemented. Six existing candidate groups remain independently unchecked, including separate Gaming and Media. The four-group concept board does not silently remove the Bluetooth/Flatpak candidates.

    python3 preview.py --appearance dark
    QT_QPA_PLATFORM=offscreen python3 preview.py --smoke-test

At widths below1150 logical pixels or heights below700 the illustration hides first. Forms scroll, bottom actions stay outside the scroll. Native checkbox focus/semantics remain, with explicit contrast-aware checked artwork. Static scenes have no renderer loop or daemon. Real local Qt pixels inspected at1024x768 and1366x768, both appearances. Navigation, checked-state persistence across appearance changes and disabled installation passed a local Qt interaction smoke test. HiDPI, RTL, long translations, screen-reader and Calamares runtime checks still pending.

Both dummy and production-skeleton branding have elto (light) and elto-dark source directories. To prepare a DARK DUMMY config only, copy the dummy tree to a disposable test location and change its settings.conf branding value to elto-dark. Do not alter its backend or module sequence. No automatic system appearance detection or font activation is claimed. Calamares keeps native sidebar/navigation until a pinned version's real UI is tested. Only welcome artwork is wired; progress/finish concepts stay outside runtime branding. These sources are not installed into the ISO.

## Board-fidelity revision

The first illustrated preview was too far from the approved board. Rebuilt its layout against the1600x1000 references: outer rounded surface, narrow brand/scene rail with the same artwork proportions, nine-label quiet stepper, hero panel, icon cards, native radio-card desktop mode, four visible bundle cards, details dialog, five-row live summary and separate caution card. Bluetooth/Flatpak and simulated internet choices remain in details rather than expanding the main page. Source package names and unresolved sizes remain visible there. The other six stepper labels are noninteractive visual context, not functioning installer stages or completed checks.

Compared all three actual local Qt pages against same-sized light/dark references. Remaining visible differences: native radio/check/dropdown shapes and font rasterization; welcome has a real language dropdown and honest untranslated notice, so its first card is taller; real candidate-package descriptions replace broader concept marketing; outer/card shadows are simplified to borders to avoid live blur; footer/top appearance selector and no-install labels are intentionally real; summary values update from choices and cannot copy a finished disk plan. At1024x768 the scene rail hides and content scrolls with bottom actions fixed, rather than shrinking the1600px board into unreadable text. No claim of pixel identity or Calamares runtime fidelity.
