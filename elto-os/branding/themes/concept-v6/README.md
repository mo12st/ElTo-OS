# ElTo OS identity v6

Static design concepts and editable sources. Not installed themes, working apps or VM-tested packages. Classic is the default; desktop layouts use one top bar and one slim bottom taskbar, with no extra desktop rail.

Extract the four archives into the same directory. They share `elto-retrofuture-v6/`:

1. `elto-v6-design-sources.zip`: six desktop studies, five preferences studies, Theme Manager, nine six-app workspaces, SVG icon studies, editable sources, specs, manifest and local index.
2. `elto-v6-lock-login-boot.zip`: nine lock/login pairs and Classic/Unix boot keyframes, with the new typography.
3. `elto-v6-wallpapers.zip`: original artwork and cached frost textures.
4. `elto-v6-typography-zen.zip`: 28 bundled font families/licenses, font manifest, nine dedicated Zen sheets, typography and icon comparison sheets.

Open INDEX.html locally after extraction. Keep relative folders intact. No network is needed to display the concept sources. Use `python sources/render.py` with Google Chrome or Chromium installed to regenerate PNGs. Browser builds may rasterize fonts slightly differently. The sources and all 52 PNG scenes are indexed in sources/render-list.json.

Read THEME-SPEC-v6.md, APP-IDENTITY-v6.md and TYPOGRAPHY-ICONS-v6.md before implementation. manifest.json inventories design assets, not an installer. Run `sha256sum -c SHA256SUMS.txt` inside the root to check all extracted files.

Coverage is intentionally explicit: six standalone desktops, nine lock/login pairs, two boots, five preferences, one manager, nine six-app workspaces, nine dedicated Zen views and two comparison sheets. Flow, faithful95 and Mono have app/lock/login studies but no new standalone desktop/preferences/boot. The pack supersedes v5 apps and manager and includes the retained artwork in one consistent v6 root.

Media players are custom Qt UI concepts. Stronger Dolphin/Kate layouts need custom work, not only a palette. Zen chrome/start surfaces and the unofficial alternative icons are opt-in design proposals. Native site content, browser security UI and default New Tab behavior must remain intact. Aero's frost is a static simulation; no equal-resource or runtime compatibility claim is made.

The final browser revision adds nine different navigation/tab/address compositions and richer optional local-start studies. Classic is deliberately restrained. Retro95 and Aero use original era-inspired browser structure, not vendor assets. See the Zen structure matrix in APP-IDENTITY-v6.md. All portal widgets and security/status labels are static design samples, not live services or actual security states.

Browser emblems are now separate from the optional local-start companion illustrations. See BROWSER-EMBLEMS-v6.md. The pack includes 54 app-icon SVG studies and nine companion SVGs. The four ZIPs form one cumulative replacement set, not four alternatives. Import and verify the complete set before considering removal of older design copies. No installer or deletion script is included.
