# -*- coding: utf-8 -*-
"""
Window sizing helpers.

We intentionally lock the app to a centered fixed size (no resize/maximize) to
keep layouts stable and readable.
"""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication


def lock_window_to_fullscreen(window) -> None:
    """
    Disable maximize/resize and size the window to a centered fixed geometry.
    Keeps minimize/close.
    """
    window.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)

    screen = QApplication.primaryScreen()
    if screen is None:
        return

    geom = screen.availableGeometry()
    # Centered window: leave ~17% margin on left and right (≈66% width).
    # This matches the "not fullscreen, centered" UX while keeping enough space.
    width = int(geom.width() * 0.66)
    height = int(geom.height() * 0.85)

    # Safety clamps to avoid tiny windows on small displays.
    width = max(980, min(width, geom.width()))
    height = max(720, min(height, geom.height()))

    x = geom.x() + max(0, (geom.width() - width) // 2)
    y = geom.y() + max(0, (geom.height() - height) // 2)

    window.setGeometry(x, y, width, height)
    window.setFixedSize(width, height)

