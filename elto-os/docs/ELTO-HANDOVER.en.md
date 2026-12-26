# ElTo OS: Project Handover Document

**25 November 2026** | Repository: github.com/mo12st/ElTo-OS (private)

> "I'm El. ElTo... somewhere. Not lost. Just exploring."

(Arabic version: ELTO-HANDOVER.md. Both versions keep the same achievements log and are updated together.)

## 1. About this document

This is the official handover file for ElTo OS. Its purpose is to let anyone (or any AI assistant) who continues the project understand my vision, what I have decided, what has actually been done so far, and how to carry on from where the work stopped. It covers 23 to 25 November 2026.

The "Achievements log" section is updated as progress lands.

## 2. My vision for the project

### The core idea
ElTo OS is a Linux distribution built on Arch Linux and the KDE Plasma desktop. It is not an attempt to reinvent Linux. It is a carefully pre-configured Arch experience, ready to use right after installation with no manual setup. In one sentence: "Arch Linux, the way I want it."

### Priorities
A ready-to-use experience, a beautiful and distinctive KDE Plasma desktop, deep customization, performance and responsiveness, reliability and easy recovery, few background services, full user control, simple maintenance, and staying close to official Arch to keep the maintenance burden low.

### El the snail and the story
The mascot is a small snail named El. Nobody knew where El was heading. One day someone asked, "El, to... where?" The question stuck and became the name: ElTo. The tagline: "I'm El. ElTo... somewhere. Not lost. Just exploring." The technical tagline: "Slow shell. Fast system." The nine themes are worlds El has visited, and every new world El visits becomes a new theme.

### Philosophy
Technology adapts to people, not the other way around. Six principles are written in the repository README: freedom (your system is yours), exploration, curiosity, customization, simplicity, and calm. I do not want ElTo to be the distribution with the most features. I want it to respect the user: the user can change everything, understand everything, fix any problem, and is never surprised by the system doing something behind their back. The approved slogan: "ElTo OS: Your system. Your freedom. Your way."

### Respecting the Linux community
The standards that earn the technical community's respect: real compatibility with Arch and its repositories, reliable rollback, no bloat, sound hardware support, full transparency (every change documented and public), clear documentation, easy installation, offline recovery, signed releases with checksums, a changelog and an issue tracker, and an automated ISO test before each release. What to avoid: breaking Arch repository compatibility, delaying security updates, unreviewed AUR packages, needless background services, untested kernel changes, forced updates, and collecting data without consent.

## 3. My decisions and what I want

### The full specification (23 November)
A 14-section specification. The main points: an Arch base with Pacman, AUR, Flatpak and Nix (on Arch, not NixOS); a fully custom "ElTo Plasma" desktop (installing a ready-made theme and renaming it is not enough); a visual identity (modern, minimal, elegant, slightly futuristic, dark and clean, mint, turquoise and charcoal colors, light glassmorphism); carefully chosen software with no duplicated functions; Btrfs with Snapper and snap-pac, bootable snapshots and an "ElTo Update Safety" system (a snapshot before updates, a health check after boot, rollback only on critical failure, and never deleting the last known-good state); a graphical update manager that respects the Pacman model; a first-boot welcome app; a unified control center; support for Intel, AMD, NVIDIA and older hardware; PipeWire, NetworkManager and Bluetooth; and an Archiso-built ISO with a graphical installer (Calamares is being evaluated) supporting UEFI, GPT, Btrfs and optional encryption.

### The multi-theme system: "worlds" (24 November)
ElTo is not limited to one identity. Four official themes at first, then nine "worlds": RETRO 95, Aero (more glass, with performance that does not raise resource use), Classic (a Mac-like philosophy of simplicity, calm and refined, with the turquoise color), and UNIX (a hacker terminal interface). Each theme is a complete, independent identity, not a color change: a different shape, a different font, icons inspired by the culture of its era (Netscape for 95, Internet Explorer for Aero, Apple browsers for Classic), a different lock screen per theme, cursors that match the theme, and a whole system that takes the theme's color including the logo, boot, login screen and apps (Dolphin, players and the preinstalled Zen browser). The taskbar is at the bottom of the screen, not at the top and not large, with no side panel. The theme store has a "map" mode that shows the worlds El has visited as a journey.

