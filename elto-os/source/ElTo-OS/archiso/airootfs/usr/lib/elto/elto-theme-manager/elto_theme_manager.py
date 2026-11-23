#!/usr/bin/env python3
"""ElTo palette manager preview. No root, browser, login or boot writes."""
import configparser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone

PALETTES = {'Classic': 'ElToClassic', 'Dark fallback': 'ElToDark', 'Light fallback': 'ElToLight'}
PLANNED = 'Flow, Retro 95, 95, Mono, Aero, Retro Aero, Y2K, Unix'


def paths():
    home = Path.home()
    return (Path(os.environ.get('XDG_CONFIG_HOME', home / '.config')) / 'kdeglobals',
            Path(os.environ.get('XDG_STATE_HOME', home / '.local/state')) / 'elto-theme-manager')


def current_scheme(config):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.read(config)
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
        shutil.copy2(config, backup)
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


def window():
    from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QPushButton, QMessageBox
    w = QWidget()
    w.setWindowTitle('ElTo Theme Manager - palette preview')
    lay = QVBoxLayout(w)
    title = QLabel('<h2>Make it yours.</h2>Classic palette preview')
    lay.addWidget(title)
    scope = QLabel('Changes only the current user\'s KDE/Qt colors. Dolphin and other apps that follow system colors can inherit them. This is not a full theme-pack switch.')
    scope.setWordWrap(True); lay.addWidget(scope)
    choices = QComboBox(); choices.addItems(PALETTES); lay.addWidget(choices)
    config, _ = paths()
    status = QLabel('Current palette: ' + (current_scheme(config) or 'unknown'))
    lay.addWidget(status)
    def act(fn, confirmation):
        if QMessageBox.question(w, 'ElTo palette preview', confirmation) != QMessageBox.StandardButton.Yes:
            return
        try:
            fn()
            status.setText('Current palette: ' + current_scheme(config))
            QMessageBox.information(w, 'ElTo', 'Palette confirmed. Some applications may need to reopen. Full VM integration testing is still pending.')
        except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
            QMessageBox.warning(w, 'ElTo', str(error))
    apply_btn = QPushButton('Apply palette')
    apply_btn.clicked.connect(lambda: act(lambda: apply(choices.currentText()), 'Save the current palette and apply this palette? Layout, files, login, boot and browser profiles stay unchanged.'))
    lay.addWidget(apply_btn)
    reset = QPushButton('Restore saved palette')
    reset.clicked.connect(lambda: act(restore, 'Restore the palette saved before the first apply? Other settings will not be restored or overwritten.'))
    lay.addWidget(reset)
    limitations = QLabel('Planned packs: ' + PLANNED + '.\n\nNot managed yet: panel layout, lock/login, boot, icons, wallpaper, terminal profiles, Zen, media-player chrome, reduced motion or system-wide changes.')
    limitations.setWordWrap(True); lay.addWidget(limitations)
    kde = QPushButton('Open KDE Colors')
    kde.setEnabled(shutil.which('systemsettings') is not None)
    kde.clicked.connect(lambda: subprocess.Popen(['systemsettings', 'kcm_colors']))
    lay.addWidget(kde)
    lay.addStretch()
    w.resize(540, 570)
    return w


def main():
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = window(); w.show()
    if '--preview-screenshot' in sys.argv:
        from PyQt6.QtCore import QTimer
        output = sys.argv[sys.argv.index('--preview-screenshot') + 1]
        QTimer.singleShot(250, lambda: (w.grab().save(output), app.quit()))
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
