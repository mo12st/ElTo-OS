#!/usr/bin/env python3
"""ElTo Monitor foundation. Read-only Linux metrics, no process control.
Classic v12 UI: designed honest empty states; charts and rows appear only
from real samples."""
from dataclasses import dataclass
from pathlib import Path
import os
import shutil
import time


@dataclass(frozen=True)
class Process:
    pid: int
    start_ticks: int
    name: str
    uid: int | None
    ticks: int
    rss_bytes: int


def cpu_times(text):
    values = [int(v) for v in text.splitlines()[0].split()[1:]]
    if len(values) < 4:
        raise ValueError('Incomplete CPU counters')
    # guest/guest_nice are already included in user/nice.
    return sum(values[:8]), values[3] + (values[4] if len(values) > 4 else 0)


def cpu_percent(previous, current):
    if previous is None:
        return None
    total = current[0] - previous[0]
    idle = current[1] - previous[1]
    if total <= 0 or idle < 0 or idle > total:
        return None
    return 100 * (total - idle) / total


def memory_info(text):
    fields = {}
    for line in text.splitlines():
        key, _, value = line.partition(':')
        if value.strip():
            fields[key] = int(value.split()[0]) * 1024
    total, available = fields['MemTotal'], fields.get('MemAvailable')
    if total <= 0 or available is None or not 0 <= available <= total:
        raise ValueError('Memory availability not reported')
    return total - available, total


def process_info(text, uid=None, page_size=4096):
    # comm may contain spaces and parentheses. Fields follow its final ')'.
    left, right = text.index('('), text.rindex(')')
    pid = int(text[:left].strip())
    fields = text[right + 1:].split()
    return Process(pid, int(fields[19]), text[left + 1:right], uid,
                   int(fields[11]) + int(fields[12]),
                   max(0, int(fields[21])) * page_size)


def process_cpu(previous, current, elapsed, hz):
    if (previous is None or elapsed <= 0 or hz <= 0 or
            previous.start_ticks != current.start_ticks):
        return None
    ticks = current.ticks - previous.ticks
    return 100 * ticks / hz / elapsed if ticks >= 0 else None


class Reader:
    def __init__(self, proc='/proc', thermal='/sys/class/thermal'):
        self.proc, self.thermal = Path(proc), Path(thermal)
        self.page_size = os.sysconf('SC_PAGE_SIZE')

    def cpu(self):
        return cpu_times((self.proc / 'stat').read_text())

    def memory(self):
        return memory_info((self.proc / 'meminfo').read_text())

    def processes(self):
        result, skipped = {}, 0
        for entry in self.proc.iterdir():
            if not entry.name.isdigit():
                continue
            try:
                process = process_info((entry / 'stat').read_text(),
                                       entry.stat().st_uid, self.page_size)
                result[process.pid] = process
            except (OSError, ValueError, IndexError):
                skipped += 1  # exited/hidden processes are normal, never invented
        return result, skipped

    def temperatures(self):
        result = []
        for entry in sorted(self.thermal.glob('thermal_zone*')):
            try:
                value = int((entry / 'temp').read_text()) / 1000
                label = (entry / 'type').read_text().strip()
                if -50 <= value <= 200:
                    result.append((label, value))
            except (OSError, ValueError):
                continue
        return result


