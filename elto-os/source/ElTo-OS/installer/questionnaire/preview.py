#!/usr/bin/env python3
"""Non-installing native Qt prototype. No disk/package operations or VM claims."""
import argparse
import json
import sys
from pathlib import Path
from model import plan, CATALOG

PACK = Path(__file__).resolve().parents[4] / 'branding/installer/classic-v2'


def main():
    from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel, QCheckBox,
                                QComboBox, QPushButton, QPlainTextEdit, QScrollArea,
                                QHBoxLayout, QFrame, QStackedWidget)
    from PyQt6.QtGui import QFontDatabase, QFont, QPixmap
    from PyQt6.QtCore import Qt, QTimer
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture')
    parser.add_argument('--smoke-test', action='store_true')
    parser.add_argument('--appearance', choices=('light', 'dark'), default='light')
    parser.add_argument('--page', type=int, choices=(0, 1, 2), default=0)
    parser.add_argument('--width', type=int, default=1024)
    parser.add_argument('--height', type=int, default=768)
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    for font in (Path(__file__).parent / 'assets/fonts').glob('*.ttf'):
        QFontDatabase.addApplicationFont(str(font))
    body = QFont('Source Sans 3', 12)
    body.setWeight(QFont.Weight.Medium)
    app.setFont(body)
    packs = {'light': PACK, 'dark': PACK.parent / 'classic-dark-v1'}
    current = {'pack': packs[args.appearance]}
    tokens = json.loads((current['pack'] / 'tokens.json').read_text())
    window = QWidget()
    window.setObjectName('ElToQuestionnaire')
    window.setWindowTitle('ElTo setup journey | DRY RUN, no installation')
    root = QVBoxLayout(window)
    root.setContentsMargins(22, 18, 22, 16)
    root.setSpacing(12)
    top = QHBoxLayout()
    brand = QLabel('ElTo')
    brand.setFont(QFont('Lora', 24))
    top.addWidget(brand)
    top.addStretch()
    appearance = QComboBox()
    appearance.addItem('Light', 'light')
    appearance.addItem('Dark', 'dark')
    appearance.setAccessibleName('Preview appearance')
    appearance.setCurrentIndex(0 if args.appearance == 'light' else 1)
    top.addWidget(appearance)
    steps = []
    for text in ('1 Welcome', '2 Your setup', '3 Review'):
        label = QLabel(text)
        label.setMinimumHeight(44)
        top.addWidget(label)
        steps.append(label)
    root.addLayout(top)
    notice = QLabel('DRY RUN ONLY. No disks or packages will change. Calamares integration is untested.')
    notice.setWordWrap(True)
    root.addWidget(notice)
    row = QHBoxLayout()
    scene = QLabel()
    scene.setAlignment(Qt.AlignmentFlag.AlignCenter)
    scene.setMinimumWidth(0)
    row.addWidget(scene, 2)
    card = QFrame()
    card.setObjectName('ContentCard')
    content = QVBoxLayout(card)
    content.setContentsMargins(22, 18, 22, 18)
    stack = QStackedWidget()
    content.addWidget(stack)
    row.addWidget(card, 3)
    root.addLayout(row, 1)

    def heading(text):
        label = QLabel(text)
        label.setFont(QFont('Lora', 24))
        label.setWordWrap(True)
        return label

    def paragraph(text):
        label = QLabel(text)
        label.setWordWrap(True)
        return label

    welcome = QWidget()
    wl = QVBoxLayout(welcome)
    wl.addStretch()
    wl.addWidget(heading('A place to begin.'))
    wl.addWidget(paragraph('El is ready for a new journey. Choose what belongs on your desktop, and leave the rest behind.'))
    wl.addWidget(paragraph('This is a safe questionnaire prototype, not an installer. The next steps record choices and show unresolved requirements only.'))
    wl.addStretch()
    stack.addWidget(welcome)
    setup = QWidget()
    sl = QVBoxLayout(setup)
    sl.setContentsMargins(0, 0, 0, 0)
    sl.addWidget(heading('Pack light. Make it yours.'))
    language = QComboBox()
    language.addItem('English', 'en')
    language.addItem('Arabic (Egypt), planned', 'ar_EG')
    language.setAccessibleName('Target language, recorded only')
    sl.addWidget(language)
    mode = QComboBox()
    mode.addItem('Normal desktop', 'normal')
    mode.addItem('Low-effects desktop, not benchmarked', 'low-effects')
    mode.setAccessibleName('Desktop effects preference, recorded only')
    sl.addWidget(mode)
    sl.addWidget(paragraph('Language and mode are recorded, not applied. UI is English only. Classic is the only base theme candidate.'))
    sl.addWidget(paragraph('Optional bundles, all off by default:'))
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    choices = QWidget()
    cl = QVBoxLayout(choices)
    boxes = {}
    for group in json.loads(CATALOG.read_text())['groups']:
        box = QCheckBox(group['name'])
        box.setAccessibleDescription(group['description'])
        boxes[group['id']] = box
        cl.addWidget(box)
        cl.addWidget(paragraph(group['description'] + '\nCandidate packages: ' + ', '.join(group['packages'])))
    cl.addStretch()
    scroll.setWidget(choices)
    sl.addWidget(scroll, 1)
    online = QCheckBox('Internet available (simulated choice)')
    sl.addWidget(online)
    stack.addWidget(setup)
    review_page = QWidget()
    rl = QVBoxLayout(review_page)
    rl.setContentsMargins(0, 0, 0, 0)
    rl.addWidget(heading('Check the map.'))
    rl.addWidget(paragraph('No disk plan, account setup or destructive-change confirmation exists here. Installation is unavailable. Package sizes and dependency resolution remain unverified.'))
    summary = QPlainTextEdit()
    summary.setReadOnly(True)
    summary.setAccessibleName('Read-only plan with unresolved gates')
    rl.addWidget(summary, 1)
    blocked = QPushButton('Install unavailable, prototype only')
    blocked.setEnabled(False)
    rl.addWidget(blocked)
    stack.addWidget(review_page)
    footer = QHBoxLayout()
    tagline = QLabel("I'm El. ElTo... somewhere")
    footer.addWidget(tagline)
    footer.addStretch()
    back = QPushButton('Back')
    next_button = QPushButton('Choose my setup')
    footer.addWidget(back)
    footer.addWidget(next_button)
    root.addLayout(footer)
    t = tokens

    def apply_style():
        window.setStyleSheet(f'''
      QWidget {{color:{t['ink']};background:{t['bg']};}}
      QFrame#ContentCard, QStackedWidget, QStackedWidget QWidget {{background:{t['surface']};}}
      QFrame#ContentCard {{border:1px solid {t['line']};border-radius:16px;}}
      QLabel {{background:transparent;}}
      QComboBox, QPlainTextEdit, QScrollArea {{background:{t['surface']};color:{t['ink']};border:1px solid {t['line']};border-radius:6px;}}
      QComboBox {{min-height:38px;padding:3px 8px;}}
      QPlainTextEdit {{padding:6px;font-size:13px;}}
      QPushButton {{background:{t['action']};color:{t['surface']};border:1px solid {t['action']};border-radius:8px;min-height:44px;padding:0 12px;font-weight:600;}}
      QPushButton:disabled {{background:{t['mint']};color:{t['muted']};border-color:{t['line']};}}
      QPushButton:focus, QComboBox:focus, QPlainTextEdit:focus, QCheckBox:focus {{border:2px solid {t['ink']};}}
      QCheckBox {{min-height:44px;background:transparent;}}
      QCheckBox::indicator {{width:22px;height:22px;border:1px solid {t['muted']};border-radius:3px;background:{t['surface']};}}
      QCheckBox::indicator:checked {{image:url({(Path(__file__).parent / 'assets' / ('check-dark.svg' if appearance.currentData() == 'dark' else 'check-light.svg')).as_posix()});}}
    ''')
    original_resize = window.resizeEvent

    def update_scene():
        # Illustration yields space before the real controls, never squeeze forms.
        visible = window.width() >= 1150 and window.height() >= 700
        scene.setVisible(visible)
        if visible:
            pix = QPixmap(str(current['pack'] / 'assets' / f'el-scene-{stack.currentIndex() + 1}.png'))
            scene.setPixmap(pix.scaled(max(120, int(window.width() * .34)), max(120, window.height() - 210), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def resize(event):
        original_resize(event)
        update_scene()

    window.resizeEvent = resize

    def go(index):
        stack.setCurrentIndex(index)
        for i, label in enumerate(steps):
            label.setStyleSheet(f"background:{t['mint'] if i == index else t['bg']};padding:0 10px;border-radius:8px;")
        back.setEnabled(index > 0)
        next_button.setText(('Choose my setup', 'Review choices', 'Review complete')[index])
        next_button.setEnabled(index < 2)
        if index == 2:
            result = plan({'groups': [key for key, box in boxes.items() if box.isChecked()],
                           'mode': mode.currentData(), 'language': language.currentData(),
                           'online': online.isChecked()})
            summary.setPlainText(json.dumps(result, indent=2, ensure_ascii=False))
        update_scene()

    def change_appearance():
        current['pack'] = packs[appearance.currentData()]
        t.clear()
        t.update(json.loads((current['pack'] / 'tokens.json').read_text()))
        apply_style()
        go(stack.currentIndex())

    appearance.currentIndexChanged.connect(change_appearance)
    apply_style()
    back.clicked.connect(lambda: go(max(0, stack.currentIndex() - 1)))
    next_button.clicked.connect(lambda: go(min(2, stack.currentIndex() + 1)))
    window.resize(args.width, args.height)
    go(args.page)
    window.show()
    if args.smoke_test:
        assert not any(box.isChecked() for box in boxes.values())
        boxes['gaming'].setChecked(True)
        appearance.setCurrentIndex(1 - appearance.currentIndex())
        assert boxes['gaming'].isChecked()
        go(2)
        assert '"dry_run": true' in summary.toPlainText()
        assert not blocked.isEnabled()
        go(1)
        assert boxes['gaming'].isChecked()
        print('Qt interaction smoke passed: navigation, selection, appearance, disabled install')
        QTimer.singleShot(0, app.quit)
    if args.capture:
        def capture():
            window.grab().save(args.capture)
            app.quit()
        QTimer.singleShot(300, capture)
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
