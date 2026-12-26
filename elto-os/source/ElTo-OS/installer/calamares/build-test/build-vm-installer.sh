#!/usr/bin/env bash
# Build-only, disposable Arch container. Does NOT launch or install anything.
# Caller must install reviewed dependencies: those from visual-only build plus
# python kpmcore kconfig ki18n kwidgetsaddons cryptsetup.
set -euo pipefail
work=${1:?Pass a new empty disposable work directory}
mkdir -p "$work"
test -z "$(ls -A "$work")"
cd "$work"
curl --fail --location --output calamares.tar.gz https://codeberg.org/Calamares/calamares/releases/download/v3.4.3/calamares-3.4.3.tar.gz
printf '%s\n' '144cbbf6bdcebfb21685950db4f0777218519df095f62f4aa392f28348110d18  calamares.tar.gz' | sha256sum -c -
tar -xzf calamares.tar.gz
src="$work/calamares-3.4.3"
# Explicit module allowlist. No package managers, online uploads or arbitrary
# external scripts. shellprocess is reserved for target cleanup, not wired yet.
keep='^(welcome|locale|keyboard|partition|users|summary|finished|mount|unpackfs|fstab|localecfg|networkcfg|hwclock|bootloader|umount|initcpiocfg|initcpio|machineid|removeuser|shellprocess|services-systemd|displaymanager)$'
skip=$(find "$src/src/modules" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | grep -Ev "$keep" | paste -sd ';')
cmake -S "$src" -B "$work/build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr \
  -DWITH_QT6=ON -DWITH_QML=OFF -DWITH_PYTHON=ON \
  -DBUILD_TESTING=OFF -DBUILD_CRASH_REPORTING=OFF \
  -DINSTALL_CONFIG=ON -DINSTALL_POLKIT=OFF -DSKIP_MODULES="$skip" \
  -DDEBUG_PARTITION_UNSAFE=OFF -DDEBUG_PARTITION_SKIP=OFF
cmake --build "$work/build" --parallel 2
DESTDIR="$work/stage" cmake --install "$work/build"
# Missing KPMCore or Python support must fail the artifact, not silently shrink it.
for module in partition mount unpackfs bootloader users initcpio; do
  test -d "$work/stage/usr/lib/calamares/modules/$module"
done
tar -C "$work/stage" -czf "$work/calamares-vm-installer-UNTESTED.tar.gz" .
sha256sum "$work/calamares-vm-installer-UNTESTED.tar.gz"
