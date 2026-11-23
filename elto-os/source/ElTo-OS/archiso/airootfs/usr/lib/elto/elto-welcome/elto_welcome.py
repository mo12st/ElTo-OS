#!/usr/bin/env python3
"""ElTo Welcome - first-boot and live-session welcome app (Phase 4 scaffold).

Status: PREVIEW. Runtime functionality needs VM validation.
Optional-software buttons install real packages with pacman via pkexec and
must be confirmed by the user; nothing runs automatically. Gaming setup,
developer setup and snapshot configuration are placeholders tracked in
documentation/DESIGN-apps.md. Every step can be skipped (spec section 8).
"""
import os
import platform
import shutil
import subprocess
import sys

LIVE = "--live" in sys.argv

TITLE = "ElTo Welcome"

OPTIONAL_SOFTWARE = [
    # (label, pacman packages, note)
    ("Steam (gaming, needs multilib)", ["steam"], "Valve's client; Proton included"),
    ("Chromium (second browser)", ["chromium"], "Only if you want a second browser"),
    ("Obsidian (notes)", ["obsidian"], "Markdown notes"),
    ("NVIDIA proprietary driver", ["nvidia-open", "nvidia-utils"], "Reboot required; only for NVIDIA GPUs"),
]

DEVELOPER_SOFTWARE = [
    ("Docker", ["docker", "docker-compose"], "Containers (service not auto-enabled)"),
    ("podman", ["podman"], "Daemonless containers"),
    ("Go", ["go"], "Go toolchain"),
    ("Rust", ["rustup"], "Rust via rustup"),
]


def system_info():
    info = []
    info.append(f"Host: {platform.node() or 'unknown'}")
    info.append(f"Kernel: {platform.release()}")
    try:
        with open("/etc/os-release") as fh:
            for line in fh:
                if line.startswith("PRETTY_NAME="):
                    info.append("OS: " + line.split("=", 1)[1].strip().strip('"'))
    except OSError:
        pass
    mem = ""
    try:
        with open("/proc/meminfo") as fh:
            kb = int(fh.readline().split()[1])
            mem = f"{kb // 1024} MiB"
    except (OSError, ValueError, IndexError):
        pass
    if mem:
        info.append(f"Memory: {mem}")
    info.append(f"CPU: {platform.processor() or 'unknown'}")
    try:
        with open("/sys/fs/btrfs/version"):
            info.append("Btrfs: supported by kernel")
    except OSError:
        pass
    return "\n".join(info)


def run_install(packages, parent):
    from PyQt6.QtWidgets import QMessageBox
    if not shutil.which("pkexec"):
        QMessageBox.warning(parent, TITLE, "pkexec not available; cannot install.")
        return
    names = " ".join(packages)
    answer = QMessageBox.question(
        parent, TITLE,
        f"Install with pacman: {names}?\n\nThis downloads packages from the official Arch repositories.")
    if answer != QMessageBox.StandardButton.Yes:
        return
    terminal = shutil.which("konsole") or shutil.which("xterm")
    if not terminal:
        QMessageBox.warning(parent, TITLE, "No supported terminal is available. Nothing installed.")
        return
    subprocess.Popen([terminal, "-e", "pkexec", "pacman", "-S", "--needed", *packages])


def set_theme(dark, parent):
    from PyQt6.QtWidgets import QMessageBox
    tool = shutil.which("plasma-apply-colorscheme")
    if not tool:
        QMessageBox.warning(parent, TITLE, "Plasma color tool is unavailable.")
        return
    result = subprocess.run([tool, "ElToDark" if dark else "ElToClassic"], capture_output=True, text=True)
    if result.returncode:
        QMessageBox.warning(parent, TITLE, "Could not apply palette. Use KDE Colors.")


