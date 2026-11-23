# ElTo OS: retrofuture revision 03

Design direction: each era gets the future it might have imagined, rather than a familiar operating system with a new wallpaper.

These are concept references, not screenshots of ElTo OS running. No theme package, login theme or animation has been installed or tested by this design revision.

Latest adjustment: running-task bars sit at the bottom and stay compact. Side rails are launcher/utility navigation, not replacements for the bottom task list. Theme differences come from launchers, window controls, preferences and motion, not oversized bars.

## Revised designs

| Theme | Imagined future | Structure | Launcher | Preferences concept | Server-side window controls | Motion target |
|---|---|---|---|---|---|---|
| Aero / Habitat | Optimistic 2006 eco-orbital habitat | Slim left launcher rail, broad workspace canvas, compact bottom task switcher | Searchable workspace atlas with places and spaces | Two-column environment cards with left navigation | Window menu left; minimize, maximize, close right | 220 ms dissolve with 0.98 to 1.00 scale; 120 ms hover |
| Retro Aero / Pearl | Friendly 2001 personal space age | Compact 68 px concept-scale bottom instrument console, no top taskbar | Three category capsules above console | Horizontal instrument tabs and tactile controls | Close left; minimize and maximize right | 260 ms panel expansion, gentle highlight pulse on activation |
| Y2K / Signal | Experimental 1999 network terminal | Slim right command rail, lower-left workspace index, compact bottom task switcher | Keyboard-first command index with ranked results | Searchable inspector with compact detail rows | Menu, minimize and maximize left; close right | 140 ms linear slide, brief focus trace; no persistent flicker |
| Retro 95 / Vector | Playful 1995 virtual workshop | Slim 52 px concept-scale bottom task/menu strip plus left project shelf | Cascading text categories, explicit nested menus | Tabbed notebook, visible Cancel and Apply | Window menu left; square minimize, maximize and close right | Immediate placement; optional 120 ms stepped panel reveal |

Years describe the artistic premise, not historical claims about particular products. Motion durations are design targets, not measured performance. The PNGs show still keyframes only.

### Aero lock and login

The lock study uses an original bright pixel-art garden/bay scene, an oversized frosted profile card, a name header, glossy rounded pills and small information panels. It follows the user's visual direction without copying the supplied scene or profile portrait. The ElTo snail stands in for a local avatar.

`aero-lock-v3.png` is the locked-session variant: no session selector. `aero-login-v3.png` is the sign-in variant with a session-options placeholder. Password dots are drawn placeholders, not a password or a working input. Clock, network text, account label and session information are illustrative.

## Eight-theme structure plan

The four themes below retain their existing visual artwork. Their structural differences are proposed next steps, not additional revised screenshots in this pack.

| Existing theme | Structure preset | Launcher | Preferences approach | Controls and motion |
|---|---|---|---|---|
| ElTo Flow | Floating bottom task dock plus slim top status panel | Compact centered search/favorites launcher | Simple category sidebar | Menu left, controls right; short fade/scale |
| ElTo Classic | Single full-width bottom task panel with named task buttons | Left-anchored two-column application menu | Familiar sidebar with search | Menu left, controls right; short fade, minimal motion |
| 95 (faithful) | Single bottom taskbar, desktop icons and no floating dock | Hierarchical text menu from bottom-left | Compact properties dialogs with explicit Apply | Menu left, square controls right; instant transitions |
| Mono | Slim bottom task/status strip, no dock, keyboard-first access | Centered text search overlay | Single-column searchable list | Close left, minimize/maximize right; no decorative animation |

Applying these planned presets would intentionally change the earlier shell layouts. Keep faithful 95 separate from the playful Vector future. Flow and Classic remain the approved v2 identity. They are not silently replaced by this revision.

## Plasma implementation map

KDE documentation supports separate panel layout templates, widgets, Plasma styles, global themes and window decorations. These are different layers, not one color-scheme file.

### Layer 1: layout presets

Use a Global Theme with a Panel Layout Template for each structure. Layout scripts can create panels, choose an edge, set length and hiding behavior, then add widgets. Use built-in task managers, pager, clock, system tray and folder views where they match. A vertical Plasma panel can provide the left launcher rail or right command rail; the Pearl console can be a compact bottom panel with custom background artwork.

