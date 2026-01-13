# -*- coding: utf-8 -*-
"""
Глобальные стили приложения (минималистичный 2026 стиль).
Содержит QSS и helper для применения к QApplication.
"""
from PyQt5.QtGui import QFont

APP_FONT = ""
# Leave `APP_FONT` empty to use the platform default font (macOS uses the system UI font).
PRIMARY = "#0ea5a4"  # teal-ish
ACCENT = "#2563eb"  # blue
BG_START = "#ffffff"
BG_END = "#f7fafc"
CARD_BG = "#ffffff"
MUTED = "#6b7280"
SUCCESS = "#16a34a"
DANGER = "#ef4444"

GLOBAL_STYLESHEET = f"""
QMainWindow {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 {BG_START}, stop:1 {BG_END});
}}

/* Cards */
QFrame[role="card"] {{
    background-color: {CARD_BG};
    border-radius: 12px;
    border: 1px solid #e6e9ee;
    padding: 14px 16px;
}}

/* Timer card */
QFrame[role="timer"] {{
    background-color: #fff7ed;
    border-radius: 10px;
    border: 1px solid #fde68a;
    padding: 10px 12px;
}}

/* Titles */
QLabel#title {{
    color: #0f172a;
    font-size: 24px;
    font-weight: 700;
}}
QLabel#subtitle {{
    color: {MUTED};
    font-size: 13px;
}}

/* Buttons */
QPushButton[variant="primary"] {{
    background-color: {ACCENT};
    color: white;
    border-radius: 12px;
    padding: 12px 16px;
    font-weight: 700;
}}
QPushButton[variant="primary"]:hover {{
    background-color: #1e40af;
}}
QPushButton[variant="secondary"] {{
    background-color: white;
    color: #0f172a;
    border: 1px solid #e6e9ee;
    border-radius: 12px;
    padding: 12px 16px;
}}
QPushButton[variant="muted"] {{
    background-color: #f3f4f6;
    color: #374151;
    border-radius: 10px;
    padding: 10px 12px;
}}

/* Progress bar */
QProgressBar {{
    border: none;
    border-radius: 8px;
    background-color: #eef2f7;
    height: 16px;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {SUCCESS}, stop:1 {PRIMARY});
    border-radius: 8px;
}}

/* Group boxes */
QGroupBox {{
    border: 1px solid #eef2f7;
    border-radius: 10px;
    margin-top: 12px;
    padding: 12px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    color: #0f172a;
    font-weight: 700;
}}

/* Inputs */
QLineEdit {{
    border: 1px solid #e6e9ee;
    border-radius: 10px;
    padding: 10px 12px;
    background: white;
}}
QLineEdit:focus {{
    border-color: {ACCENT};
}}

/* Labels small */
QLabel.small {{
    color: {MUTED};
    font-size: 12px;
}}

"""


def apply_app_style(app):
    """Apply the global stylesheet and default font to QApplication."""
    # Set a sensible default font
    font = QFont(APP_FONT, 11)
    app.setFont(font)
    app.setStyleSheet(GLOBAL_STYLESHEET)
