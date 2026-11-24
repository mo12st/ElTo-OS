# ElTo Worlds — Architecture Concept (Design Document Only)

> **Status: design document. Nothing on this page is implemented unless it is
> explicitly marked as existing, tested behavior.**
> v12 development continues unchanged; this document only maps how a future
> "worlds" layer could integrate with the existing KDE Plasma architecture.

ملخص: وثيقة تصميم فقط، مش تنفيذ. بترسم إزاي نظام "عوالم إيلتو" ممكن يتبني مستقبلاً فوق معمارية KDE Plasma الموجودة دلوقتي من غير ما يقاطع شغل v12 ومن غير ما يلزق في نواة النظام. كل حاجة اختيارية، ومفيش ميزة هنقول إنها موجودة إلا بعد ما تتجرب.

---

## 1. The concept

ElTo Worlds is an optional interactive layer on top of ElTo OS. El, the snail
mascot, "visits" fictional worlds. Each world is a complete theme pack: its own
wallpapers, colors, icons, sounds, visual identity — and a short story told
through El's eyes. The operating system must boot, run and update identically
whether zero or fifty worlds are installed.

### Confirmed design intent (owner direction, 2026-11-25)

- Worlds are **data-only theme packs** — no executable code, ever.
- **Classic comes first**: the Classic world is completed and verified before
  any second world is started, then exactly one new world at a time.
- **El's Journal is a separate app that only reads packs.** It never writes,
  installs, applies or manages them.
- Every interactive feature is **optional and off by default**; the user opts
  in, never out.
- **Original assets only** — new artwork made for ElTo, with provenance and
  licenses recorded; no copied or proprietary material.

## 2. Current architecture review (as of commit ea03eba, tested through ISO12/VM21)

What already exists and where a worlds layer would attach:

| Existing piece | Location | How a world reuses it |
| --- | --- | --- |
| Asset masters synced into `archiso/airootfs` | `scripts/sync-assets.sh` | Worlds ship as new masters, synced the same way |
| Global theme (look-and-feel) | `plasma/look-and-feel/org.elto.desktop` | One LnF package per world; KDE applies it natively |
| Plasma style (panels, popups) | `plasma/desktoptheme/org.elto.classic` | One desktoptheme per world |
| Color schemes | `plasma/color-schemes/ElTo{Classic,Dark,Light}.colors` | One or two schemes per world |
| Wallpaper packages | `wallpapers/` → `/usr/share/wallpapers/ElTo*` | World wallpaper sets, same package layout |
| Session defaults | `configs/{kdeglobals,kwinrc,plasmarc,...}` → `/etc/xdg` | Only the *default* world touches these |
| Login/boot/splash skins | `themes/sddm-elto`, `themes/plymouth-elto`, `themes/grub-elto` | Optional per-world skins (install-time only) |
| Terminal theme | `themes/konsole/` | One Konsole profile/scheme per world |
| Cursor packs | `themes/cursors/ElTo-*` (selectable, never auto-selected) | Same opt-in rule per world |
| Theme browser app | `elto-theme-manager` (v12 "Theme Center" UI) | The natural home for browsing/previewing worlds |
| Story/art pipeline | `elto-welcome/assets` (field-note art, tokens.json) | World art reuses the same token + render pipeline |
| Custom plasmoid pattern | `plasma/plasmoids/org.elto.classicbadge` | Template for El's Corner widget |

KDE Plasma gives us native integration points for every visual layer of a
world: `plasma-apply-lookandfeel` for global themes, KPackage structures for
wallpapers/desktopthemes/plasmoids, and freedesktop sound-theme and icon-theme
directories for audio and icons. A worlds system should **never** hand-edit
user config files; it should call these native mechanisms so KDE remains the
source of truth for what is applied.

## 3. World Theme Packs

The foundation. A World Theme Pack is a **versioned, content-only bundle**:
no executable code, no scripts, no installers.

```
worlds/<world-id>/
  world.json            # manifest: id, name, version, tagline, story refs,
                        # credits, licenses, preview images, content hashes
  look-and-feel/        # KPackage: Plasma/LookAndFeel
  desktoptheme/         # KPackage: Plasma/Theme (panels, popups, tooltips)
  color-schemes/        # .colors files (light + dark where available)
  wallpapers/           # KPackage wallpaper sets
  icons/                # optional icon theme (freedesktop layout)
  sounds/               # optional freedesktop sound theme
  cursors/              # optional cursor pack (opt-in, like today)
  konsole/              # optional terminal scheme/profile
  fonts/                # optional fonts with licenses
  sddm/ plymouth/ grub/ # optional install-time skins
  story/                # markdown chapters + art used by El's Journal
  previews/             # labeled concept-art previews for the browser UI
```

