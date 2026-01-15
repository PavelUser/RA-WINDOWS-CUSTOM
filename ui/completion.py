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
from ui.i18n import get_language_manager, tr
from ui.widgets.language_dropdown import LanguageDropdown
from ui.window_utils import lock_window_to_fullscreen


class CompletionWindow(QMainWindow):
    """
    Окно завершения установки.
    Показывает информацию о системе и пробном периоде.
    """

    def __init__(self, results: dict):
        super().__init__()

        self.results = results
        self._lm = get_language_manager()
        self.init_ui()
        self._lm.languageChanged.connect(lambda _: self.retranslate_ui())
        self.retranslate_ui()

    def init_ui(self):
        """
        Инициализация интерфейса.
        """
        self.setWindowTitle(f"{APP_NAME} - Встановлення завершено")
        # Lock to fullscreen-like fixed size (no resize/maximize) to keep layout stable
        lock_window_to_fullscreen(self)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)

        # === TOP BAR (language toggle on the right) ===
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self.lang_select = LanguageDropdown()
        top_bar.addWidget(self.lang_select, alignment=Qt.AlignRight)
        main_layout.addLayout(top_bar)

        # === ЗАГОЛОВОК ===
        success_icon = QLabel("✅")
        success_icon.setFont(QFont("Segoe UI", 40))
        success_icon.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(success_icon)

        self.title = QLabel()
        self.title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("color: #16a34a;")
        self.title.setObjectName("title")
        main_layout.addWidget(self.title)

        # === ИНФОРМАЦИЯ О СИСТЕМЕ ===
        info_frame = QFrame()
        info_frame.setProperty("role", "card")
        info_layout = QVBoxLayout(info_frame)

        self.info_title = QLabel()
        self.info_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        info_layout.addWidget(self.info_title)

        # ID системы
        hwid_layout = QHBoxLayout()
        self.hwid_label = QLabel()
        self.hwid_label.setProperty("class", "small")
        hwid_layout.addWidget(self.hwid_label)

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
        self.pc_label = QLabel()
        self.pc_label.setProperty("class", "small")
        pc_layout.addWidget(self.pc_label)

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

        self.trial_text = QLabel()
        self.trial_text.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.trial_text.setStyleSheet("color: #856404;")
        trial_icon_text.addWidget(self.trial_text)
        trial_icon_text.addStretch()

        trial_layout.addLayout(trial_icon_text)

        self.trial_info = QLabel()
        self.trial_info.setStyleSheet("color: #856404; font-size: 12px;")
        self.trial_info.setWordWrap(True)
        trial_layout.addWidget(self.trial_info)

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

            self.promo_text = QLabel()
            self.promo_text.setStyleSheet("color: #155724; font-weight: bold;")
            promo_layout.addWidget(self.promo_text)
            promo_layout.addStretch()

            main_layout.addWidget(promo_frame)
        else:
            self.promo_text = None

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

        self.installed_title = QLabel()
        self.installed_title.setFont(QFont("Segoe UI", 10, QFont.Bold))
        installed_layout.addWidget(self.installed_title)

        # Драйверы
        drivers = self.results.get("drivers_installed", [])
        if drivers:
            self.drivers_label = QLabel()
            self.drivers_label.setStyleSheet("color: #495057; font-size: 11px;")
            self.drivers_label.setWordWrap(True)
            installed_layout.addWidget(self.drivers_label)
        else:
            self.drivers_label = None

        # Софт
        software = self.results.get("software_installed", [])
        if software:
            self.software_label = QLabel()
            self.software_label.setStyleSheet("color: #495057; font-size: 11px;")
            self.software_label.setWordWrap(True)
            installed_layout.addWidget(self.software_label)
        else:
            self.software_label = None

        if not drivers and not software:
            self.no_items = QLabel()
            self.no_items.setStyleSheet("color: #6c757d; font-style: italic;")
            installed_layout.addWidget(self.no_items)
        else:
            self.no_items = None

        main_layout.addWidget(installed_frame)

        main_layout.addStretch()

        # === КНОПКА ЗАКРЫТИЯ ===
        self.btn_finish = QPushButton()
        self.btn_finish.setFixedHeight(45)
        self.btn_finish.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.btn_finish.setCursor(Qt.PointingHandCursor)
        self.btn_finish.setStyleSheet("""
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
        self.btn_finish.clicked.connect(self.on_finish)
        main_layout.addWidget(self.btn_finish)

    def retranslate_ui(self):
        self.title.setText(tr("done.title"))
        self.info_title.setText(tr("done.system_data"))
        self.hwid_label.setText(tr("done.hwid"))
        self.pc_label.setText(tr("done.pc_name"))
        self.trial_text.setText(tr("done.trial.title", days=TRIAL_DAYS))
        self.trial_info.setText(tr("done.trial.body"))

        promo = self.results.get("promo_code")
        if promo and self.promo_text is not None:
            self.promo_text.setText(tr("done.promo.applied", promo=promo))

        self.installed_title.setText(tr("done.installed.title"))

        drivers = self.results.get("drivers_installed", [])
        if self.drivers_label is not None and drivers:
            self.drivers_label.setText(tr("done.installed.drivers", items=", ".join(drivers)))

        software = self.results.get("software_installed", [])
        if self.software_label is not None and software:
            self.software_label.setText(tr("done.installed.software", items=", ".join(software)))

        if self.no_items is not None:
            self.no_items.setText(tr("done.installed.none"))

        self.btn_finish.setText(tr("done.btn.finish"))

    def on_finish(self):
        """
        Обработчик кнопки "Завершить".
        """
        # Показываем напоминание о перезагрузке
        reply = QMessageBox.information(
            self,
            tr("done.reboot.title"),
            tr("done.reboot.body"),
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
