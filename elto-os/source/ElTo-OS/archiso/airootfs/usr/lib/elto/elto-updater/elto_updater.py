#!/usr/bin/env python3
"""ElTo Update Manager (Phase 4 scaffold).

Status: SCAFFOLD. What works: read-only update check (checkupdates for
pacman, flatpak remote-ls for Flatpak) and update history from pacman's log.
What is intentionally missing (see documentation/DESIGN-apps.md):
applying updates with automatic pre/post snapshots, reboot-required
detection, rollback. Those land only after the Phase 5 bootable-snapshot
mechanism is chosen and tested (documentation/DESIGN-snapshots.md).

Rules honored here (spec section 7): never run two package managers at
once, never replace pacman, report errors plainly.
"""
import shutil
import subprocess
import sys
from datetime import datetime

TITLE = "ElTo Update Manager"


def check_pacman_updates():
    tool = shutil.which("checkupdates")
    if not tool:
        return None, "checkupdates (pacman-contrib) not installed."
    proc = subprocess.run([tool], capture_output=True, text=True, timeout=120)
    if proc.returncode == 0:
        return proc.stdout.strip().splitlines(), None
    if proc.returncode == 2:
        return [], None  # no updates
    return None, proc.stderr.strip() or "checkupdates failed."


def check_flatpak_updates():
    if not shutil.which("flatpak"):
        return [], None
    proc = subprocess.run(["flatpak", "remote-ls", "--updates"],
                          capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        return None, proc.stderr.strip() or "flatpak check failed."
    return [l for l in proc.stdout.strip().splitlines() if l], None


def update_history(limit=40):
    rows = []
    try:
        with open("/var/log/pacman.log", errors="replace") as fh:
            for line in fh:
                if " starting full system upgrade" in line or "[ALPM] transaction started" in line:
                    rows.append(line.strip())
    except OSError:
        pass
    return rows[-limit:]


def main():
    from PyQt6.QtWidgets import (QApplication, QLabel, QListWidget,
                                 QPushButton, QTabWidget, QVBoxLayout, QWidget)

    app = QApplication(sys.argv)
    win = QWidget()
    win.setWindowTitle(TITLE)
    root = QVBoxLayout(win)
    tabs = QTabWidget()
    root.addWidget(tabs)

    updates_tab = QWidget()
    lay = QVBoxLayout(updates_tab)
    status = QLabel("Press Check to look for updates.")
    listing = QListWidget()
    lay.addWidget(status)
    lay.addWidget(listing)

    def refresh():
        listing.clear()
        status.setText("Checking...")
        pac, perr = check_pacman_updates()
        flat, ferr = check_flatpak_updates()
        if perr:
            status.setText("Error: " + perr)
            return
        lines = [f"[pacman] {l}" for l in (pac or [])]
        if ferr is None:
            lines += [f"[flatpak] {l}" for l in (flat or [])]
        if not lines:
            status.setText(f"System is up to date ({datetime.now():%H:%M}).")
        else:
            status.setText(f"{len(lines)} update(s) available.")
            listing.addItems(lines)

    btn = QPushButton("Check for updates")
    btn.clicked.connect(refresh)
    lay.addWidget(btn)
    note = QLabel(
        "Applying updates is disabled in this scaffold. The full updater "
        "(snapshots + health checks + rollback) ships with Phase 5 - "
        "see documentation/DESIGN-snapshots.md.")
    note.setWordWrap(True)
    lay.addWidget(note)
    tabs.addTab(updates_tab, "Updates")

    hist_tab = QWidget()
    hlay = QVBoxLayout(hist_tab)
    hist = QListWidget()
    hist.addItems(update_history())
    hlay.addWidget(QLabel("Recent pacman transactions (from /var/log/pacman.log):"))
    hlay.addWidget(hist)
    tabs.addTab(hist_tab, "History")

    win.resize(720, 520)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
