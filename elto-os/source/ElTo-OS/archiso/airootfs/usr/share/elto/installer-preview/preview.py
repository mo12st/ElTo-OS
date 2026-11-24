#!/usr/bin/env python3
"""Native Qt dry-run journey, no installation or system writes."""
import argparse
import json
import sys
from pathlib import Path
from model import plan, CATALOG

HERE = Path(__file__).resolve().parent
PACK = HERE / 'packs/classic-v2' if (HERE / 'packs/classic-v2').exists() else HERE.parents[3] / 'branding/installer/classic-v2'


def main():
    from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel, QCheckBox,
                                QComboBox, QPushButton, QScrollArea, QHBoxLayout, QFrame,
                                QStackedWidget, QRadioButton, QButtonGroup, QDialog,
                                QPlainTextEdit, QGridLayout)
    from PyQt6.QtGui import QFontDatabase, QFont, QPixmap
    from PyQt6.QtCore import Qt, QTimer
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture')
    parser.add_argument('--appearance', choices=('light', 'dark'), default='light')
    parser.add_argument('--smoke-test', action='store_true')
    parser.add_argument('--page', type=int, choices=(0, 1, 2), default=0)
    parser.add_argument('--width', type=int, default=1600)
    parser.add_argument('--height', type=int, default=1000)
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setStyle('Fusion')
    for font in (Path(__file__).parent / 'assets/fonts').glob('*.ttf'):
        QFontDatabase.addApplicationFont(str(font))
    app.setFont(QFont('Source Sans 3', 13))
    packs = {'light': PACK, 'dark': PACK.parent / 'classic-dark-v1'}
    current = {'pack': packs[args.appearance]}
    t = json.loads((current['pack'] / 'tokens.json').read_text())
    class Backdrop(QWidget):
        def paintEvent(self, event):
            from PyQt6.QtGui import QPainter, QColor
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor(t['bg']))
            painter.setPen(Qt.PenStyle.NoPen)
            dark = appearance.currentData() == 'dark'
            painter.setBrush(QColor('#172f25' if dark else '#d9e6d8'))
            painter.drawEllipse(round(self.width() * .71), -370, 800, 810)
            painter.setBrush(QColor('#1b3026' if dark else '#dae4d0'))
            painter.drawEllipse(-240, round(self.height() * .55), 620, 600)
            painter.end()

    window = Backdrop()
    window.setWindowTitle('ElTo setup | LOCAL DRY RUN, no installation')
    window.setObjectName('Backdrop')
    outer = QVBoxLayout(window)
    outer.setContentsMargins(30, 12, 30, 50)
    outer.setSpacing(12)
    status = QHBoxLayout()
    warning = QLabel('ELTO CLASSIC / LOCAL QT PROTOTYPE / NO INSTALLATION / CALAMARES UNTESTED')
    warning.setObjectName('Notice')
    status.addWidget(warning)
    status.addStretch()
    appearance = QComboBox()
    appearance.addItem('Light', 'light')
    appearance.addItem('Dark', 'dark')
    appearance.setAccessibleName('Preview appearance')
    appearance.setCurrentIndex(0 if args.appearance == 'light' else 1)
    status.addWidget(appearance)
    outer.addLayout(status)
    panel = QFrame()
    panel.setObjectName('Panel')
    outer.addWidget(panel, 1)
    frame = QHBoxLayout(panel)
    frame.setContentsMargins(20, 30, 40, 25)
    frame.setSpacing(42)
    rail = QWidget()
    left = QVBoxLayout(rail)
    left.setContentsMargins(0, 0, 0, 0)
    left.setSpacing(20)
    logo_row = QHBoxLayout()
    logo = QLabel()
    logo_row.addWidget(logo)
    brand = QLabel('ElTo')
    brand.setObjectName('Brand')
    logo_row.addWidget(brand)
    logo_row.addStretch()
    left.addLayout(logo_row)
    motto = QLabel('A place to begin.')
    motto.setObjectName('Motto')
    left.addWidget(motto)
    left.addSpacing(8)
    scene = QLabel()
    scene.setAlignment(Qt.AlignmentFlag.AlignCenter)
    left.addWidget(scene, 1)
    left.addWidget(QLabel("I'm El. ElTo... somewhere"))
    left.addSpacing(28)
    frame.addWidget(rail)
    right = QWidget()
    root = QVBoxLayout(right)
    root.setContentsMargins(0, 0, 0, 0)
    root.setSpacing(20)
    frame.addWidget(right, 1)
    step_row = QHBoxLayout()
    step_row.setSpacing(0)
    steps = []
    for text in ('Welcome', 'Location', 'Keyboard', 'Your setup', 'Disk', 'Account', 'Review', 'Install', 'Finish'):
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setMinimumHeight(54)
        label.setObjectName('Step')
        label.setToolTip('Navigation preview only. Unimplemented stages cannot be skipped or run.')
        step_row.addWidget(label)
        steps.append(label)
    root.addLayout(step_row)

    def line(layout):
        item = QFrame()
        item.setObjectName('Rule')
        item.setFixedHeight(1)
        layout.addWidget(item)

    line(root)
    body_scroll = QScrollArea()
    body_scroll.setWidgetResizable(True)
    body_scroll.setFrameShape(QFrame.Shape.NoFrame)
    stack = QStackedWidget()
    body_scroll.setWidget(stack)
    root.addWidget(body_scroll, 1)

    def text(value, kind=None):
        item = QLabel(value)
        item.setWordWrap(True)
        if kind:
            item.setObjectName(kind)
        return item

    def page(title, sub):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 8, 4, 0)
        layout.setSpacing(18)
        layout.addWidget(text(title, 'Heading'))
        layout.addWidget(text(sub, 'Subtitle'))
        stack.addWidget(widget)
        return layout

    def card(layout, title, desc, icon):
        item = QFrame()
        item.setObjectName('Card')
        row = QHBoxLayout(item)
        row.setContentsMargins(18, 16, 20, 16)
        row.setSpacing(20)
        badge = QLabel(icon)
        badge.setObjectName('Badge')
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedSize(52, 52)
        row.addWidget(badge)
        words = QVBoxLayout()
        words.setSpacing(5)
        words.addWidget(text(title, 'CardTitle'))
        words.addWidget(text(desc, 'Muted'))
        row.addLayout(words, 1)
        layout.addWidget(item)
        return item

    language = QComboBox()
    language.addItem('English', 'en')
    language.addItem('Arabic (Egypt), recorded only', 'ar_EG')
    language.setAccessibleName('Target language preference, recorded only')
    wl = page('A little beginning. A whole world.', 'Welcome to ElTo. Let us make this place yours.')
    hero = QFrame()
    hero.setObjectName('Hero')
    hl = QVBoxLayout(hero)
    hl.setContentsMargins(30, 22, 30, 24)
    hl.addWidget(text("I'm El. ElTo... somewhere", 'HeroHeading'))
    hl.addWidget(text('Choose what belongs. Leave the rest behind.', 'Subtitle'))
    wl.addWidget(hero)
    language_card = card(wl, 'Speak your language', 'UI is English only. Language and keyboard integration pending.', 'Aa')
    language_card.layout().itemAt(1).layout().addWidget(language)
    card(wl, 'Feel at home', 'Accessibility, readable text and a familiar Classic desktop', '+')
    wl.addStretch()
    wl.addWidget(text('Disk changes are reviewed separately before installation.', 'Muted'))
    sl = page('Pack light. Make it yours.', 'Optional apps start off. Choose only what you need.')
    sl.addWidget(text('DESKTOP FEEL', 'Small'))
    mode_row = QHBoxLayout()
    mode_group = QButtonGroup(window)
    normal = QRadioButton('Normal')
    low = QRadioButton('Low-effects')
    normal.setChecked(True)
    mode_group.addButton(normal)
    mode_group.addButton(low)
    for button in (normal, low):
        button.setObjectName('ModeCard')
        mode_row.addWidget(button, 1)
    sl.addLayout(mode_row)
    sl.addWidget(text('Hardware may suggest. You always decide. Low-effects is not benchmarked.', 'Muted'))
    catalog = json.loads(CATALOG.read_text())
    groups = {g['id']: g for g in catalog['groups']}
    boxes = {}
    descriptions = {'study': ('Everyday & study', 'Document reader and calculator'),
                    'development': ('Development', 'Compilers and tools, no automatic services'),
                    'gaming': ('Gaming', 'Optional gaming tools, no silent drivers'),
                    'media': ('Media', 'Optional audio and video apps')}
    bundles = QVBoxLayout()
    bundles.setSpacing(10)
    for key, (title, desc) in descriptions.items():
        item = QFrame()
        item.setObjectName('BundleCard')
        row = QHBoxLayout(item)
        row.setContentsMargins(20, 4, 18, 4)
        box = QCheckBox(title.replace('&', '&&'))
        box.setObjectName('BundleCheck')
        box.setAccessibleDescription(groups[key]['description'])
        box.setToolTip('Candidate packages: ' + ', '.join(groups[key]['packages']))
        boxes[key] = box
        row.addWidget(box, 2)
        row.addWidget(text(desc, 'Muted'), 3)
        bundles.addWidget(item)
    sl.addLayout(bundles)
    details = QPushButton('See exact apps, extra options and unresolved sizes >')
    details.setObjectName('Link')
    sl.addWidget(details)
    sl.addStretch()
    # Less common choices stay available in a native details dialog, not deleted.
    dialog = QDialog(window)
    dialog.setWindowTitle('Candidate packages and unresolved gates, dry run')
    dl = QVBoxLayout(dialog)
    for key in ('bluetooth', 'flatpak'):
        box = QCheckBox(groups[key]['name'])
        boxes[key] = box
        dl.addWidget(box)
    online = QCheckBox('Internet available (simulated choice)')
    dl.addWidget(online)
    raw = QPlainTextEdit()
    raw.setReadOnly(True)
    raw.setAccessibleName('Candidate package plan, sizes unresolved')
    dl.addWidget(raw)
    close = QPushButton('Back to choices')
    close.clicked.connect(dialog.accept)
    dl.addWidget(close)
    dialog.resize(760, 560)

    def result():
        return plan({'groups': [key for key, box in boxes.items() if box.isChecked()],
                     'mode': 'normal' if normal.isChecked() else 'low-effects',
                     'language': language.currentData(), 'online': online.isChecked()})

    def show_details():
        raw.setPlainText(json.dumps(result(), indent=2, ensure_ascii=False))
        dialog.exec()

    details.clicked.connect(show_details)
    rl = page('A clear view before the next step.', 'Prototype summary. No disk has been selected.')
    table = QFrame()
    table.setObjectName('Card')
    grid = QGridLayout(table)
    grid.setContentsMargins(24, 16, 24, 16)
    grid.setHorizontalSpacing(30)
    grid.setVerticalSpacing(0)
    values = []
    for i, key in enumerate(('Desktop', 'Optional bundles', 'Downloads', 'Install size', 'Disk plan')):
        label = text(key, 'Muted')
        label.setMinimumHeight(63)
        value = text('')
        grid.addWidget(label, i * 2, 0)
        grid.addWidget(value, i * 2, 1)
        values.append(value)
        if i < 4:
            rule = QFrame()
            rule.setObjectName('Rule')
            rule.setFixedHeight(1)
            grid.addWidget(rule, i * 2 + 1, 0, 1, 2)
    grid.setColumnMinimumWidth(0, 265)
    grid.setColumnStretch(1, 1)
    rl.addWidget(table)
    caution = QFrame()
    caution.setObjectName('Caution')
    cl = QVBoxLayout(caution)
    cl.setContentsMargins(24, 15, 24, 16)
    cl.addWidget(text('Your files deserve a separate decision.', 'Motto'))
    cl.addWidget(text('Install stays disabled. Disk planning and confirmation are not implemented.'))
    rl.addWidget(caution)
    rl.addStretch()
    line(root)
    footer = QHBoxLayout()
    footer.addWidget(text('Your desktop. Your direction.', 'Muted'), 1)
    back = QPushButton('< Back')
    back.setObjectName('Secondary')
    next_button = QPushButton('Begin >')
    footer.addWidget(back)
    footer.addWidget(next_button)
    root.addLayout(footer)

    def update_scene():
        rail.setVisible(window.width() >= 1150 and window.height() >= 700)
        if window.width() >= 1150 and window.height() >= 700:
            rail.setFixedWidth(round(window.width() * .274))
            pix = QPixmap(str(current['pack'] / 'assets' / f'el-scene-{stack.currentIndex() + 1}.png'))
            size = min(rail.width(), int((window.height() - 395) * 520 / 720))
            scene.setPixmap(pix.scaled(max(1, size), max(1, int(size * 720 / 520)), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        logo_file = 'el-original-dark.png' if appearance.currentData() == 'light' else 'el-night-mint.png'
        pix = QPixmap(str(current['pack'] / 'assets' / logo_file))
        if not pix.isNull():
            # Crop transparent padding in the approved logo, not the silhouette.
            image = pix.toImage()
            from PyQt6.QtGui import QRegion
            region = QRegion(pix.mask())
            pix = pix.copy(region.boundingRect()) if not region.isEmpty() else pix
            logo.setPixmap(pix.scaled(65, 48, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    responsive = {"compact": None}

    def style():
        dark = appearance.currentData() == 'dark'
        card_bg = '#1e362c' if dark else '#ffffff'
        hero_bg = '#254234' if dark else '#e3eddd'
        caution_bg = '#433d29' if dark else '#f5ead0'
        check = (Path(__file__).parent / 'assets' / ('check-dark.svg' if dark else 'check-light.svg')).as_posix()
        sheet = f'''
          QWidget {{color:{t['ink']};font-family:'Source Sans 3';font-size:22px;}}
          QWidget#Backdrop {{background:{t['bg']};}}
          QFrame#Panel {{background:{t['surface']};border-radius:26px;}}
          QScrollArea, QStackedWidget, QStackedWidget>QWidget {{background:transparent;border:0;}}
          QLabel {{background:transparent;}}
          QLabel#Notice {{font-size:18px;}}
          QLabel#Brand {{font-family:Lora;font-size:39px;}}
          QLabel#Motto {{font-family:Lora;font-size:29px;}}
          QLabel#Heading {{font-family:Lora;font-size:42px;}}
          QLabel#Subtitle {{font-size:24px;color:{t['muted']};}}
          QLabel#HeroHeading {{font-family:Lora;font-size:36px;}}
          QLabel#Muted {{color:{t['muted']};font-size:21px;}}
          QLabel#Small {{color:{t['muted']};font-size:19px;}}
          QLabel#Step {{font-size:18px;}}
          QLabel#CardTitle {{font-size:26px;font-weight:600;}}
          QLabel#Badge {{background:{hero_bg};border-radius:12px;font-size:26px;}}
          QFrame#Rule {{background:{t['line']};}}
          QFrame#Hero {{background:{hero_bg};border-radius:18px;}}
          QFrame#Card, QFrame#BundleCard {{background:{card_bg};border:1px solid {t['line']};border-radius:14px;}}
          QFrame#Caution {{background:{caution_bg};border-radius:14px;}}
          QCheckBox {{background:transparent;min-height:48px;spacing:20px;}}
          QCheckBox#BundleCheck {{font-weight:600;}}
          QCheckBox::indicator {{width:24px;height:24px;border:1px solid {t['ink']};background:{card_bg};}}
          QCheckBox::indicator:checked {{image:url({check});}}
          QRadioButton#ModeCard {{background:{card_bg};border:1px solid {t['line']};border-radius:12px;padding:12px 20px;min-height:40px;font-size:27px;}}
          QRadioButton#ModeCard:checked {{background:{t['mint']};}}
          QRadioButton::indicator {{width:22px;height:22px;border:1px solid {t['muted']};border-radius:11px;background:{card_bg};}}
          QRadioButton::indicator:checked {{background:{t['action']};border:4px solid {t['mint']};}}
          QScrollBar:vertical {{background:{t['surface']};width:12px;}}
          QScrollBar::handle:vertical {{background:{t['line']};min-height:30px;border-radius:4px;}}
          QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0;}}
          QComboBox, QPlainTextEdit {{background:{card_bg};color:{t['ink']};border:1px solid {t['line']};border-radius:8px;padding:4px 10px;min-height:30px;}}
          QPushButton {{background:{t['action']};color:{t['surface']};border:1px solid {t['line']};border-radius:10px;min-height:50px;min-width:160px;padding:0 12px;font-size:24px;}}
          QPushButton#Secondary {{background:{card_bg};color:{t['ink']};}}
          QPushButton#Link {{background:transparent;color:{t['ink']};border:0;text-align:left;font-size:21px;}}
          QPushButton:disabled {{background:{t['mint']};color:{t['muted']};}}
          QPushButton:focus, QComboBox:focus, QRadioButton:focus, QCheckBox:focus {{outline:2px solid {t['ink']};}}
        '''
        compact = window.width() < 1250 or window.height() < 850
        responsive['compact'] = compact
        if compact:
            import re
            sheet = re.sub(r'(\d+)px', lambda match: str(max(1, round(int(match[1]) * .76))) + 'px', sheet)
            outer.setContentsMargins(18, 10, 18, 18)
            frame.setContentsMargins(18, 18, 18, 18)
            root.setSpacing(12)
            for label in steps:
                label.setMinimumHeight(40)
        else:
            outer.setContentsMargins(30, 12, 30, 50)
            frame.setContentsMargins(20, 30, 40, 25)
            root.setSpacing(20)
            for label in steps:
                label.setMinimumHeight(54)
        window.setStyleSheet(sheet)

    def go(index):
        stack.setCurrentIndex(index)
        for i, label in enumerate(steps):
            label.setStyleSheet(f"background:{t['mint'] if i == (0, 3, 6)[index] else 'transparent'};border-radius:9px;")
        back.setVisible(index > 0)
        next_button.setText(('Begin >', 'Review >', 'Install')[index])
        next_button.setEnabled(index < 2)
        if index == 2:
            selected = [box.text() for box in boxes.values() if box.isChecked()]
            for label, value in zip(values, ['Classic / ' + ('Normal effects' if normal.isChecked() else 'Low-effects, unbenchmarked'),
                                           ', '.join(selected) or 'None selected',
                                           'Unresolved optional downloads' if selected else 'No optional bundles requested',
                                           'Waiting for package resolution', 'Not selected, disk workflow not implemented']):
                label.setText(value)
        update_scene()

    def change_appearance():
        current['pack'] = packs[appearance.currentData()]
        t.clear()
        t.update(json.loads((current['pack'] / 'tokens.json').read_text()))
        style()
        window.update()
        go(stack.currentIndex())

    appearance.currentIndexChanged.connect(change_appearance)
    back.clicked.connect(lambda: go(max(0, stack.currentIndex() - 1)))
    next_button.clicked.connect(lambda: go(min(2, stack.currentIndex() + 1)))
    original_resize = window.resizeEvent

    def resize(event):
        original_resize(event)
        compact = window.width() < 1250 or window.height() < 850
        if responsive['compact'] != compact:
            style()
        update_scene()

    window.resizeEvent = resize
    style()
    window.resize(args.width, args.height)
    go(args.page)
    window.show()
    update_scene()
    if args.smoke_test:
        assert not any(box.isChecked() for box in boxes.values())
        boxes['gaming'].setChecked(True)
        appearance.setCurrentIndex(1 - appearance.currentIndex())
        assert boxes['gaming'].isChecked()
        go(2)
        assert 'Gaming' in values[1].text() and not next_button.isEnabled()
        assert result()['dry_run'] is True
        go(1)
        assert boxes['gaming'].isChecked()
        print('Qt interaction smoke passed')
        QTimer.singleShot(0, app.quit)
    if args.capture:
        def capture():
            window.grab().save(args.capture)
            app.quit()
        QTimer.singleShot(400, capture)
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
