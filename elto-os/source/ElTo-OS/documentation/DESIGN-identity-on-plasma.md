# Design note: an ElTo experience hosted on Plasma

Status: DESIGN ONLY. Nothing here is built. Approved scope is Phase 0.

Goal: ElTo runs on Plasma but is changed enough that a user would not recognise it
as Plasma. The identity must survive Plasma updates.

## Protection rules (apply to anything built later)
- Ship ElTo files in ElTo packages under ElTo paths. Do not edit files owned by Plasma packages.
- Defaults go in /etc/skel and /etc/xdg (with `backup=` so local edits survive upgrades).
- Prefer Plasma's supported override points (look-and-feel packages) over replacing files.
- The lock screen is the one place where a Plasma-owned file is replaced today
  (lockscreen/apply-lockscreen.sh, run by a pacman hook). Weaknesses: a stale copy can
  break after a Plasma change, the stock backup is taken once, and the hook resets the
  chosen lock variant. Moving to the look-and-feel mechanism needs a VM test first.

## Depth, in order of effort and risk
1. Package the existing identity: theme, lock screen, login screen, boot splash, defaults.
2. Lock screen through look-and-feel, removing the hook, if Plasma supports it.
3. ElTo first-run experience: panel layout, launcher widget, Welcome flow, sounds.
4. Own apps (Welcome, Control, Monitor, Themes exist today).
Not planned: a fork of Plasma components. Every Plasma release would need a rebase, which
conflicts with stability and maintainability for a one-person project.
