# -*- coding: utf-8 -*-
"""
Online Windows install (no USB): wipe selected disk and start setup from downloaded ISO.
"""

from __future__ import annotations

import os
from typing import Optional

from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QProgressBar,
    QComboBox,
    QLineEdit,
    QMessageBox,
)

from config import APP_NAME, DATA_DIR, WINDOWS_IMAGES, POMO_PAYLOAD_URL
from core.downloader import download_file
from core.windows_online_install import list_disks, get_system_disk_number, mount_iso_get_drive_letter, dismount_iso, write_unattend_wipe_disk, start_setup_from_mounted_iso
from ui.i18n import get_language_manager, tr
from ui.widgets.ambient_background import AmbientBackground
from ui.widgets.language_dropdown import LanguageDropdown
from ui.widgets.animated_combobox import AnimatedComboBox
from ui.window_utils import lock_window_to_fullscreen


class OnlineInstallWorker(QThread):
    progress = pyqtSignal(str, int)
    done = pyqtSignal()
    err = pyqtSignal(str)

    def __init__(self, win_ver: str, edition: str, arch: str, disk_number: int):
        super().__init__()
        self.win_ver = win_ver
        self.edition = edition
        self.arch = arch
        self.disk_number = disk_number

    def run(self):
        try:
            img = WINDOWS_IMAGES.get(self.win_ver, {}).get(self.edition, {}).get(self.arch, {})
            url = (img or {}).get("url") or ""
            sha256 = (img or {}).get("sha256") or ""
            if not url:
                self.err.emit(tr("step1.err.no_image"))
                return

            if not POMO_PAYLOAD_URL:
                self.err.emit(tr("online.err.payload"))
                return

            cache_dir = os.path.join(DATA_DIR, "images")
            os.makedirs(cache_dir, exist_ok=True)
            iso_path = os.path.join(cache_dir, f"windows_{self.win_ver}_{self.edition}_{self.arch}.iso")

            self.progress.emit(tr("online.status.downloading"), 5)

            def _cb(downloaded: int, total: int):
                if total > 0:
                    pct = 5 + int((downloaded / total) * 55)  # 5..60
                    self.progress.emit(tr("online.status.downloading"), pct)

            download_file(url, iso_path, expected_sha256=sha256, progress_cb=_cb)

            self.progress.emit(tr("online.status.mounting"), 70)
            iso_drive = mount_iso_get_drive_letter(iso_path)

            try:
                self.progress.emit(tr("online.status.starting"), 85)
                unattend = write_unattend_wipe_disk(self.disk_number, download_url=POMO_PAYLOAD_URL)
                start_setup_from_mounted_iso(iso_drive, unattend)
            finally:
                try:
                    dismount_iso(iso_path)
                except Exception:
                    pass

            self.progress.emit(tr("online.status.reboot"), 100)
            self.done.emit()
        except Exception as e:
            self.err.emit(str(e))


