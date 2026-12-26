# ElTo OS theme identity, revision 06

Design concepts, not installed themes. Classic is the default ElTo identity. Flow is an alternate. Every desktop preset uses one top bar and one compact bottom taskbar, with no extra desktop sidebar or rail. In-window navigation and Zen's browser sidebar are separate from desktop panels.

## What is included

- Six current desktop studies: Classic, Aero, Retro Aero, Y2K, playful Retro 95 and Unix.
- Nine distinct lock designs and nine matching login designs, including Flow, faithful 95 and Mono.
- Classic and Unix boot keyframes.
- Five preferences studies: Aero, Retro Aero, Y2K, Retro 95 and Unix.
- A Classic-style Theme Manager concept listing all nine themes.
- Nine distinct six-app workspaces, nine dedicated Zen views and 54 original app-icon studies.
- Unique bundled heading/body/mono typography per theme, plus Arabic fallback.
- Editable relative-path HTML/CSS, SVG icons, PNG artwork and approved supplied snail recolors.

Flow, faithful 95 and Mono do not have newly drawn desktop/preferences/boot scenes in this revision. Their lock/login designs and future desktop rules are specified here. This is not a claim that all nine complete theme packages are ready. Earlier designs are superseded where they conflict with these rules.

## Identity and interaction matrix

| Theme | Premise and palette | Top / bottom structure and launcher | Controls, settings and motion |
|---|---|---|---|
| Classic, default | The original snail, green and light mist surfaces. Base `#E3ECE8`, deep green `#174639`, green tint `#D1E5DA` | Places/workspace/status top; labeled app tasks and desktop switcher bottom. Clear searchable favorites launcher | Stable rectangular controls, right-side minimize/maximize/close. Light settings forms. Brief fades only; reduced motion available |
| Flow | Quiet dark mint, `#0C1110`, `#73DCC0`, `#E3ECE8` | Minimal status top, small centered tasks bottom. Search-first launcher | Rounded dark chrome, concise grouped forms. Gentle fades, no persistent ambient motion |
| Retro 95 | Playful lavender, `#C5C2DE`, plum `#302544`, pink/cyan gradients and purple Memphis art | Beveled menu/status top; Programs and tasks bottom. Cascading category menus | Chunky bevels, italic bold gradient titlebars, square pixel-like icon blocks. Notebook tabs and visible Apply/Cancel. Immediate placement or short stepped reveal |
| 95, faithful | Grey `#C6C6C6`, navy `#000080`, teal `#008282` | Plain menu/status top; compact Start/tasks bottom. Text menus | Grey bevels and plain navy titlebars, conventional dialogs. No decorative motion. Must stay distinct from playful Retro 95 |
| Aero / Habitat | An optimistic eco-orbital future. Frost `#DAF4F5`, water `#083B52`, cyan and mint | Workspace/places top; Atlas/tasks bottom. Searchable workspace atlas, no left rail | Rounded frosted rim, controls right. Environment cards with in-window navigation. Short dissolve, reduced-motion variant |
| Retro Aero / Pearl | Friendly personal space age. Foam `#E1F5FC`, aqua `#0C5674`, cyan and coral | Slim glossy status top; capsule launcher/tasks bottom | Pearl capsule controls, close left with other controls right where supported. Horizontal instrument settings tabs. Short expansion, no continuous glow |
| Y2K / Signal | Experimental network terminal. Space `#0A0D25`, chrome `#A8BAE4`, violet, acid `#C4F65C` | Command/status top; Index/tasks bottom. Ranked keyboard command palette, no right spine | Angular dark panels with chrome edges. Menu/minimize/maximize left and close right where supported. Compact inspector form. Brief focus trace, no flicker |
| Mono | Black `#000000`, paper `#FAFAFA`, ink `#111111` | Typographic status top; text tasks bottom. Plain text search/index | Square controls and strong focus outlines. Monochrome forms, immediate transitions |
| Unix | Terminal-first, green `#92D7A4`, amber `#D9B66F`, black `#080D0B` | Numbered workspaces/status top; run/tasks bottom. Keyboard-first command launcher | Tiled-style rectangular windows with text controls. Keyboard-navigable preferences, visible focus, no decorative animation. Optional static CRT texture only |

These are proposed interaction targets. Window placement and button layouts must be tested against actual KWin/Qt and client-side decorated applications. Unix is not a new Unix kernel or a verified automatic tiling system. Its preview shows manually arranged tiled-style windows. A custom automatic tiler would be separate work.

## Distinct lock and login compositions

Aero uses a wide static-frost habitat card; Retro Aero uses a low pearl console and floating identity; Y2K uses an offset command gate; Retro 95 uses a split notebook; Flow uses a small centered identity on dark mint; Classic uses a green identity/time column with a light sign-in area; faithful 95 uses a small workstation dialog on teal; Mono uses an oversized clock and white slab; Unix uses an open text authentication gate.