def main():
    from PyQt6.QtGui import QIcon, QPixmap
    from PyQt6.QtWidgets import (QApplication, QCheckBox, QGroupBox, QHBoxLayout,
                                 QLabel, QPushButton, QScrollArea, QTabWidget, QVBoxLayout,
                                 QWidget)

    app = QApplication(sys.argv)
    app.setApplicationName("elto-welcome")
    win = QWidget()
    win.setWindowTitle(TITLE)
    icon = "/usr/share/icons/hicolor/256x256/apps/elto.png"
    if os.path.exists(icon):
        win.setWindowIcon(QIcon(icon))
    root = QVBoxLayout(win)

    header = QHBoxLayout()
    logo = QLabel()
    pix = QPixmap("/usr/share/pixmaps/elto-snail.png")
    if not pix.isNull():
        logo.setPixmap(pix.scaledToWidth(120))
    header.addWidget(logo)
    text = QLabel("<h2>Welcome to ElTo OS</h2><p>Arch Linux, the way I want it.</p>")
    header.addWidget(text)
    header.addStretch(1)
    root.addLayout(header)

    tabs = QTabWidget()
    root.addWidget(tabs)

    info_tab = QWidget()
    info_lay = QVBoxLayout(info_tab)
    info_lay.addWidget(QLabel(system_info()))
    info_lay.addStretch(1)
    tabs.addTab(info_tab, "System information")

    theme_tab = QWidget()
    theme_lay = QVBoxLayout(theme_tab)
    theme_lay.addWidget(QLabel("Choose a starting look. You can change everything later in ElTo Control Center."))
    dark_btn = QPushButton("ElTo Dark (fallback)")
    dark_btn.clicked.connect(lambda: set_theme(True, win))
    light_btn = QPushButton("ElTo Classic (default)")
    light_btn.clicked.connect(lambda: set_theme(False, win))
    theme_lay.addWidget(dark_btn)
    theme_lay.addWidget(light_btn)
    theme_lay.addStretch(1)
    tabs.addTab(theme_tab, "Theme")

    soft_tab = QWidget()
    soft_lay = QVBoxLayout(soft_tab)
    soft_lay.addWidget(QLabel("Optional software. Nothing is installed unless you confirm."))
    for label, packages, note in OPTIONAL_SOFTWARE + DEVELOPER_SOFTWARE:
        box = QGroupBox(label)
        lay = QVBoxLayout(box)
        lay.addWidget(QLabel(note))
        btn = QPushButton("Install")
        btn.clicked.connect(lambda _=False, p=packages: run_install(p, win))
        lay.addWidget(btn)
        soft_lay.addWidget(box)
    soft_lay.addStretch(1)
    soft_scroll = QScrollArea()
    soft_scroll.setWidgetResizable(True)
    soft_scroll.setWidget(soft_tab)
    tabs.addTab(soft_scroll, "Optional software")

    setup_tab = QWidget()
    setup_lay = QVBoxLayout(setup_tab)
    setup_lay.addWidget(QLabel(
        "Coming in Phase 4/5:\n"
        "- Gaming setup (GameMode, MangoHud defaults)\n"
        "- Snapshot configuration (Snapper on Btrfs; see documentation/DESIGN-snapshots.md)\n"
        "- Update configuration (ElTo Update Manager)\n"
        "- Laptop/desktop power tuning\n\n"
        "These are intentionally not faked here."))
    setup_lay.addStretch(1)
    tabs.addTab(setup_tab, "Recommended setup")

    skip = QCheckBox("Do not show at next login")
    root.addWidget(skip)
    def remember_skip(checked):
        marker = os.path.expanduser("~/.config/elto-welcome-done")
        if checked:
            os.makedirs(os.path.dirname(marker), exist_ok=True)
            with open(marker, "w"):
                pass
        elif os.path.exists(marker):
            os.remove(marker)
    skip.toggled.connect(remember_skip)

    if LIVE:
        root.addWidget(QLabel("Live session: changes here are temporary. Install ElTo OS to keep them."))

    win.resize(760, 560)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
