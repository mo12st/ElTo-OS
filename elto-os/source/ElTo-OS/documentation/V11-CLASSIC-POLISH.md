# Classic app and Plasma polish, 2026-11-24

Source implementation, pending next-ISO VM verification.

- Welcome, Control and Theme cards gain restrained cached shadows, quieter link actions, original El art and the field-guide art label.
- Control gains rail marks, the original snail and Capture shortcut, all guarded by actual command availability.
- Monitor gains real view selectors and a shorter chart/inspector layout for 1280x800 desktops. Counters remain read-only and actual; CPU history begins empty.
- Theme gallery puts Flow, Retro 95, Aero and Retro Aero first with artwork. These are story concepts, not installable packs. Palette preview/apply/restore stay separate and confirmed.
- Palette reporting reads XDG defaults as well as the user file. Missing user config no longer falsely hides a system palette. Restore records the inherited scheme without overwriting unrelated settings.
- Classic first-login layout uses floating panels, one primary top launcher, a local identity label, a narrower bottom task strip, Places shortcut and workspace pager. Existing users are never reset.
- System icon sizes now use the approved dark original El mark, not the earlier bright mascot. Steam branding is unchanged.
- Classic system colors and ring-only wallpaper are closer to the approved board. Breeze remains the native widget/decorations base; no fake file manager or shell screenshots are embedded.

ISO10 actual-VM evidence found chart/inspector overlap and excessive Theme hero height. Those are corrected here locally, but require the next ISO to prove the actual Plasma result. Full theme switching, exact custom launcher/window styling, real installation, hardware testing and Arabic/RTL acceptance remain open.

Plasma scripting API checked against KDE documentation and current panel header, including floating property:
https://develop.kde.org/docs/plasma/scripting/api/
https://raw.githubusercontent.com/KDE/plasma-workspace/master/shell/scripting/panel.h