def gib(value):
    return f'{value / 1024 ** 3:.2f} GiB'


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
    import sys
    import argparse
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QIcon, QFontDatabase
    from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel,
                                 QTableWidget, QTableWidgetItem, QPushButton,
                                 QHeaderView, QAbstractItemView, QHBoxLayout,
                                 QFrame, QLineEdit, QListWidget, QGraphicsDropShadowEffect, QButtonGroup)
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture')
    parser.add_argument('--dark', action='store_true')
    parser.add_argument('--light', action='store_true')
    parser.add_argument('--size', default='1450x880')
    parser.add_argument('--filter', default='')
    parser.add_argument('--smoke-test', action='store_true')
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    import json
    from PyQt6.QtGui import QFont, QPainter, QPen, QColor, QPixmap
    from PyQt6.QtCore import QPointF
    from PyQt6.QtWidgets import QGridLayout, QScrollArea
    assets = Path(__file__).resolve().parents[2] / 'elto-welcome/assets'
    if not assets.exists(): assets = Path('/usr/share/elto/welcome')
    for font in (assets / 'fonts').glob('*.ttf'): QFontDatabase.addApplicationFont(str(font))
    app.setFont(QFont('Source Sans 3', 13))
    dark = args.dark or (app.palette().window().color().lightness() < 128 and not args.light)
    c = json.loads((assets / 'tokens.json').read_text())['dark' if dark else 'light']
    mode = 'dark' if dark else 'light'

    def icon(name, size=22):
        return svg_pixmap(assets / 'icons' / f'{name}-{mode}.svg', size)

    window = QWidget()
    window.setWindowIcon(QIcon.fromTheme("elto"))
    window.setObjectName('Monitor'); window.setWindowTitle('ElTo Monitor | read-only')
    shell = QVBoxLayout(window); shell.setContentsMargins(28, 24, 28, 24); shell.setSpacing(18)
    def label(text, size=16, serif=False, muted=False):
        l = QLabel(text); l.setWordWrap(True); l.setFont(QFont('Lora' if serif else 'Source Sans 3', size))
        if muted: l.setObjectName('muted')
        return l
    title_row = QHBoxLayout(); heading = label('A clear view of what is running.', 29, True); title_row.addWidget(heading, 1)
    pill = label('', 12); pill.setObjectName('pill'); pill.setStyleSheet(
        f'background:{c["mint"]};color:{c["forest"]};border-radius:11px;padding:6px 12px;font-weight:600;')
    title_row.addWidget(pill)
    search = QLineEdit(); search.setPlaceholderText('Filter process or PID...'); search.setAccessibleName('Filter live processes'); search.setFixedWidth(270)
    search.addAction(QIcon(icon('search', 18)), QLineEdit.ActionPosition.LeadingPosition)
    title_row.addWidget(search); shell.addLayout(title_row)
    intro = label('Live overview / sampled every 2 seconds / read-only', 14, muted=True); shell.addWidget(intro)
    tabs = QHBoxLayout(); tab_group = QButtonGroup(window); tab_group.setExclusive(True)
    for name in ('Overview', 'Processes', 'Resources', 'History'):
        b = QPushButton(name); b.setCheckable(True); b.setChecked(name == 'Overview'); b.setObjectName('tab'); tabs.addWidget(b); tab_group.addButton(b)
        def focus_section(_=False, title=name):
            process_card.setVisible(title in ('Overview', 'Processes')); inspector.setVisible(title in ('Overview', 'History'))
            (table.setFocus() if title == 'Processes' else history.setFocus())
            intro.setText({'Overview': 'Live overview / sampled every 2 seconds / read-only',
                           'Processes': 'Live process list / filter and inspect / read-only',
                           'Resources': 'Live system resources / sampled every 2 seconds',
                           'History': 'CPU history / last minute / starts empty'}[title])
        b.clicked.connect(focus_section)
    tabs.addStretch(); shell.addLayout(tabs)
    metrics = QGridLayout(); metrics.setSpacing(18); shell.addLayout(metrics)
    metric_values = []; metric_notes = []; metric_cards = []
    metric_icons = ('chip', 'package', 'folder', 'display')
    for i, title in enumerate(('CPU', 'MEMORY', 'ROOT FILESYSTEM', 'TEMPERATURE')):
        card = QFrame(); card.setObjectName('card'); card.setMinimumHeight(142); cl = QVBoxLayout(card); cl.setContentsMargins(20, 16, 20, 16)
        top = QHBoxLayout()
        well = QLabel(); well.setObjectName('well'); well.setPixmap(icon(metric_icons[i], 20)); well.setFixedSize(38, 38); well.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top.addWidget(well); top.addWidget(label(title, 12, muted=True), 1); cl.addLayout(top)
        value = label('Sampling...', 24, True); value.setMinimumHeight(46); cl.addWidget(value)
        note = label('Waiting for readings', 12, muted=True); cl.addWidget(note)
        metrics.addWidget(card, 0, i); metric_values.append(value); metric_notes.append(note); metric_cards.append(card)
        effect = QGraphicsDropShadowEffect(card); effect.setBlurRadius(2); effect.setOffset(2, 4)
        effect.setColor(QColor('#102319' if dark else '#d3dece')); card.setGraphicsEffect(effect)
    body = QHBoxLayout(); body.setSpacing(20); shell.addLayout(body, 1)
    process_card = QFrame(); process_card.setObjectName('card'); process_layout = QVBoxLayout(process_card); process_layout.setContentsMargins(18, 16, 18, 16)
    phead = QHBoxLayout()
    pwell = QLabel(); pwell.setObjectName('well'); pwell.setPixmap(icon('terminal', 20)); pwell.setFixedSize(38, 38); pwell.setAlignment(Qt.AlignmentFlag.AlignCenter)
    phead.addWidget(pwell); phead.addWidget(label('Processes', 23, True), 1); process_layout.addLayout(phead)
    empty = QFrame(); empty_layout = QVBoxLayout(empty); empty_layout.setContentsMargins(24, 30, 24, 30); empty_layout.setSpacing(12)
    empty_icon = QLabel(); empty_icon.setPixmap(icon('terminal', 44)); empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
    empty_layout.addWidget(empty_icon)
    empty_title = label('A quiet list is better than made-up activity.', 20, True); empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
    empty_layout.addWidget(empty_title)
    empty_note = label('The process list appears here when the reader connects.\nNo task is ended from this view.', 14, muted=True)
    empty_note.setAlignment(Qt.AlignmentFlag.AlignCenter); empty_layout.addWidget(empty_note)
    process_layout.addWidget(empty, 1)
    table = QTableWidget(0, 5); table.setHorizontalHeaderLabels(['PID', 'Process', 'UID', 'CPU %', 'Memory (RSS)'])
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers); table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents); table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
    table.verticalHeader().setVisible(False); table.setShowGrid(False); table.setAccessibleName('Read-only live process list')
    table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    process_layout.addWidget(table, 1); body.addWidget(process_card, 7)
    inspector = QFrame(); inspector.setObjectName('card'); inspector.setMinimumWidth(260); inspector.setMaximumWidth(380)
    inspect_layout = QVBoxLayout(inspector); inspect_layout.setContentsMargins(20, 18, 20, 18); inspect_layout.setSpacing(12)
    bridge = QLabel(); bridge.setPixmap(QPixmap(str(assets / 'art' / f'bridge-538x192-{mode}.png')).scaledToWidth(240, Qt.TransformationMode.SmoothTransformation))
    bridge.setAccessibleName('El on a bridge beside an empty lantern, decorative')
    bridge.setAlignment(Qt.AlignmentFlag.AlignCenter)
    bridge.setStyleSheet(f'border:1px solid {c["line"]};border-radius:10px;')
    inspect_layout.addWidget(bridge)
    bridge_note = label('Charts appear only after samples arrive.', 12, muted=True)
    bridge_note.setAlignment(Qt.AlignmentFlag.AlignCenter); inspect_layout.addWidget(bridge_note)
    inspect_layout.addWidget(label('CPU / last minute', 21, True))
    class History(QWidget):
        def __init__(self):
            super().__init__(); self.samples = []; self.setMinimumHeight(112); self.setAccessibleName('Live CPU history, begins empty')
        def add(self, value):
            self.samples.append(value); self.samples = self.samples[-30:]; self.update()
        def paintEvent(self, event):
            p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
            w, h = self.width(), self.height(); p.setPen(QPen(QColor(c['line']), 1))
            for i in range(5): p.drawLine(8, int(15 + (h - 40) * i / 4), w - 8, int(15 + (h - 40) * i / 4))
            p.setPen(QColor(c['muted'])); p.drawText(8, 12, '100%'); p.drawText(8, h - 4, '0%'); p.drawText(w - 40, h - 4, 'now')
            p.setPen(QPen(QColor(c['forest']), 2.5))
            # Samples remain right-aligned on a fixed sixty-second axis.
            for i in range(1, len(self.samples)):
                a, b = self.samples[i - 1:i + 1]
                if a is None or b is None: continue
                x1 = 8 + (w - 16) * (30 - len(self.samples) + i - 1) / 29; x2 = 8 + (w - 16) * (30 - len(self.samples) + i) / 29
                p.drawLine(QPointF(x1, 15 + (h - 40) * (1 - a / 100)), QPointF(x2, 15 + (h - 40) * (1 - b / 100)))
    history = History(); inspect_layout.addWidget(history)
    waiting = label('Waiting for the first signal', 13, muted=True)
    waiting.setAlignment(Qt.AlignmentFlag.AlignCenter); inspect_layout.addWidget(waiting)
    inspect_layout.addWidget(label('Selected process', 18, True))
    detail = label('Select a process to inspect its identity. No signal is sent.', 14, muted=True); inspect_layout.addWidget(detail); inspect_layout.addStretch()
    pause = QPushButton('Pause updates'); pause.setMinimumHeight(42)
    body.addWidget(inspector, 3)
    compact_detail = label('Select a process to inspect its identity.', 13, muted=True); shell.addWidget(compact_detail)
    footer = QHBoxLayout(); status = label('', 12, muted=True); footer.addWidget(status, 1); footer.addWidget(pause); shell.addLayout(footer)
    summary = QLabel(); summary.hide()
    nav = QListWidget(); nav.addItems(['Overview', 'Processes', 'Storage']); nav.hide()
    window.setStyleSheet(f'''
        QWidget#Monitor {{background:{c['bg']};}} QWidget {{color:{c['ink']};}}
        QLabel {{background:transparent;}} QLabel#muted {{color:{c['muted']};}}
        QLabel#well {{background:{c['mint']};border-radius:11px;}}
        QFrame#card {{background:{c['card']};border:1px solid {c['line']};border-radius:16px;}}
        QTableWidget {{background:{c['card']};border:0;selection-background-color:{c['mint']};selection-color:{c['ink']};}}
        QTableWidget::item {{padding:8px;border-bottom:1px solid {c['line']};}}
        QHeaderView::section {{background:{c['card']};color:{c['muted']};border:0;padding:8px;}}
        QLineEdit,QPushButton {{background:{c['card']};border:1px solid {c['line']};border-radius:9px;padding:10px;}}
        QPushButton#tab {{background:transparent;border:0;padding:6px 12px;text-align:left;border-radius:8px;}}
        QPushButton#tab:checked {{font-weight:600;background:{c['mint']};}}
        QPushButton:hover {{border:2px solid {c['gold']};}}
        QLineEdit:focus,QPushButton:focus {{border:2px solid {c['gold']};}}
    ''')
    def filter_rows():
        query = search.text().strip().casefold()
        for row in range(table.rowCount()):
            values = [table.item(row, col).text().casefold() for col in (0, 1)
                      if table.item(row, col) is not None]
            table.setRowHidden(row, bool(query) and not any(query in value for value in values))

    def selection():
        row = table.currentRow()
        if row >= 0 and table.item(row, 0) and table.item(row, 1):
            detail.setText('Selected: ' + table.item(row, 1).text() + ' / PID ' +
                           table.item(row, 0).text() + '. Read-only, no End Task action.')
        else:
            detail.setText('Select a process to inspect its identity. No signal is sent.')

    original_selection = selection
    def selection():
        original_selection(); compact_detail.setText(detail.text())
    search.textChanged.connect(filter_rows)
    table.itemSelectionChanged.connect(selection)
    reader, prior, previous_cpu = Reader(), {}, None
    previous_time = None
    hz = os.sysconf('SC_CLK_TCK')

    def refresh():
        nonlocal prior, previous_cpu, previous_time
        errors, parts = [], []
        now = time.monotonic()
        elapsed = now - previous_time if previous_time is not None else 0
        try:
            current_cpu = reader.cpu()
            value = cpu_percent(previous_cpu, current_cpu)
            parts.append('CPU: sampling...' if value is None else f'CPU: {value:.1f}%')
            metric_values[0].setText('Sampling...' if value is None else f'{value:.1f}%')
            metric_notes[0].setText(f'{os.cpu_count() or 0} logical CPUs')
            history.add(value)
            previous_cpu = current_cpu
        except (OSError, ValueError, IndexError):
            parts.append('CPU: unavailable')
            metric_values[0].setText('Unavailable'); history.add(None)
            previous_cpu = None
        try:
            used, total = reader.memory()
            parts.append(f'RAM: {gib(used)} / {gib(total)}')
            metric_values[1].setText(gib(used)); metric_notes[1].setText('of ' + gib(total))
        except (OSError, ValueError, KeyError):
            parts.append('RAM: unavailable'); metric_values[1].setText('Unavailable'); metric_notes[1].setText('Waiting for memory readings')
        try:
            disk = shutil.disk_usage('/')
            parts.append(f'Root filesystem used: {gib(disk.used)} / {gib(disk.total)}')
            metric_values[2].setText(gib(disk.used)); metric_notes[2].setText('Used / may be live overlay')
        except OSError:
            parts.append('Root filesystem: unavailable'); metric_values[2].setText('Unavailable'); metric_notes[2].setText('Waiting for storage readings')
        temps = reader.temperatures()
        parts.append('Temperature: ' + (', '.join(f'{label}: {v:.1f} C' for label, v in temps)
                                       if temps else 'unavailable (no readable thermal zones)'))
        metric_values[3].setText(f'{temps[0][1]:.1f} C' if temps else 'Unavailable')
        metric_notes[3].setText(temps[0][0] if temps else 'No readable thermal zones')
        summary.setText('\n'.join(parts))
        waiting.setVisible(sum(1 for s in history.samples if s is not None) < 2)
        selected_pid = table.item(table.currentRow(), 0)
        selected_pid = selected_pid.text() if selected_pid else None
        try:
            processes, skipped = reader.processes()
            rows = sorted(processes.values(), key=lambda p: (-p.rss_bytes, p.pid))
            table.setRowCount(len(rows))
            for row, process in enumerate(rows):
                cpu = process_cpu(prior.get(process.pid), process, elapsed, hz)
                values = (str(process.pid), process.name,
                          str(process.uid) if process.uid is not None else 'unavailable',
                          f'{cpu:.1f}' if cpu is not None else 'sampling', gib(process.rss_bytes))
                for col, value in enumerate(values):
                    table.setItem(row, col, QTableWidgetItem(value))
                if str(process.pid) == selected_pid:
                    table.selectRow(row)
            prior = processes
            errors.append(f'{len(rows)} readable processes; {skipped} exited or inaccessible.')
        except OSError:
            table.setRowCount(0)
            prior = {}
            errors.append('Process list unavailable.')
        empty.setVisible(table.rowCount() == 0)
        table.setVisible(table.rowCount() > 0)
        previous_time = now
        filter_rows()
        selection()
        status.setText(' '.join(errors) + ' CPU per process uses one logical CPU = 100%, so multithreaded tasks can exceed 100%. RSS includes shared pages. Root filesystem may be a live overlay, not a physical drive. Read-only; no signals or privilege escalation.')

    timer = QTimer(window)
    timer.setInterval(2000)
    timer.timeout.connect(refresh)

    def toggle():
        nonlocal prior, previous_cpu, previous_time
        if timer.isActive():
            timer.stop()
            pause.setText('Resume updates (paused)')
            pill.setText('PAUSED')
        else:
            prior, previous_cpu, previous_time = {}, None, None
            refresh()
            timer.start()
            pause.setText('Pause updates')
            pill.setText('LIVE / 2S SAMPLES')

    pause.clicked.connect(toggle)
    pill.setText('LIVE / 2S SAMPLES')
    refresh()
    timer.start()
    window.resize(*map(int, args.size.split('x')))
    window.setMinimumSize(920, 680)
    table.setMinimumHeight(110)
    def responsive():
        compact = window.width() < 1180
        short = window.height() < 820
        shell.setSpacing(12 if short else 18)
        history.setMinimumHeight(112 if short else 170)
        detail.setFont(QFont('Source Sans 3', 12 if short else 14))
        inspect_layout.setSpacing(8 if short else 12)
        bridge.setVisible(not short)
        bridge_note.setVisible(not short)
        inspector.setVisible(not compact); compact_detail.setVisible(compact)
        heading.setFont(QFont('Lora', 23 if compact else 29))
        for i, card in enumerate(metric_cards):
            metrics.removeWidget(card); card.setMinimumHeight(96 if compact or short else 142)
            metric_values[i].setFont(QFont('Lora', 19 if compact or short else 24)); metric_values[i].setMinimumHeight(30 if compact or short else 46)
            metric_notes[i].setVisible(not compact)
            card.layout().setContentsMargins(16, 10 if compact else 16, 16, 10 if compact else 16)
        for i, card in enumerate(metric_cards): metrics.addWidget(card, i // 2 if compact else 0, i % 2 if compact else i)
    old_resize = window.resizeEvent
    def resized(event):
        old_resize(event); responsive()
    window.resizeEvent = resized
    responsive()
    window.show()
    search.setText(args.filter)
    if args.smoke_test:
        search.setText('zzzz-elto-no-match')
        assert all(table.isRowHidden(row) for row in range(table.rowCount()))
        search.clear()
        assert all(not table.isRowHidden(row) for row in range(table.rowCount()))
        assert history.samples
        if table.rowCount():
            table.selectRow(0); selection(); assert 'PID' in detail.text()
        toggle()
        assert not timer.isActive()
        toggle()
        assert timer.isActive()
        print('Monitor filter/selection/history/pause smoke passed; read-only')
        QTimer.singleShot(0, app.quit)
    if args.capture:
        QTimer.singleShot(2300, lambda: (window.grab().save(args.capture), app.quit()))
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
