# -*- coding: utf-8 -*-
"""
Конфигурация приложения Помічник.
Все настройки проекта в одном месте.
"""

# URL сервера API
SERVER_URL = "https://your-server.com"  # Заменить на реальный URL

# Настройки триала
TRIAL_DAYS = 7  # Дней пробного периода

# Таймер обратного отсчета (секунды)
COUNTDOWN_SECONDS = 100

# Пути к данным
import os
DATA_DIR = os.path.join(os.environ.get('PROGRAMDATA', 'C:\\ProgramData'), 'Pomochnyk')
OFFLINE_DATA_FILE = os.path.join(DATA_DIR, 'offline_queue.dat')
LICENSE_FILE = os.path.join(DATA_DIR, 'license.dat')

# Ключ реестра
REGISTRY_KEY = r"SOFTWARE\Pomochnyk"

# Секретная соль для генерации паролей (должна совпадать на сервере!)
SECRET_SALT = "POMOCHNYK_SECRET_2026"

# Настройки ключей активации
ACTIVATION_KEY_VALIDITY_HOURS = 24
MAX_KEY_REQUESTS = 3

# Версия приложения
APP_VERSION = "1.0.0"
APP_NAME = "Помічник"
