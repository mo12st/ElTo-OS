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

# T6b: both SDDM themes: Qt6 greeter metadata and no Qt5-only context properties
for theme in ("sddm-elto", "sddm-elto-classic"):
    meta = read(f"themes/{theme}/metadata.desktop")
    qml = read(f"themes/{theme}/Main.qml")
    check(f"{theme} declares QtVersion=6", "QtVersion=6" in meta)
    check(f"{theme} has no textConstants", "textConstants" not in qml)
    check(f"{theme} MainScript exists", os.path.exists(os.path.join(ROOT, f"themes/{theme}/Main.qml")))
check("classic theme background", os.path.exists(os.path.join(ROOT, "themes/sddm-elto-classic/Background.png")))
check("classic theme snail logo", os.path.exists(os.path.join(ROOT, "themes/sddm-elto-classic/assets/snail.png")))
check("classic theme has session switch", "SWITCH SESSION" in read("themes/sddm-elto-classic/Main.qml"))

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

# T10: kernel profile policy (14327147): zram IS activated by default (his Phase 2
# explicitly enables it); the old opt-in template stays OUT of sysctl.d, the
# active memory sysctl is the paired 90-elto-memory.conf instead.
check("old zram template stays inactive", not os.path.exists(os.path.join(ROOT, "archiso/airootfs/etc/sysctl.d/90-elto-zram.conf")))
check("zram-generator active by default", os.path.exists(os.path.join(ROOT, "archiso/airootfs/etc/systemd/zram-generator.conf")))
check("memory sysctl active", os.path.exists(os.path.join(ROOT, "archiso/airootfs/etc/sysctl.d/90-elto-memory.conf")))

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


# T-sddm-painting: SDDM sign-in on his watercolor plate (approved 14304840), real auth kept
sddm_main = read("themes/sddm-elto/Main.qml")
check("SDDM painting background", "assets/painting.png" in sddm_main)
check("SDDM paint clock digits", "assets/paint/" in sddm_main and "colon" in sddm_main)
check("SDDM scrap password", "assets/scrap.png" in sddm_main)
check("SDDM real login kept", "sddm.login(" in sddm_main)
check("SDDM painting balanced braces", sddm_main.count("{") == sddm_main.count("}"))
check("SDDM painting asset exists", os.path.exists(os.path.join(ROOT, "themes/sddm-elto/assets/painting.png")))
for i in range(10):
    check(f"SDDM digit d{i} exists", os.path.exists(os.path.join(ROOT, f"themes/sddm-elto/assets/paint/paint-d{i}.png")))
check("SDDM colon digit exists", os.path.exists(os.path.join(ROOT, "themes/sddm-elto/assets/paint/paint-colon.png")))
check("SDDM scrap asset exists", os.path.exists(os.path.join(ROOT, "themes/sddm-elto/assets/scrap.png")))
check("SDDM QML digit paths match asset names", 'assets/paint/paint-"' in sddm_main)

# T-lock-painting: custom lockscreen patches the visual layer only, stock PAM plumbing kept
lock_ui = read("lockscreen/LockScreenUi.qml")
lock_mb = read("lockscreen/MainBlock.qml")
check("lock paint clock digits", "assets/paint/" in lock_ui and "colon" in lock_ui)
check("lock signature", "Not lost. Just exploring." in lock_ui)
check("lock auth kept: respond", "authenticator.respond(password)" in lock_ui)
check("lock auth kept: connections", "target: authenticator" in lock_ui)
check("lock wallpaper fader kept", "WallpaperFader" in lock_ui)
check("lock footer battery kept", "Battery {}" in lock_ui)
check("lock scrap field", "assets/scrap.png" in lock_mb and "BorderImage" in lock_mb)
check("lock passwordResult kept", "signal passwordResult(string password)" in lock_mb)
check("lock UI balanced braces", lock_ui.count("{") == lock_ui.count("}"))
check("lock MainBlock balanced braces", lock_mb.count("{") == lock_mb.count("}"))
check("lock scrap asset exists", os.path.exists(os.path.join(ROOT, "lockscreen/assets/scrap.png")))
for i in range(10):
    check(f"lock digit d{i} exists", os.path.exists(os.path.join(ROOT, f"lockscreen/assets/paint/paint-d{i}.png")))
check("lock colon digit exists", os.path.exists(os.path.join(ROOT, "lockscreen/assets/paint/paint-colon.png")))
check("lock wallpaper package", "ElToPainting" in read("configs/kscreenlockerrc"))
check("painting wallpaper master exists", os.path.exists(os.path.join(ROOT, "wallpapers/elto-painting-1920x1080.png")))
hook = read("lockscreen/99-elto-lockscreen.hook")
check("pacman hook triggers on plasma-desktop/workspace", "Target = plasma-desktop" in hook and "Target = plasma-workspace" in hook and "When = PostTransaction" in hook)
check("hook Exec goes through bash", "Exec = /usr/bin/bash" in hook)
apply = read("lockscreen/apply-lockscreen.sh")
check("apply script installs lock UI", "LockScreenUi.qml" in apply and "MainBlock.qml" in apply)
check("apply script keeps stock copies", ".elto-stock" in apply)
check("lock QML digit paths match asset names", 'assets/paint/paint-"' in lock_ui)