Back up the current layout before applying a preset. Explain whether the user is applying appearance only or appearance plus layout. Never destroy unrelated existing panels without the user's explicit choice. Support multi-monitor behavior and independent scale factors. Keyboard shortcuts must remain discoverable and remappable.

### Layer 2: launchers and desktop widgets

- Habitat atlas: custom QML plasmoid for its combined app/file/workspace view. A built-in launcher plus pager is the initial fallback.
- Pearl capsules: custom QML launcher with category tiles. Use a built-in application dashboard until the custom component passes testing.
- Signal index: custom QML front-end for the shown ranked command surface; KRunner is the standard keyboard-first fallback. Do not claim the shown ranking and shortcuts already exist.
- Vector cascade: start from a standard hierarchical application menu; project shelf can use Folder View or a custom project plasmoid.

Capsule launcher, habitat atlas and command index are drawn as framed surfaces for comparison, not ordinary windows that must all have a task entry. Production launcher popups should close with Esc/outside click, keep focus inside while open, return focus on dismissal and work without a pointer.

### Layer 3: colors, icons and window chrome

Supply color schemes, Plasma SVG assets and an original icon set. The icon glyphs in these HTML mockups are geometry studies, not production icons. Keep Noto Sans and Noto Sans Arabic for the UI, DejaVu Sans Mono for fixed-width text. Preserve Arabic shaping, mirrored navigation where appropriate and mixed-language paths. Do not use decorative tracking for Arabic text.

Use an Aurorae theme or a KDecoration implementation for server-side borders/buttons. Button positions can be configured separately from palette. This does not force arbitrary GTK/client-side-decorated applications to adopt the same control positions or redraw their internal layouts. Keep complete minimize, maximize, restore, close and focus/hover/pressed states.

### Layer 4: preferences

The four different preferences screens are concepts for an ElTo-owned front-end or set of custom KCM pages. A Global Theme cannot rearrange the internals of KDE System Settings, Dolphin or every third-party application. Keep stock KDE System Settings available as an Advanced settings route. Use supported KCMs or reviewed settings APIs for actual changes. Respect pending changes, validation, Apply/Cancel and recovery. The generic Files windows here are illustrative layout studies, not claims that Dolphin has been rewritten.

### Layer 5: motion

Use KWin effects and QML transitions where supported; custom traces or stepped reveals need implementation. Do not stack incompatible effects or add mandatory blur. Every theme gets reduced-motion mode: fade-only at most, no expanding geometry, no pulses. Avoid flashing, perpetual scanlines and surprise sound. Preserve keyboard focus during transitions.

### Layer 6: boot, greeter and lock

Plymouth boot assets, the display-manager greeter and the Plasma lock screen are separate deliverables. Do not treat one HTML scene as an installable package for all three. Boot images are visual keyframes only, with illustrative progress. Implement boot progress honestly from actual state, with text fallback. Greeter and lock must use their platform authentication components. Never implement authentication in these HTML mockups. Network, sleep, power, accessibility and session controls must only appear when supported in that context.

## Performance and accessibility

- Habitat Basic: solid Frost surfaces, clear borders, no blur; same left-rail structure.
- Pearl Basic: solid light surfaces and pre-rendered gradients; same console/capsules.
- Signal Basic: solid Deep Space, fixed highlights, no trails; same command spine.
- Vector Basic: native solid panels, zero transitions; same menus/shelf.
- High-contrast variants must not depend on wallpaper luminance. Add a sufficiently opaque backing behind text.
- Keep pointer targets at least 44 logical pixels for custom launcher/preferences controls; mockup density must be adapted to production scale. Window-decoration button targets need their own scale testing.
- Test keyboard-only operation, visible focus, screen-reader names, long translations, Arabic/RTL, 100/125/150/200% scaling, and multi-monitor edge behavior.

## Acceptance gates before calling a theme implemented

