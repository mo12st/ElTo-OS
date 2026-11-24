#!/usr/bin/env python3
"""Local, non-installing questionnaire preview. No Calamares runtime claim."""
import json
import sys
from model import plan, CATALOG


def main():
    from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel,
                                QCheckBox, QComboBox, QPushButton, QPlainTextEdit,
                                QScrollArea)
    app = QApplication(sys.argv)
    window = QWidget()
    window.setWindowTitle('ElTo setup choices | DRY RUN, no installation')
    root = QVBoxLayout(window)
    title = QLabel('What do you want on your ElTo desktop?')
    title.setStyleSheet('font-size:22px;font-weight:600')
    root.addWidget(title)
    notice = QLabel('Questionnaire prototype only. No disks or packages will change. Calamares integration is untested.')
    notice.setWordWrap(True)
    root.addWidget(notice)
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

    def review():
        result = plan({'groups': [key for key, box in boxes.items() if box.isChecked()],
                       'mode': mode.currentData(), 'language': language.currentData(),
                       'online': online.isChecked()})
        summary.setPlainText(json.dumps(result, indent=2, ensure_ascii=False))

    button.clicked.connect(review)
    window.resize(820, 760)
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
