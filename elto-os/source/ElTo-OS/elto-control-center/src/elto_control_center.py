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


def current_palette():
    import configparser
    from pathlib import Path
    parser = configparser.ConfigParser(interpolation=None)
    try:
        import os
        dirs=os.environ.get('XDG_CONFIG_DIRS','/etc/xdg').split(':')
        parser.read([str(Path(d)/'kdeglobals') for d in reversed(dirs)] + [str(Path(os.environ.get('XDG_CONFIG_HOME',Path.home()/'.config'))/'kdeglobals')])
        return parser.get('General', 'ColorScheme', fallback='Not reported')
    except configparser.Error:
        return 'Not reported'


def main():
    import argparse
    import json
    from pathlib import Path
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QFont, QIcon, QFontDatabase, QPixmap, QColor
    from PyQt6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout, QLabel,
        QLineEdit, QListWidget, QMessageBox, QPushButton, QScrollArea, QVBoxLayout, QWidget, QGraphicsDropShadowEffect)
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture')
    parser.add_argument('--section', type=int, choices=range(len(SECTIONS)), default=None)
    parser.add_argument('--smoke-test', action='store_true')
    parser.add_argument('--dark', action='store_true')
    parser.add_argument('--size', default='1380x850')
    args = parser.parse_args()
    app = QApplication([sys.argv[0]]); app.setApplicationName('elto-control')
    assets = Path(__file__).resolve().parents[2] / 'elto-welcome/assets'
    if not assets.exists(): assets = Path('/usr/share/elto/welcome')
    for font in (assets/'fonts').glob('*.ttf'): QFontDatabase.addApplicationFont(str(font))
    app.setFont(QFont('Source Sans 3', 13))
    c = json.loads((assets/'tokens.json').read_text())['dark' if args.dark or app.palette().window().color().lightness()<128 else 'light']
    modules = discover_modules()
    window = QWidget();
    window.setWindowIcon(QIcon.fromTheme("elto"))
    window.setObjectName('Control'); window.setWindowTitle('ElTo Control')
    shell = QHBoxLayout(window); shell.setContentsMargins(18, 22, 18, 22); shell.setSpacing(26)
    side = QFrame(); side.setObjectName('Sidebar'); side.setFixedWidth(218)
    side_layout = QVBoxLayout(side); side_layout.setContentsMargins(18, 22, 18, 22)
    def label(text, size=17, serif=False, muted=False):
        l = QLabel(text); l.setWordWrap(True); l.setFont(QFont('Lora' if serif else 'Source Sans 3', size))
        if muted: l.setObjectName('muted')
        return l
    side_layout.addWidget(label('Control', 30, True)); side_layout.addSpacing(20)
    nav = QListWidget(); nav.setAccessibleName('Settings categories'); nav.addItem('○   Overview')
    for mark,(section,_) in zip(('A','S','P','+','›'),SECTIONS):nav.addItem(mark+'   '+section)
    side_layout.addWidget(nav, 1)
    snail=QLabel();snail.setPixmap(QPixmap(str(assets/'el-original.png')).scaledToWidth(58,Qt.TransformationMode.SmoothTransformation));snail.setAccessibleName('El snail mark');side_layout.addWidget(snail)
    side_layout.addWidget(label('Keep it yours.', 19, True)); shell.addWidget(side)
    content = QVBoxLayout(); content.setSpacing(18); shell.addLayout(content, 1)
    heading = label('A little control. A lot of calm.', 30, True); content.addWidget(heading)
    search = QLineEdit(); search.setPlaceholderText('Search settings, tools and shortcuts...'); search.setAccessibleName('Search all settings'); search.setMinimumHeight(48); content.addWidget(search)
    scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame); content.addWidget(scroll, 1)
    notice = label('KDE tools underneath. Unavailable or unverified modules stay disabled.', 12, muted=True); content.addWidget(notice)
    grids=[]
    card_widgets=[]
    def launch(command):
        if not available(command, modules):
            QMessageBox.information(window, TITLE, 'This tool is unavailable or its KDE module could not be verified.'); return
        try: subprocess.Popen(command)
        except OSError: QMessageBox.warning(window, TITLE, 'The tool could not start. No setting was changed by ElTo Control.')

    def action(text, command):
        b=QPushButton(text); b.setMinimumHeight(40); b.setAccessibleName(text)
        b.setEnabled(available(command, modules)); b.clicked.connect(lambda _=False,c=command: launch(c))
        b.setToolTip('Opens an existing tool' if b.isEnabled() else 'Unavailable or not verified on this system')
        return b
    def category(index):
        search.clear(); nav.setCurrentRow(index+1)
    def frame():
        f=QFrame();f.setObjectName('card');effect=QGraphicsDropShadowEffect(f);effect.setBlurRadius(2);effect.setOffset(2,4);effect.setColor(QColor('#102319' if args.dark else '#d3dece'));f.setGraphicsEffect(effect);return f
    def render(*_):
        query=search.text().strip().casefold(); index=nav.currentRow(); grids.clear(); card_widgets.clear()
        page=QWidget(); lay=QVBoxLayout(page); lay.setContentsMargins(0, 4, 4, 4); lay.setSpacing(20)
        if not query and index==0:
            heading.setText('A little control. A lot of calm.')
            identity=frame(); identity.setObjectName('identity'); il=QVBoxLayout(identity); il.setContentsMargins(24,20,24,20)
            il.addWidget(label('DESKTOP APPEARANCE',12,muted=True))
            il.addWidget(label('A familiar place, with room to change.',24,True))
            il.addWidget(label('Reported palette: '+current_palette(),15,muted=True))
            b=QPushButton('Appearance  >'); b.clicked.connect(lambda:category(0)); il.addWidget(b,alignment=Qt.AlignmentFlag.AlignRight); lay.addWidget(identity)
            grid=QGridLayout(); grid.setSpacing(20); lay.addLayout(grid); grids.append(grid)
            specs=[(0,'Aa','Appearance','Theme, type and window details'),(1,'S','System','Storage, accounts and system tools'),(2,'P','Performance','Power and live Monitor'),(3,'+','Software','Open your package tools')]
            for pos,(section,symbol,name,desc) in enumerate(specs):
                card=frame(); cl=QVBoxLayout(card); cl.setContentsMargins(22,18,22,18); cl.setSpacing(12)
                row=QHBoxLayout(); badge=label(symbol,20); badge.setObjectName('badge'); badge.setFixedWidth(48); row.addWidget(badge); row.addWidget(label(name,23,True),1)
                b=QPushButton('>');b.setObjectName('link'); b.setAccessibleName('Open '+name+' category'); b.clicked.connect(lambda _=False,i=section:category(i)); row.addWidget(b)
                cl.addLayout(row); cl.addWidget(label(desc,16,muted=True)); grid.addWidget(card,pos//2,pos%2); card_widgets.append(card)
            quick=QHBoxLayout(); quick.addWidget(label('Quick actions',14))
            for title,cmd in [('Display',['systemsettings','kcm_kscreen']),('Sound',['systemsettings','kcm_pulseaudio']),('Capture',['spectacle']),('System info',['kinfocenter'])]:
                b=action(title,cmd);b.setObjectName('link');quick.addWidget(b)
            lay.addLayout(quick)
        else:
            selected=SECTIONS if query else [SECTIONS[max(0,index-1)]]
            heading.setText('Search settings' if query else selected[0][0])
            count=0
            for section,entries in selected:
                for name,cmd in entries:
                    if query and query not in (section+' '+name).casefold():continue
                    count+=1; card=frame(); cl=QVBoxLayout(card); cl.setContentsMargins(20,14,20,14)
                    cl.addWidget(action(name+'  >',cmd)); cl.addWidget(label(section+' / '+('Planned page, not implemented.' if cmd is None else 'Opens an existing tool. Changes need your action there.' if available(cmd,modules) else 'Unavailable here, or module could not be verified.'),13,muted=True)); lay.addWidget(card)
            if not count:lay.addWidget(label('No settings match. Try a category or another word.',18,muted=True))
        lay.addStretch()
        old=scroll.takeWidget()
        if old:old.deleteLater()
        scroll.setWidget(page)
        responsive()
    def responsive():
        compact=window.width()<1120
        for grid in grids:
            for card in card_widgets:grid.removeWidget(card)
            for i,card in enumerate(card_widgets):grid.addWidget(card,i if compact else i//2,0 if compact else i%2)
        heading.setFont(QFont('Lora',24 if compact else 30))
    window.setStyleSheet(f'''
        QWidget#Control, QScrollArea, QScrollArea>QWidget>QWidget {{background:{c['surface']};}}
        QWidget {{color:{c['ink']};}}
        QLabel {{background:transparent;}}
        QLabel#muted {{color:{c['muted']};}}
        QFrame#Sidebar, QListWidget {{background:{c['mint']};border:0;border-radius:16px;}}
        QListWidget::item {{padding:14px 10px;margin:3px;}}
        QListWidget::item:selected {{background:{c['surface']};color:{c['ink']};border-radius:10px;}}
        QFrame#card {{background:{c['card']};border:1px solid {c['line']};border-radius:16px;}}
        QFrame#identity {{background:{c['mint']};border-radius:16px;}}
        QLabel#badge {{background:{c['mint']};padding:8px;border-radius:10px;}}
        QLineEdit, QPushButton {{background:{c['card']};border:1px solid {c['line']};border-radius:9px;padding:9px 14px;}}
        QPushButton#link {{background:transparent;border:0;padding:6px;}}
        QPushButton:disabled {{color:{c['muted']};background:{c['bg']};}}
        QPushButton:focus, QLineEdit:focus {{border:2px solid {c['gold']};}}
    ''')
    nav.currentRowChanged.connect(render); search.textChanged.connect(render)
    nav.setCurrentRow(0 if args.section is None else args.section+1)
    window.resize(*map(int,args.size.split('x')));window.setMinimumSize(860,600);window.show();responsive()
    old_resize=window.resizeEvent
    def resized(event):
        old_resize(event);responsive()
    window.resizeEvent=resized
    if args.smoke_test:
        for i in range(len(SECTIONS)):
            nav.setCurrentRow(i+1);assert heading.text()==SECTIONS[i][0]
        search.setText('zz-no-such-setting');assert heading.text()=='Search settings'
        search.clear();nav.setCurrentRow(0)
        assert not available([sys.executable,'/nonexistent/elto-test.py'])
        print('Control categories, search and guarded availability passed; no tool launched')
        QTimer.singleShot(0,app.quit)
    if args.capture:QTimer.singleShot(300,lambda:(window.grab().save(args.capture),app.quit()))
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
