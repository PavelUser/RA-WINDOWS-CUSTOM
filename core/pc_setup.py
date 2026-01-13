# -*- coding: utf-8 -*-
"""
Модуль настройки ПК.
Генерация имени компьютера и пароля Windows.
"""

import secrets
import string
import subprocess
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SECRET_SALT


def generate_pc_name() -> str:
    """
    Генерирует уникальное имя ПК.
    Формат: POMICH-XXXX (где XXXX - случайные символы)

    Returns:
        Имя ПК в формате POMICH-XXXX
    """
    # Генерируем 4 случайных символа (буквы + цифры)
    chars = string.ascii_uppercase + string.digits
    random_suffix = ''.join(secrets.choice(chars) for _ in range(4))

    pc_name = f"POMICH-{random_suffix}"
    print(f"[INFO] Сгенерировано имя ПК: {pc_name}")

    return pc_name


def generate_windows_password() -> str:
    """
    Генерирует надежный пароль для Windows.
    Формат: 8 символов (буквы верхнего/нижнего регистра + цифры)

    Returns:
        Пароль из 8 символов
    """
    # Используем буквы и цифры для простоты ввода
    chars = string.ascii_letters + string.digits
    password = ''.join(secrets.choice(chars) for _ in range(8))

    print(f"[INFO] Сгенерирован пароль Windows: {password}")

    return password


def generate_lock_password(hwid: str) -> str:
    """
    Генерирует пароль блокировки на основе HWID.
    Этот пароль используется для разблокировки после истечения триала.
    ВАЖНО: Генерируется ОФЛАЙН и совпадает с серверным алгоритмом!

    Args:
        hwid: Идентификатор железа

    Returns:
        8-символьный пароль блокировки
    """
    # Создаем хеш из HWID + секретная соль
    hash_input = f"{hwid}-{SECRET_SALT}"
    hash_object = hashlib.sha256(hash_input.encode('utf-8'))
    lock_password = hash_object.hexdigest()[:8].upper()

    print(f"[INFO] Сгенерирован пароль блокировки: {lock_password}")

    return lock_password


def set_computer_name(new_name: str) -> bool:
    """
    Устанавливает новое имя компьютера.
    Требуются права администратора!

    Args:
        new_name: Новое имя ПК

    Returns:
        True если успешно, False если ошибка
    """
    try:
        print(f"[INFO] Установка имени ПК: {new_name}")

        # Используем WMIC для смены имени
        command = f'wmic computersystem where name="%computername%" call rename name="{new_name}"'
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print(f"[OK] Имя ПК изменено на: {new_name}")
            print("[INFO] Изменения вступят в силу после перезагрузки")
            return True
        else:
            print(f"[ERROR] Ошибка при смене имени: {result.stderr}")
            return False

    except Exception as e:
        print(f"[ERROR] Исключение при смене имени ПК: {e}")
        return False


def set_user_password(username: str, password: str) -> bool:
    """
    Устанавливает пароль для пользователя Windows.
    Требуются права администратора!

    Args:
        username: Имя пользователя
        password: Новый пароль

    Returns:
        True если успешно, False если ошибка
    """
    try:
        print(f"[INFO] Установка пароля для пользователя: {username}")

        # Используем net user для установки пароля
        command = f'net user "{username}" "{password}"'
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print(f"[OK] Пароль установлен для: {username}")
            return True
        else:
            print(f"[ERROR] Ошибка при установке пароля: {result.stderr}")
            return False

    except Exception as e:
        print(f"[ERROR] Исключение при установке пароля: {e}")
        return False


def get_current_username() -> str:
    """
    Получает имя текущего пользователя Windows.

    Returns:
        Имя текущего пользователя
    """
    return os.environ.get('USERNAME', 'User')


def create_admin_user(username: str, password: str) -> bool:
    """
    Создает нового пользователя с правами администратора.
    Требуются права администратора!

    Args:
        username: Имя нового пользователя
        password: Пароль

    Returns:
        True если успешно, False если ошибка
    """
    try:
        print(f"[INFO] Создание пользователя: {username}")

        # Создаем пользователя
        create_cmd = f'net user "{username}" "{password}" /add'
        result1 = subprocess.run(create_cmd, shell=True, capture_output=True, text=True)

        if result1.returncode != 0:
            print(f"[ERROR] Ошибка создания пользователя: {result1.stderr}")
            return False

        # Добавляем в группу администраторов
        admin_cmd = f'net localgroup administrators "{username}" /add'
        result2 = subprocess.run(admin_cmd, shell=True, capture_output=True, text=True)

        if result2.returncode != 0:
            print(f"[WARNING] Не удалось добавить в администраторы: {result2.stderr}")

        print(f"[OK] Пользователь {username} создан")
        return True

    except Exception as e:
        print(f"[ERROR] Исключение при создании пользователя: {e}")
        return False


class PCSetup:
    """
    Класс для управления настройкой ПК.
    Хранит сгенерированные данные.
    """

    def __init__(self, hwid: str):
        """
        Инициализация.

        Args:
            hwid: Идентификатор железа
        """
        self.hwid = hwid
        self.pc_name = None
        self.windows_password = None
        self.lock_password = None

    def generate_all(self) -> dict:
        """
        Генерирует все необходимые данные.

        Returns:
            Словарь со всеми сгенерированными данными
        """
        self.pc_name = generate_pc_name()
        self.windows_password = generate_windows_password()
        self.lock_password = generate_lock_password(self.hwid)

        return {
            "hwid": self.hwid,
            "pc_name": self.pc_name,
            "windows_password": self.windows_password,
            "lock_password": self.lock_password
        }

    def apply_settings(self) -> bool:
        """
        Применяет настройки (имя ПК и пароль).
        Требуются права администратора!

        Returns:
            True если успешно
        """
        success = True

        # Устанавливаем имя ПК
        if self.pc_name:
            if not set_computer_name(self.pc_name):
                success = False

        # Устанавливаем пароль текущему пользователю
        if self.windows_password:
            current_user = get_current_username()
            if not set_user_password(current_user, self.windows_password):
                success = False

        return success


# Для тестирования
if __name__ == "__main__":
    print("=== Тест генерации данных ПК ===\n")

    # Тестовый HWID
    test_hwid = "A3F5-E8D2-C1B4-A9F7"

    setup = PCSetup(test_hwid)
    data = setup.generate_all()

    print("\n=== Результаты ===")
    for key, value in data.items():
        print(f"{key}: {value}")

    print(f"\nТекущий пользователь: {get_current_username()}")
