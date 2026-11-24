#!/usr/bin/env python3
"""ElTo Control Center (Phase 4 scaffold).

Design rule from the spec (section 9): use existing KDE and Linux
interfaces instead of reinventing them. This app is therefore a curated
launcher: each section opens the relevant KDE System Settings module
(kcm) or an ElTo tool. Only gaps with no good upstream module get their
own ElTo UI later (update manager, snapshot manager).
"""
import shutil
import subprocess
import sys

TITLE = "ElTo Control Center"

SECTIONS = [
    ("Appearance", [
        ("ElTo Theme Manager (palette preview)", [sys.executable, "/usr/lib/elto/elto-theme-manager/elto_theme_manager.py"]),
        ("Global theme", ["systemsettings", "kcm_lookandfeel"]),
        ("Plasma style & colors", ["systemsettings", "kcm_colors"]),
        ("Icons", ["systemsettings", "kcm_icons"]),
        ("Cursors", ["systemsettings", "kcm_cursortheme"]),
        ("Fonts", ["systemsettings", "kcm_fonts"]),
        ("Wallpaper", ["systemsettings", "kcm_wallpaper"]),
        ("Desktop effects", ["systemsettings", "kcm_kwin_effects"]),
    ]),
    ("System", [
        ("ElTo Update Manager", [sys.executable, "/usr/lib/elto/elto-updater/elto_updater.py"]),
        ("Btrfs snapshots (Btrfs Assistant)", ["btrfs-assistant-launcher"]),
        ("Startup applications", ["systemsettings", "kcm_autostart"]),
        ("Services (systemd)", ["systemsettings", "kcm_systemd"]),
        ("Kernel & boot", ["systemsettings", "kcm_grub2"]),  # may be absent; guarded below
        ("About this system", ["kinfocenter"]),
    ]),
    ("Performance", [
        ("Power profiles", ["systemsettings", "kcm_powerdevilprofilesconfig"]),
        ("ElTo Monitor (read-only)", [sys.executable, "/usr/lib/elto/elto-monitor/elto_monitor.py"]),
        ("KDE System Monitor", ["plasma-systemmonitor"]),
        ("Gaming (GameMode/MangoHud)", ["systemsettings", "kcm_gameview"]),  # guarded
    ]),
    ("Software", [
        ("Add/remove software (pacman/AUR)", [sys.executable, "/usr/lib/elto/elto-updater/elto_updater.py"]),
        ("Flatpak", ["systemsettings", "kcm_flatpak"]),
        ("Nix", None),  # terminal how-to; shown as info
    ]),
    ("Developer", [
        ("Git identity", None),
        ("Development environments", None),
    ]),
]


def available(cmd):
    return shutil.which(cmd[0]) is not None


def main():
    from PyQt6.QtWidgets import (QApplication, QGridLayout, QLabel, QMessageBox,
                                 QPushButton, QScrollArea, QVBoxLayout, QWidget)

    app = QApplication(sys.argv)
    outer = QWidget()
    outer.setWindowTitle(TITLE)
    outer_layout = QVBoxLayout(outer)
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    inner = QWidget()
    grid = QGridLayout(inner)
    outer_layout.addWidget(scroll)
    scroll.setWidget(inner)

    def info(text):
        QMessageBox.information(outer, TITLE, text)

    row = 0
    for section, entries in SECTIONS:
        title = QLabel(f"<h3>{section}</h3>")
        grid.addWidget(title, row, 0, 1, 2)
        row += 1
        for label, cmd in entries:
            btn = QPushButton(label)
            if cmd is None:
                btn.clicked.connect(lambda _=False, l=label: info(
                    f"'{l}' has no upstream module yet. It will get an ElTo page in a later phase."))
            elif not available(cmd):
                btn.setEnabled(False)
                btn.setToolTip(f"Not available: {cmd[0]}")
            else:
                btn.clicked.connect(lambda _=False, c=cmd: subprocess.Popen(c))
            grid.addWidget(btn, row, 0, 1, 2)
            row += 1

    outer.resize(560, 640)
    outer.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
