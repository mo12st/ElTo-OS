# ElTo OS - Multi-Theme Identity Spec

Concept design system for the ElTo OS theme packs. All mockups are concept art, not a running system. All artwork is original, made in the spirit of the user's mood references - no copied or proprietary assets (no Microsoft Aero/Windows assets).

Base brand (from approved identity v2): snail spiral logo, Shell Black `#0C1110`, Deep Charcoal `#151B1A`, Mist White `#E3ECE8`, ElTo Mint `#73DCC0`, Soft Turquoise `#42BDAF`, Pistachio `#B6D69A`. Typography across all themes: **Noto Sans** (UI) + **Noto Sans Arabic** + **DejaVu Sans Mono** (terminal).

Each theme is a full system pack: logo variant, boot splash, login screen, color palette, icon family, wallpapers, window chrome, dock, top bar.

---

## 1. ElTo Flow (default) - from identity v2

The approved v2 look. Dark Shell Black surfaces, ElTo Mint accents, rounded modern chrome.

- Palette: Shell Black `#0C1110`, Deep Charcoal `#151B1A`, Mist White `#E3ECE8`, ElTo Mint `#73DCC0`, Soft Turquoise `#42BDAF`, Pistachio `#B6D69A`
- Logo variant: mint snail on dark
- Reference: v2 brand board + mockup (already delivered in the v2 zip)
- **Performance variant "Flow Lite"**: same palette, no blur/transparency, solid Deep Charcoal panels, no animations - for low-end hardware.

## 2. ElTo Classic - from identity v2 (light)

Light variant of the v2 identity. Mist White surfaces, Shell Black text, Mint/Turquoise accents.

- Same v2 palette inverted to light surfaces; accent stays ElTo Mint `#73DCC0`
- Logo variant: dark snail on light
- **Performance variant "Classic Lite"**: flat colors, no shadows/transparency.

## 3. Retro 95

Playful 90s reboot: bold outlines, pastel pop, Memphis confetti.

- Palette: Cream `#F5E9DA`, Teal Pop `#2FA8A0`, Bubblegum `#FF6FA5`, Sunbeam `#FFC93F`, Ink `#2B2B2B`, Grape `#7C5CBF`
- Chrome: chunky rounded windows, 3px ink outlines, hard offset shadows
- Icons: thick-outline flat icons in Teal Pop with Ink strokes
- Logo variant: dark snail
- Wallpapers: Memphis hero (teal+pink+yellow confetti), synthwave sunset grid, soft pastel variant
- Boot/login: cream card on Memphis wallpaper

## 4. 95 (classic)

Faithful mid-90s desktop: grey bevels on a teal desktop.

- Palette: Desktop Teal `#008282`, Button Grey `#C6C6C6`, Title Navy `#000080`, Highlight Blue `#1084D0`, Dialog White `#FFFFFF`, Folder Yellow `#FFD866`
- Chrome: 2px bevels (white/#555), navy-to-blue gradient title bars, square corners
- Icons: 16-color style with black outlines
- Bars: beveled taskbar top (with snail Start button) and bottom
- Wallpaper: flat teal with subtle dither
- Logo variant: mint snail (in navy Start button)

## 5. Aero

Modern glass: frosted panels over a soft aurora.

- Palette: Sky `#7EC8F0`, Glass Blue `#3E9BDA`, Frost `#EAF6FD`, Deep Water `#12395B`, ElTo Mint `#73DCC0`, Soft Turquoise `#42BDAF`
- Chrome: frosted blur panels, thin glass borders, soft shadows, 14px rounded corners
- Icons: simple stroke icons in Glass Blue
- Logo variant: white/mint snail
- Wallpaper: soft blue aurora silk
- **Performance variant**: "Aero Basic" - same palette, solid Frost panels, no blur.

## 6. Retro Aero

Glossy candy era: jelly buttons, pinstripes, aqua shine.

- Palette: Aqua Gloss `#3EA9F5`, Candy Blue `#1B6FD4`, Foam `#D8F1FD`, Jelly Green `#7ED957`, Bubble Pink `#F06EA8`, Lemon `#FFC93F`
- Chrome: glossy gradient title bars, candy round red/yellow/green buttons, 18px corners
- Icons: glossy jelly tiles with gradient fills
- Dock: rounded glass pill with jelly icons
- Wallpaper: glossy aqua bubbles with pinstripe bands
- Logo variant: white snail in glossy blue chip

## 7. Y2K

Chrome millennium: liquid metal, violet glow.

- Palette: Deep Space `#1A1B26`, Lilac `#B7A6F5`, Violet `#8F7BD8`, Chrome `#C9D4DD`, Ice `#EAF6FD`, Orchid `#C9A9F5`
- Chrome: dark frosted glass windows, violet accents, glow edges
- Icons: stroke icons in Lilac on dark tiles
- Wallpaper: chrome liquid-metal blobs on deep violet
- Logo variant: white snail

## 8. Mono

Black and white only: pure contrast minimal.

- Palette: Black `#000000`, Ink `#111111`, Smoke `#7A7A7A`, Paper `#FAFAFA`, White `#FFFFFF`
- Chrome: flat 1px hairlines, square geometry, zero color
- Icons: thin line icons in Ink
- Wallpaper: grayscale architectural photography
- Logo variant: white snail

---

## Light/dark and variants summary

| Theme | Base mode | Light/dark | Performance variant |
|---|---|---|---|
| ElTo Flow | dark | light twin = ElTo Classic | Flow Lite (no blur/animations) |
| ElTo Classic | light | dark twin = ElTo Flow | Classic Lite (flat) |
| Retro 95 | light pastel | - | solid panels, keep outlines |
| 95 (classic) | flat | - | already lightweight |
| Aero | light glass | dark glass possible later | Aero Basic (no blur) |
| Retro Aero | light gloss | - | solid gradients, no blur |
| Y2K | dark glass | - | solid Deep Space panels |
| Mono | both (B/W) | invertible | already lightweight |

## Files in this pack

- `desktops/` - full desktop mockups per theme (1920x1080)
- `boards/` - identity board per theme: palette HEX, typography, icon family, logo variant, chrome, wallpaper
- `concepts/` - boot splash grid + login screen grid for all six new themes
- `wallpapers/` - generated wallpapers per theme (2K where applicable)
- `logos/` - snail logo recolors: mint, white, dark
- `sources/` - HTML sources used to render the mockups (regenerate with headless Chrome)

Implementation note: Plasma 6 packaging of these packs belongs to the ElTo OS build repo; these are design references for it.
