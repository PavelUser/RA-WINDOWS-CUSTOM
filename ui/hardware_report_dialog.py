# -*- coding: utf-8 -*-
"""
Hardware report dialog shown after 'Optimal Windows choice'.
"""

from __future__ import annotations

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
)

from core.hardware import HardwareInfo
from ui.i18n import tr


class HardwareReportDialog(QDialog):
    def __init__(self, parent, info: HardwareInfo, recommended: str):
        super().__init__(parent)
        self.info = info
        self.recommended = recommended  # "10"|"11"
        self._result_continue = False

        self.setWindowTitle(tr("hw.title"))
        self.setModal(True)
        self.setMinimumWidth(640)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        card = QFrame()
        card.setProperty("role", "card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        title = QLabel(tr("hw.title"))
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(title)

        rec = QLabel(tr("hw.recommend", win=("Windows 11" if recommended == "11" else "Windows 10")))
        rec.setFont(QFont("Segoe UI", 12, QFont.Bold))
        rec.setStyleSheet("color: #2563eb;")
        layout.addWidget(rec)

        def row(label_key: str, value: str) -> QHBoxLayout:
            h = QHBoxLayout()
            l = QLabel(tr(label_key))
            l.setProperty("class", "small")
            l.setMinimumWidth(140)
            v = QLabel(value or "—")
            v.setWordWrap(True)
            v.setTextInteractionFlags(Qt.TextSelectableByMouse)
            h.addWidget(l)
            h.addWidget(v, 1)
            return h

        layout.addLayout(row("hw.cpu", f"{info.cpu_name} ({info.cpu_cores} cores)"))
        gpus = ", ".join(info.gpu_names) if info.gpu_names else "—"
        layout.addLayout(row("hw.gpu", gpus))
        layout.addLayout(row("hw.ram", f"{info.ram_gb:.1f} GB"))
        layout.addLayout(row("hw.fw", info.firmware_type))
        tpm_val = "—"
        if info.tpm_present is True:
            tpm_val = tr("hw.tpm.present", spec=info.tpm_spec or "2.0")
        elif info.tpm_present is False:
            tpm_val = tr("hw.tpm.none")
        layout.addLayout(row("hw.tpm", tpm_val))

        note = QLabel(tr("hw.note"))
        note.setObjectName("subtitle")
        note.setWordWrap(True)
        layout.addWidget(note)

        root.addWidget(card)

        buttons = QHBoxLayout()
        buttons.addStretch()
        self.btn_cancel = QPushButton(tr("common.back"))
        self.btn_cancel.setProperty("variant", "secondary")
        self.btn_cancel.clicked.connect(self._on_cancel)
        buttons.addWidget(self.btn_cancel)

        self.btn_continue = QPushButton(tr("hw.continue"))
        self.btn_continue.setProperty("variant", "primary")
        self.btn_continue.clicked.connect(self._on_continue)
        buttons.addWidget(self.btn_continue)

        root.addLayout(buttons)

    def _on_continue(self):
        self._result_continue = True
        self.accept()

    def _on_cancel(self):
        self._result_continue = False
        self.reject()

    @property
    def should_continue(self) -> bool:
        return self._result_continue