Each matching login study adds account/session selection as a visual affordance. These are static illustrations. Locks and SDDM login themes must be built as separate packages with real authentication controls, accessible focus, input validation, wrong-password feedback, account switching, keyboard layout, power, accessibility and safe-session choices. Artwork must never imitate successful authentication or bypass PAM. No login or lock has been installed or tested.

Classic is the flagship first-start desktop, login, lock and boot identity. Its boot image is a still keyframe, not actual measured progress. Unix has its own desktop, lock/login, boot and preferences scenes. Boot logs and progress in artwork are illustrative.

## Low-resource direction

Basic uses opaque fills and static borders, with reduced motion available independently. Avoid video wallpapers, particle engines, per-frame noise, animated CRT scanlines and persistent shine.

Aero defaults conceptually to Static Glass on validated devices: cached preblurred wallpaper textures on fixed shell surfaces, static highlights on moving app chrome, and opaque readable content. Unknown/weak graphics paths should start in Basic. Optional Live Glass must be an explicit device-tested choice, never silently enabled by selecting Aero. Static frost simulates a wallpaper backdrop, not blur of arbitrary windows underneath. Generate/crop textures only when wallpaper, output geometry or scale changes. Do not recapture while windows move. Texture memory still costs resources.

The current Aero previews disable live backdrop filtering through their final CSS overrides. The visuals do not prove equal hardware requirements or unchanged CPU/GPU/RAM, FPS or battery life. Benchmark Basic, Static and optional Live modes on the same image and representative low-end hardware before setting a resource budget or making performance claims. Test idle use, launcher opening, drag/resize, workspace changes, browser scrolling, lock/unlock and sustained frame times, with renderer/driver/resolution/scale recorded.

## Theme Manager concept

`interactions/theme-manager-v6.png` is a static concept, not a working app. It shows all nine themes using their current, compositionally distinct six-app workspace previews. Classic is selected/default. The performance selector represents Basic, Static Glass and optional Live Glass choices, with unsupported choices disabled per theme/device. Reduced motion is independent.

### Proposed apply flow

1. Read a versioned theme manifest with package IDs, asset checksums, required versions, components, supported performance modes and preview paths. Validate installed packages and dependencies before changes. Do not execute arbitrary commands from an untrusted theme manifest.
2. Show the exact component scope. Desktop/colors/lock can be selected separately from system-wide login/boot and opt-in Zen styling. Explain that the coordinated action is not atomic. Preview never changes real settings.
3. Back up only relevant settings, selected package IDs, layout and ElTo-owned browser module. Preserve unrelated user changes, existing widgets, browser data and user CSS. Ask separately before resetting the desktop layout; default to preserving the user's customized layout after first install.
4. Apply per-user Plasma components through supported Plasma mechanisms. Plasma Global Theme packages and layout scripting can supply shell assets, defaults, panels and widgets. KDE's LookAndFeelManager supports a component selection mask including colors, Plasma theme, window decoration, layout and lock screen. `plasma-apply-colorscheme` and `plasma-apply-desktoptheme` apply installed live-session components, but do not implement the whole proposed manager. Detect available versions/options rather than hard-coding an untested universal command.
5. New layout scripts must create/update exactly the intended top and bottom panels, not add duplicates or delete unrelated panels without confirmation. Keep a recoverable stock layout. Custom launchers, settings forms and wallpaper-aligned static frost need ElTo QML or other explicit implementation, not just a color scheme.
6. For SDDM, use a narrowly scoped privileged helper and normal system authorization. Install/validate the greeter separately and change only its theme configuration. SDDM themes conventionally live under `/usr/share/sddm/themes/`; overrides use `/etc/sddm.conf.d/`, with `[Theme] Current`. Preview using greeter test mode before deployment. Do not restart SDDM or force logout during an apply operation. The new greeter appears when the greeter next starts, normally after logout/reboot.
7. For Plymouth, use a separate privileged action, validate theme availability, select the correct distro/initramfs path and regenerate the initramfs successfully. The checked Arch guidance requires a rebuild after a theme change, with `plymouth-set-default-theme -R` providing that workflow there. Do not assume every distribution uses mkinitcpio or an identical setup. Show boot styling as pending until the next boot. Do not reboot automatically.
8. Offer Zen styling separately, identifying the intended local profile and showing any restart requirement. Apply only an ElTo-owned styling module, not a replacement profile. No bookmarks, logins, extensions, account data, homepage or search changes as a side effect.
9. Report each component: applied, pending next lock/login/boot/restart, skipped, unsupported or failed. A failed privileged step must not be labeled complete because desktop colors worked. Offer to retain successful changes or roll them back. A timed desktop keep/revert confirmation and previous-theme restore are custom work, not a promised stock transaction. Never claim automatic safe rollback of every system component until implemented and tested.

### Timing and safety

