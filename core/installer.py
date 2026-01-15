# -*- coding: utf-8 -*-
"""
Модуль установки драйверов и софта.
Автоматическое определение железа и установка нужных компонентов.
"""

import subprocess
import os
import time
from typing import List, Dict, Callable, Optional


class DriverInfo:
    """
    Информация о драйвере.
    """

    def __init__(
        self,
        name: str,
        category: str,
        installer_path: str,
        silent_args: str = "/silent",
        download_url: str = "",
        sha256: str = "",
        installer_type: str = "exe",
    ):
        self.name = name
        self.category = category  # video, audio, network, chipset
        self.installer_path = installer_path
        self.silent_args = silent_args
        self.download_url = download_url
        self.sha256 = sha256
        self.installer_type = installer_type
        self.installed = False


class SoftwareInfo:
    """
    Информация о софте.
    """

    def __init__(
        self,
        name: str,
        category: str,
        installer_path: str,
        silent_args: str = "/S",
        download_url: str = "",
        sha256: str = "",
        installer_type: str = "exe",
    ):
        self.name = name
        self.category = category  # browser, office, utils, media
        self.installer_path = installer_path
        self.silent_args = silent_args
        self.download_url = download_url
        self.sha256 = sha256
        self.installer_type = installer_type
        self.installed = False


class HardwareDetector:
    """
    Определение железа компьютера.
    """

    @staticmethod
    def get_gpu_info() -> Dict[str, str]:
        """
        Получает информацию о видеокарте.
        """
        try:
            result = subprocess.check_output(
                "wmic path win32_VideoController get name",
                shell=True
            ).decode('utf-8', errors='ignore')

            lines = [l.strip() for l in result.split('\n') if l.strip() and l.strip() != 'Name']

            gpu_name = lines[0] if lines else "Unknown"

            # Определяем производителя
            gpu_name_lower = gpu_name.lower()
            if 'nvidia' in gpu_name_lower or 'geforce' in gpu_name_lower:
                vendor = "nvidia"
            elif 'amd' in gpu_name_lower or 'radeon' in gpu_name_lower:
                vendor = "amd"
            elif 'intel' in gpu_name_lower:
                vendor = "intel"
            else:
                vendor = "unknown"

            return {"name": gpu_name, "vendor": vendor}

        except Exception as e:
            print(f"[ERROR] Ошибка определения GPU: {e}")
            return {"name": "Unknown", "vendor": "unknown"}

    @staticmethod
    def get_audio_info() -> Dict[str, str]:
        """
        Получает информацию о звуковой карте.
        """
        try:
            result = subprocess.check_output(
                "wmic sounddev get name",
                shell=True
            ).decode('utf-8', errors='ignore')

            lines = [l.strip() for l in result.split('\n') if l.strip() and l.strip() != 'Name']

            audio_name = lines[0] if lines else "Unknown"

            # Определяем тип
            audio_name_lower = audio_name.lower()
            if 'realtek' in audio_name_lower:
                vendor = "realtek"
            elif 'nvidia' in audio_name_lower:
                vendor = "nvidia_hdmi"
            else:
                vendor = "generic"

            return {"name": audio_name, "vendor": vendor}

        except Exception as e:
            print(f"[ERROR] Ошибка определения Audio: {e}")
            return {"name": "Unknown", "vendor": "generic"}

    @staticmethod
    def get_network_info() -> List[Dict[str, str]]:
        """
        Получает информацию о сетевых адаптерах.
        """
        adapters = []
        try:
            result = subprocess.check_output(
                "wmic nic where NetEnabled=true get name",
                shell=True
            ).decode('utf-8', errors='ignore')

            lines = [l.strip() for l in result.split('\n') if l.strip() and l.strip() != 'Name']

            for name in lines:
                name_lower = name.lower()
                if 'realtek' in name_lower:
                    vendor = "realtek"
                elif 'intel' in name_lower:
                    vendor = "intel"
                elif 'broadcom' in name_lower:
                    vendor = "broadcom"
                elif 'qualcomm' in name_lower or 'atheros' in name_lower:
                    vendor = "qualcomm"
                else:
                    vendor = "generic"

                adapters.append({"name": name, "vendor": vendor})

            return adapters

        except Exception as e:
            print(f"[ERROR] Ошибка определения сети: {e}")
            return []


