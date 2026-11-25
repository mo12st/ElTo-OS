# Design note: choices at the start of the installer (NOT IMPLEMENTED)

Status: recorded direction only. Nothing here is built. Phase 0 is the only approved phase; this needs his explicit approval before any work.

Source: the user's messages relayed as Telegram 16577644 ("the user chooses at the start of the installer") and 16588497 ("choose freely, put everything in: GNOME, Plasma, all of it").

## What he asked for (updated: Telegram 16590427, Plasma is the primary desktop; the others are optional choices)
- The first installer page lets the user choose, instead of the ISO fixing the choice.
- The offer includes desktop environments: Plasma and GNOME, and "everything".

## What this would change (impact, not a plan)
1. The ISO has no installer today. Calamares config exists in the repo but is not in the ISO. This note depends on that work.
2. Plasma is the only desktop today. Every ElTo identity piece is Plasma-specific: SDDM themes, the kscreenlocker lock screens, plasmoids, the Theme Center, Konsole profile, Plymouth/GRUB themes partly shared.
3. GNOME is a second desktop. It uses GDM, not SDDM, and has no kscreenlocker. ElTo identity for GNOME would be separate work (shell theme, lock screen, login screen, extensions), not a port.
4. "Everything" is undefined. Each added desktop adds packages, testing, maintenance and a separate identity. That conflicts with his priorities (stability, lightweight, maintainability, no unnecessary features) unless scoped.
5. Per-choice items already designed: session Wayland default with optional Plasma X11; SDDM theme painting or classic; lock painting or Listens.

## Open decisions for him
- Which desktops exactly (Plasma, GNOME, others) and in which order.
- Whether non-Plasma desktops carry ElTo identity or ship stock at first.
- Package-on-demand: choices install from the pacman repo at install time (needs the signed ElTo repo and network or an offline cache).

## Proof required before any claim
VM install test per choice, with screenshots. None exists.
