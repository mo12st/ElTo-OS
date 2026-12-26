#!/usr/bin/env bash
# elto-lock-theme: switch the ElTo lock screen between its variants.
#   elto-lock-theme painting   - The Unfinished Painting (default)
#   elto-lock-theme listens    - The Painting Listens (painting + media scrap + reeds)
#   elto-lock-theme stock      - restore the distribution's stock lock screen
# Needs root (writes to /usr/share/plasma). Stock files were backed up by the
# ISO build as .elto-stock. The greeter falls back to the built-in locker if a
# variant fails to load, so a broken switch can never lock you out.
set -euo pipefail

LOCK=/usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen
VARIANTS=/usr/lib/elto/lockscreen-variants

if [[ $EUID -ne 0 ]]; then
    echo 'elto-lock-theme: run with sudo' >&2
    exit 1
fi

case "${1:-}" in
    painting)
        install -Dm644 "$VARIANTS/painting/LockScreenUi.qml" "$LOCK/LockScreenUi.qml"
        rm -f "$LOCK/ElToMediaScrap.qml"
        ;;
    listens)
        install -Dm644 "$VARIANTS/listens/LockScreenUi.qml" "$LOCK/LockScreenUi.qml"
        install -Dm644 "$VARIANTS/listens/ElToMediaScrap.qml" "$LOCK/ElToMediaScrap.qml"
        ;;
    stock)
        if [[ -f "$LOCK/LockScreenUi.qml.elto-stock" ]]; then
            install -Dm644 "$LOCK/LockScreenUi.qml.elto-stock" "$LOCK/LockScreenUi.qml"
            [[ -f "$LOCK/MainBlock.qml.elto-stock" ]] && install -Dm644 "$LOCK/MainBlock.qml.elto-stock" "$LOCK/MainBlock.qml"
            rm -f "$LOCK/ElToMediaScrap.qml"
        else
            echo 'elto-lock-theme: no stock backup found' >&2
            exit 1
        fi
        ;;
    *)
        echo 'usage: elto-lock-theme painting|listens|stock' >&2
        exit 2
        ;;
esac
echo "elto-lock-theme: lock screen set to '$1' (applies on next lock)"
