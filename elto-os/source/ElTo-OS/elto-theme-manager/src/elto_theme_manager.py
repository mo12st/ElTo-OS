#!/usr/bin/env python3
"""ElTo palette manager preview, Classic v12 UI. No root, browser, login or boot writes.
Story (visited worlds) is kept strictly separate from palette availability."""
import configparser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone

PALETTES = {'Classic': 'ElToClassic', 'Dark fallback': 'ElToDark', 'Light fallback': 'ElToLight'}
PLANNED = 'Flow, Retro 95, 95 Faithful, Mono, Aero, Retro Aero Pearl, Y2K, Unix'

# Visited-in-story worlds and their journal subtitles. Concept only, never
# proof of installation. Thumbnails reuse the existing concept wallpapers.
WORLDS = [
    ('Flow', 'The quiet current', 'flow'),
    ('Retro 95', 'The playful grid', 'retro95'),
    ('95 Faithful', 'The familiar room', None),
    ('Aero', 'The glass horizon', 'aero'),
    ('Retro Aero Pearl', 'The floating garden', 'retroaero'),
    ('Y2K', 'The signal city', None),
    ('Mono', 'The room of light', None),
    ('Unix', 'The amber outpost', None),
]


def paths():
    home = Path.home()
    return (Path(os.environ.get('XDG_CONFIG_HOME', home / '.config')) / 'kdeglobals',
            Path(os.environ.get('XDG_STATE_HOME', home / '.local/state')) / 'elto-theme-manager')


def current_scheme(config):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    dirs = os.environ.get('XDG_CONFIG_DIRS', '/etc/xdg').split(':')
    parser.read([str(Path(d) / 'kdeglobals') for d in reversed(dirs)] + [str(config)])
    return parser.get('General', 'ColorScheme', fallback='')


def change(scheme, runner=subprocess.run):
    tool = shutil.which('plasma-apply-colorscheme')
    if not tool:
        raise RuntimeError('Plasma color tool is unavailable. No changes were made.')
    if not scheme or '/' in scheme or '\n' in scheme:
        raise RuntimeError('The previous palette cannot be identified. Use KDE Colors to choose one.')
    result = runner([tool, scheme], capture_output=True, text=True, timeout=15)
    if result.returncode:
        raise RuntimeError('Plasma could not apply the palette. Check KDE Colors. ' + result.stderr[-400:])
    config, _ = paths()
    if current_scheme(config) != scheme:
        raise RuntimeError('Plasma did not confirm the selected palette in kdeglobals. Check KDE Colors.')


def apply(label):
    config, state = paths()
    previous = current_scheme(config)
    if not previous:
        raise RuntimeError('Current palette is unknown. Choose a palette in KDE Colors first; nothing changed.')
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    # Never replace a pending restore point with another apply.
    record = state / 'previous.json'
    if not record.exists():
        backup = state / 'kdeglobals.before'
        if config.exists():
            shutil.copy2(config, backup)
        else:
            backup.write_text('# User config absent; palette inherited through XDG defaults.\n')
        backup.chmod(0o600)
        record.write_text(json.dumps({'scheme': previous, 'saved_at': datetime.now(timezone.utc).isoformat()}))
        record.chmod(0o600)
    change(PALETTES[label])


def restore():
    _, state = paths()
    record = state / 'previous.json'
    if not record.exists():
        raise RuntimeError('There is no saved palette to restore.')
    change(json.loads(record.read_text())['scheme'])
    record.unlink()
    # Keep the raw backup for manual recovery. Never overwrite whole live config.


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


