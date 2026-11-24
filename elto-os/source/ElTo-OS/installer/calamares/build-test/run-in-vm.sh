#!/usr/bin/env bash
# ONLY disposable live VM. /mnt is the extra read-only test CD.
set -euxo pipefail
grep -q archisobasedir /proc/cmdline
# Verify that no target hard disk was attached at all.
test -z "$(lsblk -dn -o TYPE | grep '^disk$' || true)"
# Exercise current ISO applications before injecting any native test dependency.
# This changes no settings: navigation/read-only counters only, no child tool clicks.
python /usr/lib/elto/elto-control-center/elto_control_center.py > /tmp/control.log 2>&1 &
app_pid=$!
sleep 40
kill "$app_pid" || true
python /usr/lib/elto/elto-monitor/elto_monitor.py > /tmp/monitor.log 2>&1 &
app_pid=$!
sleep 40
kill "$app_pid" || true
cat /tmp/control.log /tmp/monitor.log | sudo tee /dev/ttyS0
sudo pacman-key --init
sudo pacman-key --populate archlinux
sudo pacman -Sy --noconfirm yaml-cpp
sudo tar -C / -xzf /mnt/calamares-visual-only.tar.gz
sudo ldconfig
sudo cp -r /mnt/branding/elto /mnt/branding/elto-dark /usr/share/calamares/branding/
cp -r /mnt/test-preview /tmp/elto-cala-light
cp -r /mnt/test-preview /tmp/elto-cala-dark
cp -r /mnt/branding /tmp/elto-cala-light/
cp -r /mnt/branding /tmp/elto-cala-dark/
sed -i 's/branding: elto$/branding: elto-dark/' /tmp/elto-cala-dark/settings.conf
# Disable the existing ISO7 color tint for this live session only.
kwriteconfig6 --file kwinrc --group NightColor --key Active false
qdbus6 org.kde.KWin /KWin reconfigure || true
calamares -c /tmp/elto-cala-light -D6 > /tmp/cala-light.log 2>&1 &
pid=$!
sleep 60
kill "$pid" || true
cat /tmp/cala-light.log | sudo tee /dev/ttyS0
calamares -c /tmp/elto-cala-dark -D6 > /tmp/cala-dark.log 2>&1 &
pid=$!
sleep 60
kill "$pid" || true
cat /tmp/cala-dark.log | sudo tee /dev/ttyS0
