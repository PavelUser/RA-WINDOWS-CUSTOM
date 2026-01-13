# -*- coding: utf-8 -*-
"""
Екран вибору режиму встановлення.
Клієнт обирає: Автоматично або Вручну.
Таймер 100 секунд - якщо вийшов, автоматичне встановлення.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QFrame, QMessageBox, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QPalette, QColor

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import COUNTDOWN_SECONDS, APP_NAME, APP_VERSION


class ModeSelectionWindow(QMainWindow):
    """
    Головне вікно вибору режиму встановлення.
    Показує дві кнопки: Автоматично та Вручну.
    Таймер зворотного відліку 100 секунд.
    """

    mode_selected = pyqtSignal(str, str)  # режим, промокод

    def __init__(self):
        super().__init__()
        self.countdown = COUNTDOWN_SECONDS
        self.init_ui()
        self.start_countdown()

    def init_ui(self):
        """Ініціалізація інтерфейсу."""
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        # Allow resizing to support various screen sizes and avoid clipping
        self.setMinimumSize(700, 600)
        self.resize(760, 680)
        self.setWindowFlags(Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)
        
        # Основний стиль вікна
        # Use global stylesheet from ui.style (applied in main)
        self.setObjectName("modeWindow")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(30)

        # === ЗАГОЛОВОК ===
        title_label = QLabel(f"{APP_NAME}")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Segoe UI", 34, QFont.Bold))
        title_label.setStyleSheet("color: #1a1a1a; letter-spacing: 1px; margin-bottom: -4px;")
        main_layout.addWidget(title_label)

        subtitle_label = QLabel("Оберіть режим встановлення")
        subtitle_label.setObjectName("subtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(QFont("Segoe UI", 14))
        subtitle_label.setStyleSheet("color: #6c757d; margin-top: -6px;")
        main_layout.addWidget(subtitle_label)

        main_layout.addSpacing(20)

        # === КНОПКИ ===
        # Автоматично
        self.btn_auto = QPushButton("АВТОМАТИЧНО")
        self.btn_auto.setFixedHeight(85)
        self.btn_auto.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.btn_auto.setCursor(Qt.PointingHandCursor)
        self.btn_auto.setProperty("variant", "primary")
        self.btn_auto.clicked.connect(self.on_auto_clicked)
        self.add_shadow(self.btn_auto)
        main_layout.addWidget(self.btn_auto)

        auto_hint = QLabel("рекомендовано для швидкого встановлення")
        auto_hint.setAlignment(Qt.AlignCenter)
        auto_hint.setFont(QFont("Segoe UI", 11))
        auto_hint.setStyleSheet("color: #6c757d; margin-top: -18px;")
        main_layout.addWidget(auto_hint)

        main_layout.addSpacing(10)

        # Вручну
        self.btn_manual = QPushButton("ВРУЧНУ")
        self.btn_manual.setFixedHeight(70)
        self.btn_manual.setFont(QFont("Segoe UI", 15))
        self.btn_manual.setCursor(Qt.PointingHandCursor)
        self.btn_manual.setProperty("variant", "secondary")
        self.btn_manual.clicked.connect(self.on_manual_clicked)
        self.add_shadow(self.btn_manual, blur=15)
        main_layout.addWidget(self.btn_manual)

        # accessibility: make buttons keyboard-focusable
        self.btn_auto.setFocusPolicy(Qt.StrongFocus)
        self.btn_manual.setFocusPolicy(Qt.StrongFocus)

        main_layout.addSpacing(15)

        # === ТАЙМЕР ===
        timer_frame = QFrame()
        timer_frame.setProperty("role", "timer")
        timer_layout = QHBoxLayout(timer_frame)
        timer_layout.setContentsMargins(18, 12, 18, 12)

        timer_icon = QLabel("⏱")
        timer_icon.setFont(QFont("Segoe UI", 24))
        timer_layout.addWidget(timer_icon)

        timer_text = QLabel("Автоматичний старт через")
        timer_text.setFont(QFont("Segoe UI", 13))
        timer_text.setStyleSheet("color: #92400e;")
        timer_layout.addWidget(timer_text)

        self.timer_label = QLabel(str(self.countdown))
        self.timer_label.setFont(QFont("Segoe UI", 26, QFont.Bold))
        self.timer_label.setStyleSheet("color: #d97706;")
        timer_layout.addWidget(self.timer_label)

        timer_sec = QLabel("сек")
        timer_sec.setFont(QFont("Segoe UI", 13))
        timer_sec.setStyleSheet("color: #92400e;")
        timer_layout.addWidget(timer_sec)

        timer_layout.addStretch()
        main_layout.addWidget(timer_frame)

        # === ПРОМОКОД ===
        promo_label = QLabel("Промокод (необов'язково)")
        promo_label.setFont(QFont("Segoe UI", 12))
        promo_label.setStyleSheet("color: #6c757d; margin-bottom: -10px;")
        main_layout.addWidget(promo_label)

        self.promo_input = QLineEdit()
        self.promo_input.setPlaceholderText("Введіть промокод...")
        self.promo_input.setFixedHeight(52)
        self.promo_input.setFont(QFont("Segoe UI", 13))
        self.promo_input.setObjectName("promoInput")
        main_layout.addWidget(self.promo_input)

        main_layout.addStretch()

        # === ВЕРСІЯ ===
        version_label = QLabel(f"версія {APP_VERSION}")
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setFont(QFont("Segoe UI", 11))
        version_label.setStyleSheet("color: #9ca3af;")
        main_layout.addWidget(version_label)

    def add_shadow(self, widget, blur=20):
        """Додає тінь до віджета."""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(blur)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 30))
        widget.setGraphicsEffect(shadow)

    def start_countdown(self):
        """Запускає таймер зворотного відліку."""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_countdown)
        self.timer.start(1000)

    def update_countdown(self):
        """Оновлює лічильник кожну секунду."""
        self.countdown -= 1
        self.timer_label.setText(str(self.countdown))

        if self.countdown <= 10:
            self.timer_label.setStyleSheet("color: #dc2626; font-weight: bold; font-size: 26pt;")

        if self.countdown <= 0:
            self.timer.stop()
            self.on_auto_clicked()

    def on_auto_clicked(self):
        """Обробник натискання кнопки "Автоматично"."""
        self.timer.stop()
        promo_code = self.promo_input.text().strip().upper()

        print(f"[INFO] Обрано режим: АВТОМАТИЧНО")
        if promo_code:
            print(f"[INFO] Промокод: {promo_code}")

        self.start_installation("auto", promo_code)

    def on_manual_clicked(self):
        """Обробник натискання кнопки "Вручну"."""
        self.timer.stop()
        promo_code = self.promo_input.text().strip().upper()

        print(f"[INFO] Обрано режим: ВРУЧНУ")
        if promo_code:
            print(f"[INFO] Промокод: {promo_code}")

        self.start_installation("manual", promo_code)

    def start_installation(self, mode, promo_code):
        """
        Запускає процес встановлення.

        Args:
            mode: 'auto' або 'manual'
            promo_code: промокод якщо є
        """
        from ui.installation import InstallationWindow

        self.hide()
        self.installation_window = InstallationWindow(mode, promo_code)
        self.installation_window.show()
        self.close()


if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys

    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = ModeSelectionWindow()
    window.show()

    sys.exit(app.exec_())