1. Preset applies and can be rolled back without losing user widgets or shortcuts.
2. Panels, task switching, launcher dismissal and keyboard focus work on the target Plasma version.
3. Window states and client-side-decoration exceptions are tested.
4. Preference changes apply to real supported settings; Cancel/recovery work.
5. Reduced motion, no-blur and high-contrast modes are tested.
6. Greeter and lock use real authentication safely, including failed sign-in and input-layout changes.
7. Boot, login, desktop and lock screenshots come from the actual VM, with a recorded version/commit. Until then they remain concepts.

## Files and source portability

- 4 revised desktops, 4 identity boards, 4 interaction studies.
- 4 boot studies, 4 login studies and an additional Aero lock study.
- 5 original generated wallpaper PNGs, 1672 × 941 source resolution. Desktop PNGs are rendered at 1920 × 1080; wallpaper scaling is not extra source detail.
- Supplied ElTo snail recolors retained.
- Self-contained HTML/CSS scenes using relative paths, theme data and a rerender script.

Open HTML under `sources/` locally with its sibling folders intact. `sources/render.py` uses an installed Google Chrome executable to regenerate the screenshots. It is a static rendering workflow, not a live shell or installation script. Sources contain no authentication code or network services.

## Technical sources

Read for the implementation boundary and package mapping:

- https://develop.kde.org/docs/plasma/
- https://develop.kde.org/docs/plasma/scripting/api/
- https://develop.kde.org/docs/plasma/aurorae/
- https://develop.kde.org/docs/plasma/scripting/templates/

Art direction comes from the user's supplied reference images and requests, not those technical pages.


## Zen Browser: per-theme styling concept

Zen Browser is the user's selected preinstalled browser for ElTo OS. This section specifies its proposed theme integration only. It does not confirm installation, packaging availability, a working skin or automatic theme switching.

### Eight matching browser treatments

| ElTo theme | Browser colors | Toolbar and tab treatment | Optional new-tab/start surface |
|---|---|---|---|
| Flow | Shell Black `#0C1110`, Charcoal `#151B1A`, Mint `#73DCC0`, Mist `#E3ECE8` | Slim dark chrome, soft rounded address field, mint selected-tab edge; restrained sidebar | Dark local start surface, mint search focus and small pinned-site cards |
| Classic | Mist `#E3ECE8`, white surfaces, Shell Black `#0C1110`, Turquoise `#42BDAF` | Light chrome, clear separators, compact rectangular controls; selected tabs distinguished by shape and weight | Light start surface, labeled search and simple favorites grid |
| Retro 95 / Vector | Cream `#F7EEDC`, Plum `#30253F`, Teal `#27B6A5`, Yellow `#FFC94F`, Pink `#F477A8` | Squared toolbar fields, bold borders, small hard-offset highlights; visible navigation actions | Virtual-workshop wallpaper thumbnail, notebook-like bookmarks and explicit action labels |
| 95 (faithful) | Button Grey `#C6C6C6`, Navy `#000080`, White `#FFFFFF`, Desktop Teal `#008282` | Compact beveled buttons and square fields; no oversized pill toolbar or glass | Plain teal/grey start surface with a short text bookmark list and simple search |
| Aero / Habitat | Deep Water `#083B52`, Frost `#DAF4F5`, Cyan `#3AAED8`, Mint `#65F0D1` | Light frosted-look chrome, fine glass borders, rounded address field, habitat-colored selected tabs; opaque readable fallback | Pixel-habitat or orbital wallpaper, frosted search card and small destination tiles |
| Retro Aero / Pearl | Foam `#E1F5FC`, Deep Aqua `#0C5674`, Cyan `#00BAE8`, Coral `#F88FA4` | Thin glossy gradient toolbar, capsule controls and softly rounded tab highlights; no oversized instrument panel inside the browser | Pearl lagoon scene with a glossy search capsule and compact Create/Explore/Play bookmark groups |
| Y2K / Signal | Deep Space `#0A0D25`, Chrome `#A8BAE4`, Violet `#786BFF`, Acid `#C4F65C` | Compact dark toolbar with silver edge treatment, explicit focus outline, short rectangular address field; terminal-like labels only in owned start-page content | Dark signal grid, prominent address/search affordance and terse labeled bookmark index |
| Mono | Black `#000000`, Paper `#FAFAFA`, Ink `#111111`, Smoke `#7A7A7A` | Thin monochrome separators, square controls, strong selected-tab contrast; no gradients or glow | Plain black/white start surface, text-first favorites, no decorative image |

