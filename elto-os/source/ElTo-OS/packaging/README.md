# ElTo packages (Phase 0)

Three packages only: `elto-welcome`, `elto-branding`, `elto-keyring`.

- Build: `packaging/build.sh OUTDIR` as a normal user (needs `makepkg`). It needs `ELTO_KEYRING_DIR`
  pointing at a directory with `elto.gpg`, `elto-trusted`, `elto-revoked` (PUBLIC keys only).
  The script refuses a directory that holds private key material.
- Test: `packaging/test-lifecycle.sh` runs in a disposable Arch container (workflow
  `packages-lifecycle.yml`). It uses a throwaway key that is not the ElTo key.
- The ElTo master key is held offline by the owner. No private key lives in this repository,
  the ISO or any package. There is no package repository yet.
