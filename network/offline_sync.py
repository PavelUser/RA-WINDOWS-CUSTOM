# -*- coding: utf-8 -*-
"""
Модуль офлайн синхронизации.
Сохраняет данные локально при отсутствии интернета.
Автоматически синхронизирует при появлении соединения.
"""

import json
import os
import threading
import time
from datetime import datetime
from typing import Optional, Dict, Callable

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DATA_DIR, OFFLINE_DATA_FILE
from network.api_client import APIClient


class OfflineSync:
    """
    Менеджер офлайн синхронизации.
    Сохраняет данные локально и синхронизирует при появлении интернета.
    """

    def __init__(self):
        """
        Инициализация.
        """
        self.data_dir = DATA_DIR
        self.data_file = OFFLINE_DATA_FILE
        self.api_client = APIClient()

        # Коллбэк при успешной синхронизации
        self.on_sync_complete: Optional[Callable[[Dict], None]] = None

        # Флаг работы фонового потока
        self._sync_thread_running = False
        self._sync_thread: Optional[threading.Thread] = None

        # Создаем директорию если не существует
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        """
        Создает директорию для данных если не существует.
        """
        if not os.path.exists(self.data_dir):
            try:
                os.makedirs(self.data_dir)
                print(f"[SYNC] Создана директория: {self.data_dir}")
            except Exception as e:
                print(f"[ERROR] Не удалось создать директорию: {e}")

    def save_data(self, data: Dict) -> bool:
        """
        Сохраняет данные локально.

        Args:
            data: Данные для сохранения (hwid, pc_name, пароли и т.д.)

        Returns:
            True если успешно
        """
        try:
            # Добавляем метаданные
            data_to_save = {
                **data,
                "saved_at": datetime.now().isoformat(),
                "synced": False,
                "sync_attempts": 0
            }

            # Сохраняем в файл
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data_to_save, f, ensure_ascii=False, indent=2)

            print(f"[SYNC] Данные сохранены локально: {self.data_file}")
            return True

        except Exception as e:
            print(f"[ERROR] Ошибка сохранения данных: {e}")
            return False

    def load_data(self) -> Optional[Dict]:
        """
        Загружает данные из локального файла.

        Returns:
            Данные или None
        """
        try:
            if not os.path.exists(self.data_file):
                return None

            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            return data

        except Exception as e:
            print(f"[ERROR] Ошибка загрузки данных: {e}")
            return None

    def mark_as_synced(self):
        """
        Помечает данные как синхронизированные.
        """
        try:
            data = self.load_data()
            if data:
                data["synced"] = True
                data["synced_at"] = datetime.now().isoformat()

                with open(self.data_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

                print(f"[SYNC] Данные помечены как синхронизированные")

        except Exception as e:
            print(f"[ERROR] Ошибка обновления статуса синхронизации: {e}")

    def needs_sync(self) -> bool:
        """
        Проверяет нужна ли синхронизация.

        Returns:
            True если есть несинхронизированные данные
        """
        data = self.load_data()
        if data and not data.get("synced", False):
            return True
        return False

    def try_sync(self) -> bool:
        """
        Пробует синхронизировать данные с сервером.

        Returns:
            True если успешно
        """
        print("[SYNC] Попытка синхронизации...")

        # Загружаем локальные данные
        data = self.load_data()
        if not data:
            print("[SYNC] Нет данных для синхронизации")
            return False

        if data.get("synced", False):
            print("[SYNC] Данные уже синхронизированы")
            return True

        # Проверяем доступность сервера
        if not self.api_client.is_online():
            print("[SYNC] Сервер недоступен")
            return False

        # Отправляем данные на сервер
        client_data = {
            "hwid": data.get("hwid"),
            "pc_name": data.get("pc_name"),
            "windows_password": data.get("windows_password"),
            "lock_password": data.get("lock_password"),
            "promo_code": data.get("promo_code"),
            "install_date": data.get("saved_at")
        }

        result = self.api_client.register_client(client_data)

        if result.get("status") in ["ok", "success", "exists"]:
            # Успешная синхронизация
            self.mark_as_synced()
            print("[SYNC] Синхронизация успешна!")

            # Вызываем коллбэк
            if self.on_sync_complete:
                self.on_sync_complete(result)

            return True

        else:
            # Увеличиваем счетчик попыток
            data["sync_attempts"] = data.get("sync_attempts", 0) + 1
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            print(f"[SYNC] Ошибка синхронизации: {result}")
            return False

    def start_background_sync(self, interval_seconds: int = 60):
        """
        Запускает фоновый поток для периодической синхронизации.

        Args:
            interval_seconds: Интервал проверки в секундах
        """
        if self._sync_thread_running:
            print("[SYNC] Фоновая синхронизация уже запущена")
            return

        self._sync_thread_running = True
        self._sync_thread = threading.Thread(
            target=self._background_sync_loop,
            args=(interval_seconds,),
            daemon=True
        )
        self._sync_thread.start()
        print(f"[SYNC] Фоновая синхронизация запущена (интервал: {interval_seconds}с)")

    def stop_background_sync(self):
        """
        Останавливает фоновый поток синхронизации.
        """
        self._sync_thread_running = False
        print("[SYNC] Фоновая синхронизация остановлена")

    def _background_sync_loop(self, interval: int):
        """
        Цикл фоновой синхронизации.
        """
        while self._sync_thread_running:
            # Проверяем нужна ли синхронизация
            if self.needs_sync():
                self.try_sync()

            # Ждем перед следующей проверкой
            time.sleep(interval)

    def register_or_save(self, data: Dict) -> Dict:
        """
        Пробует зарегистрировать клиента на сервере.
        Если нет интернета - сохраняет локально.

        Args:
            data: Данные клиента

        Returns:
            Результат операции
        """
        # Сначала пробуем отправить на сервер
        if self.api_client.is_online():
            result = self.api_client.register_client(data)

            if result.get("status") in ["ok", "success", "exists"]:
                # Успешно зарегистрировали
                data["synced"] = True
                self.save_data(data)
                return {"status": "online", "result": result}

        # Если сервер недоступен - сохраняем локально
        self.save_data(data)

        # Запускаем фоновую синхронизацию
        self.start_background_sync()

        return {"status": "offline", "message": "Данные сохранены локально"}


# Глобальный экземпляр для удобства
_sync_manager: Optional[OfflineSync] = None


def get_sync_manager() -> OfflineSync:
    """
    Получает глобальный экземпляр менеджера синхронизации.
    """
    global _sync_manager
    if _sync_manager is None:
        _sync_manager = OfflineSync()
    return _sync_manager


# Для тестирования
if __name__ == "__main__":
    print("=== Тест офлайн синхронизации ===\n")

    sync = OfflineSync()

    # Тестовые данные
    test_data = {
        "hwid": "TEST-1234-5678-9ABC",
        "pc_name": "POMICH-TEST",
        "windows_password": "TestPass1",
        "lock_password": "LOCKTEST",
        "promo_code": "COFFEE2026"
    }

    # Сохраняем локально
    print("Сохранение данных...")
    sync.save_data(test_data)

    # Загружаем
    print("\nЗагрузка данных...")
    loaded = sync.load_data()
    print(f"Загружено: {loaded}")

    # Проверяем нужна ли синхронизация
    print(f"\nНужна синхронизация: {sync.needs_sync()}")

    # Пробуем синхронизировать
    print("\nПопытка синхронизации...")
    result = sync.try_sync()
    print(f"Результат: {result}")