# T-lock-listens: "The Painting Listens" variant (approved 14315778), media + reeds, switchable
lock_li = read("lockscreen/variants/listens/LockScreenUi.qml")
lock_ms = read("lockscreen/variants/listens/ElToMediaScrap.qml")
check("listens has media scrap", "ElToMediaScrap" in lock_li)
check("listens has reeds", "paintReeds" in lock_li)
check("listens auth kept", "authenticator.respond(password)" in lock_li)
check("listens balanced braces", lock_li.count("{") == lock_li.count("}"))
check("media scrap uses MPRIS", "Mpris.MultiplexerModel" in lock_ms)
check("media scrap real transport", "PlayPause()" in lock_ms and "Previous()" in lock_ms and "Next()" in lock_ms)
check("media scrap balanced braces", lock_ms.count("{") == lock_ms.count("}"))
check("daub prev asset", os.path.exists(os.path.join(ROOT, "lockscreen/assets/paint/daub-prev.png")))
check("daub pause asset", os.path.exists(os.path.join(ROOT, "lockscreen/assets/paint/daub-pause.png")))
check("daub play asset", os.path.exists(os.path.join(ROOT, "lockscreen/assets/paint/daub-play.png")))
check("daub next asset", os.path.exists(os.path.join(ROOT, "lockscreen/assets/paint/daub-next.png")))
switcher = read("lockscreen/elto-lock-theme.sh")
check("switcher has both variants", "painting)" in switcher and "listens)" in switcher)
check("switcher can restore stock", ".elto-stock" in switcher)

# T-kernel-profile: active runtime layer on stock Arch kernel (14327147)
zram = read("configs/zram-generator.conf")
check("zram zstd + ram/2", "compression-algorithm = zstd" in zram and "zram-size = ram / 2" in zram)
mem = read("configs/90-elto-memory.conf")
check("sysctl swappiness 100", "vm.swappiness = 100" in mem)
check("sysctl page-cluster 0", "vm.page-cluster = 0" in mem)
rules = read("configs/60-elto-iosched.rules")
check("hdd bfq rule", 'rotational}=="1"' in rules and '="bfq"' in rules)
check("ssd mq-deadline rule", 'rotational}=="0"' in rules and '="mq-deadline"' in rules)
check("no nvme forced scheduler", "nvme" not in rules.lower() or "left untouched" in rules.lower())
bench = read("elto-cli/elto-bench.sh")
check("bench read-only baseline", "systemd-analyze" in bench and "swappiness" in bench and "queue/scheduler" in bench)
check("bench changes nothing", "sysctl -w" not in bench and "modprobe" not in bench)
sync_s = read("scripts/sync-assets.sh")
check("sync activates zram", "$A/etc/systemd/zram-generator.conf" in sync_s)
check("sync activates sysctl", "$A/etc/sysctl.d/90-elto-memory.conf" in sync_s)
check("sync activates iosched", "$A/etc/udev/rules.d/60-elto-iosched.rules" in sync_s)
check("sync leaves oomd off pending phase-4 review (14341875)", "systemd-oomd.service" not in sync_s)
check("sync ships elto-bench", "/usr/local/bin/elto-bench" in sync_s)
check("sync ships elto-bench-suite", "/usr/local/bin/elto-bench-suite" in sync_s)
suite = read("elto-cli/elto-bench-suite.sh")
check("suite defaults to 3+ runs (rule 1)", 'ELTO_BENCH_RUNS:-3' in suite)
check("suite documents the VM environment (rule 2)", "cmd_env" in suite and "cpu_cores" in suite)
check("suite isolates zram/swappiness/iosched (rule 3)", "cmd_isolate" in suite)
check("suite watches PSI, CPU and OOM events (rule 4)", "/proc/pressure/memory" in suite and "oom_kills" in suite and "cpu_busy" in suite)
check("suite measures real KDE IPC latency (rule 5)", "qdbus6 org.kde.plasmashell" in suite)
check("suite flags regressions (rule 6)", "REGRESSION" in suite)
check("suite keeps stock baseline and never overwrites it", 'label" = stock' in suite or "label = stock" in suite)
check("suite writes a reproducible report", "REPRODUCE.md" in suite)
check("stock kernel kept", "\nlinux\n" in "\n"+read("packages/base.list")+"\n")
kdoc = read("kernel/README.md")
check("kernel doc honest: stock primary", "stock Arch `linux`" in kdoc)
check("kernel doc recovery", "Recovery/fallback" in kdoc)
check("kernel doc no measured claims", "Nothing here is called" in kdoc)

if failures:
    print(f"{passed} passed, {len(failures)} FAILED:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print(f"All {passed} test cases passed.")
