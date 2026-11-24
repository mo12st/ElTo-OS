#!/usr/bin/env python3
"""ElTo Monitor foundation. Read-only Linux metrics, no process control."""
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


def main():
    import sys
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel,
                                 QTableWidget, QTableWidgetItem, QPushButton,
                                 QHeaderView, QAbstractItemView)
    app = QApplication(sys.argv)
    window = QWidget()
    window.setWindowTitle('ElTo Monitor | read-only foundation')
    layout = QVBoxLayout(window)
    heading = QLabel('ElTo Monitor')
    heading.setStyleSheet('font-size:24px; font-weight:600;')
    layout.addWidget(heading)
    layout.addWidget(QLabel('Live Linux counters, refreshed every 2 seconds. No End Task action yet.'))
    summary = QLabel()
    summary.setWordWrap(True)
    layout.addWidget(summary)
    table = QTableWidget(0, 5)
    table.setHorizontalHeaderLabels(['PID', 'Process', 'UID', 'CPU %', 'Memory (RSS)'])
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
    layout.addWidget(table)
    status = QLabel()
    status.setWordWrap(True)
    layout.addWidget(status)
    pause = QPushButton('Pause updates')
    layout.addWidget(pause)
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
            previous_cpu = current_cpu
        except (OSError, ValueError, IndexError):
            parts.append('CPU: unavailable')
            previous_cpu = None
        try:
            used, total = reader.memory()
            parts.append(f'RAM: {gib(used)} / {gib(total)}')
        except (OSError, ValueError, KeyError):
            parts.append('RAM: unavailable')
        try:
            disk = shutil.disk_usage('/')
            parts.append(f'Root filesystem used: {gib(disk.used)} / {gib(disk.total)}')
        except OSError:
            parts.append('Root filesystem: unavailable')
        temps = reader.temperatures()
        parts.append('Temperature: ' + (', '.join(f'{label}: {v:.1f} C' for label, v in temps)
                                       if temps else 'unavailable (no readable thermal zones)'))
        summary.setText('\n'.join(parts))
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
        previous_time = now
        status.setText(' '.join(errors) + ' CPU per process uses one logical CPU = 100%, so multithreaded tasks can exceed 100%. RSS includes shared pages. Root filesystem may be a live overlay, not a physical drive. Read-only; no signals or privilege escalation.')

    timer = QTimer(window)
    timer.setInterval(2000)
    timer.timeout.connect(refresh)

    def toggle():
        nonlocal prior, previous_cpu, previous_time
        if timer.isActive():
            timer.stop()
            pause.setText('Resume updates (paused)')
        else:
            prior, previous_cpu, previous_time = {}, None, None
            refresh()
            timer.start()
            pause.setText('Pause updates')

    pause.clicked.connect(toggle)
    refresh()
    timer.start()
    window.resize(880, 670)
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