All toolbar descriptions are visual targets. Preserve Zen's supported tab/sidebar layout instead of promising a wholesale browser fork or forced horizontal-tab conversion. The OS taskbar remains compact and at the bottom; this does not mean moving the browser's address/security controls to the bottom. Sidebars and toolbar density are separate settings.

### New-tab behavior must be an explicit choice

Zen's documentation says New Tab normally opens its URL bar over the current page, rather than a dedicated new-tab page. Therefore each theme must also style that floating URL/search surface. Do not claim a wallpaper start page is visible by default.

The optional full-page start design above needs a deliberate, tested new-tab choice. Zen documents a legacy new-tab mode through `zen.urlbar.replace-newtab = false` and `about:newtab`. A separate ElTo-owned start-page implementation would be additional work. Do not silently replace search providers, home pages or existing new-tab extensions when a theme is applied. Retain Zen's normal behavior unless the user selects the optional page.

### Implementation boundary and safe defaults

1. Use Zen's supported appearance/workspace color options for a baseline. Advanced CSS through `userChrome.css` can target browser chrome, but selectors and theme variables must be tested against the exact packaged Zen release. A Plasma color scheme does not itself guarantee matching Zen chrome.
2. Keep ElTo-owned styling in a separate, clearly marked module. Back up and preserve existing user CSS, browser profiles, workspaces, extensions, bookmarks and preferences. Do not overwrite a user's complete profile to apply a theme. A fresh-install default and migration of an existing profile need different handling.
3. Treat OS-to-browser palette synchronization as a proposed integration, not an existing capability. A theme switcher must identify the intended local profile safely, offer browser styling as a separate opt-in, show when a restart is required and provide a rollback. Never change account data or unrelated settings.
4. Scope any optional internal-page CSS to the owned/selected start surface. Never restyle arbitrary websites globally to imitate ElTo. Leave website rendering and site color preferences intact. In particular, do not enable transparent website backgrounds as a shortcut for a glass look.
5. Do not obscure the address, origin, certificate/protection UI, permission prompts, private-browsing indicator, downloads, focus outline or fullscreen exit controls. Decorative browser styling must not make a website resemble browser-owned security UI. All themes need readable disabled/hover/focus/active states.
6. Treat browser-integrated window controls separately from KWin decorations. The different OS button placements in the desktop concepts are not a guarantee that Zen's own controls will follow. Use supported Zen control options where tested, or retain a stable accessible layout rather than hiding controls.
7. Keep browser remote debugging disabled in shipped defaults. The live-editing documentation describes developer tools for authoring; that is not a production configuration recommendation.
8. Provide opaque/no-blur and reduced-motion variants, keyboard navigation and Arabic/RTL testing. Validate compact/expanded sidebar modes, private windows, popup menus, downloads, permission prompts, high-DPI scaling, light/dark modes and contrast before shipping.

No Zen CSS, extension, executable theme installer or working new-tab page is included in this concept revision.

### Zen sources checked for this addition

- https://docs.zen-browser.app/guides/live-editing
- https://docs.zen-browser.app/user-manual/urlbar
- https://docs.zen-browser.app/guides/about-config-flags

These support the distinction between browser chrome styling, Zen's normal floating New Tab behavior, optional legacy new-tab mode and advanced appearance preferences. They do not establish that the proposed ElTo skins have been built or tested.


## Aero glass revision 04: appearance without a stronger-hardware requirement

The user's direction is stronger visible glass without raising the hardware bar. This is a design constraint and testing goal, not a measured claim of equal CPU/GPU/RAM use.

### Updated appearance

The Aero desktop, left utility rail, compact bottom taskbar, preferences, login and lock card now use clearer glass edges, diagonal static reflections, translucent cyan tint and a stronger frosted-wallpaper appearance. Text/input areas keep a light backing and dark ink. Taskbars remain slim and at the bottom. Other themes are unchanged.

