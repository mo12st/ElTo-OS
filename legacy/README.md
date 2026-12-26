# legacy/

Archived work. Nothing here is built, installed or released, and nothing here should be
treated as the current state of ElTo.

## elto-session-spike/

The early ElTo desktop session spike, imported from `mo12st/ElTo-Session` with its history.

It was the first attempt at an independent session: its own session entry, its own
Quickshell shell, KWin underneath, no Plasma Shell. It answered the questions that had to be
answered first, that Quickshell starts, draws, lists windows and locks under KWin on a
virtual screen in CI, and it holds the first versions of the pieces that later became real
work: the Aurorae `ElToClassic` decoration, the generated palette, the panel widgets and the
`elto-windowlist` helper.

The session in the root of this repository supersedes it. Every file here except one
(`.github/workflows/ai-assist.yml`, which only ever existed in the spike) has a counterpart
in the current session, so nothing here is a newer version of anything at the root. It is
kept for the record: the commits, the CI rig and the reasoning are still readable in
`git log -- legacy/elto-session-spike/`.

Do not port fixes from here to the root without checking whether the root already has them.
