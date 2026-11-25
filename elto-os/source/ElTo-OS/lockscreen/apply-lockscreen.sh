#!/usr/bin/env bash
# Applies ElTo's lock screen ("The Unfinished Painting") over the shell
# package's lockscreen QML. Runs from the pacman hook 99-elto-lockscreen.hook
# after any plasma-workspace install/upgrade, including the ISO build's
# pacstrap, so the patch survives plasma-workspace updates on installed
# systems too. (archiso >= v92 no longer runs customize_airootfs.sh, which is
# why this hook exists.) Idempotent: stock files are preserved once as
# .elto-stock; stock PAM authentication plumbing stays untouched.
set -euo pipefail
LOCK=/usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen
STAGE=/usr/lib/elto/lockscreen
[[ -d "$LOCK" && -d "$STAGE" ]] || exit 0
# Version guard: only patch Plasma series that were tested (TESTED-PLASMA, one "major.minor" per line).
# On an untested series the stock lock screen stays in place (safe). Override: ELTO_FORCE_LOCKSCREEN=1.
if [[ -f "$STAGE/TESTED-PLASMA" && "${ELTO_FORCE_LOCKSCREEN:-0}" != 1 ]]; then
  ver="${ELTO_PLASMA_VERSION:-$(pacman -Q plasma-workspace 2>/dev/null | awk '{print $2}' || true)}"
  series=$(echo "$ver" | sed -E 's/^[0-9]+://; s/^([0-9]+\.[0-9]+).*/\1/')
  if [[ -n "$series" ]] && ! grep -qxF "$series" "$STAGE/TESTED-PLASMA"; then
    echo "elto-lockscreen: Plasma $ver is not a tested series; leaving the stock lock screen. Restore anything applied with: elto-lock-theme stock" >&2
    exit 0
  fi
fi
[[ -f "$LOCK/LockScreenUi.qml.elto-stock" ]] || cp -a "$LOCK/LockScreenUi.qml" "$LOCK/LockScreenUi.qml.elto-stock"
[[ -f "$LOCK/MainBlock.qml.elto-stock" ]] || cp -a "$LOCK/MainBlock.qml" "$LOCK/MainBlock.qml.elto-stock"
install -Dm644 "$STAGE/LockScreenUi.qml" "$LOCK/LockScreenUi.qml"
install -Dm644 "$STAGE/MainBlock.qml" "$LOCK/MainBlock.qml"
install -Dm644 "$STAGE/assets/scrap.png" "$LOCK/assets/scrap.png"
for f in "$STAGE"/assets/paint/*.png; do
  install -Dm644 "$f" "$LOCK/assets/paint/$(basename "$f")"
done
