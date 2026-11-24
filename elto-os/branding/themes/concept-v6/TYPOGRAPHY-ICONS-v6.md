# Typography and icon identity, revision 06

Each identity has a distinct display, reading and code family. All 28 bundled families include their own unmodified SIL Open Font License 1.1 text. Exact download/license URLs, font-file hashes and available weight spans are in `fonts/font-manifest.json`. The fonts are redistributable under those license terms, not relicensed as ElTo artwork.

| Theme | Display | Reading / controls | Code |
|---|---|---|---|
| classic | Lora | Source Sans 3 | Source Code Pro |
| flow | Outfit | Manrope | JetBrains Mono |
| retro95 | Bungee | Barlow | Share Tech Mono |
| faithful | Archivo Narrow | Archivo | Inconsolata |
| aero | Exo 2 | Noto Sans | Fira Code |
| retroaero | Comfortaa | Nunito | Overpass Mono |
| y2k | Orbitron | Rajdhani | Space Mono |
| mono | Space Grotesk | Inter | DM Mono |
| unix | VT323 | IBM Plex Sans | IBM Plex Mono |

## Use and fallback

Noto Sans Arabic is bundled as the shared Arabic fallback. Display families are for short headings, never dense menus or long documents. Unix intentionally uses IBM Plex Mono in shell chrome; IBM Plex Sans remains its reading/body option. Use the exact available weight range in the manifest; static Regular files are declared at 400, not as variable fonts. Synthetic bold/italic can occur in these concept previews. Production should bundle real weight/italic files where used, or select the existing real weight and remove synthesis. Retro95's italic chrome is a styling target, not a bundled true Barlow italic file.

The local sources use `@font-face` and need the fonts folder kept beside sources. A future OS build should package/register the fonts through its normal mechanism. No font installation is performed here. Fallback should preserve legibility and then identity: theme family, Noto Sans Arabic for missing Arabic, then toolkit sans/mono. Test actual Arabic shaping, mixed direction, long translations and scaling before shipping. Bundling a fallback is not proof of full RTL support.

## Icon coverage

`icons/zen/` has nine 256-viewBox original Zen alternatives. `icons/apps/` has 45 96-viewBox original video, audio, file-manager, editor and terminal studies. These are editable SVG concepts, not official Zen/KDE logos or endorsed branding. Preserve app names so identity stays clear. No upstream app artwork has been replaced. The approved supplied ElTo snail remains the OS logo, not the Zen mark.

The final browser-emblem revision separates app icons from optional local-start companions. Classic uses a restrained compass; Flow a continuous route; Retro95 a pixel navigator/globe/horizon; Faithful95 a pixel globe/pointer; Aero a glass globe with orbit; Pearl a glossy globe tile/pointer; Y2K a chrome network gate; Mono a browser-frame arrow; Unix a character-built web terminal. The nine approved companion illustrations remain separate in icons/companions. See BROWSER-EMBLEMS-v6.md. The 54 app-role studies plus nine companion illustrations are original unofficial concepts, not copied vendor assets or official Zen branding.

Browser starts include optional internet-culture cues: personal garden, saved quiet spaces, guestbook/webring, network directory, ecological discovery, personal portal, experimental chrome portal, editorial index and text web. These are concept links and local start surfaces, not live services or replacements for Zen security UI. The era names describe inspiration, not a claim of historical reconstruction. Flow and Classic are ElTo identities rather than dated historical eras.

A signed-out ChatGPT design critique was consulted with generic art directions only, without private files or account data. Its advice was treated as art-direction input, not a primary historical source. Useful distinctions applied: deliberate pixel construction versus modern pixel filters; social Retro95 versus directory-focused faithful95; differentiated glass objects rather than identical orbs; and Y2K optimism rather than generic neon cyberpunk. The response was only partly available before the page stalled.

For implementation, create hinted 16/22/24/32/48/64/128 pixel versions, symbolic variants and HiDPI exports, with optical adjustments rather than relying on one raster reduction. These studies were reviewed in the boards at title/task sizes and larger, but are not a complete production icon set. Font licenses remain attached to each family. New SVG studies can be edited as ElTo concept work, with unofficial app status kept clear.

## Source

Font source repository: https://github.com/google/fonts/
Every exact file URL and license URL is recorded per family in `fonts/font-manifest.json`.
