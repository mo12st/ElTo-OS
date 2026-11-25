#!/usr/bin/env python3
"""Small unit tests over the ElTo source tree. No Arch host needed."""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = []
passed = 0


def check(name, cond):
    global passed
    if cond:
        passed += 1
    else:
        failures.append(name)


def read(rel):
    return open(os.path.join(ROOT, rel)).read()


# T1: make-packages output is deduped and sorted
gen = subprocess.run(["bash", "-c",
                      f"cat '{ROOT}'/packages/*.list | sed 's/[[:space:]]*#.*$//' | grep -v '^[[:space:]]*$' | sort -u"],
                     capture_output=True, text=True).stdout.split()
check("packages deduped", len(gen) == len(set(gen)))
check("packages sorted", gen == sorted(gen))

# T2: color schemes have all KDE groups
for scheme in ("ElToDark", "ElToLight", "ElToClassic", "ElToCalm"):
    content = read(f"plasma/color-schemes/{scheme}.colors")
    groups = {"Colors:Button", "Colors:Selection", "Colors:Tooltip",
              "Colors:View", "Colors:Window", "Colors:Complementary", "WM", "General"}
    check(f"{scheme} groups", all(f"[{g}]" in content for g in groups))
    check(f"{scheme} name", f"ColorScheme={scheme}" in content)

# T3: LnF metadata id matches directory name
check("LnF id", '"Id": "org.elto.desktop"' in read("plasma/look-and-feel/org.elto.desktop/metadata.json"))

# T4: LnF defaults reference shipped assets
defaults = read("plasma/look-and-feel/org.elto.desktop/contents/defaults")
check("LnF colorscheme", "ColorScheme=ElToCalm" in defaults)
check("LnF wallpapers", "ElToCalm" in defaults and "ElToCalmDusk" in defaults)

# T5: layout.js uses real plasmoid ids we ship
layout = read("plasma/look-and-feel/org.elto.desktop/contents/layouts/org.kde.plasma.desktop-layout.js")
for widget in ("org.elto.launcher", "org.kde.plasma.icontasks",
               "org.kde.plasma.systemtray", "org.kde.plasma.digitalclock"):
    check(f"layout widget {widget}", widget in layout)

# T6: SDDM theme files consistent
sddm_meta = read("themes/sddm-elto/metadata.desktop")
check("SDDM MainScript", "Main.qml" in sddm_meta)
check("SDDM background exists", os.path.exists(os.path.join(ROOT, "themes/sddm-elto/Background.png")))

# T7: boot entries point at the same kernel/initrd names
grub = read("archiso/grub/grub.cfg")
efi = read("archiso/efiboot/loader/entries/01-archiso-linux.conf")
for name in ("vmlinuz-linux", "initramfs-linux.img"):
    check(f"boot {name} in grub", name in grub)
    check(f"boot {name} in efiboot", name in efi)

# T8: live autologin matches live user creator
check("autologin user", "User=elto" in read("configs/sddm-autologin.conf"))
check("live user created", "useradd" in read("configs/elto-live-setup")
      and "elto" in read("configs/elto-live-setup"))
check("live unit guarded", "archisobasedir" in read("configs/elto-liveuser.service"))

# T9: wallpaper metadata matches images
for variant, img in (("ElToDark", "elto-dark-1920x1080.png"), ("ElToLight", "elto-light-1920x1080.png")):
    meta = read(f"archiso/airootfs/usr/share/wallpapers/{variant}/metadata.json")
    check(f"{variant} id", f'"Id": "{variant}"' in meta)
    check(f"{variant} image", os.path.exists(os.path.join(ROOT, "wallpapers", img)))

# T10: optional tuning is NOT wired into airootfs sysctl
check("zram opt-in only", not os.path.exists(os.path.join(ROOT, "archiso/airootfs/etc/sysctl.d/90-elto-zram.conf")))
check("zram-generator opt-in only", not os.path.exists(os.path.join(ROOT, "archiso/airootfs/etc/systemd/zram-generator.conf")))

# T11: no X11-only hard dependency: wayland session present, X11 fallback present
pk = read("archiso/packages.x86_64")
check("qt6-wayland present", "qt6-wayland" in pk)
check("plasma-workspace present", "plasma-workspace" in pk)

# T12: snapshot tooling present but no auto-rollback unit shipped
check("snapper present", "snapper" in pk)
check("no boot-success unit yet", not os.path.exists(os.path.join(ROOT, "configs/elto-boot-success.service")))

# T13: icons for the launcher exist at all hicolor sizes
for size in ("32", "48", "128", "256"):
    check(f"icon {size}", os.path.exists(os.path.join(ROOT, f"branding/logo/elto-{size}.png")))

# T14: fastfetch ascii references only defined color slots
ascii_logo = read("branding/fastfetch/elto-ascii.txt")
slots = set(re.findall(r"\$(\d)", ascii_logo))
check("fastfetch slots <=3", slots <= {"1", "2", "3"})

check("Night Color opt-in", "Active=false" in read("configs/kwinrc").split("[NightColor]", 1)[1].split("[", 1)[0])

# Native visual-only config regressions found during actual VM startup.
for appearance in ("elto", "elto-dark"):
    descriptor = read(f"installer/calamares/branding/{appearance}/branding.desc")
    check(f"{appearance} slideshow defined", 'slideshow: [ "el-scene-1.png" ]' in descriptor)
    check(f"{appearance} log upload off", "type: none" in descriptor)
preview_settings = read("installer/calamares/test-preview/settings.conf")
check("native preview has no execution phase", "  - exec:" not in preview_settings)
check("native preview no partition module", "partition" not in preview_settings.split("sequence:", 1)[1])
runner = read("installer/calamares/build-test/run-in-vm.sh")
check("config-relative branding copied", all(f"cp -r /mnt/branding /tmp/elto-cala-{a}/" in runner for a in ("light", "dark")))


# T-lock: custom lock screen (P / Aurora rail) ships and keeps stock plumbing
lock = read("lockscreen/LockScreenUi.qml")
check("lock QML authenticator wiring", "authenticator.respond" in lock and "startAuthenticating" in lock)
check("lock QML NoPasswordUnlock kept", "NoPasswordUnlock.qml" in lock)
check("lock QML references shipped assets", "assets/elto-lock-aurora.png" in lock and "assets/elto-lock-snail.png" in lock)
check("lock QML balanced braces", lock.count("{") == lock.count("}"))
for asset in ("lockscreen/assets/elto-lock-aurora.png", "lockscreen/assets/elto-lock-snail.png"):
    check(f"lock asset {asset}", os.path.exists(os.path.join(ROOT, asset)))
hook = read("archiso/customize_airootfs.sh")
check("customize hook installs lock", "/usr/share/plasma/shells/org.kde.plasma.desktop/contents/lockscreen" in hook and "LockScreenUi.qml" in hook)
check("customize hook keeps stock backup", "elto-stock" in hook)
check("sync stages lockscreen", "/usr/lib/elto/lockscreen" in read("scripts/sync-assets.sh"))

if failures:
    print(f"{passed} passed, {len(failures)} FAILED:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print(f"All {passed} test cases passed.")
