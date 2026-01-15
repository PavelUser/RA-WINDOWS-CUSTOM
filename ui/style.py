# -*- coding: utf-8 -*-
"""
Глобальные стили приложения (минималистичный 2026 стиль).
Содержит QSS и helper для применения к QApplication.
"""
import sys

from PyQt5.QtGui import QFont

# Prefer a modern Windows font; fall back to platform default elsewhere.
APP_FONT = "Segoe UI Variable" if sys.platform.startswith("win") else ""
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
    background: transparent;
}}

QWidget#contentRoot {{
    background: transparent;
}}

QLabel {{
    color: #0f172a;
}}

/* Cards */
QFrame[role="card"] {{
    background-color: {CARD_BG};
    border-radius: 12px;
    border: 1px solid #e6e9ee;
    padding: 14px 16px;
}}

/* Glass cards (for ambient background screens) */
QFrame[role="glass"] {{
    background-color: rgba(255, 255, 255, 210);
    border-radius: 16px;
    border: 1px solid rgba(226, 232, 240, 220);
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
    border: 1px solid #1d4ed8;
}}
QPushButton[variant="primary"]:hover {{
    background-color: #1e40af;
}}
QPushButton[variant="primary"]:pressed {{
    background-color: #1e3a8a;
}}

QPushButton[variant="secondary"] {{
    background-color: white;
    color: #0f172a;
    border: 1px solid #e6e9ee;
    border-radius: 12px;
    padding: 12px 16px;
}}
QPushButton[variant="secondary"]:hover {{
    background-color: #f8fafc;
    border-color: #cbd5e1;
}}

QPushButton[variant="muted"] {{
    background-color: #eef2f7;
    color: #0f172a;
    border-radius: 12px;
    padding: 12px 16px;
    font-weight: 700;
    border: 1px solid #cbd5e1;
}}
QPushButton[variant="muted"]:hover {{
    background-color: #e5eaf3;
    border-color: #94a3b8;
}}

/* Disabled buttons: clearly disabled but still readable */
QPushButton:disabled {{
    background-color: #e5e7eb;
    color: #9ca3af;
    border: 1px solid #e5e7eb;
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

/* Installation steps (robust, no unicode bullets) */
QFrame[role="stepRow"] {{
    background: transparent;
}}
QLabel[role="stepDot"] {{
    background-color: #cbd5e1;
    border-radius: 5px;
    margin-top: 3px;
}}
QLabel[role="stepText"] {{
    color: {MUTED};
}}
QFrame[role="stepRow"][state="done"] QLabel[role="stepDot"] {{
    background-color: {SUCCESS};
}}
QFrame[role="stepRow"][state="done"] QLabel[role="stepText"] {{
    color: {SUCCESS};
    font-weight: 700;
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
QLabel[class="small"] {{
    color: {MUTED};
    font-size: 12px;
}}

/* Language dropdown */
QWidget[role="langSelect"] {{
    background: transparent;
}}
QComboBox[role="langSelectCombo"] {{
    background-color: rgba(255, 255, 255, 230);
    border: 1px solid rgba(226, 232, 240, 220);
    border-radius: 10px;
    padding: 6px 10px;
    min-width: 110px;
    font-weight: 700;
    color: #0f172a;
}}
QComboBox[role="langSelectCombo"]::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox[role="langSelectCombo"]::down-arrow {{
    width: 0px;
    height: 0px;
}}
QComboBox[role="langSelectCombo"]:hover {{
    border-color: rgba(148, 163, 184, 220);
}}

/* Combobox popup (lists) */
QAbstractItemView {{
    outline: none;
    border: 1px solid rgba(226, 232, 240, 240);
    border-radius: 12px;
    background: #ffffff;
    padding: 6px;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}}
QAbstractItemView::item {{
    min-height: 34px;
    padding: 6px 10px;
    border-radius: 10px;
}}
QAbstractItemView::item:hover {{
    background: #f1f5f9;
}}

/* Scrollbar (subtle) */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 4px 2px 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: rgba(148, 163, 184, 160);
    border-radius: 5px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: rgba(148, 163, 184, 220);
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
}}

"""


def apply_app_style(app):
    """Apply the global stylesheet and default font to QApplication."""
    # Set a sensible default font
    font = QFont(APP_FONT, 11)
    # If requested font isn't available, fall back to Segoe UI on Windows.
    if sys.platform.startswith("win") and APP_FONT and font.family() != APP_FONT:
        font = QFont("Segoe UI", 11)
    app.setFont(font)
    app.setStyleSheet(GLOBAL_STYLESHEET)
