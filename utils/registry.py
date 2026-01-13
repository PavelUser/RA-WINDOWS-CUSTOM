# -*- coding: utf-8 -*-
"""
Утилиты для работы с реестром Windows.
Хранение данных лицензирования.
"""

import winreg
from datetime import datetime
from typing import Optional, Dict, Any

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import REGISTRY_KEY, TRIAL_DAYS


class RegistryManager:
    """
    Менеджер для работы с реестром Windows.
    Хранит данные лицензирования программы.
    """

    def __init__(self):
        """
        Инициализация.
        """
        self.key_path = REGISTRY_KEY
        self.root_key = winreg.HKEY_LOCAL_MACHINE

    def _open_key(self, create: bool = False) -> Optional[winreg.HKEYType]:
        """
        Открывает ключ реестра.

        Args:
            create: Создать если не существует

        Returns:
            Дескриптор ключа или None
        """
        try:
            if create:
                key = winreg.CreateKeyEx(
                    self.root_key,
                    self.key_path,
                    0,
                    winreg.KEY_ALL_ACCESS
                )
            else:
                key = winreg.OpenKeyEx(
                    self.root_key,
                    self.key_path,
                    0,
                    winreg.KEY_READ
                )
            return key
        except WindowsError as e:
            if create:
                print(f"[ERROR] Не удалось создать ключ реестра: {e}")
            return None

    def key_exists(self) -> bool:
        """
        Проверяет существует ли ключ реестра.
        """
        key = self._open_key(create=False)
        if key:
            winreg.CloseKey(key)
            return True
        return False

    def set_value(self, name: str, value: Any, value_type: int = winreg.REG_SZ) -> bool:
        """
        Устанавливает значение в реестре.

        Args:
            name: Имя параметра
            value: Значение
            value_type: Тип значения (REG_SZ, REG_DWORD и т.д.)

        Returns:
            True если успешно
        """
        try:
            key = self._open_key(create=True)
            if key:
                winreg.SetValueEx(key, name, 0, value_type, value)
                winreg.CloseKey(key)
                print(f"[REGISTRY] Установлено: {name} = {value}")
                return True
            return False
        except Exception as e:
            print(f"[ERROR] Ошибка записи в реестр: {e}")
            return False

    def get_value(self, name: str, default: Any = None) -> Any:
        """
        Получает значение из реестра.

        Args:
            name: Имя параметра
            default: Значение по умолчанию

        Returns:
            Значение или default
        """
        try:
            key = self._open_key(create=False)
            if key:
                value, _ = winreg.QueryValueEx(key, name)
                winreg.CloseKey(key)
                return value
            return default
        except:
            return default

    def delete_value(self, name: str) -> bool:
        """
        Удаляет значение из реестра.

        Args:
            name: Имя параметра

        Returns:
            True если успешно
        """
        try:
            key = self._open_key(create=False)
            if key:
                winreg.DeleteValue(key, name)
                winreg.CloseKey(key)
                return True
            return False
        except:
            return False

    def save_license_data(self, data: Dict) -> bool:
        """
        Сохраняет данные лицензии в реестр.

        Args:
            data: Данные (hwid, install_date, status и т.д.)

        Returns:
            True если успешно
        """
        success = True

        # HWID
        if "hwid" in data:
            success &= self.set_value("HWID", data["hwid"])

        # Имя ПК
        if "pc_name" in data:
            success &= self.set_value("PCName", data["pc_name"])

        # Дата установки
        if "install_date" not in data:
            data["install_date"] = datetime.now().isoformat()
        success &= self.set_value("InstallDate", data["install_date"])

        # Количество дней триала
        if "trial_days" not in data:
            data["trial_days"] = TRIAL_DAYS
        success &= self.set_value("TrialDays", data["trial_days"], winreg.REG_DWORD)

        # Статус
        if "status" not in data:
            data["status"] = "trial"
        success &= self.set_value("Status", data["status"])

        # Последняя проверка
        success &= self.set_value("LastCheck", datetime.now().isoformat())

        return success

    def load_license_data(self) -> Optional[Dict]:
        """
        Загружает данные лицензии из реестра.

        Returns:
            Словарь с данными или None
        """
        if not self.key_exists():
            return None

        data = {
            "hwid": self.get_value("HWID"),
            "pc_name": self.get_value("PCName"),
            "install_date": self.get_value("InstallDate"),
            "trial_days": self.get_value("TrialDays", TRIAL_DAYS),
            "status": self.get_value("Status", "trial"),
            "last_check": self.get_value("LastCheck")
        }

        return data

    def get_trial_status(self) -> Dict:
        """
        Получает статус пробного периода.

        Returns:
            Словарь:
                - is_trial: True если пробный период
                - days_left: Дней осталось
                - expired: True если истек
                - status: trial/active/blocked
        """
        data = self.load_license_data()

        if not data or not data.get("install_date"):
            return {"is_trial": True, "days_left": TRIAL_DAYS, "expired": False, "status": "trial"}

        status = data.get("status", "trial")

        # Если активирован
        if status == "active":
            return {"is_trial": False, "days_left": -1, "expired": False, "status": "active"}

        # Если заблокирован
        if status == "blocked":
            return {"is_trial": False, "days_left": 0, "expired": True, "status": "blocked"}

        # Расчет оставшихся дней триала
        try:
            install_date = datetime.fromisoformat(data["install_date"])
            trial_days = data.get("trial_days", TRIAL_DAYS)

            days_passed = (datetime.now() - install_date).days
            days_left = max(0, trial_days - days_passed)

            expired = days_left <= 0

            return {
                "is_trial": True,
                "days_left": days_left,
                "expired": expired,
                "status": "blocked" if expired else "trial"
            }

        except Exception as e:
            print(f"[ERROR] Ошибка расчета триала: {e}")
            return {"is_trial": True, "days_left": 0, "expired": True, "status": "blocked"}

    def activate(self) -> bool:
        """
        Активирует лицензию.
        """
        return self.set_value("Status", "active")

    def block(self) -> bool:
        """
        Блокирует лицензию.
        """
        return self.set_value("Status", "blocked")


# Для тестирования
if __name__ == "__main__":
    print("=== Тест работы с реестром ===\n")

    registry = RegistryManager()

    print(f"Ключ существует: {registry.key_exists()}")

    # Тестовые данные
    test_data = {
        "hwid": "TEST-1234-5678-9ABC",
        "pc_name": "POMICH-TEST",
        "status": "trial"
    }

    print("\nСохранение данных...")
    registry.save_license_data(test_data)

    print("\nЗагрузка данных...")
    loaded = registry.load_license_data()
    print(f"Загружено: {loaded}")

    print("\nСтатус триала:")
    status = registry.get_trial_status()
    print(f"Статус: {status}")
