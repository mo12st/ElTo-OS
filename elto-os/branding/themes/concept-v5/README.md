# ElTo OS identity v5

Static concept art and editable HTML/CSS. Not installed themes, working applications or VM-tested packages.

Classic is the default. All desktop concepts use top + bottom bars, no extra desktop side rail.

Extract all three archives into the same directory. They share the root `elto-retrofuture-v5/`:

1. `elto-v5-design-sources.zip`: six desktop PNGs, six interaction PNGs (five preferences and Theme Manager), nine six-app style boards, editable sources, logo recolors, specs, manifest and preview index.
2. `elto-v5-lock-login-boot.zip`: nine lock PNGs, nine login PNGs and Classic/Unix boot keyframes.
3. `elto-v5-wallpapers.zip`: original wallpaper PNG artwork and cached frost companion textures.

Open `INDEX.html` after extraction for a local gallery. Open individual files in `sources/` to edit; relative asset paths must be preserved. Static controls are decorative and do not authenticate or change settings. `python sources/render.py` regenerates all PNGs with Google Chrome installed and Noto Sans / DejaVu Sans Mono fonts. Font availability can affect rendering. No network access is required by these relative-path scenes.

Read `THEME-SPEC-v5.md` and `APP-IDENTITY-v5.md` before implementation. `manifest.json` is an asset inventory, not an executable installer manifest.

Coverage: six revised desktops; all nine lock/login pairs; two boot concepts; five preferences concepts; one Theme Manager; nine boards each showing video, audio, Zen, Dolphin, Kate and Konsole. Flow, faithful 95 and Mono have new lock/login/app studies but no new standalone desktop/preferences/boot scenes in this revision. No complete nine-theme runtime package is claimed.

The video/audio players are custom Qt UI concepts, not verified skins for a selected player. Zen styles are opt-in proposed work; preserve normal New Tab and security UI. App identity cannot guarantee every third-party app follows one setting. Aero uses simulated static frost, not mandatory live blur; no measured hardware/resource claim is made.

New art is original concept work. The supplied approved snail recolors are retained. User reference screenshots are not repackaged as wallpapers. Superseded v3/v4 documents and scenes are not included, to avoid conflicts with the current no-side-rail and Classic-default rules.

With all archives extracted, run `sha256sum -c SHA256SUMS.txt` inside the root to check the delivered files.
