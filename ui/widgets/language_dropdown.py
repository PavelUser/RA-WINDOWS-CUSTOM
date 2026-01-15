# -*- coding: utf-8 -*-
"""
Language dropdown (system/UA/RU/EN).
Replaces the segmented buttons to reduce visual noise.
"""

from __future__ import annotations

from PyQt5.QtWidgets import QWidget, QHBoxLayout
from PyQt5.QtCore import Qt

from ui.i18n import get_language_manager, tr
from ui.widgets.animated_combobox import AnimatedComboBox


class LanguageDropdown(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lm = get_language_manager()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.combo = AnimatedComboBox()
        # Roles are styled via QSS in ui/style.py
        self.setProperty("role", "langSelect")
        self.combo.setProperty("role", "langSelectCombo")
        self.combo.setCursor(Qt.PointingHandCursor)
        self.combo.setMinimumHeight(36)
        layout.addWidget(self.combo)

        self._lm.languageChanged.connect(self._sync_from_manager)
        self.combo.currentIndexChanged.connect(self._on_changed)

        self._rebuild_items()
        self._sync_from_manager(self._lm.get_lang())

    def _rebuild_items(self):
        self.combo.blockSignals(True)
        self.combo.clear()
        self.combo.addItem(tr("lang.ua"), "uk")
        self.combo.addItem(tr("lang.ru"), "ru")
        self.combo.addItem(tr("lang.en"), "en")
        self.combo.blockSignals(False)

    def _sync_from_manager(self, lang: str):
        # update labels (for current UI language)
        current = self.combo.currentData()
        self._rebuild_items()
        # restore selection by lang
        idx = self.combo.findData(lang)
        if idx >= 0:
            self.combo.setCurrentIndex(idx)
        else:
            # if stored value is "system", fall back to English label by default
            if lang == "system":
                idx = self.combo.findData("en")
                if idx >= 0:
                    self.combo.setCurrentIndex(idx)
                    return
            if current is not None:
                idx = self.combo.findData(current)
                if idx >= 0:
                    self.combo.setCurrentIndex(idx)

    def _on_changed(self, _idx: int):
        lang = (self.combo.currentData() or "system").strip()
        self._lm.set_lang(lang)