Colors and shell theme can affect the current session. Applications may need reopening for some toolkit/decorations changes. Lock changes are evaluated on the next lock. SDDM takes effect at the next greeter start, not by changing a lock wallpaper. Plymouth changes are visible next boot only after successful image generation. Zen custom chrome may require browser restart. Privileged changes must be scoped and auditable, with configuration backups and a tested recovery route. Never run the entire graphical manager as root.

### Implementation status

Feasible existing building blocks: Plasma Global Theme packages, color schemes, desktop themes, layout scripting, Aurorae decoration assets, separate SDDM and Plymouth themes. Custom work: the manager UI/orchestrator, safe manifest validation, per-component progress/error/rollback, custom launchers/settings, cached-frost components, Zen integration and any automatic tiling. No executable theme installer, QML package, SDDM/Plymouth package, Zen skin or working manager is delivered here.

## Zen styling across all nine

Use supported appearance/workspace colors as a baseline. Advanced `userChrome.css` selectors need testing against the shipped Zen release. Preserve supported tab/sidebar behavior and browser security UI. OS window controls do not guarantee that Zen client-side controls follow.

- Classic: light mist/green, clear compact fields and labeled favorites.
- Flow: dark mint, subtle round fields, mint selected-tab edge.
- Retro 95: lavender bevels, square fields, pastel-gradient accent, playful bookmark notebook.
- Faithful 95: grey bevels, navy selection, plain text bookmarks.
- Aero: frosted-look cyan chrome, fine borders and an opaque fallback.
- Retro Aero: pearl/cyan capsule controls with restrained glossy highlights.
- Y2K: dark space/chrome, acid focus outline and compact address field.
- Mono: square black/white chrome, strong selected-tab contrast, no decorative image.
- Unix: dark green/amber chrome, monospace labels in owned surfaces, visible security controls and focus, no blinking cursor effect or global website restyling.

Zen normally opens New Tab as a floating URL bar over the current page. Style that surface too. A full-page wallpaper start page is optional additional work, not the default behavior. Its documentation describes legacy new-tab mode via `zen.urlbar.replace-newtab = false` and `about:newtab`; validate the exact shipped version and preserve existing user choices. Do not silently replace a homepage, search engine or new-tab extension. Keep remote debugging disabled in production. Never hide address/origin, permissions, protection UI, private indicators or fullscreen exit controls. Test private windows, popups, downloads, compact/expanded sidebar, HiDPI, Arabic/RTL, keyboard access and opaque/reduced-motion variants.

## Shipping gates

Test in a VM and representative physical hardware before calling the designs implemented. Check login/lock accessibility and authentication, multiple accounts and layouts, output changes, scaling, RTL, fallback fonts, contrast, panel duplication, resume, initramfs recovery, theme uninstall, version migration and rollback. Preserve native application behavior when a theme cannot safely style it. No working-build or performance claim is made by these images.

## Technical sources

Checked documentation and code support the feasibility boundaries, not a claim that ElTo implemented them:

- https://develop.kde.org/docs/plasma/
- https://develop.kde.org/docs/plasma/scripting/api/
- https://develop.kde.org/docs/plasma/scripting/templates/
- https://develop.kde.org/docs/plasma/aurorae/
- https://lxr.kde.org/source/plasma/plasma-workspace/kcms/lookandfeel/lookandfeelmanager.cpp
- https://lxr.kde.org/source/plasma/plasma-workspace/kcms/colors/plasma-apply-colorscheme.cpp
- https://lxr.kde.org/source/plasma/plasma-workspace/kcms/desktoptheme/plasma-apply-desktoptheme.cpp
- https://wiki.archlinux.org/title/SDDM
- https://wiki.archlinux.org/title/Plymouth
- https://docs.zen-browser.app/guides/live-editing
- https://docs.zen-browser.app/user-manual/urlbar
- https://docs.zen-browser.app/guides/about-config-flags

Art direction comes from the supplied ElTo logo/design/wallpaper packs and the user's references. New wallpaper artwork is original concept artwork; supplied snail recolors are retained. The Retro 95 Memphis and Unix wallpapers are procedurally drawn. No reference screenshot is repackaged as original wallpaper.

## App identity expansion

The nine boards in `apps/` each cover video, audio, Zen, Dolphin, Kate and Konsole. See `APP-IDENTITY-v6.md` for per-app adapter boundaries and testing requirements. Every board is concept art, not a running or VM-verified app skin. Theme Manager should report per-app support and partial failures rather than promise that all third-party apps obey one setting.


## Revision 06 typography and app identity

Read APP-IDENTITY-v6.md and TYPOGRAPHY-ICONS-v6.md. The new workspaces replace the repeated-grid v5 app boards. Shared app names and sample content are deliberate; compositions, icons, chrome, control geometry and type roles differ. Custom Dolphin/Kate compositions shown here may require an ElTo front end or explicit app code; stock palette adapters alone cannot reproduce them. The bundled media UIs remain custom Qt concepts.
