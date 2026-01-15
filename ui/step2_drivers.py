# -*- coding: utf-8 -*-
"""
Step 2: Drivers installation (post-Windows).
MVP: detect hardware -> recommend drivers -> install with progress.
"""

from __future__ import annotations

from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QProgressBar,
    QMessageBox,
    QTextEdit,
)

import platform
from datetime import datetime

from config import APP_NAME
from core.installer import Installer, DriverInfo
from core.client_id import get_or_create_client_id
from core.hwid import generate_hwid
from core.telegram_notify import is_configured as tg_is_configured, send_message as tg_send
from ui.i18n import get_language_manager, tr
from ui.widgets.language_dropdown import LanguageDropdown
from ui.widgets.ambient_background import AmbientBackground
from ui.window_utils import lock_window_to_fullscreen


class Step2Worker(QThread):
    progress = pyqtSignal(str, int)
    log = pyqtSignal(str)
    done = pyqtSignal(dict)
    err = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.installer = Installer()
        self.installer.set_progress_callback(self._cb)

    def _cb(self, msg: str, pct: int):
        self.log.emit(msg)
        self.progress.emit(msg, pct)

    def run(self):
        try:
            self.log.emit(tr("log.step2.start"))
            hardware = self.installer.detect_hardware()
            try:
                gpu = hardware.get("gpu", {})
                aud = hardware.get("audio", {})
                net = hardware.get("network", [])
                if gpu:
                    self.log.emit(tr("log.hw.gpu", name=gpu.get("name", "")))
                if aud:
                    self.log.emit(tr("log.hw.audio", name=aud.get("name", "")))
                self.log.emit(tr("log.hw.net", count=len(net)))
            except Exception:
                pass
            drivers = self.installer.get_recommended_drivers(hardware)
            if drivers:
                self.log.emit(tr("log.step2.recommended"))
                for d in drivers:
                    self.log.emit(f"  - {d.name}")
            else:
                self.log.emit(tr("log.step2.none"))
            ok, failed = [], []
            total = max(1, len(drivers))
            for i, d in enumerate(drivers, start=1):
                base = int((i - 1) / total * 80) + 10
                self.progress.emit(tr("worker.install_item", item=d.name), base)
                if self.installer.install_driver(d):
                    ok.append(d.name)
                    self.log.emit(tr("log.driver.ok", name=d.name))
                else:
                    failed.append(d.name)
                    self.log.emit(tr("log.driver.fail", name=d.name))
                self.progress.emit(tr("worker.install_item", item=d.name), int(i / total * 80) + 10)
            self.progress.emit(tr("worker.done"), 100)
            self.done.emit({"drivers_installed": ok, "drivers_failed": failed})
        except Exception as e:
            self.err.emit(str(e))