class WindowsOnlineInstallWindow(QMainWindow):
    def __init__(self, promo_code: str = ""):
        super().__init__()
        self.promo_code = promo_code
        self._lm = get_language_manager()
        self.worker: Optional[OnlineInstallWorker] = None
        self._disks = []

        self.init_ui()
        self._lm.languageChanged.connect(lambda _: self.retranslate_ui())
        self.retranslate_ui()
        self._load_disks()

    def init_ui(self):
        self.setWindowTitle(f"{APP_NAME} — Online install")
        lock_window_to_fullscreen(self)

        central = AmbientBackground()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(40, 40, 40, 40)
        root.addStretch(1)

        content = QFrame()
        content.setObjectName("contentRoot")
        content.setProperty("role", "glass")
        root.addWidget(content, 2)
        root.addStretch(1)
        central.set_exclude_widget(content, padding=34)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        top = QHBoxLayout()
        self.btn_back = QPushButton(tr("common.back"))
        self.btn_back.setProperty("variant", "secondary")
        self.btn_back.setMinimumHeight(36)
        self.btn_back.clicked.connect(self.on_back)
        top.addWidget(self.btn_back)
        top.addStretch()
        self.lang_select = LanguageDropdown()
        top.addWidget(self.lang_select, alignment=Qt.AlignRight)
        layout.addLayout(top)

        self.title = QLabel()
        self.title.setObjectName("title")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        layout.addWidget(self.title)

        self.subtitle = QLabel()
        self.subtitle.setObjectName("subtitle")
        self.subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.subtitle)

        card = QFrame()
        card.setProperty("role", "card")
        c_l = QVBoxLayout(card)
        c_l.setContentsMargins(16, 16, 16, 16)
        c_l.setSpacing(10)

        self.disk_label = QLabel()
        self.disk_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        c_l.addWidget(self.disk_label)
        self.disk_combo = AnimatedComboBox()
        self.disk_combo.setMinimumHeight(44)
        c_l.addWidget(self.disk_combo)

        self.win_label = QLabel()
        self.win_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        c_l.addWidget(self.win_label)
        row = QHBoxLayout()
        self.win_combo = AnimatedComboBox()
        self.win_combo.setMinimumHeight(44)
        self.win_combo.addItems(["10", "11"])
        row.addWidget(self.win_combo, 2)
        self.edition_combo = AnimatedComboBox()
        self.edition_combo.setMinimumHeight(44)
        self.edition_combo.addItems(["Pro", "Home"])
        row.addWidget(self.edition_combo, 2)
        self.arch_combo = AnimatedComboBox()
        self.arch_combo.setMinimumHeight(44)
        self.arch_combo.addItems(["x64"])
        row.addWidget(self.arch_combo, 1)
        c_l.addLayout(row)

        self.confirm_label = QLabel()
        self.confirm_label.setObjectName("subtitle")
        self.confirm_label.setWordWrap(True)
        c_l.addWidget(self.confirm_label)
        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("WIPE")
        self.confirm_input.setMinimumHeight(44)
        c_l.addWidget(self.confirm_input)

        layout.addWidget(card)

        pcard = QFrame()
        pcard.setProperty("role", "card")
        p_l = QVBoxLayout(pcard)
        p_l.setContentsMargins(16, 12, 16, 12)
        p_l.setSpacing(8)
        self.status = QLabel(tr("install.status.prep"))
        self.status.setAlignment(Qt.AlignCenter)
        p_l.addWidget(self.status)
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        p_l.addWidget(self.bar)
        layout.addWidget(pcard)

        layout.addStretch()

        buttons = QHBoxLayout()
        self.btn_start = QPushButton()
        self.btn_start.setProperty("variant", "primary")
        self.btn_start.setMinimumHeight(48)
        self.btn_start.clicked.connect(self.on_start)
        buttons.addWidget(self.btn_start, 2)
        layout.addLayout(buttons)

    def _load_disks(self):
        self.disk_combo.clear()
        self._disks = list_disks()
        sys_disk = get_system_disk_number()
        for d in self._disks:
            self.disk_combo.addItem(d.display(), d.number)
        # default to system disk
        if sys_disk is not None:
            idx = self.disk_combo.findData(sys_disk)
            if idx >= 0:
                self.disk_combo.setCurrentIndex(idx)

    def retranslate_ui(self):
        self.title.setText(tr("online.title"))
        self.subtitle.setText(tr("online.subtitle"))
        self.disk_label.setText(tr("online.disk"))
        self.win_label.setText(tr("online.win"))
        self.confirm_label.setText(tr("online.confirm"))
        self.btn_start.setText(tr("online.btn.start"))
        self.btn_back.setText(tr("common.back"))

    def on_back(self):
        from ui.mode_selection import ModeSelectionWindow

        self.hide()
        w = ModeSelectionWindow()
        w.show()
        self.close()

    def on_start(self):
        if (self.confirm_input.text() or "").strip().upper() != "WIPE":
            QMessageBox.warning(self, tr("common.warning"), tr("online.err.confirm"))
            return

        disk_number = int(self.disk_combo.currentData())
        win_ver = self.win_combo.currentText().strip()
        edition = self.edition_combo.currentText().strip()
        arch = self.arch_combo.currentText().strip()

        self.btn_start.setEnabled(False)
        self.status.setText(tr("online.status.downloading"))
        self.bar.setValue(0)

        self.worker = OnlineInstallWorker(win_ver, edition, arch, disk_number)
        self.worker.progress.connect(self._on_progress)
        self.worker.done.connect(self._on_done)
        self.worker.err.connect(self._on_err)
        self.worker.start()

    def _on_progress(self, msg: str, pct: int):
        self.status.setText(msg)
        self.bar.setValue(max(0, min(100, int(pct))))

    def _on_done(self):
        self.status.setText(tr("online.status.reboot"))
        self.bar.setValue(100)
        QMessageBox.information(self, tr("common.confirm"), tr("online.status.reboot"))

    def _on_err(self, err: str):
        self.btn_start.setEnabled(True)
        QMessageBox.critical(self, tr("err.title"), err)

