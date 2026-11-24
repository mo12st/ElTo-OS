# Native Calamares visual-test config

Prepared, not yet executed. This two-page config deliberately has no partition
module, execution phase, package backend, users module or bootloader jobs.
It can test actual native light/dark branding, not installation, questionnaire
integration or disk safety. It must be run in a disposable VM, not on a user's
computer. Build the pinned upstream release first. Copy one approved branding
directory into Calamares' installed branding location and use `-c` with this
config directory. For dark, change only `branding` to `elto-dark` in a temporary
copy. Never run the incomplete production skeleton to get a prettier screenshot.

Upstream3.4.3 source tarball was locally checked against the release SHA256 and
its detached signature. GPG reported a good cryptographic signature under
subkey6D0837841C068A233F24127B14B6CC381BC256D6. The keyring is not certified by
a local trust network; fingerprint was compared with the release page and the
author's HTTPS site. This verifies provenance/integrity checks, not code safety.

Sources checked2026-11-24:
- https://codeberg.org/Calamares/calamares/releases/
- https://codeberg.org/Calamares/calamares/releases/download/v3.4.3/calamares-3.4.3.tar.gz
- https://codeberg.org/Calamares/calamares/releases/download/v3.4.3/calamares-3.4.3.tar.gz.asc
- https://euroquis.nl/about/
- https://euroquis.nl/doc/pubkey.asc
- https://calamares.euroquis.nl/docs/test-guide/
