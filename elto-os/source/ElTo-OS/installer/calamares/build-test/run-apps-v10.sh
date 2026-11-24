#!/usr/bin/env bash
# Disposable live VM only. No target disk or settings changes.
# Also exercises the Classic shell: closes the autostarted Welcome window,
# opens a floating file-manager window and the application launcher so the
# fixed-time workflow captures land on floating panels + wallpaper.
set -euxo pipefail
exec > >(tee /tmp/elto-apps-v10.log | sudo tee /dev/ttyS0) 2>&1
grep -q archisobasedir=elto /proc/cmdline
test -z "$(lsblk -dn -o TYPE | grep '^disk$' || true)"
# Shell evidence stage (workflow screendump lands ~15s after this script starts).
pkill -f elto_welcome.py || true
sleep 7
setsid dolphin >/dev/null 2>&1 &
sleep 7
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu || true
sleep 8
# The first app window opening below closes the launcher menu (focus change).
python /usr/lib/elto/elto-control-center/elto_control_center.py --smoke-test
python /usr/lib/elto/elto-monitor/elto_monitor.py --smoke-test
python /usr/lib/elto/elto-theme-manager/elto_theme_manager.py --smoke-test
for app in elto-welcome elto-control-center elto-monitor elto-theme-manager; do
  file=${app//-/_}
  echo "APP_SHOW_BEGIN $app"
  python "/usr/lib/elto/$app/$file.py" &
  pid=$!
  sleep 29
  kill "$pid" || true
  wait "$pid" || true
  echo "APP_SHOW_END $app"
done
echo 'APP_V10_CAPTURE_DONE. Read-only smoke only, no tools launched or palettes applied.'