### Identity and logo
The first identity was not satisfying; the goal is a more beautiful and professional one. The story in its final wording is approved for the README, and the old text stays preserved whenever the README is edited. "ElTo Classic" is the distribution's primary identity.

### System software
ElTo Welcome, ElTo Control Center, ElTo Pulse (notification center), ElTo Monitor (performance monitor with a built-in task manager), a theme store, and lightweight system tools, all matching every theme. ElTo programs are written in Rust to be fast, and the system must run well on weak hardware. The installer asks the user about their needs during installation and stays easy and light (in the spirit of Calamares) with our themes. The user chooses on the first installer page: session, desktop, login theme and lock screen. Plasma is the primary and default desktop, and any other desktop (such as GNOME) is an optional choice. This is a recorded design direction only; nothing of it has been implemented.

### The lock screen "The Unfinished Painting" (25 November)
An approved artistic concept: the lock screen is a living, unfinished watercolor painting that El the snail is painting ("The World Is Still Being Painted"). The password field is a paper scrap from the drawing, the clock looks like fallen colors forming its digits, El walks and leaves a colored trail, and a random line appears in a small dialogue box on every boot. A realistic crawl animation: a wave passes from tail to head over five frames. The SDDM login screen is a separate design: elements on the left of the screen, the traditional snail logo, and a session-switch button. There are two SDDM themes: "Painting" (the default) and "Classic".

### Kernel and performance (25 November)
The "ElTo OS Kernel Optimization Profile" in two phases: audit, then optimization (ZRAM, desktop responsiveness). Decisions: the LTS kernel is not added to the ISO for now (an optional install from Welcome after installation), the Zen kernel is also optional, and a custom kernel is postponed entirely until there is a technical reason and measurement results. Measurement rules: each scenario at least 3 times with mean and spread, the full VM settings documented, ZRAM results separated from I/O scheduler and swappiness results, memory-pressure tests with PSI, CPU and OOM, real KDE responsiveness compared and not only numbers, any regression recorded, no final adoption of swappiness 100 or ZSTD before comparison, and the original Arch results kept with a reproducible report. If a problem appears, the rule is to find a solution and not stop.

### The ElTo ecosystem (25 November)
A full system around the identity of exploration and calm: 1) ElTo World Engine: a unified system for worlds (themes, sounds, icons, wallpapers and widgets), 2) El Companion: a light optional desktop character with contextual reactions, 3) ElTo Guardian: system health monitoring, safe updates, snapshots and rollback, 4) ElTo Discovery: a curated platform for apps, worlds, sound packs and extensions, 5) ElTo Adaptive: hardware-aware settings. The architecture is approved on the condition that only Phase 0 is implemented and Phase 1 does not start without explicit approval, with conflicts inspected first and no working function replaced. The priorities are stability, light weight, maintainability and ElTo identity, with no unnecessary features and no invented benchmark numbers.

### The ElTo Council
An idea: a small group of AI agents that discusses what gets added in themes, programs and system interactions, and the ElTo agent, with the final decision staying with the project owner. It is documented as a section in revision 3 of the ecosystem document, without being built.

### Design goal: an ElTo experience hosted on Plasma (26 November)

I want ElTo to be built on Plasma but changed so deeply that a user would not recognise it as Plasma: an ElTo experience that Plasma hosts. This is a design goal only. Nothing is built for it yet, and the approved scope is still Phase 0. The identity must also be protected: ElTo's look must live in its own packages and its own paths, so that Plasma updates cannot overwrite it. The working notes are in documentation/DESIGN-identity-on-plasma.md.

### Languages
Support for several languages including Arabic in the Egyptian dialect, with a written concept first before implementation, and a design that respects RTL.

