#!/usr/bin/env bash
# Build the ElTo OS ISO. Requires an x86_64 Arch Linux host with archiso.
# Nothing here runs destructive disk operations: mkarchiso writes an ISO file.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
PLYMOUTH=0
while (( $# )); do
  case "$1" in
    --plymouth) PLYMOUTH=1; shift;;
    *) echo 'Usage: sudo bash scripts/build.sh [--plymouth]' >&2; exit 2;;
  esac
done
if [[ $(uname -m) != x86_64 ]] || ! command -v pacman >/dev/null || ! command -v mkarchiso >/dev/null; then
  echo 'ElTo needs a current x86_64 Arch Linux build host with archiso. No ISO built.' >&2
  exit 1
fi
(( EUID == 0 )) || { echo 'Run with sudo on your Arch build host.' >&2; exit 1; }
bash "$ROOT/scripts/make-packages.sh"
bash "$ROOT/scripts/sync-assets.sh"
python3 "$ROOT/scripts/validate-source.py"
python3 "$ROOT/scripts/check-packages-offline.py" || echo 'WARNING: package check failed or offline; continuing is your choice (Ctrl+C to abort, 10s)' && sleep 10
if (( PLYMOUTH )); then
  cp "$ROOT/configs/mkinitcpio-archiso-plymouth.conf" "$ROOT/archiso/airootfs/etc/mkinitcpio.conf.d/archiso.conf"
else
  cp "$ROOT/configs/mkinitcpio-archiso.conf" "$ROOT/archiso/airootfs/etc/mkinitcpio.conf.d/archiso.conf"
fi
mkdir -p "$ROOT/out"
WORK=$(mktemp -d "$ROOT/work-XXXXXXXX")
printf 'Build work dir: %s\nIf interrupted, inspect findmnt before deleting work directories.\n' "$WORK"
mkarchiso -v -r -w "$WORK/build" -o "$ROOT/out" "$ROOT/archiso"
(cd "$ROOT/out"; sha256sum ./*.iso > SHA256SUMS)
echo 'ISO written to out/. It still needs VM and hardware tests: documentation/TESTING.md.'
