#!/usr/bin/env bash
# VM-only, read/show phase. No execution phase in this configuration.
set -euxo pipefail
python /mnt/vm-install/guard.py
sudo pacman-key --init
sudo pacman-key --populate archlinux
sudo pacman -Sy --noconfirm yaml-cpp kpmcore
sudo tar -C / -xzf /mnt/calamares-vm-installer-UNTESTED.tar.gz
sudo ldconfig
cp -r /mnt/vm-install /tmp/elto-native-preflight
cp -r /mnt/branding /tmp/elto-native-preflight/branding
# Fail closed if an execution phase has accidentally been introduced.
python - <<'CHECK'
import pathlib
s=pathlib.Path('/tmp/elto-native-preflight/settings.conf').read_text()
assert '  - exec:' not in s
CHECK
sudo -E calamares -c /tmp/elto-native-preflight -D6 > /tmp/native-preflight.log 2>&1 &
pid=$!
sleep 120
kill "$pid" || true
cat /tmp/native-preflight.log | sudo tee /dev/ttyS0
