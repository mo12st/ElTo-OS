# Cursor add-on status

Revision2 additive cursors-v6/ pack, superseding the first import: nine theme identities, 15 static roles each, four raster sizes, aliases, editable source and exact hotspots. ElTo-pearl maps to retroaero. Classic remains the design default; runtime source now installs them for explicit selection through KDE Cursors, without selecting a new default.

ZIP SHA256 verified: 7ce654e1fa99c51c5bb8029acdca5fa001f9ebb1cfed4495e505b49516a107ca. Full included checksum list passed. Compiled files were independently checked for Xcursor magic, all24/32/48/64 size chunks and hotspots inside image bounds. These are structural checks, not pointer-accuracy or display-scale tests.

Adwaita fallback is declared and the next ISO package list now includes official adwaita-cursors. Actual distribution fallback coverage, X11/Wayland behavior,1x/1.25x/1.5x/2x scaling, pointer accuracy, app roles and mirrored/accessibility variants remain unverified. Do not claim these cursor themes work until those gates pass in a disposable VM.
