# -*- coding: utf-8 -*-
"""
Compact UA|RU language toggle (segmented control).
"""

from __future__ import annotations

from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import Qt

from ui.i18n import get_language_manager, tr


class LanguageToggle(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lm = get_language_manager()

        self.setProperty("role", "langToggle")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.btn_sys = QPushButton(tr("lang.system"))
        self.btn_sys.setCursor(Qt.PointingHandCursor)
        self.btn_sys.setProperty("role", "langToggleBtn")
        self.btn_sys.clicked.connect(lambda: self._lm.set_lang("system"))

        self.btn_ua = QPushButton(tr("lang.ua"))
        self.btn_ua.setCursor(Qt.PointingHandCursor)
        self.btn_ua.setProperty("role", "langToggleBtn")
        self.btn_ua.clicked.connect(lambda: self._lm.set_lang("uk"))

        self.btn_ru = QPushButton(tr("lang.ru"))
        self.btn_ru.setCursor(Qt.PointingHandCursor)
        self.btn_ru.setProperty("role", "langToggleBtn")
        self.btn_ru.clicked.connect(lambda: self._lm.set_lang("ru"))

        self.btn_en = QPushButton(tr("lang.en"))
        self.btn_en.setCursor(Qt.PointingHandCursor)
        self.btn_en.setProperty("role", "langToggleBtn")
        self.btn_en.clicked.connect(lambda: self._lm.set_lang("en"))

        layout.addWidget(self.btn_sys)
        layout.addWidget(self.btn_ua)
        layout.addWidget(self.btn_ru)
        layout.addWidget(self.btn_en)

        self._lm.languageChanged.connect(self._on_lang_changed)
        self._on_lang_changed(self._lm.get_lang())

    def _on_lang_changed(self, lang: str):
        self.btn_sys.setText(tr("lang.system"))
        self.btn_ua.setText(tr("lang.ua"))
        self.btn_ru.setText(tr("lang.ru"))
        self.btn_en.setText(tr("lang.en"))

        self.btn_sys.setProperty("active", lang == "system")
        self.btn_ua.setProperty("active", lang == "uk")
        self.btn_ru.setProperty("active", lang == "ru")
        self.btn_en.setProperty("active", lang == "en")

        # Force style refresh for dynamic properties
        self.btn_sys.style().unpolish(self.btn_sys)
        self.btn_sys.style().polish(self.btn_sys)
        self.btn_ua.style().unpolish(self.btn_ua)
        self.btn_ua.style().polish(self.btn_ua)
        self.btn_ru.style().unpolish(self.btn_ru)
        self.btn_ru.style().polish(self.btn_ru)
        self.btn_en.style().unpolish(self.btn_en)
        self.btn_en.style().polish(self.btn_en)

