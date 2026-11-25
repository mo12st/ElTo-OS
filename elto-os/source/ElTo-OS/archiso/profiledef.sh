#!/usr/bin/env bash
# ElTo OS x86_64 live/install ISO. Boot templates: Archiso (GPL-3.0).
iso_name="elto"
iso_label="ELTO_$(date -u +%Y%m)"
iso_publisher="ElTo project"
iso_application="ElTo OS Live"
iso_version="0.1.$(date -u +%Y%m%d)"
install_dir="elto"
arch="x86_64"
buildmodes=('iso')
bootmodes=('bios.syslinux' 'uefi.grub')
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'zstd' '-b' '1M')
bootstrap_tarball_compression=('zstd' '-c' '-T0' '--long' '-19')
file_permissions=(
  ["/usr/local/bin/elto-live-setup"]="0:0:755"
  ["/etc/sudoers.d/10-elto-live"]="0:0:440"
  ["/usr/lib/elto/elto-welcome/elto_welcome.py"]="0:0:755"
  ["/usr/lib/elto/elto-updater/elto_updater.py"]="0:0:755"
  ["/usr/lib/elto/elto-control-center/elto_control_center.py"]="0:0:755"
  ["/usr/local/bin/elto-lock-theme"]="0:0:755"
  ["/usr/local/bin/elto-bench"]="0:0:755"
  ["/usr/local/bin/elto-bench-suite"]="0:0:755"
)
