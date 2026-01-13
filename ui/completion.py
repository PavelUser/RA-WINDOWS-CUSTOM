# -*- coding: utf-8 -*-
"""
Экран завершения установки.
Показывает результаты и данные для пользователя.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFrame, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import APP_NAME, TRIAL_DAYS


class CompletionWindow(QMainWindow):
    """
    Окно завершения установки.
    Показывает информацию о системе и пробном периоде.
    """

    def __init__(self, results: dict):
        super().__init__()

        self.results = results
        self.init_ui()

    def init_ui(self):
        """
        Инициализация интерфейса.
        """
        self.setWindowTitle(f"{APP_NAME} - Встановлення завершено")
        # Allow resizing for better readability on different screens
        self.setMinimumSize(520, 520)
        self.resize(620, 620)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)

        # === ЗАГОЛОВОК ===
        success_icon = QLabel("✅")
        success_icon.setFont(QFont("Segoe UI", 40))
        success_icon.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(success_icon)

        title = QLabel("Встановлення завершено!")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #16a34a;")
        title.setObjectName("title")
        main_layout.addWidget(title)

        # === ИНФОРМАЦИЯ О СИСТЕМЕ ===
        info_frame = QFrame()
        info_frame.setProperty("role", "card")
        info_layout = QVBoxLayout(info_frame)

        info_title = QLabel("Дані вашої системи:")
        info_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        info_layout.addWidget(info_title)

        # ID системы
        hwid_layout = QHBoxLayout()
        hwid_label = QLabel("ID системи:")
        hwid_label.setProperty("class", "small")
        hwid_layout.addWidget(hwid_label)

        hwid_value = QLabel(self.results.get("hwid", "N/A"))
        hwid_value.setFont(QFont("Consolas", 11, QFont.Bold))
        hwid_value.setStyleSheet("color: #0f172a;")
        hwid_value.setWordWrap(True)
        hwid_value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        hwid_layout.addWidget(hwid_value)
        hwid_layout.addStretch()
        info_layout.addLayout(hwid_layout)

        # Имя ПК
        pc_layout = QHBoxLayout()
        pc_label = QLabel("Ім'я ПК:")
        pc_label.setProperty("class", "small")
        pc_layout.addWidget(pc_label)

        pc_value = QLabel(self.results.get("pc_name", "N/A"))
        pc_value.setFont(QFont("Consolas", 11, QFont.Bold))
        pc_value.setStyleSheet("color: #0f172a;")
        pc_value.setWordWrap(True)
        pc_value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        pc_layout.addWidget(pc_value)
        pc_layout.addStretch()
        info_layout.addLayout(pc_layout)

        main_layout.addWidget(info_frame)

        # === ПРОБНЫЙ ПЕРИОД ===
        trial_frame = QFrame()
        trial_frame.setStyleSheet("""
            QFrame {
                background-color: #fff3cd;
                border: 1px solid #ffc107;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        trial_layout = QVBoxLayout(trial_frame)

        trial_icon_text = QHBoxLayout()
        trial_icon = QLabel("⏱️")
        trial_icon.setFont(QFont("Segoe UI", 18))
        trial_icon_text.addWidget(trial_icon)

        trial_text = QLabel(f"Пробний період: {TRIAL_DAYS} днів")
        trial_text.setFont(QFont("Segoe UI", 13, QFont.Bold))
        trial_text.setStyleSheet("color: #856404;")
        trial_icon_text.addWidget(trial_text)
        trial_icon_text.addStretch()

        trial_layout.addLayout(trial_icon_text)

        trial_info = QLabel(
            "Після закінчення пробного періоду необхідно активувати систему.\n"
            "Зв'яжіться з технічною підтримкою для отримання ключа активації."
        )
        trial_info.setStyleSheet("color: #856404; font-size: 12px;")
        trial_info.setWordWrap(True)
        trial_layout.addWidget(trial_info)

        main_layout.addWidget(trial_frame)

        # === ПРОМОКОД (если есть) ===
        promo = self.results.get("promo_code")
        if promo:
            promo_frame = QFrame()
            promo_frame.setStyleSheet("""
                QFrame {
                    background-color: #d4edda;
                    border: 1px solid #28a745;
                    border-radius: 8px;
                    padding: 10px;
                }
            """)
            promo_layout = QHBoxLayout(promo_frame)

            promo_icon = QLabel("🎁")
            promo_icon.setFont(QFont("Segoe UI", 16))
            promo_layout.addWidget(promo_icon)

            promo_text = QLabel(f"Промокод {promo} застосовано! Знижка 10%")
            promo_text.setStyleSheet("color: #155724; font-weight: bold;")
            promo_layout.addWidget(promo_text)
            promo_layout.addStretch()

            main_layout.addWidget(promo_frame)

        # === УСТАНОВЛЕННЫЕ КОМПОНЕНТЫ ===
        installed_frame = QFrame()
        installed_frame.setStyleSheet("""
            QFrame {
                background-color: #fff;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        installed_layout = QVBoxLayout(installed_frame)

        installed_title = QLabel("Встановлено:")
        installed_title.setFont(QFont("Segoe UI", 10, QFont.Bold))
        installed_layout.addWidget(installed_title)

        # Драйверы
        drivers = self.results.get("drivers_installed", [])
        if drivers:
            drivers_text = ", ".join(drivers)
            drivers_label = QLabel(f"🔧 Драйвери: {drivers_text}")
            drivers_label.setStyleSheet("color: #495057; font-size: 11px;")
            drivers_label.setWordWrap(True)
            installed_layout.addWidget(drivers_label)

        # Софт
        software = self.results.get("software_installed", [])
        if software:
            software_text = ", ".join(software)
            software_label = QLabel(f"📦 Програми: {software_text}")
            software_label.setStyleSheet("color: #495057; font-size: 11px;")
            software_label.setWordWrap(True)
            installed_layout.addWidget(software_label)

        if not drivers and not software:
            no_items = QLabel("Компоненти не встановлювались")
            no_items.setStyleSheet("color: #6c757d; font-style: italic;")
            installed_layout.addWidget(no_items)

        main_layout.addWidget(installed_frame)

        main_layout.addStretch()

        # === КНОПКА ЗАКРЫТИЯ ===
        btn_finish = QPushButton("Завершити")
        btn_finish.setFixedHeight(45)
        btn_finish.setFont(QFont("Segoe UI", 11, QFont.Bold))
        btn_finish.setCursor(Qt.PointingHandCursor)
        btn_finish.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        btn_finish.clicked.connect(self.on_finish)
        main_layout.addWidget(btn_finish)

    def on_finish(self):
        """
        Обработчик кнопки "Завершить".
        """
        # Показываем напоминание о перезагрузке
        reply = QMessageBox.information(
            self,
            "Перезавантаження",
            "Для застосування всіх змін рекомендується перезавантажити комп'ютер.\n\n"
            "Перезавантажити зараз?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            # Перезагрузка
            import subprocess
            subprocess.run("shutdown /r /t 5", shell=True)

        self.close()


# Для тестирования
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    test_results = {
        "hwid": "A3F5-E8D2-C1B4-A9F7",
        "pc_name": "POMICH-X7K2",
        "windows_password": "Kj7mPq2x",
        "lock_password": "XK7M2PQ9",
        "promo_code": "COFFEE2026",
        "drivers_installed": ["NVIDIA Graphics", "Realtek Audio"],
        "software_installed": ["Google Chrome", "7-Zip", "Telegram"]
    }

    window = CompletionWindow(test_results)
    window.show()

    sys.exit(app.exec_())
