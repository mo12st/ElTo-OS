# App identity system, revision 05

Nine app-style boards each show six coordinated windows: video player, audio player, Zen Browser, Dolphin, Kate and Konsole. They are static styling studies, not running application screenshots. The extra apps are Kate (editor) and Konsole (terminal). No app has been installed, modified or VM-verified by this design task.

## Shared theme tokens

Each theme owns surface, text, selection, focus, separator, warning/error and disabled colors; border radius, bevel/highlight treatment; icons; titlebar buttons; typography and density; motion and Basic/Static/optional Live policy. See THEME-SPEC-v5.md for all nine palettes. Theme identity should be recognizable without recoloring media or documents.

Classic uses light mist/green, Flow dark mint, Retro 95 lavender bevels/italic gradient bars, faithful 95 grey/navy, Aero frosted cyan, Retro Aero pearl/capsules, Y2K chrome/acid, Mono square black/white and Unix green/amber monospace. The boards preserve the same app content for direct visual comparison.

## App adapters to build and test

| App | Proposed integration | Preserve / limits |
|---|---|---|
| Video player | Choose the actual shipped player first. For a Qt/KDE player, test shared palette/icons plus app-specific controls or an ElTo-owned media UI if needed | Video pixels, subtitles, HDR/color output, aspect ratio, fullscreen exit, seek, volume, accessibility. The board's player controls are a custom Qt UI concept, not a verified skin for VLC, Haruna or another selected player |
| Audio player | Choose the shipped player first. Test shared Qt/KDE palette/icons, playlist states, compact transport and album frame; custom UI if unsupported | Album art, track metadata, volume, queue, playback state and keyboard access. The board is not a verified Elisa or other player skin |
| Zen | Supported appearance/workspace colors plus a separate opt-in ElTo chrome module, tested on the exact shipped release | Address/origin/protection UI, permissions and private indicators. No global web-content restyling. Floating New Tab remains normal; optional local start page is additional work |
| Dolphin | Test KDE color scheme, supported widget style, icon theme and decoration together; style the file view without replacing core behavior | File names, MIME icons, previews, permissions, network locations, dialogs and selection visibility. Exact spacing/icon style in the board is a target, not proof that a palette alone provides it |
| Kate | Shared Qt/KDE UI plus a separate editor color scheme and clear active-tab/focus states | Syntax distinctions, diagnostics, diff/error colors, text contrast, font size, shortcuts and document content |
| Konsole | Shared Qt UI plus a separate terminal color-scheme/profile adapter | Full ANSI palette, normal/bright colors, selection, cursor and contrast. Never map all ANSI colors to green just for Unix. Do not replace the user's shell, startup files, commands or history |

These adapters are proposed implementation paths. Toolkit version, Qt Quick versus Widgets, app-owned styling, GTK apps, Electron apps, Flatpak permissions and client-side decorations can prevent exact visual matching. Do not promise that every third-party app obeys one global theme. Prefer a matching supported palette and consistent focus/controls to fragile invasive patches. Unsupported apps keep their native UI and appear as partial support in Theme Manager.

## Theme Manager extension

Add an App identity section with per-app status: supported palette, custom module, restart needed, partial support or unsupported. A theme click should coordinate only validated adapters. Preserve existing custom app settings, profile identity, data and extensions. Do not change media libraries, browser security, search providers, homepage, shell configuration or default apps as a theme side effect. Back up only adapter-owned configuration and offer per-app opt-out/restore. Show any restart explicitly; never force-close an app with unsaved work.

Basic disables expensive decorative effects across shell and app modules. No effect may change the content itself. Static Glass can style a rim/header with prepared gradients but must not blur video surfaces, make text transparent or capture the screen continuously. Unix has no animated scanlines, glow timer or blinking decorative cursor. Reduced motion stays independent.

## Verification before shipping

Test each shipped version in the intended VM/ISO and on representative hardware. Check normal/hover/focus/disabled/error/selected states, open/save/permissions dialogs, HiDPI, Arabic/RTL, long file and track names, dark/light changes, keyboard-only access, player fullscreen/subtitles, Zen private windows/security prompts, Kate diagnostics and Konsole ANSI colors. Record the actual supported styling path and version in the theme manifest. Restore adapters independently after a partial failure. No working skin, automatic adapter or compatibility claim is delivered by the PNG boards.