class Step2DriversWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._lm = get_language_manager()
        self.worker: Step2Worker | None = None
        self._tg_ping_sent = False
        self.init_ui()
        self._lm.languageChanged.connect(lambda _: self.retranslate_ui())
        self.retranslate_ui()
        self._send_tg_ping_once()

    def init_ui(self):
        self.setWindowTitle(f"{APP_NAME} — Step 2")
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
        top.addStretch()
        self.lang_select = LanguageDropdown()
        top.addWidget(self.lang_select, alignment=Qt.AlignRight)
        layout.addLayout(top)

        self.title = QLabel("Step 2")
        self.title.setObjectName("title")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        layout.addWidget(self.title)

        self.subtitle = QLabel("")
        self.subtitle.setObjectName("subtitle")
        self.subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.subtitle)

        # Client ID (copyable)
        cid_card = QFrame()
        cid_card.setProperty("role", "card")
        cid_l = QHBoxLayout(cid_card)
        cid_l.setContentsMargins(16, 10, 16, 10)
        cid_l.setSpacing(10)
        self.cid_label = QLabel(tr("id.client"))
        self.cid_label.setProperty("class", "small")
        cid_l.addWidget(self.cid_label)
        self.cid_value = QLabel(get_or_create_client_id())
        self.cid_value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.cid_value.setFont(QFont("Consolas", 10, QFont.Bold))
        cid_l.addWidget(self.cid_value, 1)
        layout.addWidget(cid_card)

        card = QFrame()
        card.setProperty("role", "card")
        c_l = QVBoxLayout(card)
        c_l.setContentsMargins(16, 16, 16, 16)
        c_l.setSpacing(10)

        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setWordWrap(True)
        c_l.addWidget(self.status)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(110)
        self.log_view.setMaximumHeight(140)
        self.log_view.setStyleSheet("QTextEdit { background: rgba(255,255,255,210); border: 1px solid rgba(226,232,240,220); border-radius: 12px; padding: 10px; }")
        c_l.addWidget(self.log_view)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        c_l.addWidget(self.bar)

        self.progress_card = card
        self.progress_card.setVisible(False)  # show only after user clicks Start
        layout.addWidget(self.progress_card)
        layout.addStretch()

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        self.btn_start = QPushButton()
        self.btn_start.setProperty("variant", "primary")
        self.btn_start.setMinimumHeight(48)
        self.btn_start.clicked.connect(self.on_start)
        buttons.addWidget(self.btn_start, 2)

        self.btn_next = QPushButton()
        self.btn_next.setProperty("variant", "muted")
        self.btn_next.setMinimumHeight(48)
        self.btn_next.setEnabled(False)
        self.btn_next.clicked.connect(self.on_next)
        buttons.addWidget(self.btn_next, 1)
        layout.addLayout(buttons)

    def retranslate_ui(self):
        self.title.setText(tr("step2.title"))
        self.subtitle.setText(tr("install.step.drivers"))
        self.cid_label.setText(tr("id.client"))
        self.btn_start.setText(tr("common.start"))
        self.btn_next.setText(tr("common.next"))
        if not self.status.text():
            self.status.setText(tr("install.status.prep"))

    def on_start(self):
        self.btn_start.setEnabled(False)
        self.btn_next.setEnabled(False)
        self.bar.setValue(0)
        self.status.setText(tr("worker.install_components"))
        self.log_view.clear()
        self.progress_card.setVisible(True)

        self.worker = Step2Worker()
        self.worker.progress.connect(self._on_progress)
        self.worker.log.connect(self._on_log)
        self.worker.done.connect(self._on_done)
        self.worker.err.connect(self._on_err)
        self.worker.start()

    def _on_progress(self, msg: str, pct: int):
        self.status.setText(msg)
        self.bar.setValue(max(0, min(100, int(pct))))

    def _on_log(self, line: str):
        self.log_view.append(line)

    def _on_done(self, res: dict):
        self.status.setText(tr("worker.done"))
        self.bar.setValue(100)
        self.btn_next.setEnabled(True)
        # keep start disabled to prevent re-run

        if res.get("drivers_failed"):
            QMessageBox.warning(
                self,
                tr("common.warning"),
                "Не вдалося встановити:\n" + "\n".join(res["drivers_failed"]),
            )

    def _on_err(self, err: str):
        self.btn_start.setEnabled(True)
        QMessageBox.critical(self, tr("err.title"), err)

    class _TgPingWorker(QThread):
        log = pyqtSignal(str)

        def run(self):
            try:
                client_id = get_or_create_client_id()
                self.log.emit(f"[client] id: {client_id}")

                # Collect system info
                try:
                    hwid = generate_hwid()
                except Exception:
                    hwid = "N/A"
                pc_name = platform.node() or "Unknown"
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                if not tg_is_configured():
                    self.log.emit(tr("log.tg.not_configured"))
                    return

                self.log.emit(tr("log.tg.sending"))

                # Build detailed message
                msg = (
                    f"🖥 <b>Pomochnyk: Step 2</b>\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🔑 <b>HWID:</b> <code>{hwid}</code>\n"
                    f"💻 <b>PC Name:</b> {pc_name}\n"
                    f"📅 <b>Date:</b> {timestamp}"
                )
                tg_send(msg, parse_mode="HTML")
                self.log.emit(tr("log.tg.sent"))
            except Exception as e:
                self.log.emit(tr("log.tg.failed", err=str(e)))

    def _send_tg_ping_once(self):
        if self._tg_ping_sent:
            return
        self._tg_ping_sent = True
        self._tg_worker = self._TgPingWorker()
        self._tg_worker.log.connect(self._on_log)
        self._tg_worker.start()

    def on_next(self):
        from ui.step3_software import Step3SoftwareWindow

        self.hide()
        w = Step3SoftwareWindow()
        w.show()
        self.close()

