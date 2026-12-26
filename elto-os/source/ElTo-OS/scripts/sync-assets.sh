#!/usr/bin/env bash
# Copy master assets (branding/, themes/, wallpapers/, plasma/, configs/)
# into archiso/airootfs. The archiso/ tree is what mkarchiso reads; the
# top-level dirs are the editable masters (spec section 13).
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
A="$ROOT/archiso/airootfs"

install -Dm644 "$ROOT/branding/logo/elto-32.png"  "$A/usr/share/icons/hicolor/32x32/apps/elto.png"
install -Dm644 "$ROOT/branding/logo/elto-48.png"  "$A/usr/share/icons/hicolor/48x48/apps/elto.png"
install -Dm644 "$ROOT/branding/logo/elto-128.png" "$A/usr/share/icons/hicolor/128x128/apps/elto.png"
install -Dm644 "$ROOT/branding/logo/elto-256.png" "$A/usr/share/icons/hicolor/256x256/apps/elto.png"
install -Dm644 "$ROOT/branding/mascot/elto-snail-512.png" "$A/usr/share/pixmaps/elto-snail.png"

install -Dm644 "$ROOT/wallpapers/elto-dark-1920x1080.png"  "$A/usr/share/wallpapers/ElToDark/contents/images/1920x1080.png"
install -Dm644 "$ROOT/wallpapers/elto-light-1920x1080.png" "$A/usr/share/wallpapers/ElToLight/contents/images/1920x1080.png"

install -Dm644 "$ROOT/plasma/color-schemes/ElToDark.colors"  "$A/usr/share/color-schemes/ElToDark.colors"
install -Dm644 "$ROOT/plasma/color-schemes/ElToLight.colors" "$A/usr/share/color-schemes/ElToLight.colors"

install -Dm644 "$ROOT/plasma/color-schemes/ElToClassic.colors" "$A/usr/share/color-schemes/ElToClassic.colors"
install -Dm644 "$ROOT/wallpapers/elto-classic-1920x1080.png" "$A/usr/share/wallpapers/ElToClassic/contents/images/1920x1080.png"

mkdir -p "$A/usr/share/plasma/plasmoids/"
cp -r "$ROOT/plasma/plasmoids/." "$A/usr/share/plasma/plasmoids/"

mkdir -p "$A/usr/share/plasma/look-and-feel/"
rm -rf "$A/usr/share/plasma/look-and-feel/org.elto.desktop"
cp -r "$ROOT/plasma/look-and-feel/org.elto.desktop" "$A/usr/share/plasma/look-and-feel/"

mkdir -p "$A/usr/share/plasma/desktoptheme/"
rm -rf "$A/usr/share/plasma/desktoptheme/org.elto.classic"
cp -r "$ROOT/plasma/desktoptheme/org.elto.classic" "$A/usr/share/plasma/desktoptheme/"

mkdir -p "$A/usr/share/icons/ElToClassic"
rm -rf "$A/usr/share/icons/ElToClassic"
cp -r "$ROOT/plasma/icons/ElToClassic" "$A/usr/share/icons/"

# Calm world: icon theme, color scheme, plasma theme, wallpapers.
mkdir -p "$A/usr/share/icons/ElToCalm"
rm -rf "$A/usr/share/icons/ElToCalm"
cp -r "$ROOT/plasma/icons/ElToCalm" "$A/usr/share/icons/"

install -Dm644 "$ROOT/plasma/color-schemes/ElToCalm.colors" "$A/usr/share/color-schemes/ElToCalm.colors"

mkdir -p "$A/usr/share/plasma/desktoptheme/"
rm -rf "$A/usr/share/plasma/desktoptheme/org.elto.calm"
cp -r "$ROOT/plasma/desktoptheme/org.elto.calm" "$A/usr/share/plasma/desktoptheme/"

install -Dm644 "$ROOT/wallpapers/elto-calm-1920x1080.png" "$A/usr/share/wallpapers/ElToCalm/contents/images/1920x1080.png"
install -Dm644 "$ROOT/wallpapers/elto-calm-dusk-1920x1080.png" "$A/usr/share/wallpapers/ElToCalmDusk/contents/images/1920x1080.png"
# His watercolor plate ("The Unfinished Painting"), lock-screen wallpaper package.
install -Dm644 "$ROOT/wallpapers/elto-painting-1920x1080.png" "$A/usr/share/wallpapers/ElToPainting/contents/images/1920x1080.png"