### Default: static frost, not live blur

The updated HTML previews use pre-blurred wallpaper images and normal image/background layers, with live `backdrop-filter` disabled by the final Aero override. Their frosted appearance does not demonstrate compositor blur running.

The proposed low-cost production mode has:

- A pre-generated, softly blurred companion to each supported Aero wallpaper, with opaque flattened tint/highlights where possible. Keep a small shared texture rather than duplicating a full-resolution image per widget. Texture memory is still a cost and must be measured.
- Fixed Plasma panels, launcher surfaces and the lock card sample/crop that cached image in wallpaper coordinates. Update only on wallpaper, output geometry or scale changes, not on a frame timer. No animated wallpaper, parallax, dynamic refraction, scrolling shine or continuous shader noise.
- Normal app window decorations use static gradient/shine assets with an opaque pale-cyan backing. They must not depend on a moving wallpaper-aligned crop or reveal content from behind other application windows. A convincing glass rim is sufficient. Arbitrary app content remains opaque; do not apply whole-window opacity that weakens text or video.
- The lock screen/greeter can composite a prepared frosted card image over its static background. Keep real authentication controls above the decorative artwork. A wallpaper change may regenerate the matching decorative texture as a bounded background job, or fall back immediately to the solid tint.

A cached wallpaper image is simulated frost. It is not true blur of whatever window happens to be underneath. Prefer honest fixed reflections and legible opaque backing to an expensive or misleading imitation. If a window moves, keep its texture local; do not recapture the desktop on every move.

### Three performance choices

| Mode | Intended default | Treatment |
|---|---|---|
| Static Glass | Default Aero appearance | Cached frost on fixed owned surfaces; static rim/gradient on moving app chrome; no live blur |
| Basic | Default for unknown/weak graphics paths and recovery | Solid Frost `#DAF4F5`, dark ink, static thin border/highlight; no translucency or blur |
| Live Glass | Explicit optional mode after device testing | Limited compositor blur on selected shell surfaces only; never the full desktop or every app window |

The theme selector should expose these modes clearly. Do not silently turn on expensive effects when the user chooses Aero. Reduced motion is independent of glass mode, and disabling all decoration effects must leave a usable desktop.

### Plasma feasibility and limits

A Plasma layout preset can provide panels/widgets and style assets, but static wallpaper-aware crops need an ElTo-owned QML component or prepared images, not a color scheme alone. Aurorae SVG gradients/highlights can supply lightweight-looking window decoration artwork. Actual cost depends on the compositor, renderer, assets and driver. The custom lock/greeter themes are separate packages and require their own testing.

For initial deployment, unknown graphics backends, software rendering and VM configurations should start in Basic unless a validated device profile allows Static Glass. An optional detector can choose a conservative profile from trusted local renderer information. Runtime automatic fallback based on frame timing is proposed work, not a built-in promise of a Global Theme. Always provide a manual Basic toggle and a recoverable settings route.

Do not change the user's graphics driver or relax security to get blur working. If optional compositor blur is unavailable, use static/opaque assets, not an error or forced software effect.

### Required measurements before a resource-use claim

Compare Basic, Static Glass and optional Live Glass on the same ISO/VM snapshot and at least one intended low-end physical device. Record resolution/scale, Plasma/KWin versions, renderer/driver, memory allocation and effect settings. Measure idle CPU/GPU activity and memory, then frame-time percentiles while opening the launcher, dragging/resizing windows, switching workspaces, scrolling the browser and locking/unlocking. Observe sustained behavior, not one screenshot or an idle average alone.

Ship Static Glass by default only if it meets a defined responsiveness/resource budget against Basic. Otherwise keep Basic as the default on that device. No percentage savings, unchanged FPS, battery-life benefit, zero extra cost or equal hardware requirement is established by these design images.

### Current deliverable boundary

This update contains static PNGs, relative-path HTML/CSS, cached frost artwork and this specification. It is not an installed Plasma effect, automatic GPU detector or tested performance optimization. The full theme spec also retains the Zen per-theme concept and its separate browser-security/compatibility limits.
