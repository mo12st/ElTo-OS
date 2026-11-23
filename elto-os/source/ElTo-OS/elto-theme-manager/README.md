# ElTo Theme Manager: palette preview

Implemented source, pending Plasma VM verification. This is not the full v5 Theme Manager.

- Explicitly apply Classic, or old Dark/Light fallback palettes with the upstream Plasma color tool.
- Save the first previous palette and a mode-0600 raw kdeglobals backup under XDG_STATE_HOME/elto-theme-manager.
- Restore only the saved palette using Plasma, never overwrite unrelated settings with the raw backup.
- Keep the restore point on failure. A command success is followed by a kdeglobals readback.
- No root operations, no background apply, no panel deletion, no browser/profile edits, no boot or login changes.
- All eight other packs are planned, not selectable implementations. App chrome and system-wide switching are still planned.

Unit tests: python scripts/test-theme-manager.py. Local offscreen Qt layout inspection is not Plasma integration proof.

Implementation references inspected on 2026-11-24:
- https://develop.kde.org/docs/plasma/
- https://develop.kde.org/docs/plasma/scripting/api/
- https://invent.kde.org/plasma/plasma-workspace/-/raw/master/kcms/colors/plasma-apply-colorscheme.cpp

The Classic runtime wallpaper is a new simple composition derived from the v5 palette and v5 snail logo. It is not a screenshot of the illustrated desktop. New first-login layout uses upstream widgets; no pixel-identical rendering is claimed. Existing user panels are not changed by palette apply.
