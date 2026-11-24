#!/usr/bin/env bash
# Run ONLY in a disposable Arch build container. No target disks or host mounts.
set -euo pipefail
work=${1:?Pass a new empty disposable work directory}
mkdir -p "$work"
test -z "$(ls -A "$work")"
cd "$work"
curl --fail --location --output calamares.tar.gz https://codeberg.org/Calamares/calamares/releases/download/v3.4.3/calamares-3.4.3.tar.gz
printf '%s\n' '144cbbf6bdcebfb21685950db4f0777218519df095f62f4aa392f28348110d18  calamares.tar.gz' | sha256sum -c -
tar -xzf calamares.tar.gz
src="$work/calamares-3.4.3"
# Only visual modules. All disk/user/package modules excluded from this build.
skip=$(find "$src/src/modules" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | grep -Ev '^(welcome|summary)$' | paste -sd ';')
cmake -S "$src" -B "$work/build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr \
  -DWITH_QT6=ON -DWITH_QML=OFF -DWITH_PYTHON=OFF \
  -DBUILD_TESTING=OFF -DBUILD_CRASH_REPORTING=OFF \
  -DINSTALL_CONFIG=ON -DINSTALL_POLKIT=OFF -DSKIP_MODULES="$skip"
cmake --build "$work/build" --parallel 2
DESTDIR="$work/stage" cmake --install "$work/build"
tar -C "$work/stage" -czf "$work/calamares-visual-only.tar.gz" .
sha256sum "$work/calamares-visual-only.tar.gz"