### Ways of working
Using AI tools when needed, and Canva and Google Flow for designs. Visual evidence (screenshots and video) before any claim. Working on several parallel tracks and merging them. The repository stays private until a decision is made to open it to the public, and then the saved closing line is added: "Want to be part of ElTo's journey? Come explore with us."

## 4. Achievements log (updated as work lands)

Each entry is backed by a screenshot, a video or a successful build. **This section is updated with every new step of progress, together with the Arabic version.**

- **23 Nov:** Delivered Elto 0.1 and 0.2 (a source pack plus previews) before a build environment existed. Then the full specification was approved and the first complete source was delivered, covering stages 1-3 with design documents for stages 4-5.
- **23 Nov:** Connected the GitHub account (mo12st), created the private repository mo12st/ElTo-OS, and set up GitHub Actions to build the ISO inside an Arch container.
- **23 Nov:** Build #3 succeeded: the first real ISO (3.35 GB). The first VM boot test showed a root mount failure in the initramfs; fixed in Build #4 and retested.
- **24 Nov:** Successive theme packs (v3, then v6/v7/v9) imported, the Theme Manager set up, a specification for a theme-styled Zen browser, a bottom taskbar, and the nine-worlds concept.
- **24 Nov:** New README in the approved wording (commit 8bfbcb9); the technical documentation is kept in PROJECT-STATUS.md.
- **24 Nov:** The first real boot video from a VM (build #6), with an honest statement of scope. A morning report with the ISO8 boot evidence and an honest list of what was not ready.
- **24 Nov:** The four ElTo apps (Welcome, Control, Monitor, Themes) with real Qt rendering. ISO11 booted into Plasma in VM20 and opened all four apps, with recorded notes: horizontal overflow in Themes at 1280x800, scrolling in Control and Welcome, a GRUB pf2 warning, and a generic Places icon.
- **24-25 Nov:** The v12 redesign (commit dc44569) after an assessment that v11 was too plain, with added touches (El peeking over the panel, buds on disabled cards). Verified on ISO12 in VM21 with screenshots.
- **25 Nov:** Documented docs/ELTO_WORLDS.md (architecture only, no implementation).
- **25 Nov:** The "Painting" lock screen was proven in a VM (smoke 31): the lock works, a wrong password is rejected, and the right one unlocks. Documented with screenshots.
- **25 Nov:** Diagnosed the black SDDM screen: the greeter was Qt5 while the theme was Qt6 (QtVersion=6 added to the metadata). Fixed and proven in smoke 34, then the greeter screenshot was reviewed, a missing password field was found and fixed (ISO35).
- **25 Nov:** Approved the ecosystem architecture, Phase 0 only. The Phase 0 inspection (PHASE0-INSPECTION.md) is complete and the 0.1-0.6 plan is ready.
- **25 Nov (midday):** The SDDM login screen with the approved painting was proven in a VM (smoke 45611538157 on ISO35): the screen shows the clock, the snail and the password field, a wrong password gives "Login failed", and the right one reaches the Plasma desktop. Limitation: a live ISO in a VM, not an installed system and not real hardware.
- **25 Nov:** A second SDDM theme, "Classic" (design C, a rounded card with a session-switch button), was added next to the painting theme. Proven in a VM (smoke 45624212457 on ISO36): the screen shows, a wrong password is rejected, and the right one logs in. The session-switch button is not yet proven: a text overlap was found and fixed, and the test now adds a dummy session in the VM only, for the trial.
- **25 Nov:** The "Painting Listens" lock screen did not work in the real locker (smoke 45624223190): the system log showed ElToMediaScrap.qml lacked `import QtQuick.Controls`, so the lock fell back to the default look. The fix is in ISO37 (build 45628662269), awaiting proof.
- **25 Nov:** The kernel measurement (bench 5) finished but its numbers are not valid for any decision: most metrics failed (CPU, app launch, storage). No value was adopted. A fix and a re-measurement in randomized order are coming.
- **25 Nov:** Recorded the decision "the user chooses at the start of the installer" (session, themes and desktops, with Plasma as primary and the rest optional) in documentation/DESIGN-installer-choices.md as a design only, with no code. What is approved for implementation remains Phase 0 only.
- **25 Nov:** Added this document (PDF and MD) and its build tool tools/handover to the repository, then the English version.
- **25 Nov:** ISO37 was proven in a VM: the Classic session switch changes the session label, and the "Painting Listens" lock screen now loads without errors, rejects a wrong password and unlocks. Not yet proven: that the media scrap appears while music plays. A private test release of ISO37 was published in the repository (split into two parts).
- **25 Nov:** ISO38 includes the Classic design pass (contrast, keyboard focus, an error line with a symbol and text). Proven in a VM: the screen renders, the error line shows, and the painting login still reaches the desktop. Not yet proven: focus rings and tab order.
- **25 Nov:** Phase 0 started with three packages only: elto-welcome, elto-branding and elto-keyring (public keys only). A lifecycle test in a disposable Arch container passed 36 of 36 checks: two clean builds are byte-identical; pacman accepts signed packages and refuses tampered and unsigned ones; upgrade keeps user settings and a locally edited config; remove and reinstall work. Limits: the test used a throwaway key, no ElTo key and no package repository exist yet, and the ISO does not use these packages yet.

## 5. Current project state

Repository: github.com/mo12st/ElTo-OS, private. Builds run through GitHub Actions (an Arch container, a $0 spending limit). Testing: booting the ISO in a QEMU VM with screenshots reviewed visually before any success is announced. The last version proven by video and screenshots: v12 on ISO12/VM21, with an ISO series up to ISO36/ISO37 for the lock, SDDM and performance tests.

Key files in the repository: README.md (the approved identity), PROJECT-STATUS.md (the technical state), docs/ELTO_WORLDS.md (the worlds architecture), documentation/PHASE0-INSPECTION.md (the Phase 0 inspection), documentation/DESIGN-installer-choices.md (installer choices), and tools/handover/ (the tool that builds this document).

## 6. Open points

- Languages: exactly which languages, who reviews the Egyptian wording, whether the interface mirrors fully for RTL, the language-switch button, and the approved Arabic font.
- Decisions before Phase 0.6: whether a public package repository is opened, and who holds the release signing key.
- An open decision in the architecture document: making Btrfs the default for Guardian.
- Which optional desktops besides Plasma, and in what order, and whether they ship stock first.
- Whether to add a Plasma X11 session to the ISO so the session-switch button has a real second choice.
- The Steam logo: stay as it is or adapt to the theme.
- Kernel measurement: the current measurements are not valid for any decision and need the tool fixed and a re-run. No value is adopted.
- The closing line of the public README ("Want to be part of ElTo's journey?") is added only when the repository is opened to the public.

## 7. How to continue from here

- Read in this order: this document, then PROJECT-STATUS.md, then docs/ELTO_WORLDS.md and PHASE0-INSPECTION.md in the repository.
- The golden rule: never say "done" without visible evidence (a screenshot or a video from a real VM boot), and reports must state what does not work as clearly as what does.
- Every change is built through a GitHub Actions workflow, and its boot is tested in QEMU before delivery.
- Do not start Phase 1 of the ecosystem without a new explicit approval; only Phase 0 is approved now.
- Respect the written decisions: no new kernel changes before the measurement results, no breaking Arch compatibility, and the repository stays private until decided otherwise.
- With every new achievement, update the "Achievements log" in both documents (sources: docs/ELTO-HANDOVER.md and docs/ELTO-HANDOVER.en.md) and regenerate both PDFs with `python3 tools/handover/build_handover_pdf.py` (Arabic) and `python3 tools/handover/build_handover_pdf.py docs/ELTO-HANDOVER.en.md docs/ELTO-HANDOVER.en.pdf` (English), then commit all four files together.
