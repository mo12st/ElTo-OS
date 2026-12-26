# App identity system, revision 06

Nine app-style boards each show six coordinated windows: video player, audio player, Zen Browser, Dolphin, Kate and Konsole. They are static styling studies, not running application screenshots. The extra apps are Kate (editor) and Konsole (terminal). No app has been installed, modified or VM-verified by this design task.

## Shared theme tokens

Each theme owns surface, text, selection, focus, separator, warning/error and disabled colors; border radius, bevel/highlight treatment; icons; titlebar buttons; typography and density; motion and Basic/Static/optional Live policy. See THEME-SPEC-v6.md for all nine palettes. Theme identity should be recognizable without recoloring media or documents.

Classic uses light mist/green, Flow dark mint, Retro 95 lavender bevels/italic gradient bars, faithful 95 grey/navy, Aero frosted cyan, Retro Aero pearl/capsules, Y2K chrome/acid, Mono square black/white and Unix green/amber monospace. App content stays illustrative, while each identity has its own composition, icon geometry, control treatment and typography hierarchy.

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


## Composition and polish matrix

| Theme | App identity and content structure | Detail language |
|---|---|---|
| Classic | Balanced file/browser forms, readable media library, conventional editor and terminal | Lora display only; green folder glyphs, labeled rectangular controls, quiet inset title buttons |
| Flow | Browser-led quiet canvas, recent-space list, compact floating transport and notes rail | Outfit display, Manrope text, mint path icon, rounded fields and subdued circular controls |
| Retro 95 | Staggered workshop, pastel block files, cassette-style audio and lined notebook editor | Bungee headings in short bursts, Barlow italic chrome, lavender bevels and pink close buttons |
| Faithful 95 | Details/tree file manager, small browser utility and standard editor/media windows | Archivo Narrow headings, Archivo menus, navy utility bars, grey inset fields, compact beveled controls |
| Aero | Large habitat browser, places atlas, side-transport video and short terminal instrument | Exo 2 display, Noto Sans reading, static frosted rims and orbital/reflection icon language |
| Retro Aero / Pearl | Personal instrument windows, circular album, capsule file categories and glossy chrome | Comfortaa display, Nunito labels, pearl-orb icons and round capsule controls |
| Y2K | Stream router, node tree, chrome modules, static meter and code inspector | Orbitron short headings, Rajdhani controls, acid signal accents and angular chrome badges |
| Mono | Editorial video page, horizontal audio strip, numbered text file index and large-type editor | Space Grotesk display, Inter labels, DM Mono code, strong rules and flat black/white glyphs |
| Unix | Asymmetric manual tiles, text playlist/file controls, shell-led workspace and keyboard notes | VT323 display, IBM Plex Mono chrome/code, green/amber prompt glyphs and no decorative motion |

The polish pass adds matching app title/task icons and theme-specific controls, improves spacing, prevents Classic media clipping, and keeps the file/browser/editor/terminal identity intact. These are not complete icon themes: 54 icon studies cover six app roles across nine identities, not every MIME type, action, symbolic icon or desktop size. Real document text, video pixels, album art and web pages must not be recolored to force an identity.

Some Dolphin and Kate compositions are custom front-end targets, not supported stock layout presets. A supported implementation may preserve stock composition with matching colors/icons/fonts instead, and must label that as partial fidelity. Shown animation durations are design targets only, not measured performance. No interactive motion is implemented in these static sheets.

## Zen structure revision

Each browser board now has a separate chrome and local-start composition:

| Identity | Navigation and tabs | Local start surface |
|---|---|---|
| Classic | Compact unified toolbar, centered address pill, quiet tabs below | Three favorites, a reading link and generous whitespace |
| Flow | Spaces rail, floating command/address field near the bottom | Two reading cards and a short pinned-link list |
| Retro95 | Menubar, large labeled toolbar, location field, directory buttons, static mascot throbber, status/progress strip | Personal-web links, webring, guestbook, sample counter and badges |
| Faithful95 | Plain utility buttons, location row, directory/window tree, no modern tabs | File-like directory table |
| Aero | Large back/forward controls, address/search split, glass tabs, command and status bars | Habitat cards and small weather/reading/note samples |
| Pearl | Capsule tabs, portal dock, bottom address console | Favorites bubbles and local message-board sample |
| Y2K | Route console, left channel list, bottom channel tabs and status | Link matrix, draft transmission and static signal meter |
| Mono | Editorial tab row and full-width address field | Large heading and numbered reading index |
| Unix | Numbered buffer tabs, bookmark pane, bottom URL command and status | Text-web bookmarks and a local note |

Classic follows restrained, simple desktop/browser composition rather than dense decoration. Retro95 references playful early-web browser structure. Aero references late-2000s glass-browser structure. These are original visual homages, not copied vendor chrome or upstream logos. The unofficial app-icon studies must remain distinguishable from the official Zen identity.

Counters, weather, messages, links, private-mode labels and meters are illustrative static states. They do not report real account data or security state. Production must show authentic native origin, permissions, protection and private-window indicators. It must never make a local page impersonate those indicators. Moving address bars, tab regions and sidebars requires exact-release feasibility work, potentially a custom maintained chrome module. The boards do not establish that stock settings can implement these layouts. Preserve ordinary site content and the user's homepage, search provider, profile and default New Tab unless they separately opt in.
