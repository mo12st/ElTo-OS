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


def available(cmd, modules=None):
    if not cmd or shutil.which(cmd[0]) is None:
        return False
    if cmd[0] == sys.executable and len(cmd) > 1:
        from pathlib import Path
        return Path(cmd[1]).is_file()
    if cmd[0] == "systemsettings" and len(cmd) > 1:
        return modules is not None and cmd[1] in modules
    return True


def discover_modules():
    """Read KDE's actual local module list once, never guess from the launcher."""
    if not shutil.which("kcmshell6"):
        return None
    try:
        result = subprocess.run(["kcmshell6", "--list"], capture_output=True,
                                text=True, timeout=8)
        if result.returncode:
            return None
        import re
        return {match[1] for line in result.stdout.splitlines()
                if (match := re.match(r"^\s*([A-Za-z0-9_.-]+)\s+-\s+", line))}
    except (OSError, subprocess.TimeoutExpired):
        return None


def main():
    import argparse
    from pathlib import Path
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QFontDatabase
    from PyQt6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel,
                                 QListWidget, QMessageBox, QPushButton,
                                 QScrollArea, QVBoxLayout, QWidget)
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture")
    parser.add_argument("--section", type=int, choices=range(len(SECTIONS)), default=0)
    parser.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setApplicationName("elto-control")
    fonts = Path(__file__).resolve().parents[2] / "installer/questionnaire/assets/fonts"
    if not fonts.exists():
        fonts = Path("/usr/share/elto/installer-preview/assets/fonts")
    for font in fonts.glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(font))
    modules = discover_modules()
    window = QWidget()
    window.setObjectName("Control")
    window.setWindowTitle("ElTo Control | Classic settings launcher")
    shell = QVBoxLayout(window)
    shell.setContentsMargins(0, 0, 0, 0)
    shell.setSpacing(0)
    bar = QLabel("ElTo Control / Classic")
    bar.setObjectName("Bar")
    shell.addWidget(bar)
    row = QHBoxLayout()
    row.setSpacing(0)
    shell.addLayout(row, 1)
    side = QFrame()
    side.setObjectName("Sidebar")
    side.setFixedWidth(230)
    side_layout = QVBoxLayout(side)
    side_layout.setContentsMargins(24, 24, 20, 24)
    side_layout.addWidget(QLabel("Settings"))
    nav = QListWidget()
    for section, _ in SECTIONS:
        nav.addItem(section)
    nav.setAccessibleName("Settings sections")
    side_layout.addWidget(nav, 1)
    side_layout.addWidget(QLabel("KDE tools underneath.\nNothing changes on open."))
    row.addWidget(side)
    content = QWidget()
    content_layout = QVBoxLayout(content)
    content_layout.setContentsMargins(32, 24, 32, 20)
    heading = QLabel()
    heading.setObjectName("Heading")
    content_layout.addWidget(heading)
    subtitle = QLabel()
    subtitle.setWordWrap(True)
    subtitle.setObjectName("Subtitle")
    content_layout.addWidget(subtitle)
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    content_layout.addWidget(scroll, 1)
    notice = QLabel("Settings launcher, not a new settings engine. Unavailable or unverified modules stay disabled.")
    notice.setWordWrap(True)
    notice.setObjectName("Notice")
    content_layout.addWidget(notice)
    row.addWidget(content, 1)
    descriptions = ["A quiet desktop, down to the details.",
                    "Upstream tools for your system. Review every change there.",
                    "Read the system first. No silent tuning.",
                    "Software tools, with their own confirmations.",
                    "Developer tools. Unimplemented pages are marked clearly."]

    def launch(cmd):
        try:
            subprocess.Popen(cmd)
        except OSError:
            QMessageBox.warning(window, TITLE, "The tool could not start. No setting was changed by ElTo Control.")

    def select(index):
        section, entries = SECTIONS[index]
        heading.setText(section)
        subtitle.setText(descriptions[index])
        page = QWidget()
        items = QVBoxLayout(page)
        items.setContentsMargins(0, 16, 0, 0)
        items.setSpacing(0)
        for label, cmd in entries:
            item = QFrame()
            item.setObjectName("SettingRow")
            item_layout = QVBoxLayout(item)
            item_layout.setContentsMargins(0, 12, 0, 12)
            button = QPushButton(label + "  >")
            button.setObjectName("SettingAction")
            button.setAccessibleName(label)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            detail = QLabel()
            detail.setWordWrap(True)
            detail.setObjectName("Detail")
            if cmd is None:
                button.setEnabled(False)
                detail.setText("Planned page, not implemented.")
            elif not available(cmd, modules):
                button.setEnabled(False)
                detail.setText("Unavailable here, or KDE module could not be verified. Nothing will be launched.")
            else:
                detail.setText("Opens an existing tool. Changes need your action in that tool.")
                button.clicked.connect(lambda _=False, c=cmd: launch(c))
            item_layout.addWidget(button)
            item_layout.addWidget(detail)
            items.addWidget(item)
        items.addStretch()
        old = scroll.takeWidget()
        if old is not None:
            old.deleteLater()
        scroll.setWidget(page)

    window.setStyleSheet("""
      QWidget {background:#fbfdfb;color:#174639;font-family:'Source Sans 3';font-size:17px;}
      QLabel {background:transparent;}
      QLabel#Bar {background:#dfebe4;padding:14px 24px;font-size:19px;font-weight:600;}
      QFrame#Sidebar, QListWidget {background:#ecf3ee;border:0;}
      QFrame#Sidebar QLabel {font-size:17px;}
      QListWidget::item {padding:14px 12px;margin:3px 0;}
      QListWidget::item:selected {background:#d4e2d9;color:#174639;font-weight:600;}
      QLabel#Heading {font-family:Lora;font-size:34px;padding-bottom:10px;}
      QLabel#Subtitle {color:#507469;padding-bottom:10px;}
      QLabel#Detail, QLabel#Notice {color:#507469;font-size:14px;}
      QScrollArea {border:0;background:transparent;}
      QFrame#SettingRow {border-bottom:1px solid #d2ddd6;}
      QPushButton#SettingAction {text-align:left;background:transparent;border:0;padding:3px 0;font-size:21px;min-height:28px;}
      QPushButton#SettingAction:disabled {color:#72877e;}
      QPushButton#SettingAction:hover {color:#267d5c;}
      QPushButton:focus, QListWidget:focus {outline:2px solid #267d5c;}
    """)
    nav.currentRowChanged.connect(select)
    nav.setCurrentRow(args.section)
    window.resize(1100, 760)
    window.show()
    if args.smoke_test:
        for index in range(len(SECTIONS)):
            nav.setCurrentRow(index)
            assert heading.text() == SECTIONS[index][0]
        assert not available([sys.executable, "/nonexistent/elto-test.py"])
        assert not available(["systemsettings", "kcm_nonexistent"], set())
        print("Control navigation and availability smoke passed; no tool launched")
        QTimer.singleShot(0, app.quit)
    if args.capture:
        QTimer.singleShot(300, lambda: (window.grab().save(args.capture), app.quit()))
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
