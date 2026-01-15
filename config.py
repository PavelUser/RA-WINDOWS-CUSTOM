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

# Windows images (Step 1: create bootable USB)
# NOTE: Provide your licensed URLs + optional SHA256. Start with Win10/Win11.
# Structure:
#   WINDOWS_IMAGES[version][edition][arch] = {"url": "...", "sha256": "..."}
WINDOWS_IMAGES = {
    "10": {
        "Pro": {
            "x64": {"url": "https://software.download.prss.microsoft.com/dbazure/Win10_22H2_English_x32v1.iso?t=22d71577-f611-4202-b2cd-0c814c2e2f37&P1=1768527642&P2=601&P3=2&P4=vDtmQisbQX0Gb5msGqmwnnaCgfCAua6C045h2aZ2IzhwQnSeRhy%2fUM6a%2bYQm8dWGUUDUuHPblbWOU7sNcMbZg1CekH%2bvOrMK468FiwfU9NLGxZUFphARIV5IpdW7grR88zaPjYWr12vMYWt7%2b%2fcQlIoDG3N6UUJpGSssF6RQa21tXTiH3BmGfHgJEsLVgEkeAh69xQC70GFo8%2bT7T6bKi6xFVEUqzbGNXo%2f%2fbNg%2fnepxnlKM8Opk6YDEOdDktvhgp%2fgn1D%2fJGKIO1pjqx8sZ7Q92nine8cIWUuaZxtm3a%2bkJCz3q%2fFIpynz8D%2bPiNgFlRFC2mb94iSy8WTj58SPdDg%3d%3d", "sha256": "ac0b7045b6c3a72a4d46daab0944e109a55d9ede3a11b775fdb57c2dd3fca2ef"},
        },
        "Home": {
            "x64": {"url": "", "sha256": ""},
        },
    },
    "11": {
        "Pro": {
            "x64": {"url": "https://software.download.prss.microsoft.com/dbazure/Win11_25H2_EnglishInternational_x64.iso?t=9898c0ca-b55e-499f-8c22-37d14441ff55&P1=1768503294&P2=601&P3=2&P4=UWj%2fteUCq6twcD6htmN13EBdgTUV76TbnDnVVtyVbRIdcoIzRMI6cONQRXetK4T0U3zpFvfnk8%2f8NyhUJqmtsCV5skltSOZoV6iypSQ1IXEYUgCx56A4xzoUSF8sY8t%2f%2f%2bCprxQTvEhzQ2P5MRa7b2FGmOPMcZMnR9SE6P3dFcE1fGmSvtICQqgiNE7m9OIwLeTvkJ8%2f64O7R3frWoq7pCU0WEYobvoVqbTBAba6J6JGl4dBTeMwzPSS%2bZlkaJ1XdggSVMU4kNhhH1Mc9aA7UcQZ1mT%2bEgAYRbFqMBzm4bD%2bmI0tnt2VVJ8LHTHKB72mr1LGGff48JRQmcK8PtrJ1w%3d%3d", "sha256": "E1EFE78F43A1E059912FC600BBCECAC349A33F8BB7B1562B0A2966C31E9674BC  "},
        },
        "Home": {
            "x64": {"url": "", "sha256": ""},
        },
    },
}

# Step 2/3 catalogs (downloadable installers)
# Structure:
#   SOFTWARE_CATALOG[name] = {"url": "...", "sha256": "", "silent": "...", "type": "exe|msi"}
#   DRIVER_CATALOG[name]   = {"url": "...", "sha256": "", "silent": "...", "type": "exe|msi", "category": "..."}
SOFTWARE_CATALOG = {
    # Examples (fill with your real licensed URLs):
    # "Google Chrome": {"url": "https://...", "sha256": "", "silent": "/silent /install", "type": "exe"},
}

DRIVER_CATALOG = {
    # Examples:
    # "NVIDIA Graphics": {"url": "https://...", "sha256": "", "silent": "-s", "type": "exe", "category": "video"},
}

# Winget catalog (recommended for Step 3)
# Structure:
#   WINGET_SOFTWARE[name] = {"id": "Vendor.App", "category": "browser|office|utils|media|messenger|dev|drivers"}
WINGET_SOFTWARE = {
    "Google Chrome": {"id": "Google.Chrome", "category": "browser"},
    "Mozilla Firefox": {"id": "Mozilla.Firefox", "category": "browser"},
    "7-Zip": {"id": "7zip.7zip", "category": "utils"},
    "WinRAR": {"id": "RARLab.WinRAR", "category": "utils"},
    "Telegram": {"id": "Telegram.TelegramDesktop", "category": "messenger"},
    "VLC Player": {"id": "VideoLAN.VLC", "category": "media"},
    # Add more as needed:
    # "Notepad++": {"id": "Notepad++.Notepad++", "category": "utils"},
    # "Microsoft Office": often not installable directly via winget depending on your licensing flow.
}

# Step 1 storage behavior
# If True, remove downloaded ISO from local cache after USB has been created successfully.
DELETE_ISO_AFTER_USB = True

# Online install (no USB): URL to download packaged Pomochnyk.exe after clean install.
# Must be reachable from the installed Windows (internet required).
POMO_PAYLOAD_URL = ""

# Telegram bot credentials (for registration pings)
# Set your bot token and chat ID here. These will be embedded in the exe.
# Priority: config.py -> environment variables -> tg.local.json file
TG_BOT_TOKEN = "8394906281:AAEhRCN2hJxV7uPfZw-UnISXcAcHEHonago"  # e.g. "123456789:ABCdefGHIjklMNOpqrsTUVwxyz"
TG_CHAT_ID = "942720632"    # e.g. "-1001234567890" or "123456789"
