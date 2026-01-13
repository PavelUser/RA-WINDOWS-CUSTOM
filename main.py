# -*- coding: utf-8 -*-
"""
Помічник - Главный файл приложения.
Точка входа в программу установки Windows.
"""

import sys
import os

# Добавляем путь к модулям
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from ui.mode_selection import ModeSelectionWindow
from config import APP_NAME, APP_VERSION
from ui.style import apply_app_style


def main():
    """
    Главная функция запуска приложения.
    """
    # Enable High-DPI scaling and high-DPI pixmaps for better rendering on macOS/HiDPI displays
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    # Создаем приложение
    app = QApplication(sys.argv)

    # Устанавливаем имя приложения
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    # Apply global minimalist 2026 style
    apply_app_style(app)

    # Создаем и показываем главное окно
    window = ModeSelectionWindow()
    window.show()

    # Запускаем цикл событий
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