Rules:

- **Manifest-first.** `world.json` is the single source of truth for what the
  pack contains; the UI renders from it, and every file is hash-pinned.
- **Apply through KDE.** Applying a world means installing its KPackages into
  `~/.local/share` (user scope first) and calling
  `plasma-apply-lookandfeel` / `kwriteconfig6`. System scope
  (`/usr/share/elto/worlds`) is only for packs shipped on the ISO.
- **Rollback is a feature.** "Return to ElTo Classic" is always one action:
  re-apply the default LnF package. A broken world must never break the
  session.
- **Provenance is mandatory.** Every asset carries author and license in the
  manifest; concept art is labeled as concept art, as it is today.

## 4. Components

All five are optional, independent, and removable. None of them are required
for the OS to function, and none change boot, update, or security behavior.

### 4.1 ElTo Worlds (the experience umbrella)

The browse/preview/apply surface, grown out of today's Theme Center
(`elto-theme-manager`), which already presents "worlds El remembers" as a
read-only journal UI. Future work: read installed packs from their manifests,
render previews, apply through KDE's own tools, and show honest state
("preview only", "applied", "partially applied — icons missing").

### 4.2 El's Journal (the story layer)

A **separate app with read-only access to packs**. It reads installed World
Theme Packs and renders their stories; it never installs, applies, modifies or
deletes packs — that separation keeps the narrative layer unable to damage the
system layer. Story content itself is plain data: markdown chapters plus art,
readable with any text editor under `~/.local/share/elto/journal/`. Unlocking a
chapter is a side effect of *applying* a world, never of telemetry or
accounts. If the journal directory is deleted, nothing else breaks.

### 4.3 ElTo Garden (the keepsake place)

A cosmetic desktop place — most likely a single optional plasmoid or a small
dedicated window — where items collected from visited worlds (a plant, a
shell, a postcard) are displayed. Pure decoration: it must degrade gracefully
when absent and hold no state the journal doesn't already own.

### 4.4 El's Corner (the presence widget)

A small optional panel widget, following the `org.elto.classicbadge` pattern:
El's icon, a gentle status line, and a shortcut into the journal. Ships
**disabled** by default; users add it to a panel if they want it. It must
never be required by any other component.

### 4.5 World Theme Packs (the content)

As specified in section 3. Classic itself should become the reference pack
once the manifest format exists — a repackaging of assets that already ship,
not new artwork.

## 5. Integration rules (binding for any future implementation)

1. **Optional and separable.** Core OS functionality never imports, links or
   probes for any worlds component. Every interactive feature ships off by
   default; the user opts in, never out. Removing the whole worlds tree
   returns a stock ElTo session.
2. **Native mechanisms only.** Look-and-feel packages, desktopthemes, color
   schemes, wallpaper packages, icon/sound themes. No config file surgery, no
   daemons watching files, no session hooks beyond standard XDG autostart.
3. **User scope before system scope.** Install and apply in
   `~/.local/share` first; `/usr/share` is reserved for ISO-shipped packs.
4. **Honesty.** No feature is described as working until it has run in a VM
   with captured evidence, the same bar as ISO12/VM21 and the ISO13 shell
   pass. Previews and mockups are labeled as concept art.
5. **Offline-first.** Worlds live on disk; nothing requires an account, a
   network connection, or a remote service.
6. **$0 and private.** Design and docs happen in this private repo with free
   CI only, matching the project's current constraints.

## 6. Suggested phases (not commitments)

| Phase | Content | "Tested" means |
| --- | --- | --- |
| 0 | This document | Reviewed by maintainers |
| 1 | `world.json` manifest spec + Classic repackaged as the **complete reference world, finished first** | Pack validates; VM screenshot shows identical Classic session |
| 2 | Preview/apply/rollback in Theme Center via `plasma-apply-lookandfeel` | VM evidence of apply + rollback to Classic |
| 3 | Exactly **one** new world (owner picks which) as a data-only pack | VM evidence of the new world applied and rolled back |
| 4 | El's Journal as a separate read-only app over installed packs | Journal renders pack stories; packs verified untouched |
| 5 | Garden / Corner experiments as optional plasmoids, off by default | VM evidence; OS verified unchanged with them removed |

Each phase lands only when the previous one is verified, and v12 priorities
always come first.

## 7. What changes today

Nothing. No code, no packages, no config. This document is the entire
deliverable of the current step; v12 and the ISO13 shell pass continue on
their existing track.
