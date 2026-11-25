#!/usr/bin/env bash
# Build the three Phase 0 packages from the working tree.
# Usage: packaging/build.sh OUTDIR   (run as a non-root user, needs makepkg)
# Env:   ELTO_KEYRING_DIR  dir with elto.gpg, elto-trusted, elto-revoked (public keys only)
#        ELTO_PKGREL       package release number (default 1)
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
OUT=$(realpath -m "${1:?usage: build.sh OUTDIR}")
KR=${ELTO_KEYRING_DIR:-$ROOT/packaging/elto-keyring/keyring}
for f in elto.gpg elto-trusted elto-revoked; do
  [[ -f "$KR/$f" ]] || { echo "missing $KR/$f: the keyring needs the owner's PUBLIC key export" >&2; exit 1; }
done
if grep -rIl 'PRIVATE KEY' "$KR" >/dev/null 2>&1; then echo 'refusing: private key material in keyring dir' >&2; exit 1; fi

STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/elto-src/keyring"
cp "$ROOT/LICENSE" "$STAGE/elto-src/"
cp -r "$ROOT/elto-welcome" "$ROOT/branding" "$STAGE/elto-src/"
find "$STAGE" -name __pycache__ -type d -prune -exec rm -rf {} +
cp "$KR/elto.gpg" "$KR/elto-trusted" "$KR/elto-revoked" "$STAGE/elto-src/keyring/"

export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-1767225600}
mkdir -p "$OUT"
tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner \
    -C "$STAGE" -cf - elto-src | gzip -n > "$OUT/elto-src.tar.gz"
export ELTO_SRC_SHA256=$(sha256sum "$OUT/elto-src.tar.gz" | cut -d' ' -f1)

for pkg in elto-keyring elto-branding elto-welcome; do
  W="$OUT/work/$pkg"; rm -rf "$W"; mkdir -p "$W"
  cp "$ROOT/packaging/$pkg/"* "$W/"
  cp "$OUT/elto-src.tar.gz" "$W/"
  (cd "$W" && makepkg --force --nodeps --clean --cleanbuild \
      PKGDEST="$OUT/pkgs" BUILDDIR="$OUT/build")
done
ls -l "$OUT/pkgs"