def window():
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont, QIcon, QFontDatabase, QPixmap, QColor
    from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QLabel,
        QPushButton, QComboBox, QMessageBox, QScrollArea, QDialog, QGraphicsDropShadowEffect, QSizePolicy)
    assets = Path(__file__).resolve().parents[2] / 'elto-welcome/assets'
    if not assets.exists(): assets = Path('/usr/share/elto/welcome')
    for font in (assets / 'fonts').glob('*.ttf'): QFontDatabase.addApplicationFont(str(font))
    w = QWidget()
    w.setWindowIcon(QIcon.fromTheme("elto"))
    w.setObjectName('Themes'); w.setWindowTitle('ElTo Theme Center | palette preview')
    dark = '--dark' in sys.argv or (w.palette().window().color().lightness() < 128 and '--light' not in sys.argv)
    c = json.loads((assets / 'tokens.json').read_text())['dark' if dark else 'light']
    mode = 'dark' if dark else 'light'
    w.setFont(QFont('Source Sans 3', 13))
    root = QVBoxLayout(w); root.setContentsMargins(28, 24, 28, 24); root.setSpacing(18)
    def label(text, size=16, serif=False, muted=False):
        l = QLabel(text); l.setWordWrap(True); l.setFont(QFont('Lora' if serif else 'Source Sans 3', size))
        if muted: l.setObjectName('muted')
        return l
    row = QHBoxLayout(); row.addWidget(label('The worlds El remembers.', 30, True), 1)
    gallery = QPushButton('Gallery'); gallery.setObjectName('primary')
    atlas = QPushButton('Map >')
    row.addWidget(gallery); row.addWidget(atlas); root.addLayout(row)
    root.addWidget(label('A field journal of visited places, not a list of unlocked rewards.', 16, muted=True))
    scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame); root.addWidget(scroll, 1)
    page = QWidget(); lay = QVBoxLayout(page); lay.setSpacing(20); lay.setContentsMargins(0, 0, 4, 0); scroll.setWidget(page)

    # Featured story hero, with availability kept visibly separate.
    hero = QFrame(); hero.setObjectName('hero'); hl = QHBoxLayout(hero); hl.setContentsMargins(26, 22, 26, 22); hl.setSpacing(24)
    info = QVBoxLayout(); info.setSpacing(8)
    info.addWidget(label('FEATURED STORY / CLASSIC', 12, muted=True))
    info.addWidget(label('The mint home', 30, True))
    info.addWidget(label('El found a little place where any beginning could grow.', 17, muted=True))
    info.addWidget(label('Visited in the story. Availability is a separate check.', 13, muted=True))
    rule = QFrame(); rule.setFrameShape(QFrame.Shape.HLine); rule.setStyleSheet('color: ' + c['line']); info.addWidget(rule)
    config, state = paths(); scheme = current_scheme(config)
    info.addWidget(label('YOUR REPORTED PALETTE', 12, muted=True))
    status = label(scheme or 'Not reported', 22, True); info.addWidget(status)
    choices = QComboBox(); choices.addItems(PALETTES); choices.setMaximumWidth(270); info.addWidget(choices)
    actions = QHBoxLayout(); preview = QPushButton('Preview world'); apply_btn = QPushButton('Apply palette')
    actions.addWidget(preview); actions.addWidget(apply_btn); info.addLayout(actions)
    hl.addLayout(info, 7)
    art = QLabel(); art.setPixmap(QPixmap(str(assets / 'art' / f'atlas-600x286-{mode}.png')).scaledToWidth(320, Qt.TransformationMode.SmoothTransformation))
    art.setAccessibleName('El atlas illustration, decorative'); art.setAlignment(Qt.AlignmentFlag.AlignCenter)
    hl.addWidget(art, 3); lay.addWidget(hero)

    def show_preview():
        dialog = QDialog(w); dialog.setWindowTitle('Color preview, no changes'); dl = QVBoxLayout(dialog)
        dl.addWidget(label(choices.currentText() + ' / color preview', 23, True))
        dl.addWidget(label('This preview does not apply colors, wallpaper or layout.', 14, muted=True))
        file = PALETTES[choices.currentText()]
        paths_to_try = [Path('/usr/share/color-schemes') / (file + '.colors'), Path(__file__).resolve().parents[2] / 'plasma/color-schemes' / (file + '.colors')]
        cp = configparser.ConfigParser(interpolation=None, strict=False); cp.optionxform = str
        selected = next((p for p in paths_to_try if p.is_file()), None)
        if selected:
            cp.read(selected)
            for title, section, key in [('Window', 'Colors:Window', 'BackgroundNormal'), ('Text', 'Colors:Window', 'ForegroundNormal'), ('Selection', 'Colors:Selection', 'BackgroundNormal')]:
                value = cp.get(section, key, fallback='')
                try:
                    parts = [int(x) for x in value.split(',')]; assert len(parts) == 3 and all(0 <= x <= 255 for x in parts)
                    swatch = label(title + ' / ' + value, 16); swatch.setStyleSheet('background:rgb(' + value + ');color:' + ('#193f33' if sum(parts) > 390 else '#ffffff') + ';padding:18px;border:1px solid ' + c['line']); dl.addWidget(swatch)
                except (ValueError, AssertionError): dl.addWidget(label(title + ': unavailable', 14))
        else: dl.addWidget(label('Palette file is not installed here. Nothing changed.', 15))
        close = QPushButton('Close preview'); close.clicked.connect(dialog.accept); dl.addWidget(close); dialog.exec()
    preview.clicked.connect(show_preview)

    def act(fn, confirmation):
        if QMessageBox.question(w, 'ElTo palette preview', confirmation) != QMessageBox.StandardButton.Yes: return
        try:
            fn(); status.setText(current_scheme(config) or 'Not reported')
            QMessageBox.information(w, 'ElTo', 'Palette confirmed in KDE settings. Some apps may need to reopen.')
        except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error: QMessageBox.warning(w, 'ElTo', str(error))
    apply_btn.clicked.connect(lambda: act(lambda: apply(choices.currentText()), 'Save the current palette and apply this palette? Layout, files, login, boot and browser profiles stay unchanged.'))
    apply_btn.setEnabled(bool(shutil.which('plasma-apply-colorscheme')) and bool(scheme))
    if not apply_btn.isEnabled(): apply_btn.setToolTip('Requires installed Plasma color tool and a known current palette')
    reset = QPushButton('Restore saved palette'); reset.setEnabled((state / 'previous.json').is_file()); reset.clicked.connect(lambda: act(restore, 'Restore the saved palette only?')); actions.addWidget(reset)

    head = QHBoxLayout(); head.addWidget(label('Postcards from elsewhere', 24, True), 1)
    head.addWidget(label('Visited / story history', 13, muted=True)); lay.addLayout(head)
    caption = label('World journal concepts / not installed theme packs', 14, muted=True); lay.addWidget(caption)
    cards = QGridLayout(); cards.setSpacing(18); lay.addLayout(cards); widgets = []

    def story(name, subtitle, thumb):
        dialog = QDialog(w); dialog.setWindowTitle(name + ' / story postcard'); dl = QVBoxLayout(dialog)
        if thumb:
            image = QLabel(); image.setPixmap(QPixmap(str(assets / ('concept-' + thumb + '.png'))).scaledToWidth(420, Qt.TransformationMode.SmoothTransformation))
            image.setAccessibleName(name + ' concept artwork, not installed'); dl.addWidget(image)
        dl.addWidget(label(name, 24, True)); dl.addWidget(label(subtitle, 16, muted=True))
        dl.addWidget(label('Visited in the story. This is a concept postcard, not an installed palette; nothing here applies or unlocks anything.', 14, muted=True))
        close = QPushButton('Close'); close.clicked.connect(dialog.accept); dl.addWidget(close); dialog.exec()

    for i, (name, story_sub, thumb) in enumerate(WORLDS):
        card = QFrame(); card.setObjectName('card'); card.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        cl = QVBoxLayout(card); cl.setContentsMargins(14, 12, 14, 14); cl.setSpacing(8)
        if thumb:
            image = QLabel(); image.setPixmap(QPixmap(str(assets / ('concept-' + thumb + '.png'))).scaledToWidth(240, Qt.TransformationMode.SmoothTransformation))
            image.setAccessibleName(name + ' concept artwork, not installed')
            image.setStyleSheet(f'border:1px solid {c["line"]};border-radius:8px;')
            image.setAlignment(Qt.AlignmentFlag.AlignCenter)
            stamp = QLabel('POSTCARD / CONCEPT', image)
            stamp.setStyleSheet(f'background:{c["mint"]};color:{c["forest"]};border-radius:7px;padding:3px 7px;font-size:10px;font-weight:600;')
            stamp.move(8, 8); stamp.adjustSize()
            cl.addWidget(image)
        cl.addWidget(label(name, 21, True)); cl.addWidget(label(story_sub, 14, muted=True))
        b = QPushButton('Read && preview >'); b.setObjectName('cardlink')
        b.clicked.connect(lambda _=False, n=name, s=story_sub, t=thumb: story(n, s, t))
        cl.addWidget(b, alignment=Qt.AlignmentFlag.AlignLeft)
        effect = QGraphicsDropShadowEffect(card); effect.setBlurRadius(2); effect.setOffset(2, 4)
        effect.setColor(QColor('#102319' if dark else '#d3dece')); card.setGraphicsEffect(effect)
        cards.addWidget(card, i // 4, i % 4); widgets.append(card)
    lay.addWidget(label('Preview never installs or applies. Visited is story history, never proof of installation. This app does not change login, boot, browser profiles or panel layout.', 12, muted=True))

    def mode_layout(map_mode):
        caption.setText('Map view / the same world records as a route index, not real locations' if map_mode else 'World journal concepts / not installed theme packs')
        for i, card in enumerate(widgets):
            cards.removeWidget(card)
            cards.addWidget(card, i if map_mode else i // (2 if w.width() < 1150 else 4), 0 if map_mode else i % (2 if w.width() < 1150 else 4))
    gallery.clicked.connect(lambda: mode_layout(False)); atlas.clicked.connect(lambda: mode_layout(True))
    w.setStyleSheet(f'''
      QWidget#Themes,QScrollArea,QScrollArea>QWidget>QWidget {{background:{c['bg']};}}
      QWidget {{color:{c['ink']};}} QLabel {{background:transparent;}} QLabel#muted {{color:{c['muted']};}}
      QFrame#hero {{background:{c['mint']};border-radius:18px;}}
      QFrame#card {{background:{c['card']};border:1px solid {c['line']};border-radius:16px;}}
      QFrame#card:hover {{border:2px solid {c['gold']};}}
      QPushButton,QComboBox {{background:{c['card']};border:1px solid {c['line']};border-radius:9px;padding:10px 14px;}}
      QPushButton#primary {{background:{c['forest']};color:{c['on']};border-color:{c['forest']};font-weight:600;}}
      QPushButton#cardlink {{background:transparent;border:0;text-align:left;font-weight:600;color:{c['forest']};padding:6px 0 0 0;}}
      QPushButton:hover {{border:2px solid {c['gold']};}}
      QPushButton:disabled {{color:{c['muted']};background:{c['bg']};}}
      QPushButton:focus,QComboBox:focus {{border:2px solid {c['gold']};}}
    ''')
    w.resize(1450, 900); w.setMinimumSize(880, 640)
    old_resize = w.resizeEvent
    def resized(event):
        old_resize(event); art.setVisible(w.width() >= 1150); mode_layout(False)
    w.resizeEvent = resized
    return w


def main():
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv); w = window(); w.show()
    if '--smoke-test' in sys.argv:
        from PyQt6.QtCore import QTimer
        from PyQt6.QtWidgets import QPushButton
        for b in w.findChildren(QPushButton):
            if b.text() in ('Gallery', 'Map >'): b.click()
        print('Theme gallery/journal navigation passed; no palette applied')
        QTimer.singleShot(0, app.quit)
    if '--preview-screenshot' in sys.argv:
        from PyQt6.QtCore import QTimer
        output = sys.argv[sys.argv.index('--preview-screenshot') + 1]
        if '--compact' in sys.argv: w.resize(1024, 768)
        QTimer.singleShot(250, lambda: (w.grab().save(output), app.quit()))
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