class Installer:
    """
    Главный класс установщика.
    Управляет установкой драйверов и софта.
    """

    def __init__(self, base_path: str = None):
        """
        Инициализация.

        Args:
            base_path: Базовый путь к папке с установщиками
        """
        if base_path is None:
            # По умолчанию - папка рядом с программой
            base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

        self.base_path = base_path
        self.drivers_path = os.path.join(base_path, "drivers")
        self.software_path = os.path.join(base_path, "software")

        self.hardware_detector = HardwareDetector()

        # Коллбэк для обновления прогресса
        self.progress_callback: Optional[Callable[[str, int], None]] = None

        # Списки драйверов и софта
        self.available_drivers: List[DriverInfo] = []
        self.available_software: List[SoftwareInfo] = []

        self._scan_available()

    def set_progress_callback(self, callback: Callable[[str, int], None]):
        """
        Устанавливает коллбэк для обновления прогресса.

        Args:
            callback: Функция(текст, процент)
        """
        self.progress_callback = callback

    def _update_progress(self, message: str, percent: int):
        """
        Обновляет прогресс.
        """
        print(f"[{percent}%] {message}")
        if self.progress_callback:
            self.progress_callback(message, percent)

    def _scan_available(self):
        """
        Сканирует доступные драйверы и софт.
        """
        # Определяем какие драйверы доступны
        # Optional: catalogs can provide download URLs; otherwise local installers are used.
        try:
            import sys
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from config import DRIVER_CATALOG, SOFTWARE_CATALOG
        except Exception:
            DRIVER_CATALOG, SOFTWARE_CATALOG = {}, {}

        def d(name: str):
            return (DRIVER_CATALOG.get(name) or {})

        def s(name: str):
            return (SOFTWARE_CATALOG.get(name) or {})

        self.available_drivers = [
            DriverInfo(
                "NVIDIA Graphics",
                "video",
                os.path.join(self.drivers_path, "video", "nvidia_setup.exe"),
                download_url=d("NVIDIA Graphics").get("url", ""),
                sha256=d("NVIDIA Graphics").get("sha256", ""),
                silent_args=d("NVIDIA Graphics").get("silent", "/silent"),
                installer_type=d("NVIDIA Graphics").get("type", "exe"),
            ),
            DriverInfo(
                "AMD Radeon",
                "video",
                os.path.join(self.drivers_path, "video", "amd_setup.exe"),
                download_url=d("AMD Radeon").get("url", ""),
                sha256=d("AMD Radeon").get("sha256", ""),
                silent_args=d("AMD Radeon").get("silent", "/silent"),
                installer_type=d("AMD Radeon").get("type", "exe"),
            ),
            DriverInfo(
                "Intel Graphics",
                "video",
                os.path.join(self.drivers_path, "video", "intel_setup.exe"),
                download_url=d("Intel Graphics").get("url", ""),
                sha256=d("Intel Graphics").get("sha256", ""),
                silent_args=d("Intel Graphics").get("silent", "/silent"),
                installer_type=d("Intel Graphics").get("type", "exe"),
            ),
            DriverInfo(
                "Realtek Audio",
                "audio",
                os.path.join(self.drivers_path, "audio", "realtek_setup.exe"),
                download_url=d("Realtek Audio").get("url", ""),
                sha256=d("Realtek Audio").get("sha256", ""),
                silent_args=d("Realtek Audio").get("silent", "/silent"),
                installer_type=d("Realtek Audio").get("type", "exe"),
            ),
            DriverInfo(
                "Realtek Network",
                "network",
                os.path.join(self.drivers_path, "network", "realtek_lan.exe"),
                download_url=d("Realtek Network").get("url", ""),
                sha256=d("Realtek Network").get("sha256", ""),
                silent_args=d("Realtek Network").get("silent", "/silent"),
                installer_type=d("Realtek Network").get("type", "exe"),
            ),
            DriverInfo(
                "Intel Network",
                "network",
                os.path.join(self.drivers_path, "network", "intel_lan.exe"),
                download_url=d("Intel Network").get("url", ""),
                sha256=d("Intel Network").get("sha256", ""),
                silent_args=d("Intel Network").get("silent", "/silent"),
                installer_type=d("Intel Network").get("type", "exe"),
            ),
        ]

        # Определяем доступный софт
        self.available_software = [
            SoftwareInfo(
                "Google Chrome",
                "browser",
                os.path.join(self.software_path, "browsers", "chrome_setup.exe"),
                download_url=s("Google Chrome").get("url", ""),
                sha256=s("Google Chrome").get("sha256", ""),
                silent_args=s("Google Chrome").get("silent", "/S"),
                installer_type=s("Google Chrome").get("type", "exe"),
            ),
            SoftwareInfo(
                "Mozilla Firefox",
                "browser",
                os.path.join(self.software_path, "browsers", "firefox_setup.exe"),
                download_url=s("Mozilla Firefox").get("url", ""),
                sha256=s("Mozilla Firefox").get("sha256", ""),
                silent_args=s("Mozilla Firefox").get("silent", "/S"),
                installer_type=s("Mozilla Firefox").get("type", "exe"),
            ),
            SoftwareInfo(
                "Microsoft Office",
                "office",
                os.path.join(self.software_path, "office", "office_setup.exe"),
                download_url=s("Microsoft Office").get("url", ""),
                sha256=s("Microsoft Office").get("sha256", ""),
                silent_args=s("Microsoft Office").get("silent", "/quiet"),
                installer_type=s("Microsoft Office").get("type", "exe"),
            ),
            SoftwareInfo(
                "7-Zip",
                "utils",
                os.path.join(self.software_path, "utils", "7zip_setup.exe"),
                download_url=s("7-Zip").get("url", ""),
                sha256=s("7-Zip").get("sha256", ""),
                silent_args=s("7-Zip").get("silent", "/S"),
                installer_type=s("7-Zip").get("type", "exe"),
            ),
            SoftwareInfo(
                "WinRAR",
                "utils",
                os.path.join(self.software_path, "utils", "winrar_setup.exe"),
                download_url=s("WinRAR").get("url", ""),
                sha256=s("WinRAR").get("sha256", ""),
                silent_args=s("WinRAR").get("silent", "/S"),
                installer_type=s("WinRAR").get("type", "exe"),
            ),
            SoftwareInfo(
                "Telegram",
                "messenger",
                os.path.join(self.software_path, "messengers", "telegram_setup.exe"),
                download_url=s("Telegram").get("url", ""),
                sha256=s("Telegram").get("sha256", ""),
                silent_args=s("Telegram").get("silent", "/S"),
                installer_type=s("Telegram").get("type", "exe"),
            ),
            SoftwareInfo(
                "VLC Player",
                "media",
                os.path.join(self.software_path, "media", "vlc_setup.exe"),
                download_url=s("VLC Player").get("url", ""),
                sha256=s("VLC Player").get("sha256", ""),
                silent_args=s("VLC Player").get("silent", "/S"),
                installer_type=s("VLC Player").get("type", "exe"),
            ),
        ]

    def _ensure_installer_file(self, name: str, installer_path: str, url: str, sha256: str) -> str:
        """
        Ensures installer exists locally; downloads into cache if needed.
        """
        if os.path.exists(installer_path):
            return installer_path
        if not url:
            return installer_path

        try:
            from config import DATA_DIR
            from core.downloader import download_file
        except Exception:
            return installer_path

        cache_dir = os.path.join(DATA_DIR, "packages")
        os.makedirs(cache_dir, exist_ok=True)
        fname = os.path.basename(installer_path) or (name.replace(" ", "_") + ".exe")
        out = os.path.join(cache_dir, fname)

        self._update_progress(f"Завантаження {name}...", 0)
        def _cb(downloaded: int, total: int):
            if total > 0:
                pct = int((downloaded / total) * 100)
            else:
                pct = 0
            self._update_progress(f"Завантаження {name}... ({pct}%)", min(20, max(0, pct // 5)))

        return download_file(url, out, expected_sha256=sha256, progress_cb=_cb)

    def detect_hardware(self) -> Dict:
        """
        Определяет железо компьютера.

        Returns:
            Словарь с информацией о железе
        """
        self._update_progress("Визначення обладнання...", 5)

        gpu = self.hardware_detector.get_gpu_info()
        audio = self.hardware_detector.get_audio_info()
        network = self.hardware_detector.get_network_info()

        hardware = {
            "gpu": gpu,
            "audio": audio,
            "network": network
        }

        print(f"[INFO] GPU: {gpu['name']} ({gpu['vendor']})")
        print(f"[INFO] Audio: {audio['name']} ({audio['vendor']})")
        print(f"[INFO] Network: {len(network)} адаптеров")

        return hardware

    def get_recommended_drivers(self, hardware: Dict) -> List[DriverInfo]:
        """
        Возвращает список рекомендуемых драйверов на основе железа.

        Args:
            hardware: Информация о железе

        Returns:
            Список рекомендуемых драйверов
        """
        recommended = []

        # Драйвер видеокарты
        gpu_vendor = hardware['gpu']['vendor']
        for driver in self.available_drivers:
            if driver.category == "video" and gpu_vendor in driver.name.lower():
                recommended.append(driver)
                break

        # Драйвер звука
        audio_vendor = hardware['audio']['vendor']
        for driver in self.available_drivers:
            if driver.category == "audio" and audio_vendor in driver.name.lower():
                recommended.append(driver)
                break

        # Драйверы сети
        for adapter in hardware['network']:
            for driver in self.available_drivers:
                if driver.category == "network" and adapter['vendor'] in driver.name.lower():
                    if driver not in recommended:
                        recommended.append(driver)
                    break

        return recommended

    def install_driver(self, driver: DriverInfo) -> bool:
        """
        Устанавливает драйвер.

        Args:
            driver: Информация о драйвере

        Returns:
            True если успешно
        """
        path = driver.installer_path
        if not os.path.exists(path):
            path = self._ensure_installer_file(driver.name, driver.installer_path, driver.download_url, driver.sha256)
        if not os.path.exists(path):
            print(f"[WARNING] Файл не найден: {driver.installer_path}")
            return False

        try:
            self._update_progress(f"Встановлення {driver.name}...", 0)

            # Запускаем установщик в тихом режиме
            command = f'"{path}" {driver.silent_args}'
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                timeout=300  # 5 минут на установку
            )

            if result.returncode == 0:
                driver.installed = True
                print(f"[OK] {driver.name} встановлено")
                return True
            else:
                print(f"[ERROR] Помилка встановлення {driver.name}")
                return False

        except subprocess.TimeoutExpired:
            print(f"[ERROR] Таймаут при встановленні {driver.name}")
            return False
        except Exception as e:
            print(f"[ERROR] Виняток при встановленні {driver.name}: {e}")
            return False

    def install_software(self, software: SoftwareInfo) -> bool:
        """
        Устанавливает софт.

        Args:
            software: Информация о софте

        Returns:
            True если успешно
        """
        path = software.installer_path
        if not os.path.exists(path):
            path = self._ensure_installer_file(software.name, software.installer_path, software.download_url, software.sha256)
        if not os.path.exists(path):
            print(f"[WARNING] Файл не найден: {software.installer_path}")
            return False

        try:
            self._update_progress(f"Встановлення {software.name}...", 0)

            # Запускаем установщик в тихом режиме
            command = f'"{path}" {software.silent_args}'
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                timeout=300
            )

            if result.returncode == 0:
                software.installed = True
                print(f"[OK] {software.name} встановлено")
                return True
            else:
                print(f"[ERROR] Помилка встановлення {software.name}")
                return False

        except subprocess.TimeoutExpired:
            print(f"[ERROR] Таймаут при встановленні {software.name}")
            return False
        except Exception as e:
            print(f"[ERROR] Виняток при встановленні {software.name}: {e}")
            return False

    def install_all_auto(self) -> Dict:
        """
        Автоматическая установка всех драйверов и софта.

        Returns:
            Результаты установки
        """
        results = {
            "drivers_installed": [],
            "drivers_failed": [],
            "software_installed": [],
            "software_failed": []
        }

        # Определяем железо
        hardware = self.detect_hardware()

        # Получаем рекомендуемые драйверы
        recommended_drivers = self.get_recommended_drivers(hardware)

        total_items = len(recommended_drivers) + len(self.available_software)
        current_item = 0

        # Устанавливаем драйверы
        self._update_progress("Встановлення драйверів...", 10)

        for driver in recommended_drivers:
            current_item += 1
            percent = int(10 + (current_item / total_items * 80))
            self._update_progress(f"Встановлення {driver.name}...", percent)

            if self.install_driver(driver):
                results["drivers_installed"].append(driver.name)
            else:
                results["drivers_failed"].append(driver.name)

            time.sleep(0.5)  # Пауза между установками

        # Устанавливаем базовый софт (браузер, архиватор)
        self._update_progress("Встановлення програм...", 60)

        base_software = [s for s in self.available_software
                         if s.category in ["browser", "utils"]]

        for software in base_software[:3]:  # Макс. 3 программы в авто-режиме
            current_item += 1
            percent = int(10 + (current_item / total_items * 80))
            self._update_progress(f"Встановлення {software.name}...", percent)

            if self.install_software(software):
                results["software_installed"].append(software.name)
            else:
                results["software_failed"].append(software.name)

            time.sleep(0.5)

        self._update_progress("Встановлення завершено!", 100)

        return results

    def get_all_software_list(self) -> List[SoftwareInfo]:
        """
        Возвращает список всего доступного софта.
        """
        return self.available_software

    def get_all_drivers_list(self) -> List[DriverInfo]:
        """
        Возвращает список всех доступных драйверов.
        """
        return self.available_drivers


# Для тестирования
if __name__ == "__main__":
    print("=== Тест определения железа ===\n")

    installer = Installer()
    hardware = installer.detect_hardware()

    print("\n=== Рекомендуемые драйверы ===")
    recommended = installer.get_recommended_drivers(hardware)
    for d in recommended:
        print(f"- {d.name} ({d.category})")

    print("\n=== Доступный софт ===")
    for s in installer.available_software:
        print(f"- {s.name} ({s.category})")
