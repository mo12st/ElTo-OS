# Editable OS source

The 164 original files were decoded from source-parts/ into this directory without changing bytes or executable bits. The original compressed import remains in Git for provenance. At the import commit, run python3 scripts/verify-original-source.py from the repository root to verify every file against that archive. Future intentional changes belong here and are reviewed through normal Git diffs, not by re-encoding source-parts.

The ISO workflow now copies this editable tree. The build5 compatibility fixes now live in editable package/config masters and sync-assets.sh: mkinitcpio-archiso, obsolete kms-hook removal and live-session service/timezone defaults. CI retains its idempotent compatibility checks temporarily; they produce the same result. This import does not change the running desktop. The existing ISO and VM evidence refer to build 5 before this maintenance step; no new runtime success is implied.

Current design references live separately under branding/themes/concept-v5 at the repository root. Older artwork within this preserved original source is build input or provenance, not the approved current mockup set. Installer, recovery, updater, Theme Manager and application styling need the gates in the root MILESTONES.md.

The original-file comparison script verifies the import commit only. Intentional later source changes mean it is expected to report differences on newer commits.
