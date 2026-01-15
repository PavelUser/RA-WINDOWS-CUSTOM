# -*- coding: utf-8 -*-
"""
Step 3: Software installation (post-Windows).
MVP: show big categorized list, install selected items (download + silent install).
"""

from __future__ import annotations

from collections import defaultdict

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
    QScrollArea,
    QWidget,
    QCheckBox,
    QMessageBox,
    QTextEdit,
)

from config import APP_NAME, WINGET_SOFTWARE
from core.winget import is_winget_available, winget_install_stream
from core.client_id import get_or_create_client_id
from ui.i18n import get_language_manager, tr
from ui.widgets.language_dropdown import LanguageDropdown
from ui.widgets.ambient_background import AmbientBackground
from ui.window_utils import lock_window_to_fullscreen


class Step3Worker(QThread):
    progress = pyqtSignal(str, int)
    log = pyqtSignal(str)
    done = pyqtSignal(dict)
    err = pyqtSignal(str)

    def __init__(self, items: list[tuple[str, str]]):  # (name, winget_id)
        super().__init__()
        self.items = items

    def _cb(self, msg: str, pct: int):
        self.progress.emit(msg, pct)

    def run(self):
        try:
            ok, failed = [], []
            total = max(1, len(self.items))
            for i, (name, winget_id) in enumerate(self.items, start=1):
                pct = int((i - 1) / total * 90) + 5
                self.progress.emit(tr("worker.install_item", item=name), pct)
                try:
                    self.log.emit(f"[winget] {name} ({winget_id})")
                    winget_install_stream(winget_id, log_cb=lambda ln: self.log.emit(f"[winget] {ln}"))
                    ok.append(name)
                except Exception:
                    failed.append(name)
                self.progress.emit(tr("worker.install_item", item=name), int(i / total * 90) + 5)
            self.progress.emit(tr("worker.done"), 100)
            self.done.emit({"software_installed": ok, "software_failed": failed})
        except Exception as e:
            self.err.emit(str(e))


