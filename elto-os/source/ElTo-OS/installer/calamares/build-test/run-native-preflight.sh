#!/usr/bin/env bash
# VM-only read/show phase. No execution phase in this configuration.
set -euxo pipefail
exec > >(tee /tmp/native-preflight-session.log | sudo tee /dev/ttyS0) 2>&1
python /mnt/vm-install/guard.py
sudo pacman-key --init
sudo pacman-key --populate archlinux
sudo pacman -Sy --noconfirm yaml-cpp kpmcore squashfs-tools libpwquality os-prober smartmontools
unsquashfs -ll /run/archiso/bootmnt/elto/x86_64/airootfs.sfs boot etc/mkinitcpio.d usr/lib/modules
sudo tar -C / -xzf /mnt/calamares-vm-installer-UNTESTED.tar.gz
sudo ldconfig
sudo cp -r /mnt/branding/elto /usr/share/calamares/branding/
cp -r /mnt/vm-install /tmp/elto-native-preflight
cp -r /mnt/branding /tmp/elto-native-preflight/branding
# Parse YAML rather than trusting indentation or a text search.
python - <<'CHECK'
import pathlib, yaml
config = yaml.safe_load(pathlib.Path('/tmp/elto-native-preflight/settings.conf').read_text())
assert config['sequence'] == [{'show': ['welcome', 'locale', 'keyboard', 'partition', 'users', 'summary']}]
assert config['prompt-install'] is True
CHECK
status=0
sudo -E env QT_QPA_PLATFORM=xcb timeout --signal=TERM 120 calamares -c /tmp/elto-native-preflight -D6 > /tmp/native-preflight.log 2>&1 || status=$?
cat /tmp/native-preflight.log
test "$status" -eq 124 -o "$status" -eq 0