# Custom painting lock screen (patched LockScreenUi/MainBlock, stock PAM plumbing
# kept). Staged under /usr/lib/elto and applied over the shell package's
# lockscreen QML by the pacman hook below after plasma-workspace installs or
# upgrades (archiso >= v92 no longer runs customize_airootfs.sh).
install -Dm644 "$ROOT/lockscreen/LockScreenUi.qml" "$A/usr/lib/elto/lockscreen/LockScreenUi.qml"
install -Dm644 "$ROOT/lockscreen/MainBlock.qml" "$A/usr/lib/elto/lockscreen/MainBlock.qml"
install -Dm644 "$ROOT/lockscreen/assets/scrap.png" "$A/usr/lib/elto/lockscreen/assets/scrap.png"
for f in "$ROOT"/lockscreen/assets/paint/*.png; do
  install -Dm644 "$f" "$A/usr/lib/elto/lockscreen/assets/paint/$(basename "$f")"
done

install -Dm755 "$ROOT/lockscreen/apply-lockscreen.sh" "$A/usr/local/lib/elto/apply-lockscreen"
install -Dm644 "$ROOT/lockscreen/99-elto-lockscreen.hook" "$A/usr/share/libalpm/hooks/99-elto-lockscreen.hook"

# Lock screen variants ("painting" is installed by default by the pacman
# hook; "listens" adds the MPRIS media scrap + reeds). elto-lock-theme switches.
install -Dm644 "$ROOT/lockscreen/variants/painting/LockScreenUi.qml" "$A/usr/lib/elto/lockscreen-variants/painting/LockScreenUi.qml"
install -Dm644 "$ROOT/lockscreen/variants/listens/LockScreenUi.qml" "$A/usr/lib/elto/lockscreen-variants/listens/LockScreenUi.qml"
install -Dm644 "$ROOT/lockscreen/variants/listens/ElToMediaScrap.qml" "$A/usr/lib/elto/lockscreen-variants/listens/ElToMediaScrap.qml"
install -Dm755 "$ROOT/lockscreen/elto-lock-theme.sh" "$A/usr/local/bin/elto-lock-theme"

# Calm UI fonts (Nunito = UI type, Cairo = Arabic fallback; both OFL 1.1).
for f in "$ROOT"/fonts/nunito/Nunito-*.ttf; do
  install -Dm644 "$f" "$A/usr/share/fonts/nunito/$(basename "$f")"
done
for f in "$ROOT"/fonts/cairo/Cairo-*.ttf; do
  install -Dm644 "$f" "$A/usr/share/fonts/cairo/$(basename "$f")"
done
install -Dm644 "$ROOT/fonts/nunito/OFL.txt" "$A/usr/share/licenses/elto-fonts/OFL-nunito.txt"
install -Dm644 "$ROOT/fonts/cairo/OFL.txt" "$A/usr/share/licenses/elto-fonts/OFL-cairo.txt"

# ElTo sound theme (original synthesized .oga set; wav intermediates are not shipped).
mkdir -p "$A/usr/share/sounds/elto"
rm -rf "$A/usr/share/sounds/elto"
mkdir -p "$A/usr/share/sounds/elto/stereo"
install -Dm644 "$ROOT/sounds/index.theme" "$A/usr/share/sounds/elto/index.theme"
for f in "$ROOT"/sounds/stereo/*.oga; do
  install -Dm644 "$f" "$A/usr/share/sounds/elto/stereo/$(basename "$f")"
done

install -Dm644 "$ROOT/themes/konsole/ElToDark.colorscheme" "$A/usr/share/konsole/ElToDark.colorscheme"
install -Dm644 "$ROOT/themes/konsole/ElTo.profile"         "$A/usr/share/konsole/ElTo.profile"

install -Dm644 "$ROOT/themes/grub-elto/background.png" "$ROOT/archiso/grub/elto/background.png"
install -Dm644 "$ROOT/themes/grub-elto/theme.txt"      "$ROOT/archiso/grub/elto/theme.txt"

install -Dm644 "$ROOT/themes/plymouth-elto/elto.plymouth" "$A/usr/share/plymouth/themes/elto/elto.plymouth"
install -Dm644 "$ROOT/themes/plymouth-elto/elto.script"   "$A/usr/share/plymouth/themes/elto/elto.script"
install -Dm644 "$ROOT/themes/plymouth-elto/elto.png"      "$A/usr/share/plymouth/themes/elto/elto.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-1.png"    "$A/usr/share/plymouth/themes/elto/elto-1.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-2.png"    "$A/usr/share/plymouth/themes/elto/elto-2.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-3.png"    "$A/usr/share/plymouth/themes/elto/elto-3.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-4.png"    "$A/usr/share/plymouth/themes/elto/elto-4.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-5.png"    "$A/usr/share/plymouth/themes/elto/elto-5.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-6.png"    "$A/usr/share/plymouth/themes/elto/elto-6.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-7.png"    "$A/usr/share/plymouth/themes/elto/elto-7.png"
install -Dm644 "$ROOT/themes/plymouth-elto/elto-8.png"    "$A/usr/share/plymouth/themes/elto/elto-8.png"

mkdir -p "$A/usr/share/sddm/themes/elto"
cp -r "$ROOT/themes/sddm-elto/." "$A/usr/share/sddm/themes/elto/"
mkdir -p "$A/usr/share/sddm/themes/elto-classic"
cp -r "$ROOT/themes/sddm-elto-classic/." "$A/usr/share/sddm/themes/elto-classic/"

install -Dm644 "$ROOT/branding/fastfetch/elto-ascii.txt"  "$A/usr/share/elto/fastfetch/ascii.txt"
install -Dm644 "$ROOT/branding/fastfetch/config.jsonc"    "$A/etc/xdg/fastfetch/config.jsonc"

install -Dm644 "$ROOT/configs/kdeglobals"   "$A/etc/xdg/kdeglobals"
install -Dm644 "$ROOT/configs/kscreenlockerrc" "$A/etc/xdg/kscreenlockerrc"
install -Dm644 "$ROOT/configs/kwinrc"       "$A/etc/xdg/kwinrc"
install -Dm644 "$ROOT/configs/plasmarc"     "$A/etc/xdg/plasmarc"
install -Dm644 "$ROOT/configs/kxkbrc"       "$A/etc/xdg/kxkbrc"
install -Dm644 "$ROOT/configs/kcminputrc"   "$A/etc/xdg/kcminputrc"
install -Dm644 "$ROOT/configs/konsolerc"    "$A/etc/xdg/konsolerc"
install -Dm644 "$ROOT/configs/sddm-elto.conf"        "$A/etc/sddm.conf.d/10-elto-theme.conf"
install -Dm644 "$ROOT/configs/sddm-autologin.conf"   "$A/etc/sddm.conf.d/20-elto-live-autologin.conf"
install -Dm644 "$ROOT/configs/nm-elto.conf"          "$A/etc/NetworkManager/conf.d/10-elto.conf"
install -Dm644 "$ROOT/configs/plymouthd.conf"        "$A/etc/plymouth/plymouthd.conf"
install -Dm644 "$ROOT/configs/mkinitcpio-archiso.conf" "$A/etc/mkinitcpio.conf.d/archiso.conf"
install -Dm644 "$ROOT/configs/elto-liveuser.service" "$A/etc/systemd/system/elto-liveuser.service"
install -Dm644 "$ROOT/configs/elto-live-setup"       "$A/usr/local/bin/elto-live-setup"
install -Dm644 "$ROOT/configs/90-elto-zram.conf"     "$A/usr/share/elto/tuning/90-elto-zram.conf"
install -Dm644 "$ROOT/configs/zram-generator.conf"   "$A/usr/share/elto/tuning/zram-generator.conf"

# ElTo kernel profile (14327147), active layer on the stock Arch kernel:
# zram swap, paired sysctl, I/O scheduler rules, baseline tool.
# oomd stays OFF until Phase 4 review shows which kill policies the
# distro defaults would arm (his rule, 14341875).
install -Dm644 "$ROOT/configs/zram-generator.conf"   "$A/etc/systemd/zram-generator.conf"
install -Dm644 "$ROOT/configs/90-elto-memory.conf"   "$A/etc/sysctl.d/90-elto-memory.conf"
install -Dm644 "$ROOT/configs/60-elto-iosched.rules" "$A/etc/udev/rules.d/60-elto-iosched.rules"
install -Dm755 "$ROOT/elto-cli/elto-bench.sh"        "$A/usr/local/bin/elto-bench"
install -Dm755 "$ROOT/elto-cli/elto-bench-suite.sh"  "$A/usr/local/bin/elto-bench-suite"
install -Dm644 "$ROOT/configs/elto-polkit.desktop"   "$A/etc/xdg/autostart/elto-polkit.desktop"
install -Dm644 "$ROOT/configs/elto-welcome-live.desktop" "$A/etc/xdg/autostart/elto-welcome-live.desktop"

for app in elto-welcome elto-updater elto-control-center elto-theme-manager elto-monitor; do
  install -Dm755 "$ROOT/$app/src/${app//-/_}.py" "$A/usr/lib/elto/$app/${app//-/_}.py"
done
install -Dm644 "$ROOT/elto-welcome/org.elto.Welcome.desktop"           "$A/usr/share/applications/org.elto.Welcome.desktop"
install -Dm644 "$ROOT/elto-updater/org.elto.Updater.desktop"           "$A/usr/share/applications/org.elto.Updater.desktop"
install -Dm644 "$ROOT/elto-control-center/org.elto.ControlCenter.desktop" "$A/usr/share/applications/org.elto.ControlCenter.desktop"

install -Dm644 "$ROOT/elto-theme-manager/org.elto.ThemeManager.desktop" "$A/usr/share/applications/org.elto.ThemeManager.desktop"

install -Dm644 "$ROOT/elto-monitor/org.elto.Monitor.desktop" "$A/usr/share/applications/org.elto.Monitor.desktop"

install -Dm755 "$ROOT/elto-cli/elto.py" "$A/usr/local/bin/elto"

# Install approved cursor packs as selectable assets; never select them for users.
for cursor_theme in "$ROOT"/themes/cursors/ElTo-*; do
  mkdir -p "$A/usr/share/icons/$(basename "$cursor_theme")"
  cp -a "$cursor_theme/." "$A/usr/share/icons/$(basename "$cursor_theme")/"
done

# Live-only service defaults, previously applied only by CI (build5).
# These links are inside the ISO profile, never the build host's /etc.
live="$A/etc"
mkdir -p "$live/systemd/system/multi-user.target.wants"
ln -sfn /usr/lib/systemd/system/graphical.target "$live/systemd/system/default.target"
ln -sfn /usr/lib/systemd/system/sddm.service "$live/systemd/system/display-manager.service"
ln -sfn /etc/systemd/system/elto-liveuser.service "$live/systemd/system/multi-user.target.wants/elto-liveuser.service"
ln -sfn /usr/lib/systemd/system/NetworkManager.service "$live/systemd/system/multi-user.target.wants/NetworkManager.service"
ln -sfn /dev/null "$live/systemd/system/systemd-firstboot.service"
ln -sfn /usr/share/zoneinfo/UTC "$live/localtime"

echo 'Assets synced into archiso/airootfs.'

# Additive approved tagline wallpapers. Keep the unbranded default unchanged.
for variant in "$ROOT"/wallpapers/tagline-v9/*; do
  name=$(basename "$variant")
  target="$A/usr/share/wallpapers/ElToTagline-$name"
  install -Dm644 "$variant/1920x1080.jpg" "$target/contents/images/1920x1080.jpg"
  install -Dm644 "$variant/metadata.json" "$target/metadata.json"
done
install -Dm644 "$ROOT/branding/tagline-v9/branding.json" "$A/usr/share/elto/branding/tagline-v9.json"

# Welcome journal artwork and fonts, separate from installer branding.
mkdir -p "$A/usr/share/elto/welcome"
cp -r "$ROOT/elto-welcome/assets/." "$A/usr/share/elto/welcome/"

# Safe local installer journey preview only. Does not launch Calamares or write disks.
preview="$A/usr/share/elto/installer-preview"
mkdir -p "$preview"
cp "$ROOT/installer/questionnaire/"*.py "$ROOT/installer/questionnaire/"*.json "$preview/"
cp -r "$ROOT/installer/questionnaire/assets" "$preview/"
find "$preview" -name __pycache__ -type d -prune -exec rm -rf {} +
install -Dm644 "$ROOT/installer/questionnaire/org.elto.InstallerPreview.desktop" "$A/usr/share/applications/org.elto.InstallerPreview.desktop"

for pack in classic-v2 classic-dark-v1; do
  master="$ROOT/installer/questionnaire/packs/$pack"
  mkdir -p "$preview/packs/$pack"
  cp "$master/tokens.json" "$preview/packs/$pack/"
  cp -r "$master/assets" "$preview/packs/$pack/"
done
