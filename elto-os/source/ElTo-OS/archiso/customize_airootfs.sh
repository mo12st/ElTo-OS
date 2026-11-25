#!/usr/bin/env bash
# ElTo post-install customization. archiso runs this inside the chroot AFTER
# all packages are installed and the airootfs overlay is copied, so changes
# here land on top of whatever pacman shipped.

set -euo pipefail

# Custom lock screen: replace the shell package's lockscreen UI with the ElTo
# "P / Aurora rail" design. Only the QML visual layer is replaced; the stock
# PAM authentication plumbing (kscreenlocker greeter, NoPasswordUnlock page,
# PasswordSync, OSD, config) stays. The stock file is kept as .elto-stock.
LOCK=/usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen
STAGE=/usr/lib/elto/lockscreen

if [[ ! -d "$LOCK" ]]; then
    echo 'customize_airootfs: shell lockscreen dir missing; plasma-desktop not installed?' >&2
    exit 1
fi

cp -n "$LOCK/LockScreenUi.qml" "$LOCK/LockScreenUi.qml.elto-stock"
install -Dm644 "$STAGE/LockScreenUi.qml" "$LOCK/LockScreenUi.qml"
install -Dm644 "$STAGE/assets/elto-lock-aurora.png" "$LOCK/assets/elto-lock-aurora.png"
install -Dm644 "$STAGE/assets/elto-lock-snail.png" "$LOCK/assets/elto-lock-snail.png"
