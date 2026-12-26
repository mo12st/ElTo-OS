#!/usr/bin/env python3
"""Optional desktop field guide, distinct from the disk installer.
Classic v12 UI. Tools are guarded by real installed paths. No background
service, network request or autostart write occurs at launch. Optional
package installs retain a separate confirmation and native authorization.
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


def asset_dir():
    from pathlib import Path
    local = Path(__file__).resolve().parents[1] / 'assets'
    return local if local.is_dir() else Path('/usr/share/elto/welcome')


def login_enabled():
    from pathlib import Path
    override = Path.home() / '.config/autostart/elto-welcome.desktop'
    if override.exists():
        return 'Hidden=true' not in override.read_text()
    return False


def set_login_enabled(enabled):
    from pathlib import Path
    target = Path.home() / '.config/autostart/elto-welcome.desktop'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('[Desktop Entry]\nType=Application\nName=ElTo Welcome\n'
                      'Exec=python3 /usr/lib/elto/elto-welcome/elto_welcome.py\n'
                      'Terminal=false\nHidden=' + ('false' if enabled else 'true') + '\n')


def svg_pixmap(path, size):
    from PyQt6.QtCore import Qt, QRectF
    from PyQt6.QtGui import QPixmap, QPainter
    from PyQt6.QtSvg import QSvgRenderer
    renderer = QSvgRenderer(str(path))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter, QRectF(0, 0, size, size))
    painter.end()
    return pixmap


def main():
    import json
    from pathlib import Path
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QFont, QIcon, QFontDatabase, QPixmap, QColor
    from PyQt6.QtWidgets import (QApplication, QCheckBox, QDialog, QFrame,
        QGridLayout, QHBoxLayout, QLabel, QMessageBox, QPushButton,
        QScrollArea, QSizePolicy, QVBoxLayout, QWidget, QGraphicsDropShadowEffect)

    app = QApplication(sys.argv)
    app.setApplicationName('elto-welcome')
    assets = asset_dir()
    for f in (assets / 'fonts').glob('*.ttf'):
        QFontDatabase.addApplicationFont(str(f))
    app.setFont(QFont('Source Sans 3', 13))
    win = QWidget()
    win.setWindowIcon(QIcon.fromTheme("elto"))
    win.setWindowTitle('Welcome to ElTo')
    win.setMinimumSize(680, 540)
    colors = json.loads((assets / 'tokens.json').read_text())
    dark = '--dark' in sys.argv or (app.palette().window().color().lightness() < 128 and '--light' not in sys.argv)
    c = colors['dark' if dark else 'light']
    mode = 'dark' if dark else 'light'

    def art_pixmap(name, width):
        return QPixmap(str(assets / 'art' / f'{name}-{mode}.png')).scaledToWidth(
            width, Qt.TransformationMode.SmoothTransformation)

    def icon(name, size=24):
        return svg_pixmap(assets / 'icons' / f'{name}-{mode}.svg', size)

    win.setStyleSheet(f'''
        QWidget {{ color: {c['ink']}; }}
        QWidget#home {{ background: {c['bg']}; }}
        QScrollArea {{ border: none; background: {c['bg']}; }}
        QLabel {{ background: transparent; }}
        QLabel#muted {{ color: {c['muted']}; }}
        QFrame#card {{ background: {c['card']}; border: 1px solid {c['line']}; border-radius: 17px; }}
        QFrame#card:hover {{ border: 2px solid {c['gold']}; }}
        QFrame#footer {{ background: {c['paper']}; border: 1px solid {c['line']}; border-radius: 12px; }}
        QLabel#badge {{ background: {c['mint']}; color: {c['forest']}; border-radius: 10px; padding: 6px 10px; font-weight: 600; }}
        QLabel#well {{ background: {c['mint']}; border-radius: 12px; padding: 8px; }}
        QPushButton {{ background: {c['card']}; border: 1px solid {c['line']}; border-radius: 9px; padding: 10px 18px; }}
        QPushButton:hover {{ border: 2px solid {c['gold']}; }}
        QPushButton#primary {{ background: {c['forest']}; color: {c['on']}; border-color: {c['forest']}; font-weight: 600; }}
        QPushButton#cardlink {{ text-align: left; border: 0; background: transparent; font-weight: 600; color: {c['forest']}; padding: 8px 0 0 0; }}
        QPushButton:focus {{ border: 2px solid {c['gold']}; }}
        QPushButton:disabled {{ color: {c['muted']}; background: {c['bg']}; }}
        QCheckBox {{ padding: 4px; }}
    ''')
    win.setObjectName('home')
    outer = QVBoxLayout(win)
    outer.setContentsMargins(0, 0, 0, 0)
    scroll = QScrollArea(); scroll.setWidgetResizable(True)
    content = QWidget(); content.setObjectName('home')
    scroll.setWidget(content); outer.addWidget(scroll)
    root = QVBoxLayout(content); root.setContentsMargins(38, 34, 38, 26); root.setSpacing(20)

    def label(text, size=17, serif=False, muted=False):
        w = QLabel(text); w.setWordWrap(True)
        w.setFont(QFont('Lora' if serif else 'Source Sans 3', size))
        if muted: w.setObjectName('muted')
        return w

    def show_info():
        QMessageBox.information(win, 'This system', system_info())

    tools = {
        'Themes & the atlas': [sys.executable, '/usr/lib/elto/elto-theme-manager/elto_theme_manager.py'],
        'Open Control': [sys.executable, '/usr/lib/elto/elto-control-center/elto_control_center.py'],
        'Monitor': [sys.executable, '/usr/lib/elto/elto-monitor/elto_monitor.py'],
        'Files': ['dolphin'], 'Terminal': ['konsole'], 'System information': ['kinfocenter'],
    }
    def available(command):
        if len(command) > 1 and command[1].endswith('.py'):
            return Path(command[1]).is_file()
        return bool(shutil.which(command[0]))

    def launch(command):
        if not available(command):
            QMessageBox.information(win, TITLE, 'This tool is not installed. Nothing was launched.'); return
        try: subprocess.Popen(command)
        except OSError as e: QMessageBox.warning(win, TITLE, str(e))

    def button(text, callback, primary=False):
        b = QPushButton(text); b.setCursor(Qt.CursorShape.PointingHandCursor)
        if primary: b.setObjectName('primary')
        b.clicked.connect(callback); b.setMinimumHeight(44)
        return b

    def optional_software():
        dialog = QDialog(win); dialog.setWindowTitle('Optional software')
        lay = QVBoxLayout(dialog)
        lay.addWidget(label('Nothing installs unless you confirm.', 18, True))
        for title, packages, note in OPTIONAL_SOFTWARE + DEVELOPER_SOFTWARE:
            b = button(title, lambda _=False, p=packages: run_install(p, dialog))
            b.setToolTip(note); lay.addWidget(b)
        lay.addWidget(button('Close', dialog.accept)); dialog.exec()

    def browse():
        dialog = QDialog(win); dialog.setWindowTitle('Your desktop tools')
        lay = QVBoxLayout(dialog)
        lay.addWidget(label('A small, useful ElTo family.', 24, True))
        lay.addWidget(label('Only tools installed on this system can be opened.', 14, muted=True))
        for title, command in tools.items():
            b = button(title, lambda _=False, cmd=command: launch(cmd))
            b.setEnabled(available(command)); b.setToolTip('Open tool' if available(command) else 'Not installed on this system')
            lay.addWidget(b)
        lay.addWidget(button('This system', show_info))
        lay.addWidget(button('Optional software', optional_software))
        lay.addWidget(button('Close', dialog.accept)); dialog.resize(500, 540); dialog.exec()

    # Hero: editorial field-guide copy beside the desk illustration.
    hero = QHBoxLayout(); hero.setSpacing(28)
    copy = QVBoxLayout(); copy.setSpacing(12)
    badge = label('FIELD GUIDE / 01', 12); badge.setObjectName('badge'); badge.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
    copy.addWidget(badge)
    title = label('A desktop with a story.', 33, True); copy.addWidget(title)
    copy.addWidget(label("I'm El. ElTo... somewhere", 20))
    copy.addWidget(label('El has seen nine worlds. This little corner is yours.', 18, muted=True))
    actions = QHBoxLayout()
    actions.addWidget(button('Explore the desktop', browse, True))
    actions.addWidget(button('Close Welcome', win.close)); actions.addStretch()
    copy.addSpacing(12); copy.addLayout(actions); copy.addStretch()
    hero.addLayout(copy, 7)
    art = QLabel(); art.setPixmap(art_pixmap('desk-585x335', 360))
    art.setAccessibleName('El at a desk, an open field note'); art.setFixedWidth(360)
    hero.addWidget(art, 3); root.addLayout(hero)
    rule = QFrame(); rule.setFrameShape(QFrame.Shape.HLine); rule.setStyleSheet('color: ' + c['line']); root.addWidget(rule)

    heading = QHBoxLayout(); heading.addWidget(label('Where would you like to begin?', 24, True)); heading.addStretch()
    note = label('OPTIONAL / NO SETUP REQUIRED', 12, muted=True); note.setMinimumWidth(240); heading.addWidget(note); root.addLayout(heading)

    grid = QGridLayout(); grid.setSpacing(20)
    cards = []
    specs = [
        ('atlas-510x139', 'map', 'Find your world', 'An atlas of places El remembers.', 'Open Theme Center', tools['Themes & the atlas']),
        ('tools-510x139', 'sliders', 'Make room for you', 'Display, sound and small details.', 'Open Control', tools['Open Control']),
        ('bridge-510x139', 'book', 'Meet the ElTo tools', 'A useful family, with no busywork.', None, None),
    ]
    for i, (strip, symbol, name, description, action, cmd) in enumerate(specs):
        card = QFrame(); card.setObjectName('card'); card.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        lay = QVBoxLayout(card); lay.setContentsMargins(18, 16, 18, 18); lay.setSpacing(10)
        scene = QLabel(); scene.setPixmap(art_pixmap(strip, 300)); scene.setAccessibleName('Decorative El field-note scene')
        scene.setStyleSheet(f'border-radius: 10px; border: 1px solid {c["line"]};')
        scene.setMinimumHeight(88); scene.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(scene)
        row = QHBoxLayout(); row.setSpacing(10)
        well = QLabel(); well.setObjectName('well'); well.setPixmap(icon(symbol, 22)); well.setFixedSize(40, 40)
        well.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(well); row.addWidget(label(name, 22, True), 1); lay.addLayout(row)
        lay.addWidget(label(description, 16, muted=True)); lay.addStretch()
        if cmd is not None:
            b = button(action + '  >', (lambda _=False, command=cmd: launch(command)))
            b.setEnabled(available(cmd)); b.setToolTip('Open tool' if available(cmd) else 'Not installed on this system')
        else:
            b = button('Browse your tools  >', browse)
        b.setObjectName('cardlink'); lay.addWidget(b)
        effect = QGraphicsDropShadowEffect(card); effect.setBlurRadius(2); effect.setOffset(2, 4)
        effect.setColor(QColor('#20362b' if dark else '#d3dece')); card.setGraphicsEffect(effect)
        card.setMinimumHeight(268); grid.addWidget(card, 0, i); cards.append(card)
    root.addLayout(grid)

    footer = QFrame(); footer.setObjectName('footer'); foot = QHBoxLayout(footer); foot.setContentsMargins(18, 12, 18, 12)
    footer_text = label('A home hub, not an installer. Come back whenever you like.', 15)
    footer_text.setMinimumWidth(330); foot.addWidget(footer_text); foot.addStretch()
    check = QCheckBox('Show at login'); check.setChecked(login_enabled())
    def save_login(checked):
        try: set_login_enabled(checked)
        except OSError:
            check.blockSignals(True); check.setChecked(not checked); check.blockSignals(False)
            QMessageBox.warning(win, TITLE, 'Could not save your login preference.')
    check.toggled.connect(save_login); foot.addWidget(check); root.addWidget(footer)
    if LIVE: root.addWidget(label('Live session: this is a desktop guide, not an installer. Preferences are temporary.', 12, muted=True))
    root.addStretch()

    def responsive():
        compact = win.width() < 1120
        art.setVisible(not compact)
        title.setFont(QFont('Lora', 27 if compact else 33))
        for card in cards: grid.removeWidget(card)
        for i, card in enumerate(cards): grid.addWidget(card, i if compact else 0, 0 if compact else i)
    win.resize(1480, 880); win.show(); responsive()
    old_resize = win.resizeEvent
    def resized(event):
        old_resize(event); responsive()
    win.resizeEvent = resized
    if os.environ.get('ELTO_SCREENSHOT'):
        def capture():
            size = os.environ.get('ELTO_SCREENSHOT_SIZE', '1480x880').split('x')
            win.resize(*map(int, size)); responsive()
            QTimer.singleShot(150, lambda: (win.grab().save(os.environ['ELTO_SCREENSHOT']), app.quit()))
        QTimer.singleShot(150, capture)
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
