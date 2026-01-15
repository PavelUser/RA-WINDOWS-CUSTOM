# -*- coding: utf-8 -*-
"""
Ambient animated background: subtle gradient + floating circles.

Designed to feel modern (not "Windows XP"): low contrast, low saturation, soft alpha.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Optional

from PyQt5.QtCore import Qt, QTimer, QSize, QRect
from PyQt5.QtGui import QColor, QPainter, QBrush, QLinearGradient, QPainterPath, QRegion
from PyQt5.QtWidgets import QWidget


@dataclass
class _Blob:
    x: float
    y: float
    r: float
    vx: float
    vy: float
    phase: float
    alpha: int
    color: QColor


class AmbientBackground(QWidget):
    """
    A QWidget that paints the animated background. Put your content on top of it.
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self.setAutoFillBackground(False)

        self._t = 0.0
        self._blobs: List[_Blob] = []
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)  # ~30 FPS, light enough

        # Delayed init until we have size
        self._inited = False
        self._exclude_widget: Optional[QWidget] = None
        self._exclude_padding = 26

    def sizeHint(self) -> QSize:
        return QSize(980, 720)

    def set_exclude_widget(self, widget: Optional[QWidget], padding: int = 26) -> None:
        """
        Exclude a child widget rect from blob drawing (so blobs never overlap the card).
        """
        self._exclude_widget = widget
        self._exclude_padding = max(0, int(padding))
        self.update()

    def _init_blobs(self):
        w = max(1, self.width())
        h = max(1, self.height())
        self._blobs.clear()

        palette = [
            QColor("#60a5fa"),  # blue-400
            QColor("#34d399"),  # green-400
            QColor("#a78bfa"),  # purple-400
        ]

        for i in range(8):
            c = QColor(random.choice(palette))
            c.setAlpha(18)
            self._blobs.append(
                _Blob(
                    x=random.uniform(0.1, 0.9) * w,
                    y=random.uniform(0.1, 0.9) * h,
                    r=random.uniform(90, 180),
                    vx=random.uniform(-0.20, 0.20),
                    vy=random.uniform(-0.15, 0.15),
                    phase=random.uniform(0, math.pi * 2),
                    alpha=random.randint(10, 20),
                    color=c,
                )
            )
        self._inited = True

    def _tick(self):
        self._t += 0.03
        self.update()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        # Re-init when size changes significantly
        if not self._inited:
            self._init_blobs()

    def paintEvent(self, _e):
        if not self._inited:
            self._init_blobs()

        w = max(1, self.width())
        h = max(1, self.height())

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)

        # Background gradient
        g = QLinearGradient(0, 0, 0, h)
        g.setColorAt(0.0, QColor("#ffffff"))
        g.setColorAt(1.0, QColor("#f4f7ff"))
        p.fillRect(self.rect(), g)

        # Soft vignette
        vignette = QLinearGradient(0, 0, w, h)
        v0 = QColor("#0f172a")
        v0.setAlpha(10)
        vignette.setColorAt(0.0, v0)
        vignette.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.fillRect(self.rect(), vignette)

        # Compute exclude rect in our coordinate space (expanded a bit)
        exclude_rect = None
        if self._exclude_widget is not None:
            try:
                top_left = self._exclude_widget.mapTo(self, self._exclude_widget.rect().topLeft())
                bottom_right = self._exclude_widget.mapTo(self, self._exclude_widget.rect().bottomRight())
                exclude_rect = QRect(top_left, bottom_right).adjusted(
                    -self._exclude_padding,
                    -self._exclude_padding,
                    self._exclude_padding,
                    self._exclude_padding,
                )
            except Exception:
                exclude_rect = None

        # Floating blobs (never under the excluded card area)
        if exclude_rect is not None:
            try:
                clip = QRegion(self.rect()).subtracted(QRegion(exclude_rect))
                p.save()
                p.setClipRegion(clip)
            except Exception:
                exclude_rect = None

        for i, b in enumerate(self._blobs):
            # Simple organic float using sine + drift
            ox = math.sin(self._t + b.phase) * 18.0
            oy = math.cos(self._t * 0.85 + b.phase) * 14.0
            x = b.x + ox + (self._t * b.vx * 60.0)
            y = b.y + oy + (self._t * b.vy * 60.0)

            # wrap
            if x < -b.r:
                x = w + b.r
            if x > w + b.r:
                x = -b.r
            if y < -b.r:
                y = h + b.r
            if y > h + b.r:
                y = -b.r

            # draw
            c = QColor(b.color)
            c.setAlpha(b.alpha)
            p.setBrush(QBrush(c))
            p.setPen(Qt.NoPen)

            path = QPainterPath()
            path.addEllipse(int(x - b.r), int(y - b.r), int(b.r * 2), int(b.r * 2))
            p.drawPath(path)

        if exclude_rect is not None:
            try:
                p.restore()
            except Exception:
                pass