class Step3SoftwareWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._lm = get_language_manager()
        self.worker: Step3Worker | None = None
        self.checkboxes: dict[str, QCheckBox] = {}
        self.init_ui()
        self._lm.languageChanged.connect(lambda _: self.retranslate_ui())
        self.retranslate_ui()

    def init_ui(self):
        self.setWindowTitle(f"{APP_NAME} — Step 3")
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

        self.title = QLabel("Step 3")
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

        # Controls
        controls = QHBoxLayout()
        self.btn_all = QPushButton()
        self.btn_all.setProperty("variant", "secondary")
        self.btn_all.clicked.connect(self.select_all)
        controls.addWidget(self.btn_all)
        self.btn_none = QPushButton()
        self.btn_none.setProperty("variant", "secondary")
        self.btn_none.clicked.connect(self.select_none)
        controls.addWidget(self.btn_none)
        controls.addStretch()
        layout.addLayout(controls)

        # List
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        inner = QWidget()
        inner_l = QVBoxLayout(inner)
        inner_l.setContentsMargins(0, 0, 0, 0)
        inner_l.setSpacing(10)

        # Build categorized list from winget catalog
        cats = defaultdict(list)
        for name, meta in (WINGET_SOFTWARE or {}).items():
            cats[(meta.get("category") or "apps")].append((name, meta.get("id") or ""))

        self._category_headers = []  # (category_key, label_widget)
        for cat, items in sorted(cats.items(), key=lambda x: x[0]):
            group = QFrame()
            group.setProperty("role", "card")
            g_l = QVBoxLayout(group)
            g_l.setContentsMargins(14, 14, 14, 14)
            g_l.setSpacing(8)
            h = QLabel()
            h.setFont(QFont("Segoe UI", 11, QFont.Bold))
            g_l.addWidget(h)
            self._category_headers.append((cat, h))
            for name, winget_id in sorted(items, key=lambda x: x[0]):
                if not winget_id:
                    continue
                cb = QCheckBox(name)
                cb.setChecked(True)
                cb.setFont(QFont("Segoe UI", 11))
                g_l.addWidget(cb)
                self.checkboxes[name] = cb
            inner_l.addWidget(group)

        inner_l.addStretch()
        scroll.setWidget(inner)
        layout.addWidget(scroll, 1)

        # Progress
        pcard = QFrame()
        pcard.setProperty("role", "card")
        p_l = QVBoxLayout(pcard)
        p_l.setContentsMargins(16, 12, 16, 12)
        p_l.setSpacing(8)
        self.status = QLabel(tr("install.status.prep"))
        self.status.setAlignment(Qt.AlignCenter)
        p_l.addWidget(self.status)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(110)
        self.log_view.setMaximumHeight(140)
        self.log_view.setStyleSheet("QTextEdit { background: rgba(255,255,255,210); border: 1px solid rgba(226,232,240,220); border-radius: 12px; padding: 10px; }")
        p_l.addWidget(self.log_view)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        p_l.addWidget(self.bar)
        self.progress_card = pcard
        self.progress_card.setVisible(False)  # show only after user clicks Install
        layout.addWidget(self.progress_card)

        # Buttons
        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        self.btn_auto = QPushButton()
        self.btn_auto.setProperty("variant", "secondary")
        self.btn_auto.setMinimumHeight(48)
        self.btn_auto.clicked.connect(self.on_auto_install)
        buttons.addWidget(self.btn_auto, 1)

        self.btn_install = QPushButton()
        self.btn_install.setProperty("variant", "primary")
        self.btn_install.setMinimumHeight(48)
        self.btn_install.clicked.connect(self.on_install)
        buttons.addWidget(self.btn_install, 2)

        self.btn_finish = QPushButton("Finish")
        self.btn_finish.setProperty("variant", "muted")
        self.btn_finish.setMinimumHeight(48)
        self.btn_finish.setEnabled(False)
        buttons.addWidget(self.btn_finish, 1)
        layout.addLayout(buttons)

    def retranslate_ui(self):
        self.title.setText(tr("step3.title"))
        self.subtitle.setText(tr("install.step.software"))
        self.cid_label.setText(tr("id.client"))
        self.btn_all.setText(tr("common.select_all"))
        self.btn_none.setText(tr("common.clear"))
        self.btn_auto.setText(tr("step3.auto_install"))
        self.btn_install.setText(tr("step3.install_selected"))
        self.btn_finish.setText(tr("done.btn.finish"))

        # category headers
        for cat, lbl in getattr(self, "_category_headers", []):
            key = f"cat.{cat}"
            txt = tr(key)
            lbl.setText(txt if txt != key else tr("cat.apps"))

    def select_all(self):
        for cb in self.checkboxes.values():
            cb.setChecked(True)

    def select_none(self):
        for cb in self.checkboxes.values():
            cb.setChecked(False)

    def on_auto_install(self):
        # MVP: auto-select everything and start install
        self.select_all()
        self.on_install()

    def on_install(self):
        if not is_winget_available():
            QMessageBox.critical(
                self,
                tr("err.title"),
                tr("step3.winget_missing"),
            )
            return
        selected = [name for name, cb in self.checkboxes.items() if cb.isChecked()]
        items = [(n, WINGET_SOFTWARE[n]["id"]) for n in selected if n in WINGET_SOFTWARE and WINGET_SOFTWARE[n].get("id")]
        if not items:
            QMessageBox.warning(self, tr("common.warning"), tr("step3.select_at_least_one"))
            return
        self.btn_install.setEnabled(False)
        self.btn_auto.setEnabled(False)
        self.bar.setValue(0)
        self.status.setText(tr("worker.install_components"))
        self.log_view.clear()
        self.progress_card.setVisible(True)

        self.worker = Step3Worker(items)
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
        self.btn_finish.setEnabled(True)
        if res.get("software_failed"):
            QMessageBox.warning(
                self,
                tr("common.warning"),
                tr("step3.failed_list", items="\n".join(res["software_failed"])),
            )

    def _on_err(self, err: str):
        self.btn_install.setEnabled(True)
        self.btn_auto.setEnabled(True)
        QMessageBox.critical(self, tr("err.title"), err)

