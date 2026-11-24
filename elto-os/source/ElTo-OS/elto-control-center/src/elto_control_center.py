#!/usr/bin/env python3
"""ElTo Control Center (Phase 4 scaffold), Classic v12 UI.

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

# Real SVG symbols for the rail and the overview cards.
SECTION_ICONS = ['sliders', 'chip', 'display', 'package', 'terminal']
# Muted category tints for the icon wells (charm addendum: mint, sky, peach, lavender).
WELL_TINTS = {
    'light': {'Appearance': '#dce8cc', 'System': '#d3e2e6', 'Performance': '#ecded0', 'Software': '#e2dbe8', 'Developer': '#dce8cc'},
    'dark': {'Appearance': '#365236', 'System': '#33454c', 'Performance': '#4a4033', 'Software': '#403a4c', 'Developer': '#365236'},
}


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


def current_palette():
    import configparser
    from pathlib import Path
    parser = configparser.ConfigParser(interpolation=None)
    try:
        import os
        dirs = os.environ.get('XDG_CONFIG_DIRS', '/etc/xdg').split(':')
        parser.read([str(Path(d) / 'kdeglobals') for d in reversed(dirs)] + [str(Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'kdeglobals')])
        return parser.get('General', 'ColorScheme', fallback='Not reported')
    except configparser.Error:
        return 'Not reported'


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
    import argparse
    import json
    from pathlib import Path
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QFont, QIcon, QFontDatabase, QPixmap, QColor
    from PyQt6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout, QLabel,
        QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QPushButton, QScrollArea,
        QSizePolicy, QVBoxLayout, QWidget, QGraphicsDropShadowEffect)
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture')
    parser.add_argument('--section', type=int, choices=range(len(SECTIONS)), default=None)
    parser.add_argument('--smoke-test', action='store_true')
    parser.add_argument('--dark', action='store_true')
    parser.add_argument('--light', action='store_true')
    parser.add_argument('--size', default='1380x850')
    args = parser.parse_args()
    app = QApplication([sys.argv[0]]); app.setApplicationName('elto-control')
    assets = Path(__file__).resolve().parents[2] / 'elto-welcome/assets'
    if not assets.exists(): assets = Path('/usr/share/elto/welcome')
    for font in (assets / 'fonts').glob('*.ttf'): QFontDatabase.addApplicationFont(str(font))
    app.setFont(QFont('Source Sans 3', 13))
    dark = args.dark or (app.palette().window().color().lightness() < 128 and not args.light)
    c = json.loads((assets / 'tokens.json').read_text())['dark' if dark else 'light']
    mode = 'dark' if dark else 'light'
    tints = WELL_TINTS[mode]
    modules = discover_modules()

    def icon(name, size=22):
        return svg_pixmap(assets / 'icons' / f'{name}-{mode}.svg', size)

    window = QWidget()
    window.setWindowIcon(QIcon.fromTheme("elto"))
    window.setObjectName('Control'); window.setWindowTitle('ElTo Control')
    shell = QHBoxLayout(window); shell.setContentsMargins(18, 22, 18, 22); shell.setSpacing(26)
    side = QFrame(); side.setObjectName('Sidebar'); side.setFixedWidth(228)
    side_layout = QVBoxLayout(side); side_layout.setContentsMargins(18, 22, 18, 22)
    def label(text, size=17, serif=False, muted=False):
        l = QLabel(text); l.setWordWrap(True); l.setFont(QFont('Lora' if serif else 'Source Sans 3', size))
        if muted: l.setObjectName('muted')
        return l
    side_layout.addWidget(label('Control', 30, True)); side_layout.addSpacing(18)
    nav = QListWidget(); nav.setAccessibleName('Settings categories'); nav.setIconSize(nav.iconSize().expandedTo(nav.sizeHint()))
    from PyQt6.QtCore import QSize
    nav.setIconSize(QSize(22, 22))
    items = [('Overview', 'compass')] + [(name, SECTION_ICONS[i]) for i, (name, _) in enumerate(SECTIONS)]
    for name, symbol in items:
        item = QListWidgetItem(QIcon(icon(symbol, 22)), '  ' + name)
        item.setSizeHint(QSize(-1, 44)); nav.addItem(item)
    side_layout.addWidget(nav, 1)
    rail_art = QLabel(); rail_art.setPixmap(QPixmap(str(assets / 'art' / f'tools-235x182-{mode}.png')).scaledToWidth(150, Qt.TransformationMode.SmoothTransformation))
    rail_art.setAccessibleName('El with tools, decorative field note'); rail_art.setAlignment(Qt.AlignmentFlag.AlignCenter)
    side_layout.addWidget(rail_art)
    side_layout.addWidget(label('A place for every detail.', 15, True))
    shell.addWidget(side)
    content = QVBoxLayout(); content.setSpacing(16); shell.addLayout(content, 1)
    heading = label('Small details. Your whole world.', 30, True); content.addWidget(heading)
    subtitle = label('Settings and tools, arranged with a little more care.', 16, muted=True); content.addWidget(subtitle)
    search = QLineEdit(); search.setPlaceholderText('Search settings and native KDE tools...'); search.setAccessibleName('Search all settings'); search.setMinimumHeight(48)
    search.addAction(QIcon(icon('search', 20)), QLineEdit.ActionPosition.LeadingPosition)
    content.addWidget(search)
    scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame); content.addWidget(scroll, 1)
    notice = label('KDE tools underneath. Unavailable or unverified modules stay disabled.', 12, muted=True); content.addWidget(notice)
    grids = []
    card_widgets = []

    def launch(command):
        if not available(command, modules):
            QMessageBox.information(window, TITLE, 'This tool is unavailable or its KDE module could not be verified.'); return
        try: subprocess.Popen(command)
        except OSError: QMessageBox.warning(window, TITLE, 'The tool could not start. No setting was changed by ElTo Control.')

    def action(text, command):
        b = QPushButton(text); b.setMinimumHeight(40); b.setAccessibleName(text)
        b.setEnabled(available(command, modules)); b.clicked.connect(lambda _=False, c=command: launch(c))
        b.setToolTip('Opens an existing tool' if b.isEnabled() else 'Unavailable or not verified on this system')
        return b
    def category(index):
        search.clear(); nav.setCurrentRow(index + 1)
    def frame():
        f = QFrame(); f.setObjectName('card'); f.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        effect = QGraphicsDropShadowEffect(f); effect.setBlurRadius(2); effect.setOffset(2, 4)
        effect.setColor(QColor('#102319' if dark else '#d3dece')); f.setGraphicsEffect(effect); return f

    def well(name, tint):
        w = QLabel(); w.setPixmap(icon(SECTION_ICONS[[s for s, _ in SECTIONS].index(name)] if name in [s for s, _ in SECTIONS] else 'compass', 22))
        w.setFixedSize(44, 44); w.setAlignment(Qt.AlignmentFlag.AlignCenter)
        w.setStyleSheet(f'background: {tint}; border-radius: 12px;')
        return w

    def render(*_):
        query = search.text().strip().casefold(); index = nav.currentRow(); grids.clear(); card_widgets.clear()
        page = QWidget(); lay = QVBoxLayout(page); lay.setContentsMargins(0, 4, 4, 4); lay.setSpacing(20)
        if not query and index == 0:
            heading.setText('Small details. Your whole world.')
            subtitle.setText('Settings and tools, arranged with a little more care.')
            identity = frame(); identity.setObjectName('identity'); il = QHBoxLayout(identity); il.setContentsMargins(24, 20, 24, 20); il.setSpacing(22)
            icol = QVBoxLayout(); icol.setSpacing(8)
            icol.addWidget(label('CLASSIC / EXAMPLE STATE', 12, muted=True))
            icol.addWidget(label('A familiar place, open to change.', 24, True))
            icol.addWidget(label('Preview a world before you make it home.', 15, muted=True))
            icol.addWidget(label('Reported palette: ' + current_palette(), 13, muted=True))
            b = QPushButton('Appearance  >'); b.setObjectName('link'); b.clicked.connect(lambda: category(0)); icol.addWidget(b, alignment=Qt.AlignmentFlag.AlignLeft)
            il.addLayout(icol, 7)
            hero_art = QLabel(); hero_art.setPixmap(QPixmap(str(assets / 'art' / f'atlas-600x286-{mode}.png')).scaledToWidth(300, Qt.TransformationMode.SmoothTransformation))
            hero_art.setAccessibleName('El atlas illustration, decorative'); hero_art.setAlignment(Qt.AlignmentFlag.AlignCenter)
            il.addWidget(hero_art, 3); lay.addWidget(identity)
            grid = QGridLayout(); grid.setSpacing(20); lay.addLayout(grid); grids.append(grid)
            specs = [
                (0, 'Appearance', 'Type, windows and desktop identity', 'Theme / Fonts / Panels'),
                (1, 'System', 'Find the right native settings page', 'Display / Network / Sound'),
                (2, 'Performance', 'Understand before you change', 'Monitor / Power / Effects'),
                (3, 'Software', 'A useful entry point, not a second backend', 'Packages / Updates / Tools'),
            ]
            for pos, (section, name, desc, links) in enumerate(specs):
                card = frame(); cl = QVBoxLayout(card); cl.setContentsMargins(22, 18, 22, 18); cl.setSpacing(10)
                row = QHBoxLayout(); row.addWidget(well(name, tints[name])); row.addWidget(label(name, 22, True), 1)
                b = QPushButton('>'); b.setObjectName('link'); b.setAccessibleName('Open ' + name + ' category'); b.clicked.connect(lambda _=False, i=section: category(i)); row.addWidget(b)
                cl.addLayout(row); cl.addWidget(label(desc, 15, muted=True))
                ruled = QFrame(); ruled.setFrameShape(QFrame.Shape.HLine); ruled.setStyleSheet('color: ' + c['line']); cl.addWidget(ruled)
                cl.addWidget(label(links, 13, muted=True)); grid.addWidget(card, pos // 2, pos % 2); card_widgets.append(card)
            quick = QHBoxLayout(); quick.addWidget(label('Quick actions', 14))
            for title, cmd in [('Display', ['systemsettings', 'kcm_kscreen']), ('Sound', ['systemsettings', 'kcm_pulseaudio']), ('Capture', ['spectacle']), ('System info', ['kinfocenter'])]:
                b = action(title, cmd); b.setObjectName('link'); quick.addWidget(b)
            quick.addStretch(); lay.addLayout(quick)
        else:
            selected = SECTIONS if query else [SECTIONS[max(0, index - 1)]]
            heading.setText('Search settings' if query else selected[0][0])
            subtitle.setText('Matching settings and tools.' if query else selected[0][0] + ' settings and tools.')
            count = 0
            for section, entries in selected:
                for name, cmd in entries:
                    if query and query not in (section + ' ' + name).casefold(): continue
                    count += 1; card = frame(); cl = QVBoxLayout(card); cl.setContentsMargins(20, 14, 20, 14)
                    cl.addWidget(action(name + '  >', cmd)); cl.addWidget(label(section + ' / ' + ('Planned page, not implemented.' if cmd is None else 'Opens an existing tool. Changes need your action there.' if available(cmd, modules) else 'Unavailable here, or module could not be verified.'), 13, muted=True)); lay.addWidget(card)
            if not count: lay.addWidget(label('No settings match. Try a category or another word.', 18, muted=True))
        lay.addStretch()
        old = scroll.takeWidget()
        if old: old.deleteLater()
        scroll.setWidget(page)
        responsive()
    def responsive():
        compact = window.width() < 1120
        for grid in grids:
            for card in card_widgets: grid.removeWidget(card)
            for i, card in enumerate(card_widgets): grid.addWidget(card, i if compact else i // 2, 0 if compact else i % 2)
        heading.setFont(QFont('Lora', 24 if compact else 30))
    window.setStyleSheet(f'''
        QWidget#Control, QScrollArea, QScrollArea>QWidget>QWidget {{background:{c['bg']};}}
        QWidget {{color:{c['ink']};}}
        QLabel {{background:transparent;}}
        QLabel#muted {{color:{c['muted']};}}
        QFrame#Sidebar, QListWidget {{background:{c['paper']};border:1px solid {c['line']};border-radius:16px;}}
        QListWidget {{border:0;}}
        QListWidget::item {{padding:10px 8px;margin:3px;border-radius:10px;color:{c['ink']};}}
        QListWidget::item:selected {{background:{c['mint']};color:{c['ink']};}}
        QListWidget::item:hover {{border:1px solid {c['gold']};}}
        QFrame#card {{background:{c['card']};border:1px solid {c['line']};border-radius:16px;}}
        QFrame#card:hover {{border:2px solid {c['gold']};}}
        QFrame#identity {{background:{c['mint']};border-radius:16px;}}
        QLineEdit, QPushButton {{background:{c['card']};border:1px solid {c['line']};border-radius:9px;padding:9px 14px;}}
        QPushButton:hover {{border:2px solid {c['gold']};}}
        QPushButton#link {{background:transparent;border:0;padding:6px;font-weight:600;color:{c['forest']};}}
        QPushButton:disabled {{color:{c['muted']};background:{c['bg']};}}
        QPushButton:focus, QLineEdit:focus {{border:2px solid {c['gold']};}}
    ''')
    nav.currentRowChanged.connect(render); search.textChanged.connect(render)
    nav.setCurrentRow(0 if args.section is None else args.section + 1)
    window.resize(*map(int, args.size.split('x'))); window.setMinimumSize(860, 600); window.show(); responsive()
    old_resize = window.resizeEvent
    def resized(event):
        old_resize(event); responsive()
    window.resizeEvent = resized
    if args.smoke_test:
        for i in range(len(SECTIONS)):
            nav.setCurrentRow(i + 1); assert heading.text() == SECTIONS[i][0]
        search.setText('zz-no-such-setting'); assert heading.text() == 'Search settings'
        search.clear(); nav.setCurrentRow(0)
        assert not available([sys.executable, '/nonexistent/elto-test.py'])
        print('Control categories, search and guarded availability passed; no tool launched')
        QTimer.singleShot(0, app.quit)
    if args.capture: QTimer.singleShot(300, lambda: (window.grab().save(args.capture), app.quit()))
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
