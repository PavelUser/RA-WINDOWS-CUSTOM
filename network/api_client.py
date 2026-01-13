# -*- coding: utf-8 -*-
"""
API клиент для связи с сервером.
Регистрация клиентов, проверка лицензий, активация.
"""

import requests
import json
from typing import Optional, Dict
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SERVER_URL


class APIClient:
    """
    Клиент для работы с API сервера.
    """

    def __init__(self, server_url: str = None):
        """
        Инициализация.

        Args:
            server_url: URL сервера API
        """
        self.server_url = server_url or SERVER_URL
        self.timeout = 10  # Таймаут запросов в секундах

    def is_online(self) -> bool:
        """
        Проверяет доступность сервера.

        Returns:
            True если сервер доступен
        """
        try:
            response = requests.get(
                f"{self.server_url}/api/health",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False

    def register_client(self, client_data: Dict) -> Dict:
        """
        Регистрирует нового клиента на сервере.

        Args:
            client_data: Данные клиента:
                - hwid: Идентификатор железа
                - pc_name: Имя ПК
                - windows_password: Пароль Windows
                - lock_password: Пароль блокировки
                - promo_code: Промокод (если есть)

        Returns:
            Ответ сервера или статус офлайн
        """
        try:
            print(f"[API] Регистрация клиента: {client_data.get('hwid')}")

            response = requests.post(
                f"{self.server_url}/api/register",
                json=client_data,
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
            )

            if response.status_code == 200:
                result = response.json()
                print(f"[API] Клиент зарегистрирован успешно")
                return result

            elif response.status_code == 409:
                # Клиент уже существует
                print(f"[API] Клиент уже зарегистрирован")
                return {"status": "exists", "message": "Client already registered"}

            else:
                print(f"[API] Ошибка регистрации: {response.status_code}")
                return {"status": "error", "code": response.status_code}

        except requests.exceptions.ConnectionError:
            print(f"[API] Нет соединения с сервером")
            return {"status": "offline"}

        except requests.exceptions.Timeout:
            print(f"[API] Таймаут соединения")
            return {"status": "timeout"}

        except Exception as e:
            print(f"[API] Ошибка: {e}")
            return {"status": "error", "message": str(e)}

    def check_license(self, hwid: str) -> Dict:
        """
        Проверяет статус лицензии.

        Args:
            hwid: Идентификатор железа

        Returns:
            Статус лицензии:
                - status: trial/active/blocked
                - days_left: Дней до окончания триала
                - expires_at: Дата окончания
        """
        try:
            print(f"[API] Проверка лицензии: {hwid}")

            response = requests.get(
                f"{self.server_url}/api/check/{hwid}",
                timeout=self.timeout
            )

            if response.status_code == 200:
                result = response.json()
                print(f"[API] Статус: {result.get('status')}, дней осталось: {result.get('days_left')}")
                return result

            elif response.status_code == 404:
                print(f"[API] Клиент не найден")
                return {"status": "not_found"}

            else:
                return {"status": "error", "code": response.status_code}

        except requests.exceptions.ConnectionError:
            return {"status": "offline"}

        except Exception as e:
            return {"status": "error", "message": str(e)}

    def activate(self, hwid: str, activation_key: str) -> Dict:
        """
        Активирует клиента по ключу.

        Args:
            hwid: Идентификатор железа
            activation_key: Ключ активации

        Returns:
            Результат активации
        """
        try:
            print(f"[API] Активация: {hwid} с ключом {activation_key}")

            response = requests.post(
                f"{self.server_url}/api/activate",
                json={
                    "hwid": hwid,
                    "activation_key": activation_key
                },
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
            )

            if response.status_code == 200:
                result = response.json()
                print(f"[API] Активация успешна")
                return result

            elif response.status_code == 400:
                print(f"[API] Неверный ключ активации")
                return {"status": "invalid_key", "message": "Invalid activation key"}

            elif response.status_code == 410:
                print(f"[API] Ключ истек")
                return {"status": "expired_key", "message": "Activation key expired"}

            else:
                return {"status": "error", "code": response.status_code}

        except requests.exceptions.ConnectionError:
            return {"status": "offline"}

        except Exception as e:
            return {"status": "error", "message": str(e)}

    def request_new_key(self, hwid: str) -> Dict:
        """
        Запрашивает новый ключ активации.

        Args:
            hwid: Идентификатор железа

        Returns:
            Результат запроса:
                - success: True/False
                - remaining_attempts: Оставшееся количество попыток
        """
        try:
            print(f"[API] Запрос нового ключа для: {hwid}")

            response = requests.post(
                f"{self.server_url}/api/request-key",
                json={"hwid": hwid},
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
            )

            if response.status_code == 200:
                result = response.json()
                print(f"[API] Ключ запрошен. Осталось попыток: {result.get('remaining_attempts')}")
                return result

            elif response.status_code == 429:
                print(f"[API] Превышен лимит запросов")
                return {
                    "success": False,
                    "status": "limit_exceeded",
                    "message": "Maximum key requests exceeded (3)"
                }

            else:
                return {"status": "error", "code": response.status_code}

        except requests.exceptions.ConnectionError:
            return {"status": "offline"}

        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_contacts(self) -> Dict:
        """
        Получает контактные данные поддержки.

        Returns:
            Контакты:
                - phone: Телефон
                - telegram: Telegram
                - viber: Viber
        """
        try:
            response = requests.get(
                f"{self.server_url}/api/contacts",
                timeout=self.timeout
            )

            if response.status_code == 200:
                return response.json()
            else:
                return self._get_default_contacts()

        except:
            return self._get_default_contacts()

    def _get_default_contacts(self) -> Dict:
        """
        Возвращает контакты по умолчанию (если сервер недоступен).
        """
        return {
            "phone": "+380 XX XXX XX XX",
            "telegram": "@support",
            "viber": "+380 XX XXX XX XX"
        }

    def validate_promo_code(self, promo_code: str) -> Dict:
        """
        Проверяет валидность промокода.

        Args:
            promo_code: Промокод

        Returns:
            Информация о промокоде:
                - valid: True/False
                - discount: Скидка в процентах
                - partner_name: Имя партнера
        """
        try:
            response = requests.get(
                f"{self.server_url}/api/promo/{promo_code}",
                timeout=self.timeout
            )

            if response.status_code == 200:
                return response.json()
            else:
                return {"valid": False}

        except:
            return {"valid": False, "status": "offline"}


# Для тестирования
if __name__ == "__main__":
    print("=== Тест API клиента ===\n")

    client = APIClient()

    print(f"Сервер онлайн: {client.is_online()}")

    # Тест регистрации
    test_data = {
        "hwid": "TEST-1234-5678-9ABC",
        "pc_name": "POMICH-TEST",
        "windows_password": "TestPass1",
        "lock_password": "LOCKTEST",
        "promo_code": "TEST123"
    }

    result = client.register_client(test_data)
    print(f"\nРегистрация: {result}")

    # Тест проверки лицензии
    result = client.check_license("TEST-1234-5678-9ABC")
    print(f"Проверка лицензии: {result}")

    # Тест получения контактов
    contacts = client.get_contacts()
    print(f"Контакты: {contacts}")
