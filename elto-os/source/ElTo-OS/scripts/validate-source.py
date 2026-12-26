#!/usr/bin/env python3
"""Static source validation for the ElTo repo. Fails loudly, fixes nothing."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []
warnings = []


def err(msg):
    errors.append(msg)


# 1. profiledef.sh sanity
pd = os.path.join(ROOT, "archiso", "profiledef.sh")
text = open(pd).read()
for var in ("iso_name", "iso_label", "iso_publisher", "iso_application",
            "iso_version", "install_dir", "arch", "bootmodes", "pacman_conf"):
    if f'{var}=' not in text:
        err(f"profiledef.sh missing {var}")
if '"x86_64"' not in text:
    err('profiledef.sh arch must be "x86_64"')

# 2. every file_permissions target must exist
for m in re.finditer(r'\["([^"]+)"\]\s*=', text):
    target = os.path.join(ROOT, "archiso", "airootfs", m.group(1).lstrip("/"))
    if not os.path.exists(target):
        err(f"file_permissions target missing in airootfs: {m.group(1)}")

# 3. package list generated and non-empty
pk = os.path.join(ROOT, "archiso", "packages.x86_64")
if not os.path.exists(pk):
    err("archiso/packages.x86_64 missing - run scripts/make-packages.sh")
else:
    names = [l.strip() for l in open(pk) if l.strip() and not l.startswith("#")]
    if len(names) < 50:
        err(f"suspiciously few packages ({len(names)})")
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        err(f"duplicate packages: {sorted(dup)}")

# 4. generated file matches masters
import subprocess
gen = subprocess.run(["bash", "-c",
                      f"cat '{ROOT}'/packages/*.list | sed 's/[[:space:]]*#.*$//' | grep -v '^[[:space:]]*$' | sort -u"],
                     capture_output=True, text=True).stdout
if os.path.exists(pk):
    current = "\n".join(l for l in open(pk).read().splitlines() if not l.startswith("#")) + "\n"
    if current != gen:
        err("packages.x86_64 is stale - run scripts/make-packages.sh")

# 5. no Xfce/LightDM leftovers
for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "archiso", "airootfs")):
    for f in files:
        p = os.path.join(dirpath, f)
        try:
            content = open(p, errors="strict").read()
        except (UnicodeDecodeError, OSError):
            continue
        for bad in ("lightdm", "xfce4", "xfwm"):
            if bad in content.lower():
                err(f"leftover reference to {bad} in {p}")

# 6. required branding/theme files
required = [
    "branding/mascot/elto-snail-512.png",
    "wallpapers/elto-dark-1920x1080.png",
    "wallpapers/elto-light-1920x1080.png",
    "themes/grub-elto/background.png",
    "themes/grub-elto/theme.txt",
    "themes/plymouth-elto/elto.script",
    "themes/sddm-elto/Main.qml",
    "plasma/color-schemes/ElToDark.colors",
    "plasma/color-schemes/ElToLight.colors",
    "plasma/look-and-feel/org.elto.desktop/metadata.json",
    "plasma/look-and-feel/org.elto.desktop/contents/defaults",
    "plasma/look-and-feel/org.elto.desktop/contents/layouts/org.kde.plasma.desktop-layout.js",
    "themes/konsole/ElToDark.colorscheme",
    "branding/fastfetch/elto-ascii.txt",
    "branding/fastfetch/config.jsonc",
]
for rel in required:
    if not os.path.exists(os.path.join(ROOT, rel)):
        err(f"missing required file: {rel}")

# 7. JSON validity
import json
for rel in ("branding/fastfetch/config.jsonc",
            "plasma/look-and-feel/org.elto.desktop/metadata.json"):
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        try:
            json.loads(open(p).read())
        except Exception as e:
            err(f"invalid JSON in {rel}: {e}")

# 8. scripts executable + bash syntax
for rel in ("scripts/build.sh", "scripts/make-packages.sh", "scripts/sync-assets.sh",
            "scripts/install-aur-helper.sh"):
    p = os.path.join(ROOT, rel)
    if not os.access(p, os.X_OK):
        err(f"{rel} not executable")
    r = subprocess.run(["bash", "-n", p], capture_output=True, text=True)
    if r.returncode != 0:
        err(f"bash syntax error in {rel}: {r.stderr.strip()}")

# 9. Python apps compile
import py_compile
for rel in ("elto-welcome/src/elto_welcome.py", "elto-updater/src/elto_updater.py",
            "elto-control-center/src/elto_control_center.py"):
    try:
        py_compile.compile(os.path.join(ROOT, rel), doraise=True)
    except py_compile.PyCompileError as e:
        err(f"python error in {rel}: {e}")

# 10. safety: no destructive commands in shipped scripts
for rel in ("scripts/build.sh", "scripts/sync-assets.sh", "scripts/make-packages.sh"):
    content = open(os.path.join(ROOT, rel)).read()
    for bad in ("mkfs.", " dd ", "wipefs", "fdisk", "parted"):
        if bad in content:
            err(f"destructive-sounding '{bad}' found in {rel}")

if errors:
    print("VALIDATION FAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
for w in warnings:
    print("warning:", w)
print("Source validation passed.")
