# -*- coding: utf-8 -*-
"""
Lightweight animated dots (3 circles) for modern minimal UI.
"""

from __future__ import annotations

from PyQt5.QtCore import Qt, QTimer, QSize
from PyQt5.QtGui import QColor, QPainter, QBrush
from PyQt5.QtWidgets import QWidget


class DotsLoader(QWidget):
    def __init__(self, parent=None, dot_color: str = "#94a3b8"):
        super().__init__(parent)
        self._phase = 0
        self._color = QColor(dot_color)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(250)
        self.setFixedHeight(18)

    def sizeHint(self) -> QSize:
        return QSize(60, 18)

    def _tick(self):
        self._phase = (self._phase + 1) % 3
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)

        w = self.width()
        h = self.height()
        r = 4
        gap = 10
        total = r * 2 * 3 + gap * 2
        x0 = (w - total) // 2
        y0 = (h - r * 2) // 2

        for i in range(3):
            c = QColor(self._color)
            c.setAlpha(70 if i != self._phase else 190)
            p.setBrush(QBrush(c))
            x = x0 + i * (r * 2 + gap)
            p.drawEllipse(x, y0, r * 2, r * 2)

