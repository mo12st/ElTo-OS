# ElTo cursor identities v6 add-on, revision 2

This additive pack accompanies the four final ElTo v6 design archives. It does not replace or delete them. Open cursor-identities-v6.png for the concept sheet.

Nine original theme identities, each with 15 static roles and 24, 32, 48 and 64 px raster sizes. The theme folders contain compiled Linux Xcursor files, index.theme metadata and common role aliases. Names align with the design pack, except Pearl uses ElTo-pearl here and corresponds to retroaero in the main pack. Classic remains the main default identity, but nothing is installed or selected by this pack.

Editable 64-unit SVG artwork, transparent PNGs at every size, portable xcursorgen configuration files and exact per-size hotspots are in sources. The SVGs and PNGs come from the same geometry. Small pixel/terminal forms use nearest-neighbor rasterization; other themes use supersampling. Some shared functional cursor silhouettes are deliberate for recognition, while default arrows, palette, stroke, material details and busy forms carry each identity. Wait and progress are static to avoid decorative motion.

CI integration: package each themes/ElTo-* folder as a cursor theme. Do not run an installer or change user settings as a side effect. index.theme uses Adwaita as a fallback for unimplemented roles; that fallback is not bundled. Verify the chosen distribution supplies it or change the fallback deliberately. Applications can request additional cursor names and legacy hashes not included here. This is not a complete alias database. Core aliases are duplicated files rather than symlinks for archive portability.

Rebuild core roles with python rebuild.py and xcursorgen installed. The rebuild script also refreshes aliases from aliases.json. The source manifest lists roles/sizes/themes. Compiled magic, all four image-size chunks and exact hotspot coordinates were checked. No X11, KDE, Wayland, compositor-specific scale, RTL cursor-direction or live pointer test was performed. Verify 1x/1.25x/1.5x/2x scale, light/dark surfaces, pointer accuracy, text selection, drag/drop, resize, app fallback, accessibility and left-handed/mirrored variants before shipping. No mirrored variants are included.

Original artwork may be used, modified and redistributed in ElTo OS, including its CI packages. No third-party trademarked cursor artwork is included. These are design assets, not operating-system vendor endorsements.

Revision 2 supersedes the first cursor add-on only. It strengthens the functional role shapes: Classic split fine tools, Flow petal forms, Retro95 stepped blocks, faithful95 traditional utility forms, Aero beveled chevrons, Pearl bubble tools, Y2K cut facets, Mono slab tools and Unix outlined/bracket-built glyphs. Shared hand functions remain recognizable. No trademarked artwork was used.
