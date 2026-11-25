#!/usr/bin/env python3
"""ElTo Update Manager.

Status: SCAFFOLD with the Calm family look. What works: read-only update
check (checkupdates for pacman, flatpak remote-ls for Flatpak) and update
history from pacman's log. What is intentionally missing (see
documentation/DESIGN-apps.md): applying updates with automatic pre/post
snapshots, reboot-required detection, rollback. Those land only after the
Phase 5 bootable-snapshot mechanism is chosen and tested
(documentation/DESIGN-snapshots.md).

Rules honored here (spec section 7): never run two package managers at
once, never replace pacman, report errors plainly.
"""
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

TITLE = "ElTo Update Manager"


def check_pacman_updates():
    tool = shutil.which("checkupdates")
    if not tool:
        return None, "checkupdates (pacman-contrib) not installed."
    proc = subprocess.run([tool], capture_output=True, text=True, timeout=120)
    if proc.returncode == 0:
        return proc.stdout.strip().splitlines(), None
    if proc.returncode == 2:
        return [], None  # no updates
    return None, proc.stderr.strip() or "checkupdates failed."


def check_flatpak_updates():
    if not shutil.which("flatpak"):
        return [], None
    proc = subprocess.run(["flatpak", "remote-ls", "--updates"],
                          capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        return None, proc.stderr.strip() or "flatpak check failed."
    return [l for l in proc.stdout.strip().splitlines() if l], None


def update_history(limit=40):
    rows = []
    try:
        with open("/var/log/pacman.log", errors="replace") as fh:
            for line in fh:
                if " starting full system upgrade" in line or "[ALPM] transaction started" in line:
                    rows.append(line.strip())
    except OSError:
        pass
    return rows[-limit:]


def main():
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont, QFontDatabase, QIcon, QPixmap
    from PyQt6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel, QListWidget,
                                 QPushButton, QTabWidget, QVBoxLayout, QWidget)

    app = QApplication(sys.argv)
    assets = Path(__file__).resolve().parents[2] / 'elto-welcome/assets'
    if not assets.exists():
        assets = Path('/usr/share/elto/welcome')
    for f in (assets / 'fonts').glob('*.ttf'):
        QFontDatabase.addApplicationFont(str(f))
    app.setFont(QFont('Source Sans 3', 13))
    dark = '--dark' in sys.argv or (app.palette().window().color().lightness() < 128 and '--light' not in sys.argv)
    mode = 'dark' if dark else 'light'
    c = json.loads((assets / 'tokens.json').read_text())[mode]

    win = QWidget()
    win.setObjectName('home')
    win.setWindowIcon(QIcon.fromTheme("elto"))
    win.setWindowTitle(TITLE)
    win.setMinimumSize(680, 540)

    win.setStyleSheet(f'''
        QWidget {{ color: {c['ink']}; }}
        QWidget#home {{ background: {c['bg']}; }}
        QLabel {{ background: transparent; }}
        QLabel#muted {{ color: {c['muted']}; }}
        QLabel#pill {{ background: {c['mint']}; color: {c['forest']};
            border-radius: 9px; padding: 3px 10px; font-weight: 600; }}
        QFrame#card {{ background: {c['card']}; border: 1px solid {c['line']};
            border-radius: 16px; }}
        QFrame#footer {{ background: {c['paper']}; border: 1px solid {c['line']};
            border-radius: 12px; }}
        QListWidget {{ background: transparent; border: 0;
            selection-background-color: {c['mint']}; selection-color: {c['ink']}; }}
        QListWidget::item {{ padding: 7px; border-bottom: 1px solid {c['line']}; }}
        QPushButton {{ background: {c['forest']}; color: {c['on']}; border: 0;
            border-radius: 9px; padding: 11px 20px; font-weight: 600; }}
        QPushButton:disabled {{ background: {c['line']}; color: {c['muted']}; }}
        QTabWidget::pane {{ border: 0; }}
        QTabBar::tab {{ background: transparent; color: {c['muted']};
            padding: 8px 16px; }}
        QTabBar::tab:selected {{ color: {c['forest']}; font-weight: 700;
            border-bottom: 2px solid {c['forest']}; }}
    ''')

    def label(text, size=13, bold=False, muted=False, name=None):
        l = QLabel(text)
        l.setFont(QFont('Source Sans 3', size, QFont.Weight.Bold if bold else QFont.Weight.Normal))
        if name:
            l.setObjectName(name)
        elif muted:
            l.setObjectName('muted')
        l.setWordWrap(True)
        return l

    root = QVBoxLayout(win)
    root.setContentsMargins(26, 22, 26, 18)
    root.setSpacing(12)

    head = QHBoxLayout()
    headtext = QVBoxLayout()
    headtext.setSpacing(2)
    headtext.addWidget(label('A quiet check for new things.', 22, True))
    headtext.addWidget(label('Read-only: El can look, nothing is installed from here.', 13, muted=True))
    head.addLayout(headtext, 1)
    art = assets / 'art' / f'bridge-510x139-{mode}.png'
    if art.exists():
        pic = QLabel()
        pic.setPixmap(QPixmap(str(art)).scaledToWidth(190, Qt.TransformationMode.SmoothTransformation))
        head.addWidget(pic, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    root.addLayout(head)

    tabs = QTabWidget()
    root.addWidget(tabs, 1)

    # --- Updates tab ---
    updates_tab = QWidget()
    lay = QVBoxLayout(updates_tab)
    lay.setContentsMargins(0, 10, 0, 0)
    lay.setSpacing(10)
    card = QFrame(); card.setObjectName('card')
    clay = QVBoxLayout(card)
    clay.setContentsMargins(16, 14, 16, 14)
    status = label('Press Check and El will go and look.', 13, muted=True)
    listing = QListWidget()
    clay.addWidget(status)
    clay.addWidget(listing, 1)
    lay.addWidget(card, 1)

    def refresh():
        listing.clear()
        status.setText('El is looking...')
        btn.setEnabled(False)
        app.processEvents()
        pac, perr = check_pacman_updates()
        flat, ferr = check_flatpak_updates()
        btn.setEnabled(True)
        if perr:
            status.setText('Could not check: ' + perr)
            return
        lines = [f'[pacman] {l}' for l in (pac or [])]
        if ferr is None:
            lines += [f'[flatpak] {l}' for l in (flat or [])]
        if not lines:
            status.setText(f'Everything is already home. Up to date ({datetime.now():%H:%M}).')
        else:
            status.setText(f'{len(lines)} update(s) waiting.')
            listing.addItems(lines)

    btn = QPushButton('Check for updates')
    btn.clicked.connect(refresh)
    lay.addWidget(btn)
    tabs.addTab(updates_tab, 'Updates')

    # --- History tab ---
    hist_tab = QWidget()
    hlay = QVBoxLayout(hist_tab)
    hlay.setContentsMargins(0, 10, 0, 0)
    hcard = QFrame(); hcard.setObjectName('card')
    hclay = QVBoxLayout(hcard)
    hclay.setContentsMargins(16, 14, 16, 14)
    hclay.addWidget(label('Where the system has been (from /var/log/pacman.log):', 13, muted=True))
    hist = QListWidget()
    rows = update_history()
    hist.addItems(rows if rows else ['No pacman history on this system yet.'])
    hclay.addWidget(hist, 1)
    hlay.addWidget(hcard, 1)
    tabs.addTab(hist_tab, 'History')

    footer = QFrame(); footer.setObjectName('footer')
    flay = QVBoxLayout(footer)
    flay.setContentsMargins(14, 10, 14, 10)
    flay.addWidget(label(
        'Applying updates is disabled in this scaffold on purpose: the safe '
        'updater (snapshots, health checks, rollback) arrives with Phase 5. '
        'See documentation/DESIGN-snapshots.md.', 12, muted=True))
    root.addWidget(footer)

    win.resize(760, 560)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
