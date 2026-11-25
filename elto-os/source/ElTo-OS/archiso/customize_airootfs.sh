#!/usr/bin/env bash
# ElTo post-install customization. archiso runs this inside the chroot AFTER
# all packages are installed and the airootfs overlay is copied, so changes
# here land on top of whatever pacman shipped.

set -euo pipefail

# Custom lock screen "The Unfinished Painting": replace the visual QML layer of
# the shell package's lockscreen UI. Stock PAM authentication plumbing stays
# (kscreenlocker greeter, NoPasswordUnlock page, PasswordSync, OSD, config);
# stock files are kept as .elto-stock. If the custom QML fails to load, the
# greeter falls back to its built-in locker.
LOCK=/usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen
STAGE=/usr/lib/elto/lockscreen

if [[ ! -d "$LOCK" ]]; then
    echo 'customize_airootfs: shell lockscreen dir missing; plasma-desktop not installed?' >&2
    exit 1
fi

cp -n "$LOCK/LockScreenUi.qml" "$LOCK/LockScreenUi.qml.elto-stock"
cp -n "$LOCK/MainBlock.qml" "$LOCK/MainBlock.qml.elto-stock"
install -Dm644 "$STAGE/LockScreenUi.qml" "$LOCK/LockScreenUi.qml"
install -Dm644 "$STAGE/MainBlock.qml" "$LOCK/MainBlock.qml"
install -Dm644 "$STAGE/assets/scrap.png" "$LOCK/assets/scrap.png"
for f in "$STAGE"/assets/paint/*.png; do
    install -Dm644 "$f" "$LOCK/assets/paint/$(basename "$f")"
done
