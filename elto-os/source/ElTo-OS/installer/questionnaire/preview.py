#!/usr/bin/env python3
"""Local, non-installing questionnaire preview. No Calamares runtime claim."""
import json
import sys
from pathlib import Path
from model import plan, CATALOG


def main():
    from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel,
                                QCheckBox, QComboBox, QPushButton, QPlainTextEdit,
                                QScrollArea, QHBoxLayout, QFrame)
    from PyQt6.QtGui import QFontDatabase, QFont, QPixmap
    app = QApplication(sys.argv)
    assets = Path(__file__).resolve().parents[4] / 'branding/installer/classic-v1'
    for font in (Path(__file__).parent / 'assets/fonts').glob('*.ttf'):
        QFontDatabase.addApplicationFont(str(font))
    body_font = QFont('Source Sans 3', 12)
    body_font.setWeight(QFont.Weight.Medium)
    app.setFont(body_font)
    window = QWidget()
    window.setWindowTitle('ElTo setup choices | DRY RUN, no installation')
    window.setObjectName('ElToQuestionnaire')
    frame = QHBoxLayout(window)
    frame.setContentsMargins(0, 0, 0, 0)
    frame.setSpacing(0)
    rail = QFrame()
    rail.setObjectName('ElToSidebar')
    rail.setFixedWidth(160)
    rail_layout = QVBoxLayout(rail)
    rail_layout.setContentsMargins(16, 24, 16, 20)
    logo = QLabel()
    pix = QPixmap(str(assets / 'el-snail-trimmed.png'))
    if not pix.isNull():
        from PyQt6.QtCore import Qt
        logo.setPixmap(pix.scaled(90, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    rail_layout.addWidget(logo)
    brand = QLabel('ElTo')
    brand.setFont(QFont('Lora', 23))
    rail_layout.addWidget(brand)
    rail_layout.addWidget(QLabel('A place to begin.'))
    for step in ['01 Welcome', '02 Your setup', '03 Review']:
        label = QLabel(step)
        label.setMinimumHeight(44)
        if step.startswith('02'):
            label.setObjectName('CurrentStep')
        rail_layout.addWidget(label)
    rail_layout.addStretch()
    disclaimer = QLabel('DRY RUN ONLY\nNo installation')
    disclaimer.setWordWrap(True)
    rail_layout.addWidget(disclaimer)
    frame.addWidget(rail)
    content = QWidget()
    root = QVBoxLayout(content)
    root.setContentsMargins(20, 20, 20, 16)
    root.setSpacing(9)
    frame.addWidget(content)
    window.setStyleSheet("""
      QWidget#ElToQuestionnaire {background:#f9fcf9;color:#174639;}
      QFrame#ElToSidebar {background:#d3e6d9;color:#174639;border-right:1px solid #aacbb6;}
      QLabel {color:#174639;font-weight:600;}
      QLabel#CurrentStep {background:#c8e1d1;border-radius:8px;padding-left:6px;}
      QComboBox, QPlainTextEdit, QScrollArea {background:#f9fcf9;color:#174639;border:1px solid #aacbb6;border-radius:6px;}
      QComboBox {min-height:36px;padding:4px;font-weight:600;}
      QPushButton {font-weight:600;background:#174639;color:#f9fcf9;border:1px solid #174639;border-radius:7px;min-height:44px;padding:0 12px;}
      QPushButton:focus, QComboBox:focus, QPlainTextEdit:focus, QCheckBox:focus {border:2px solid #174639;}
      QPushButton:disabled {background:#dce5df;color:#4b685b;}
      QCheckBox {font-weight:600;min-height:38px;color:#174639;}
      QCheckBox::indicator {width:20px;height:20px;}
    """)
    title = QLabel('What do you want on your ElTo desktop?')
    title.setFont(QFont('Lora', 22))
    title.setWordWrap(True)
    root.addWidget(title)
    notice = QLabel('Questionnaire prototype only. No disks or packages will change. Calamares integration is untested.')
    notice.setWordWrap(True)
    root.addWidget(notice)
    notice.setStyleSheet('color:#174639;font-size:12px')
    language = QComboBox()
    language.addItem('English', 'en')
    language.addItem('Arabic (Egypt), intended ElTo language', 'ar_EG')
    root.addWidget(language)
    root.addWidget(QLabel('Language selection is recorded only; this prototype UI is not translated yet.'))
    mode = QComboBox()
    mode.addItem('Normal desktop', 'normal')
    mode.addItem('Low-effects desktop, planned and not benchmarked', 'low-effects')
    root.addWidget(mode)
    root.addWidget(QLabel('Classic is the only base theme candidate. Other themes remain unvalidated.'))
    root.addWidget(QLabel('Optional bundles, all off by default:'))
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    choices = QWidget()
    choices.setStyleSheet('background:#f9fcf9;')
    layout = QVBoxLayout(choices)
    boxes = {}
    for group in json.loads(CATALOG.read_text())['groups']:
        box = QCheckBox(group['name'])
        boxes[group['id']] = box
        layout.addWidget(box)
        label = QLabel(group['description'] + '\nPackages: ' + ', '.join(group['packages']))
        label.setWordWrap(True)
        layout.addWidget(label)
    scroll.setWidget(choices)
    root.addWidget(scroll)
    online = QCheckBox('Internet available for optional downloads (simulated choice)')
    root.addWidget(online)
    button = QPushButton('Review choices, no installation')
    root.addWidget(button)
    summary = QPlainTextEdit()
    summary.setReadOnly(True)
    summary.setPlaceholderText('Summary will show base candidates, optional packages and unresolved gates. No Install button exists.')
    summary.setMaximumHeight(160)
    root.addWidget(summary)
    footer = QLabel("I'm El. ElTo... somewhere")
    footer.setStyleSheet('font-size:12px;color:#174639')
    root.addWidget(footer)

    def review():
        result = plan({'groups': [key for key, box in boxes.items() if box.isChecked()],
                       'mode': mode.currentData(), 'language': language.currentData(),
                       'online': online.isChecked()})
        summary.setPlainText(json.dumps(result, indent=2, ensure_ascii=False))

    button.clicked.connect(review)
    window.resize(1024, 768)
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
