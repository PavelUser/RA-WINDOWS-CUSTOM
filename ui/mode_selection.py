# -*- coding: utf-8 -*-
"""
Екран вибору режиму встановлення.
Крок 0: вибір способу. Основна дія — "Оптимальний вибір Windows" (скан заліза),
альтернатива — "Ручне встановлення".
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QFrame, QMessageBox, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import APP_NAME, APP_VERSION
from ui.i18n import get_language_manager, tr
from ui.widgets.language_dropdown import LanguageDropdown
from ui.window_utils import lock_window_to_fullscreen
from ui.widgets.dots_loader import DotsLoader
from ui.widgets.ambient_background import AmbientBackground
from ui.windows_online_install import WindowsOnlineInstallWindow


class ModeSelectionWindow(QMainWindow):
    """
    Головне вікно вибору режиму встановлення.
    Показує дві кнопки: Автоматично та Вручну.
    Таймер зворотного відліку 100 секунд.
    """

    mode_selected = pyqtSignal(str, str)  # режим, промокод

    def __init__(self):
        super().__init__()
        self._lm = get_language_manager()
        self.init_ui()
        self._lm.languageChanged.connect(lambda _: self.retranslate_ui())
        self.retranslate_ui()

    def init_ui(self):
        """Ініціалізація інтерфейсу."""
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        # Lock to fullscreen-like fixed size (no resize/maximize) to keep layout stable
        lock_window_to_fullscreen(self)
        
        # Основний стиль вікна
        # Use global stylesheet from ui.style (applied in main)
        self.setObjectName("modeWindow")

        # Ambient background + content overlay
        central_widget = AmbientBackground()
        self.setCentralWidget(central_widget)
        
        content = QFrame()
        content.setObjectName("contentRoot")
        content.setProperty("role", "glass")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(22)

        # center content with side margins
        root = QHBoxLayout(central_widget)
        root.setContentsMargins(40, 40, 40, 40)
        root.addStretch(1)
        root.addWidget(content, 2)
        root.addStretch(1)

        main_layout = content_layout

        # ensure blobs never appear under the glass card
        central_widget.set_exclude_widget(content, padding=34)

        # === TOP BAR (language toggle on the right) ===
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self.lang_select = LanguageDropdown()
        top_bar.addWidget(self.lang_select, alignment=Qt.AlignRight)
        main_layout.addLayout(top_bar)

        # === ЗАГОЛОВОК ===
        self.title_label = QLabel()
        self.title_label.setObjectName("title")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Segoe UI", 34, QFont.Bold))
        main_layout.addWidget(self.title_label)

        self.subtitle_label = QLabel()
        self.subtitle_label.setObjectName("subtitle")
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        self.subtitle_label.setFont(QFont("Segoe UI", 14))
        main_layout.addWidget(self.subtitle_label)

        self.dots = DotsLoader(dot_color="#94a3b8")
        main_layout.addWidget(self.dots, alignment=Qt.AlignCenter)

        main_layout.addSpacing(20)

        # === КНОПКИ ===
        # Optimal (auto detect)
        self.btn_optimal = QPushButton()
        self.btn_optimal.setFixedHeight(92)
        self.btn_optimal.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.btn_optimal.setCursor(Qt.PointingHandCursor)
        self.btn_optimal.setProperty("variant", "primary")
        self.btn_optimal.clicked.connect(self.on_optimal_clicked)
        self.add_shadow(self.btn_optimal)
        main_layout.addWidget(self.btn_optimal)

        self.optimal_hint = QLabel()
        self.optimal_hint.setAlignment(Qt.AlignCenter)
        self.optimal_hint.setFont(QFont("Segoe UI", 11))
        self.optimal_hint.setObjectName("subtitle")
        main_layout.addWidget(self.optimal_hint)

        main_layout.addSpacing(12)

        # Manual
        self.btn_manual = QPushButton()
        self.btn_manual.setFixedHeight(64)
        self.btn_manual.setFont(QFont("Segoe UI", 14))
        self.btn_manual.setCursor(Qt.PointingHandCursor)
        self.btn_manual.setProperty("variant", "secondary")
        self.btn_manual.clicked.connect(self.on_manual_clicked)
        self.add_shadow(self.btn_manual, blur=14)
        main_layout.addWidget(self.btn_manual)

        self.manual_hint = QLabel()
        self.manual_hint.setAlignment(Qt.AlignCenter)
        self.manual_hint.setFont(QFont("Segoe UI", 11))
        self.manual_hint.setObjectName("subtitle")
        main_layout.addWidget(self.manual_hint)

        self.btn_optimal.setFocusPolicy(Qt.StrongFocus)
        self.btn_manual.setFocusPolicy(Qt.StrongFocus)

        # === ПРОМОКОД ===
        self.promo_label = QLabel()
        self.promo_label.setFont(QFont("Segoe UI", 12))
        self.promo_label.setObjectName("subtitle")
        main_layout.addWidget(self.promo_label)

        self.promo_input = QLineEdit()
        self.promo_input.setFixedHeight(52)
        self.promo_input.setFont(QFont("Segoe UI", 13))
        self.promo_input.setObjectName("promoInput")
        main_layout.addWidget(self.promo_input)

        main_layout.addStretch()

        # === ВЕРСІЯ ===
        self.version_label = QLabel()
        self.version_label.setAlignment(Qt.AlignCenter)
        self.version_label.setFont(QFont("Segoe UI", 11))
        self.version_label.setStyleSheet("color: #9ca3af;")
        main_layout.addWidget(self.version_label)

    def retranslate_ui(self):
        self.title_label.setText(tr("mode.title"))
        self.subtitle_label.setText(tr("mode.subtitle"))
        self.btn_optimal.setText(tr("mode.optimal"))
        self.optimal_hint.setText(tr("mode.optimal_hint"))
        self.btn_manual.setText(tr("mode.manual"))
        self.manual_hint.setText(tr("mode.manual_hint"))
        self.promo_label.setText(tr("mode.promo.label"))
        self.promo_input.setPlaceholderText(tr("mode.promo.placeholder"))
        self.version_label.setText(tr("mode.version", version=APP_VERSION))

    def add_shadow(self, widget, blur=20):
        """Додає тінь до віджета."""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(blur)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 30))
        widget.setGraphicsEffect(shadow)

    def on_optimal_clicked(self):
        promo_code = self.promo_input.text().strip().upper()
        # Automatic = online install window (no USB)
        self.hide()
        w = WindowsOnlineInstallWindow(promo_code=promo_code)
        w.show()
        self.close()

    def on_manual_clicked(self):
        """Обробник натискання кнопки "Вручну"."""
        promo_code = self.promo_input.text().strip().upper()

        print(f"[INFO] Обрано режим: ВРУЧНУ")
        if promo_code:
            print(f"[INFO] Промокод: {promo_code}")

        # Manual = USB flow
        self.start_installation("manual", promo_code)

    def start_installation(self, mode, promo_code, preset=None):
        """
        Запускає процес встановлення.

        Args:
            mode: 'auto' або 'manual'
            promo_code: промокод якщо є
        """
        from ui.windows_step1 import WindowsStep1Window

        self.hide()
        self.step1_window = WindowsStep1Window(mode, promo_code, preset=preset)
        self.step1_window.show()
        self.close()


if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys

    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = ModeSelectionWindow()
    window.show()

    sys.exit(app.exec_())