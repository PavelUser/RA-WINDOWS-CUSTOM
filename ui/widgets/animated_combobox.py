# -*- coding: utf-8 -*-
"""
Animated QComboBox popup (fade + slight slide).

Qt stylesheets can't animate dropdowns; this widget gives a subtle modern feel.
"""

from __future__ import annotations

from PyQt5.QtCore import QPoint, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup
from PyQt5.QtWidgets import QComboBox


class AnimatedComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._anim_group: QParallelAnimationGroup | None = None

    def showPopup(self) -> None:
        super().showPopup()

        popup = self.view().window()
        if popup is None:
            return

        # Target position after Qt places it
        target_pos = popup.pos()

        # Start slightly above + transparent
        try:
            popup.setWindowOpacity(0.0)
        except Exception:
            return

        start_pos = QPoint(target_pos.x(), target_pos.y() - 10)
        popup.move(start_pos)

        # Build animations
        opacity = QPropertyAnimation(popup, b"windowOpacity", popup)
        opacity.setDuration(140)
        opacity.setStartValue(0.0)
        opacity.setEndValue(1.0)
        opacity.setEasingCurve(QEasingCurve.OutCubic)

        slide = QPropertyAnimation(popup, b"pos", popup)
        slide.setDuration(160)
        slide.setStartValue(start_pos)
        slide.setEndValue(target_pos)
        slide.setEasingCurve(QEasingCurve.OutCubic)

        group = QParallelAnimationGroup(popup)
        group.addAnimation(opacity)
        group.addAnimation(slide)
        self._anim_group = group
        group.start()

