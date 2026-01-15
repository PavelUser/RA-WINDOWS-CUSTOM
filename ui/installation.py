# -*- coding: utf-8 -*-
"""
Экран процесса установки.
Показывает прогресс установки драйверов и софта.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QProgressBar, QFrame,
    QCheckBox, QScrollArea, QGroupBox, QMessageBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import APP_NAME, APP_VERSION
from core.hwid import generate_hwid
from core.pc_setup import PCSetup
from core.installer import Installer
from ui.i18n import get_language_manager, tr
from ui.widgets.language_dropdown import LanguageDropdown
from ui.window_utils import lock_window_to_fullscreen


class InstallationWorker(QThread):
    """
    Рабочий поток для установки.
    Выполняет установку в фоне, чтобы UI не зависал.
    """

    # Сигналы для обновления UI
    progress_updated = pyqtSignal(str, int)  # текст, процент
    installation_finished = pyqtSignal(dict)  # результаты
    step_completed = pyqtSignal(str)  # название шага

    def __init__(self, mode: str, promo_code: str, selected_items: list = None):
        super().__init__()
        self.mode = mode
        self.promo_code = promo_code
        self.selected_items = selected_items or []

        # Данные для отправки на сервер
        self.client_data = {}

    def run(self):
        """
        Основной метод выполнения в потоке.
        """
        try:
            results = {
                "success": True,
                "hwid": None,
                "pc_name": None,
                "windows_password": None,
                "lock_password": None,
                "promo_code": self.promo_code,
                "drivers_installed": [],
                "software_installed": [],
                "errors": []
            }

            # === ШАГ 1: Генерация HWID ===
            self.progress_updated.emit(tr("worker.gen_id"), 5)
            self.step_completed.emit("install.step.hwid")

            hwid = generate_hwid()
            results["hwid"] = hwid

            # === ШАГ 2: Генерация имени ПК и пароля ===
            self.progress_updated.emit(tr("worker.setup"), 15)
            self.step_completed.emit("install.step.pc")

            pc_setup = PCSetup(hwid)
            setup_data = pc_setup.generate_all()

            results["pc_name"] = setup_data["pc_name"]
            results["windows_password"] = setup_data["windows_password"]
            results["lock_password"] = setup_data["lock_password"]

            # === ШАГ 3: Установка драйверов и софта ===
            self.progress_updated.emit(tr("worker.install_components"), 25)
            self.step_completed.emit("install.step.drivers")

            installer = Installer()
            installer.set_progress_callback(self._on_installer_progress)

            if self.mode == "auto":
                # Автоматическая установка
                install_results = installer.install_all_auto()

                results["drivers_installed"] = install_results["drivers_installed"]
                results["software_installed"] = install_results["software_installed"]

                if install_results["drivers_failed"]:
                    results["errors"].extend(install_results["drivers_failed"])
                if install_results["software_failed"]:
                    results["errors"].extend(install_results["software_failed"])
                self.step_completed.emit("install.step.software")

            else:
                # Ручная установка выбранных компонентов
                self.step_completed.emit("install.step.software")

                total = len(self.selected_items)
                for i, item_name in enumerate(self.selected_items):
                    percent = int(25 + ((i + 1) / total * 60))
                    self.progress_updated.emit(tr("worker.install_item", item=item_name), percent)

                    # Симуляция установки (в реальности - вызов installer)
                    import time
                    time.sleep(1)

                    results["software_installed"].append(item_name)

            # === ШАГ 4: Применение настроек ПК ===
            self.progress_updated.emit(tr("worker.apply_settings"), 90)
            self.step_completed.emit("install.step.settings")

            # В реальности здесь будет:
            # pc_setup.apply_settings()

            # === ШАГ 5: Отправка данных на сервер ===
            self.progress_updated.emit(tr("worker.register"), 95)
            self.step_completed.emit("install.step.register")

            # Здесь будет отправка на сервер
            # api_client.register(results)

            # === Готово ===
            self.progress_updated.emit(tr("worker.done"), 100)

            self.client_data = results
            self.installation_finished.emit(results)

        except Exception as e:
            error_results = {
                "success": False,
                "errors": [str(e)]
            }
            self.installation_finished.emit(error_results)

    def _on_installer_progress(self, message: str, percent: int):
        """
        Коллбэк от установщика.
        """
        # Пересчитываем процент в диапазон 25-85%
        adjusted_percent = int(25 + (percent * 0.6))
        self.progress_updated.emit(message, adjusted_percent)


class InstallationWindow(QMainWindow):
    """
    Окно процесса установки.
    """

    def __init__(self, mode: str, promo_code: str):
        super().__init__()

        self._lm = get_language_manager()
        self.mode = mode
        self.promo_code = promo_code
        self.selected_items = []

        self.init_ui()
        self._lm.languageChanged.connect(lambda _: self.retranslate_ui())
        self.retranslate_ui()

        # Если автоматический режим - сразу запускаем
        if mode == "auto":
            self.start_installation()

    def init_ui(self):
        """
        Инициализация интерфейса.
        """
        self.setWindowTitle(f"{APP_NAME} - Встановлення")
        # Lock to fullscreen-like fixed size (no resize/maximize) to keep layout stable
        lock_window_to_fullscreen(self)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(45, 45, 45, 45)
        main_layout.setSpacing(25)

        # === TOP BAR (language toggle on the right) ===
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self.lang_select = LanguageDropdown()
        top_bar.addWidget(self.lang_select, alignment=Qt.AlignRight)
        main_layout.addLayout(top_bar)

        # === ЗАГОЛОВОК ===
        self.title = QLabel()
        self.title.setFont(QFont("Segoe UI", 26, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("color: #212529;")
        main_layout.addWidget(self.title)

        self.mode_label = QLabel()
        self.mode_label.setFont(QFont("Segoe UI", 13))
        self.mode_label.setAlignment(Qt.AlignCenter)
        self.mode_label.setStyleSheet("color: #6c757d;")
        main_layout.addWidget(self.mode_label)

        # === ПРОГРЕСС ===
        progress_frame = QFrame()
        progress_frame.setProperty("role", "card")
        progress_layout = QVBoxLayout(progress_frame)
        progress_layout.setSpacing(12)
        progress_layout.setContentsMargins(12, 12, 12, 12)

        self.status_label = QLabel()
        self.status_label.setFont(QFont("Segoe UI", 13))
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #495057; font-weight: 500;")
        self.status_label.setWordWrap(True)
        self.status_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        progress_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        # Use a thinner progress bar to reduce vertical pressure on layout
        self.progress_bar.setFixedHeight(14)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 8px;
                background-color: #e9ecef;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #27ae60, stop:1 #2ecc71);
                border-radius: 8px;
            }
        """)
        progress_layout.addWidget(self.progress_bar)

        self.percent_label = QLabel("0%")
        # Slightly smaller percent label to avoid layout overflow on narrow windows
        self.percent_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.percent_label.setAlignment(Qt.AlignCenter)
        self.percent_label.setStyleSheet("color: #0ea5a4;")
        progress_layout.addWidget(self.percent_label)

        main_layout.addWidget(progress_frame)

        # === СПИСОК ШАГОВ ===
        steps_frame = QFrame()
        steps_frame.setProperty("role", "card")
        steps_layout = QVBoxLayout(steps_frame)
        steps_layout.setSpacing(8)
        # Ensure readable left padding and avoid overlap
        steps_layout.setContentsMargins(12, 12, 12, 12)

        self.steps_title = QLabel()
        self.steps_title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.steps_title.setObjectName("subtitle")
        steps_layout.addWidget(self.steps_title)

        self.step_keys = [
            "install.step.hwid",
            "install.step.pc",
            "install.step.drivers",
            "install.step.software",
            "install.step.settings",
            "install.step.register",
        ]

        # Robust step list (no Unicode bullets; uses styled dot + text)
        self.step_widgets = {}  # key -> (row_frame, text_label)
        for key in self.step_keys:
            row = QFrame()
            row.setProperty("role", "stepRow")
            row.setProperty("state", "pending")  # pending|done
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(6, 4, 6, 4)
            row_layout.setSpacing(10)

            dot = QLabel()
            dot.setProperty("role", "stepDot")
            dot.setFixedSize(10, 10)
            row_layout.addWidget(dot, alignment=Qt.AlignTop)

            text = QLabel()
            text.setProperty("role", "stepText")
            text.setFont(QFont("Segoe UI", 12))
            text.setWordWrap(True)
            row_layout.addWidget(text)

            steps_layout.addWidget(row)
            self.step_widgets[key] = (row, text)

        main_layout.addWidget(steps_frame)

        # === РУЧНОЙ РЕЖИМ - ВЫБОР КОМПОНЕНТОВ ===
        if self.mode == "manual":
            self.init_manual_selection(main_layout)

        main_layout.addStretch()

        # === КНОПКИ ===
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)

        self.btn_cancel = QPushButton()
        self.btn_cancel.setFixedHeight(45)
        self.btn_cancel.setFont(QFont("Segoe UI", 11))
        self.btn_cancel.setProperty("variant", "muted")
        self.btn_cancel.clicked.connect(self.close)
        buttons_layout.addWidget(self.btn_cancel)

        if self.mode == "manual":
            self.btn_start = QPushButton()
            self.btn_start.setFixedHeight(45)
            self.btn_start.setFont(QFont("Segoe UI", 11))
            self.btn_start.setProperty("variant", "primary")
            self.btn_start.clicked.connect(self.start_installation)
            buttons_layout.addWidget(self.btn_start)

        main_layout.addLayout(buttons_layout)

    def init_manual_selection(self, parent_layout):
        """
        Инициализация выбора компонентов для ручного режима.
        """
        # Создаем область прокрутки
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedHeight(220)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(15)

        # Группа драйверов
        drivers_group = QGroupBox()
        drivers_group.setFont(QFont("Segoe UI", 12, QFont.Bold))
        drivers_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 15px;
                background-color: white;
            }
            QGroupBox::title {
                color: #212529;
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
            }
        """)
        drivers_layout = QVBoxLayout(drivers_group)
        drivers_layout.setSpacing(10)
        drivers_layout.setContentsMargins(15, 20, 15, 15)

        self.driver_checkboxes = []
        drivers = ["NVIDIA Graphics", "AMD Radeon", "Realtek Audio", "Realtek Network"]
        for driver in drivers:
            cb = QCheckBox(driver)
            cb.setFont(QFont("Segoe UI", 11))
            cb.setStyleSheet("QCheckBox { color: #495057; }")
            cb.setChecked(True)
            drivers_layout.addWidget(cb)
            self.driver_checkboxes.append(cb)

        scroll_layout.addWidget(drivers_group)

        # Группа софта
        software_group = QGroupBox()
        software_group.setFont(QFont("Segoe UI", 12, QFont.Bold))
        software_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 15px;
                background-color: white;
            }
            QGroupBox::title {
                color: #212529;
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
            }
        """)
        software_layout = QVBoxLayout(software_group)
        software_layout.setSpacing(10)
        software_layout.setContentsMargins(15, 20, 15, 15)

        self.software_checkboxes = []
        software_list = ["Google Chrome", "7-Zip", "Telegram", "VLC Player"]
        for soft in software_list:
            cb = QCheckBox(soft)
            cb.setFont(QFont("Segoe UI", 11))
            cb.setStyleSheet("QCheckBox { color: #495057; }")
            cb.setChecked(True)
            software_layout.addWidget(cb)
            self.software_checkboxes.append(cb)

        scroll_layout.addWidget(software_group)

        scroll.setWidget(scroll_content)
        parent_layout.addWidget(scroll)

        # give group boxes a consistent objectName so styling applies
        drivers_group.setObjectName("driversGroup")
        software_group.setObjectName("softwareGroup")
        self.drivers_group = drivers_group
        self.software_group = software_group

    def start_installation(self):
        """
        Запускает процесс установки.
        """
        # Собираем выбранные элементы (для ручного режима)
        if self.mode == "manual":
            self.selected_items = []

            for cb in self.driver_checkboxes:
                if cb.isChecked():
                    self.selected_items.append(cb.text())

            for cb in self.software_checkboxes:
                if cb.isChecked():
                    self.selected_items.append(cb.text())

            if hasattr(self, 'btn_start'):
                self.btn_start.setEnabled(False)

        # Создаем и запускаем рабочий поток
        self.worker = InstallationWorker(
            self.mode,
            self.promo_code,
            self.selected_items
        )

        self.worker.progress_updated.connect(self.on_progress_updated)
        self.worker.step_completed.connect(self.on_step_completed)
        self.worker.installation_finished.connect(self.on_installation_finished)

        self.worker.start()

        self.btn_cancel.setEnabled(False)

    def on_progress_updated(self, message: str, percent: int):
        """
        Обработчик обновления прогресса.
        """
        self.status_label.setText(message)
        self.progress_bar.setValue(percent)
        self.percent_label.setText(f"{percent}%")
        # update percent color on progress
        if percent >= 100:
            self.percent_label.setStyleSheet("color: #16a34a;")
        else:
            self.percent_label.setStyleSheet("color: #0ea5a4;")

    def on_step_completed(self, step_name: str):
        """
        Обработчик завершения шага.
        """
        key = (step_name or "").strip()
        if key in getattr(self, "step_widgets", {}):
            self._mark_step_done(key)
            return

        # Backwards-compat fallback: try to match by localized text
        step_name_l = key.lower()
        for k in getattr(self, "step_widgets", {}).keys():
            candidate = tr(k).lower()
            if candidate and (candidate in step_name_l or step_name_l in candidate):
                self._mark_step_done(k)
                return

    def on_installation_finished(self, results: dict):
        """
        Обработчик завершения установки.
        """
        if results.get("success", False):
            # Показываем результаты
            self.show_results(results)
        else:
            # Показываем ошибки
            errors = "\n".join(results.get("errors", ["Невідома помилка"]))
            QMessageBox.critical(
                self,
                tr("err.title"),
                tr("err.install_failed", errors=errors)
            )

        self.btn_cancel.setEnabled(True)
        self.btn_cancel.setText(tr("common.close"))

    def _mark_step_done(self, key: str):
        row, _text = self.step_widgets[key]
        row.setProperty("state", "done")
        # Force style refresh for dynamic properties
        row.style().unpolish(row)
        row.style().polish(row)
        row.update()

    def retranslate_ui(self):
        self.title.setText(tr("install.title"))
        self.mode_label.setText(tr("install.mode.auto") if self.mode == "auto" else tr("install.mode.manual"))
        if self.progress_bar.value() <= 0:
            self.status_label.setText(tr("install.status.prep"))
        self.steps_title.setText(tr("install.steps.title"))
        for key, (row, text_label) in getattr(self, "step_widgets", {}).items():
            text_label.setText(tr(key))

        self.btn_cancel.setText(tr("install.btn.cancel"))
        if hasattr(self, "btn_start"):
            self.btn_start.setText(tr("install.btn.start"))

        if hasattr(self, "drivers_group"):
            self.drivers_group.setTitle(tr("install.manual.drivers_group"))
        if hasattr(self, "software_group"):
            self.software_group.setTitle(tr("install.manual.software_group"))

    def show_results(self, results: dict):
        """
        Показывает результаты установки.
        """
        from ui.completion import CompletionWindow

        self.hide()

        self.completion_window = CompletionWindow(results)
        self.completion_window.show()

        self.close()


# Для тестирования
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # Тест автоматического режима
    window = InstallationWindow("auto", "TEST123")
    window.show()

    sys.exit(app.exec_())
