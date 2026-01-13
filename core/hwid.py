# -*- coding: utf-8 -*-
"""
Модуль генерации HWID (Hardware ID).
Создает уникальный идентификатор на основе железа компьютера.
"""

import hashlib
import subprocess
import platform


def get_wmic_value(wmic_class: str, property_name: str) -> str:
    """
    Получает значение из WMI (Windows Management Instrumentation).

    Args:
        wmic_class: Класс WMI (например: cpu, baseboard, diskdrive)
        property_name: Имя свойства (например: ProcessorId, SerialNumber)

    Returns:
        Строка со значением или 'UNKNOWN' если не удалось получить
    """
    try:
        # Выполняем команду wmic
        command = f"wmic {wmic_class} get {property_name}"
        result = subprocess.check_output(
            command,
            shell=True,
            stderr=subprocess.DEVNULL
        ).decode('utf-8', errors='ignore')

        # Парсим результат (первая строка - заголовок, вторая - значение)
        lines = [line.strip() for line in result.split('\n') if line.strip()]

        if len(lines) >= 2:
            return lines[1]

        return "UNKNOWN"

    except Exception as e:
        print(f"[WARNING] Не удалось получить {wmic_class}.{property_name}: {e}")
        return "UNKNOWN"


def get_cpu_id() -> str:
    """
    Получает идентификатор процессора.
    """
    return get_wmic_value("cpu", "ProcessorId")


def get_motherboard_id() -> str:
    """
    Получает серийный номер материнской платы.
    """
    return get_wmic_value("baseboard", "SerialNumber")


def get_disk_id() -> str:
    """
    Получает серийный номер жесткого диска.
    """
    return get_wmic_value("diskdrive", "SerialNumber")


def get_bios_id() -> str:
    """
    Получает серийный номер BIOS.
    """
    return get_wmic_value("bios", "SerialNumber")


def generate_hwid() -> str:
    """
    Генерирует уникальный HWID на основе железа компьютера.

    Использует комбинацию:
    - ID процессора
    - Серийный номер материнской платы
    - Серийный номер диска
    - Серийный номер BIOS

    Returns:
        16-символьный HWID в формате XXXX-XXXX-XXXX-XXXX
    """
    print("[INFO] Генерация HWID...")

    # Собираем данные железа
    cpu_id = get_cpu_id()
    motherboard_id = get_motherboard_id()
    disk_id = get_disk_id()
    bios_id = get_bios_id()

    print(f"[DEBUG] CPU ID: {cpu_id}")
    print(f"[DEBUG] Motherboard: {motherboard_id}")
    print(f"[DEBUG] Disk: {disk_id}")
    print(f"[DEBUG] BIOS: {bios_id}")

    # Создаем строку для хеширования
    hardware_string = f"{cpu_id}-{motherboard_id}-{disk_id}-{bios_id}"

    # Генерируем SHA256 хеш
    hash_object = hashlib.sha256(hardware_string.encode('utf-8'))
    hash_hex = hash_object.hexdigest()

    # Берем первые 16 символов и форматируем
    hwid_raw = hash_hex[:16].upper()

    # Форматируем как XXXX-XXXX-XXXX-XXXX
    hwid = '-'.join([hwid_raw[i:i+4] for i in range(0, 16, 4)])

    print(f"[INFO] Сгенерированный HWID: {hwid}")

    return hwid


def get_system_info() -> dict:
    """
    Получает информацию о системе.

    Returns:
        Словарь с информацией о системе
    """
    return {
        "platform": platform.system(),
        "platform_version": platform.version(),
        "platform_release": platform.release(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "hostname": platform.node()
    }


# Для тестирования
if __name__ == "__main__":
    print("=== Тест генерации HWID ===")
    hwid = generate_hwid()
    print(f"\nИтоговый HWID: {hwid}")

    print("\n=== Информация о системе ===")
    info = get_system_info()
    for key, value in info.items():
        print(f"{key}: {value}")
