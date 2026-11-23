# ElTo OS

Personal Arch Linux + KDE Plasma prototype. Private development repository.

## Source layout

The complete 0.1 source drop is preserved in `source-parts/part0.b64` through
`part4.b64`. These are one compressed, content-addressed archive, split for
reliable import. The workflow restores all 164 file entries under
`source/ElTo-OS/` and verifies each unique file's SHA256 before building.
The source archive includes its original documentation and license notices.

This storage layout is temporary. A future ordinary Git checkout can expand
the source into directly editable files without changing its contents.

## Build

Open Actions, choose **Build ElTo OS ISO**, then **Run workflow** on `main`.
The workflow uses an isolated, privileged Arch Linux container on a standard
Ubuntu runner. It runs 37 source tests, checks package names against current
Arch repository metadata, and runs `mkarchiso` through `scripts/build.sh`.

A successful run uploads an `elto-os-iso-*` artifact with the ISO, SHA256SUMS,
and build-tool package versions. Artifacts expire after 3 days. Build logs
are uploaded separately where available. A running workflow is not proof
that an ISO exists. Inspect the final result and artifact list.

## Safety and status

This is a source prototype, not a stable distribution. No ISO has been
boot-tested in a virtual machine or on hardware. A green build alone does
not validate boot, graphics, networking, installation, or recovery.
Calamares and the ElTo apps are scaffolds. Automatic rollback is not enabled.
Do not install this on a disk containing data you need.

Only manual workflow dispatch is enabled. No billing settings are changed
by the workflow. Keep GitHub's Actions spending budget at zero if you do
not want paid usage.
