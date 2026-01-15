# -*- coding: utf-8 -*-
"""
Simple in-app i18n (UA/RU) with persistence via QSettings (per-user, no admin rights).
"""

from __future__ import annotations

from typing import Dict

from PyQt5.QtCore import QObject, pyqtSignal, QSettings, QLocale


ORG_NAME = "Pomochnyk"
APP_NAME = "Pomochnyk"
SETTINGS_KEY_LANG = "ui/lang"  # "system" | "uk" | "ru" | "en"


STRINGS: Dict[str, Dict[str, str]] = {
    "uk": {
        # Mode selection
        "mode.title": "Помічник",
        "mode.subtitle": "Оберіть режим встановлення",
        "mode.optimal": "АВТОМАТИЧНЕ ВСТАНОВЛЕННЯ (ОНЛАЙН)",
        "mode.optimal_hint": "без флешки: завантажить Windows і встановить на цей ПК",
        "mode.manual": "РУЧНЕ ВСТАНОВЛЕННЯ",
        "mode.manual_hint": "з флешкою: створити завантажувальний USB",
        "mode.promo.label": "Промокод (необов'язково)",
        "mode.promo.placeholder": "Введіть промокод...",
        "mode.version": "версія {version}",
        "mode.scan.title": "Сканування ПК",
        "mode.scan.body": "Визначаємо характеристики комп'ютера...",
        "mode.rec.win11": "Рекомендовано Windows 11",
        "mode.rec.win10": "Рекомендовано Windows 10",
        "rec.win11": "Рекомендовано Windows 11",
        "rec.win10": "Рекомендовано Windows 10",
        "hw.title": "Сканування ПК",
        "hw.recommend": "Рекомендовано: {win}",
        "hw.cpu": "Процесор",
        "hw.gpu": "Відеокарта",
        "hw.ram": "ОЗП",
        "hw.fw": "Прошивка",
        "hw.tpm": "TPM",
        "hw.tpm.present": "Є (Spec: {spec})",
        "hw.tpm.none": "Немає",
        "hw.note": "Рекомендація базується на TPM/UEFI/пам'яті та може бути змінена вручну.",
        "hw.continue": "Продовжити",
        "id.title": "Ідентифікатор",
        "id.client": "Client ID:",
        "common.close": "Закрити",
        "common.refresh": "Оновити",
        "common.start": "Почати",
        "common.next": "Далі",
        "common.back": "Назад",
        "common.select_all": "Обрати все",
        "common.clear": "Очистити",
        "common.install": "Встановити",
        "common.install_selected": "Встановити обране",
        "common.automatic": "Автоматично",
        "common.failed": "Не вдалося",
        "common.warning": "Увага",
        "common.confirm": "Підтвердження",
        "common.yes": "Так",
        "common.no": "Ні",
        # Step 1: Windows USB
        "step1.title": "Крок 1: Встановлення Windows",
        "step1.subtitle": "Створіть завантажувальну флешку (Win10/Win11)",
        "step1.usb.title": "Флешка (USB)",
        "step1.usb.none": "Вставте флешку і натисніть «Оновити»",
        "step1.win.title": "Версія Windows",
        "step1.edition.title": "Редакція",
        "step1.arch.title": "Архітектура",
        "step1.btn.make_usb": "Створити флешку",
        "step1.btn.reboot": "Перезавантажити і продовжити",
        "step1.note": "Дані на флешці буде видалено під час підготовки.",
        "step1.confirm.format": "Всі дані на {usb} буде видалено. Продовжити?",
        "step1.err.no_usb": "Не знайдено флешок. Вставте USB і натисніть «Оновити».",
        "step1.err.no_image": "Немає URL для вибраного образу Windows. Додайте його в config.py → WINDOWS_IMAGES.",
        "step1.status.ready": "Готово до створення флешки.",
        "step1.status.downloading": "Завантаження образу...",
        "step1.status.formatting": "Підготовка флешки (форматування)...",
        "step1.status.mounting": "Монтування ISO...",
        "step1.status.copying": "Копіювання файлів на флешку...",
        "step1.status.splitting": "Оптимізація для FAT32 (розбиття install.wim)...",
        "step1.status.done": "Флешка готова. Натисніть «Перезавантажити і продовжити».",
        "step1.hint.boot": "Якщо інсталяція не стартувала автоматично — при старті ПК натисніть F12 і виберіть USB.",
        "step1.iso.local": "Локальний ISO (без інтернету)",
        "step1.iso.choose": "Обрати ISO…",
        "step1.iso.selected": "ISO: {path}",
        "step1.err.iso_missing": "Оберіть ISO-файл Windows (.iso).",
        "step1.err.iso_on_target": "ISO знаходиться на цільовому USB ({usb}). Перемістіть ISO на інший диск, інакше він буде видалений.",
        "lang.ua": "UA",
        "lang.ru": "RU",
        "lang.en": "EN",
        "lang.system": "SYS",
        # Installation
        "install.title": "Встановлення Windows",
        "install.mode.auto": "Автоматичний режим",
        "install.mode.manual": "Ручний режим",
        "install.status.prep": "Підготовка...",
        "install.steps.title": "Етапи встановлення:",
        "install.step.hwid": "Генерація HWID",
        "install.step.pc": "Налаштування ПК",
        "install.step.drivers": "Встановлення драйверів",
        "install.step.software": "Встановлення програм",
        "install.step.settings": "Застосування налаштувань",
        "install.step.register": "Реєстрація",
        "install.btn.cancel": "Скасувати",
        "install.btn.start": "Почати встановлення",
        "install.manual.drivers_group": "Драйвери",
        "install.manual.software_group": "Програми",
        # Worker/progress messages
        "worker.gen_id": "Генерація ідентифікатора системи...",
        "worker.setup": "Налаштування системи...",
        "worker.install_components": "Встановлення компонентів...",
        "worker.install_item": "Встановлення {item}...",
        "worker.apply_settings": "Застосування налаштувань...",
        "worker.register": "Реєстрація в системі...",
        "worker.done": "Готово!",
        "log.step2.start": "[крок2] Старт: перевірка драйверів…",
        "log.hw.gpu": "[hw] Відеокарта: {name}",
        "log.hw.audio": "[hw] Аудіо: {name}",
        "log.hw.net": "[hw] Мережа: {count} адаптерів",
        "log.step2.none": "[крок2] Рекомендованих драйверів не знайдено (вже встановлено або немає джерел).",
        "log.step2.recommended": "[крок2] Рекомендовані драйвери:",
        "log.driver.ok": "[driver] {name}: OK",
        "log.driver.fail": "[driver] {name}: FAILED",
        "log.tg.not_configured": "[tg] не налаштовано (задати POMO_TG_BOT_TOKEN і POMO_TG_CHAT_ID)",
        "log.tg.sending": "[tg] надсилаємо ping…",
        "log.tg.sent": "[tg] sent",
        "log.tg.failed": "[tg] failed: {err}",

        "step2.title": "Крок 2: Драйвери",
        "step3.title": "Крок 3: Програми",
        "step3.auto_install": "Автоматична установка",
        "step3.install_selected": "Встановити обране",
        "step3.select_at_least_one": "Оберіть хоча б одну програму.",
        "step3.winget_missing": "winget недоступний. Встановіть App Installer або використайте прямі URL інсталяторів.",
        "step3.failed_list": "Не вдалося:\n{items}",
        "cat.browser": "БРАУЗЕРИ",
        "cat.utils": "УТИЛІТИ",
        "cat.media": "МЕДІА",
        "cat.messenger": "МЕСЕНДЖЕРИ",
        "cat.office": "ОФІС",
        "cat.apps": "ПРОГРАМИ",
        "online.title": "Онлайн встановлення Windows",
        "online.subtitle": "Увага: буде повністю очищено вибраний диск",
        "online.disk": "Диск для встановлення",
        "online.win": "Версія Windows",
        "online.btn.start": "Почати установку",
        "online.confirm": "ЦЕ СТЕРЕ ВСЕ НА ДИСКУ. Для підтвердження введіть WIPE",
        "online.err.confirm": "Введіть WIPE для підтвердження.",
        "online.err.payload": "Потрібно вказати POMO_PAYLOAD_URL у config.py (URL на Pomochnyk.exe).",
        "online.status.downloading": "Завантаження Windows...",
        "online.status.mounting": "Монтування ISO...",
        "online.status.starting": "Запуск інсталятора Windows...",
        "online.status.reboot": "Інсталяцію запущено. ПК перезавантажиться і почнеться установка.",
        # Completion
        "done.title": "Встановлення завершено!",
        "done.system_data": "Дані вашої системи:",
        "done.hwid": "ID системи:",
        "done.pc_name": "Ім'я ПК:",
        "done.trial.title": "Пробний період: {days} днів",
        "done.trial.body": (
            "Після закінчення пробного періоду необхідно активувати систему.\n"
            "Зв'яжіться з технічною підтримкою для отримання ключа активації."
        ),
        "done.promo.applied": "Промокод {promo} застосовано! Знижка 10%",
        "done.installed.title": "Встановлено:",
        "done.installed.drivers": "🔧 Драйвери: {items}",
        "done.installed.software": "📦 Програми: {items}",
        "done.installed.none": "Компоненти не встановлювались",
        "done.btn.finish": "Завершити",
        "done.reboot.title": "Перезавантаження",
        "done.reboot.body": (
            "Для застосування всіх змін рекомендується перезавантажити комп'ютер.\n\n"
            "Перезавантажити зараз?"
        ),
        # Errors
        "err.title": "Помилка",
        "err.install_failed": "Під час встановлення виникли помилки:\n\n{errors}",
        "err.unknown": "Невідома помилка",
    },
    "ru": {
        # Mode selection
        "mode.title": "Помощник",
        "mode.subtitle": "Выберите режим установки",
        "mode.optimal": "АВТОМАТИЧЕСКАЯ УСТАНОВКА (ОНЛАЙН)",
        "mode.optimal_hint": "без флешки: скачает Windows и установит на этот ПК",
        "mode.manual": "РУЧНАЯ УСТАНОВКА",
        "mode.manual_hint": "с флешкой: создать загрузочный USB",
        "mode.promo.label": "Промокод (необязательно)",
        "mode.promo.placeholder": "Введите промокод...",
        "mode.version": "версия {version}",
        "mode.scan.title": "Сканирование ПК",
        "mode.scan.body": "Определяем характеристики компьютера...",
        "mode.rec.win11": "Рекомендована Windows 11",
        "mode.rec.win10": "Рекомендована Windows 10",
        "rec.win11": "Рекомендована Windows 11",
        "rec.win10": "Рекомендована Windows 10",
        "hw.title": "Сканирование ПК",
        "hw.recommend": "Рекомендовано: {win}",
        "hw.cpu": "Процессор",
        "hw.gpu": "Видеокарта",
        "hw.ram": "ОЗУ",
        "hw.fw": "Прошивка",
        "hw.tpm": "TPM",
        "hw.tpm.present": "Есть (Spec: {spec})",
        "hw.tpm.none": "Нет",
        "hw.note": "Рекомендация основана на TPM/UEFI/памяти и может быть изменена вручную.",
        "hw.continue": "Продолжить",
        "id.title": "Идентификатор",
        "id.client": "Client ID:",
        "common.close": "Закрыть",
        "common.refresh": "Обновить",
        "common.start": "Начать",
        "common.next": "Далее",
        "common.back": "Назад",
        "common.select_all": "Выбрать всё",
        "common.clear": "Очистить",
        "common.install": "Установить",
        "common.install_selected": "Установить выбранное",
        "common.automatic": "Автоматически",
        "common.failed": "Не удалось",
        "common.warning": "Внимание",
        "common.confirm": "Подтверждение",
        "common.yes": "Да",
        "common.no": "Нет",
        # Step 1: Windows USB
        "step1.title": "Шаг 1: Установка Windows",
        "step1.subtitle": "Создайте загрузочную флешку (Win10/Win11)",
        "step1.usb.title": "Флешка (USB)",
        "step1.usb.none": "Вставьте флешку и нажмите «Обновить»",
        "step1.win.title": "Версия Windows",
        "step1.edition.title": "Редакция",
        "step1.arch.title": "Архитектура",
        "step1.btn.make_usb": "Создать флешку",
        "step1.btn.reboot": "Перезагрузить и продолжить",
        "step1.note": "Данные на флешке будут удалены во время подготовки.",
        "step1.confirm.format": "Все данные на {usb} будут удалены. Продолжить?",
        "step1.err.no_usb": "Флешки не найдены. Вставьте USB и нажмите «Обновить».",
        "step1.err.no_image": "Нет URL для выбранного образа Windows. Добавьте его в config.py → WINDOWS_IMAGES.",
        "step1.status.ready": "Готово к созданию флешки.",
        "step1.status.downloading": "Загрузка образа...",
        "step1.status.formatting": "Подготовка флешки (форматирование)...",
        "step1.status.mounting": "Монтирование ISO...",
        "step1.status.copying": "Копирование файлов на флешку...",
        "step1.status.splitting": "Оптимизация для FAT32 (разбиение install.wim)...",
        "step1.status.done": "Флешка готова. Нажмите «Перезагрузить и продолжить».",
        "step1.hint.boot": "Если установка не стартовала автоматически — при старте ПК нажмите F12 и выберите USB.",
        "step1.iso.local": "Локальный ISO (без интернета)",
        "step1.iso.choose": "Выбрать ISO…",
        "step1.iso.selected": "ISO: {path}",
        "step1.err.iso_missing": "Выберите ISO-файл Windows (.iso).",
        "step1.err.iso_on_target": "ISO находится на целевом USB ({usb}). Переместите ISO на другой диск, иначе он будет удален.",
        "lang.ua": "UA",
        "lang.ru": "RU",
        "lang.en": "EN",
        "lang.system": "SYS",
        # Installation
        "install.title": "Установка Windows",
        "install.mode.auto": "Автоматический режим",
        "install.mode.manual": "Ручной режим",
        "install.status.prep": "Подготовка...",
        "install.steps.title": "Этапы установки:",
        "install.step.hwid": "Генерация HWID",
        "install.step.pc": "Настройка ПК",
        "install.step.drivers": "Установка драйверов",
        "install.step.software": "Установка программ",
        "install.step.settings": "Применение настроек",
        "install.step.register": "Регистрация",
        "install.btn.cancel": "Отмена",
        "install.btn.start": "Начать установку",
        "install.manual.drivers_group": "Драйверы",
        "install.manual.software_group": "Программы",
        # Worker/progress messages
        "worker.gen_id": "Генерация идентификатора системы...",
        "worker.setup": "Настройка системы...",
        "worker.install_components": "Установка компонентов...",
        "worker.install_item": "Установка {item}...",
        "worker.apply_settings": "Применение настроек...",
        "worker.register": "Регистрация в системе...",
        "worker.done": "Готово!",
        "log.step2.start": "[шаг2] Старт: проверка драйверов…",
        "log.hw.gpu": "[hw] Видеокарта: {name}",
        "log.hw.audio": "[hw] Аудио: {name}",
        "log.hw.net": "[hw] Сеть: {count} адаптеров",
        "log.step2.none": "[шаг2] Рекомендованные драйверы не найдены (уже установлены или нет источников).",
        "log.step2.recommended": "[шаг2] Рекомендованные драйверы:",
        "log.driver.ok": "[driver] {name}: OK",
        "log.driver.fail": "[driver] {name}: FAILED",
        "log.tg.not_configured": "[tg] не настроено (задать POMO_TG_BOT_TOKEN и POMO_TG_CHAT_ID)",
        "log.tg.sending": "[tg] отправляем ping…",
        "log.tg.sent": "[tg] sent",
        "log.tg.failed": "[tg] failed: {err}",

        "step2.title": "Шаг 2: Драйверы",
        "step3.title": "Шаг 3: Программы",
        "step3.auto_install": "Автоматическая установка",
        "step3.install_selected": "Установить выбранное",
        "step3.select_at_least_one": "Выберите хотя бы одну программу.",
        "step3.winget_missing": "winget недоступен. Установите App Installer или используйте прямые URL установщиков.",
        "step3.failed_list": "Не удалось:\n{items}",
        "cat.browser": "БРАУЗЕРЫ",
        "cat.utils": "УТИЛИТЫ",
        "cat.media": "МЕДИА",
        "cat.messenger": "МЕССЕНДЖЕРЫ",
        "cat.office": "ОФИС",
        "cat.apps": "ПРОГРАММЫ",
        "online.title": "Онлайн установка Windows",
        "online.subtitle": "Внимание: выбранный диск будет полностью очищен",
        "online.disk": "Диск для установки",
        "online.win": "Версия Windows",
        "online.btn.start": "Начать установку",
        "online.confirm": "ЭТО УДАЛИТ ВСЕ НА ДИСКЕ. Для подтверждения введите WIPE",
        "online.err.confirm": "Введите WIPE для подтверждения.",
        "online.err.payload": "Нужно указать POMO_PAYLOAD_URL в config.py (URL на Pomochnyk.exe).",
        "online.status.downloading": "Загрузка Windows...",
        "online.status.mounting": "Монтирование ISO...",
        "online.status.starting": "Запуск установщика Windows...",
        "online.status.reboot": "Установщик запущен. ПК перезагрузится и начнется установка.",
        # Completion
        "done.title": "Установка завершена!",
        "done.system_data": "Данные вашей системы:",
        "done.hwid": "ID системы:",
        "done.pc_name": "Имя ПК:",
        "done.trial.title": "Пробный период: {days} дней",
        "done.trial.body": (
            "После окончания пробного периода необходимо активировать систему.\n"
            "Свяжитесь с технической поддержкой для получения ключа активации."
        ),
        "done.promo.applied": "Промокод {promo} применён! Скидка 10%",
        "done.installed.title": "Установлено:",
        "done.installed.drivers": "🔧 Драйверы: {items}",
        "done.installed.software": "📦 Программы: {items}",
        "done.installed.none": "Компоненты не устанавливались",
        "done.btn.finish": "Завершить",
        "done.reboot.title": "Перезагрузка",
        "done.reboot.body": (
            "Для применения всех изменений рекомендуется перезагрузить компьютер.\n\n"
            "Перезагрузить сейчас?"
        ),
        # Errors
        "err.title": "Ошибка",
        "err.install_failed": "Во время установки возникли ошибки:\n\n{errors}",
        "err.unknown": "Неизвестная ошибка",
    },
    "en": {
        # Mode selection
        "mode.title": "Assistant",
        "mode.subtitle": "Select installation mode",
        "mode.optimal": "AUTOMATIC INSTALL (ONLINE)",
        "mode.optimal_hint": "no USB: download Windows and install on this PC",
        "mode.manual": "MANUAL INSTALLATION",
        "mode.manual_hint": "with USB: create a bootable drive",
        "mode.promo.label": "Promo code (optional)",
        "mode.promo.placeholder": "Enter promo code...",
        "mode.version": "version {version}",
        "mode.scan.title": "Scanning PC",
        "mode.scan.body": "Detecting hardware capabilities...",
        "mode.rec.win11": "Recommended: Windows 11",
        "mode.rec.win10": "Recommended: Windows 10",
        "rec.win11": "Recommended: Windows 11",
        "rec.win10": "Recommended: Windows 10",
        "hw.title": "Hardware scan",
        "hw.recommend": "Recommended: {win}",
        "hw.cpu": "CPU",
        "hw.gpu": "GPU",
        "hw.ram": "RAM",
        "hw.fw": "Firmware",
        "hw.tpm": "TPM",
        "hw.tpm.present": "Present (Spec: {spec})",
        "hw.tpm.none": "Not present",
        "hw.note": "Recommendation is based on TPM/UEFI/memory and can be changed manually.",
        "hw.continue": "Continue",
        "id.title": "Identifier",
        "id.client": "Client ID:",
        "lang.ua": "UA",
        "lang.ru": "RU",
        "lang.en": "EN",
        "lang.system": "SYS",
        # Common
        "common.close": "Close",
        "common.refresh": "Refresh",
        "common.start": "Start",
        "common.next": "Next",
        "common.back": "Back",
        "common.select_all": "Select all",
        "common.clear": "Clear",
        "common.install": "Install",
        "common.install_selected": "Install selected",
        "common.automatic": "Automatic",
        "common.failed": "Failed",
        "common.warning": "Warning",
        "common.confirm": "Confirm",
        "common.yes": "Yes",
        "common.no": "No",
        # Step 1: Windows USB
        "step1.title": "Step 1: Install Windows",
        "step1.subtitle": "Create a bootable USB (Win10/Win11)",
        "step1.usb.title": "USB drive",
        "step1.usb.none": "Insert a USB drive and click “Refresh”",
        "step1.win.title": "Windows version",
        "step1.edition.title": "Edition",
        "step1.arch.title": "Architecture",
        "step1.btn.make_usb": "Create USB",
        "step1.btn.reboot": "Reboot and continue",
        "step1.note": "Data on the USB drive will be erased during preparation.",
        "step1.confirm.format": "All data on {usb} will be erased. Continue?",
        "step1.err.no_usb": "No USB drives found. Insert USB and click “Refresh”.",
        "step1.err.no_image": "No URL for the selected Windows image. Add it in config.py → WINDOWS_IMAGES.",
        "step1.status.ready": "Ready to create the USB drive.",
        "step1.status.downloading": "Downloading image...",
        "step1.status.formatting": "Preparing USB (formatting)...",
        "step1.status.mounting": "Mounting ISO...",
        "step1.status.copying": "Copying files to USB...",
        "step1.status.splitting": "Optimizing for FAT32 (splitting install.wim)...",
        "step1.status.done": "USB is ready. Click “Reboot and continue”.",
        "step1.hint.boot": "If installation didn’t start automatically, press F12 at boot and select USB.",
        "step1.iso.local": "Local ISO (no internet)",
        "step1.iso.choose": "Choose ISO…",
        "step1.iso.selected": "ISO: {path}",
        "step1.err.iso_missing": "Please select a Windows ISO file (.iso).",
        "step1.err.iso_on_target": "ISO is located on the target USB ({usb}). Move it to another drive, otherwise it will be erased.",
        # Installation
        "install.title": "Windows installation",
        "install.mode.auto": "Automatic mode",
        "install.mode.manual": "Manual mode",
        "install.status.prep": "Preparing...",
        "install.steps.title": "Installation steps:",
        "install.step.hwid": "Generate HWID",
        "install.step.pc": "PC setup",
        "install.step.drivers": "Install drivers",
        "install.step.software": "Install apps",
        "install.step.settings": "Apply settings",
        "install.step.register": "Register",
        "install.btn.cancel": "Cancel",
        "install.btn.start": "Start installation",
        "install.manual.drivers_group": "Drivers",
        "install.manual.software_group": "Apps",
        # Worker/progress messages
        "worker.gen_id": "Generating system identifier...",
        "worker.setup": "Configuring system...",
        "worker.install_components": "Installing components...",
        "worker.install_item": "Installing {item}...",
        "worker.apply_settings": "Applying settings...",
        "worker.register": "Registering...",
        "worker.done": "Done!",
        "log.step2.start": "[step2] Start: checking drivers…",
        "log.hw.gpu": "[hw] GPU: {name}",
        "log.hw.audio": "[hw] Audio: {name}",
        "log.hw.net": "[hw] Network: {count} adapters",
        "log.step2.none": "[step2] No recommended drivers found (already installed or no sources).",
        "log.step2.recommended": "[step2] Recommended drivers:",
        "log.driver.ok": "[driver] {name}: OK",
        "log.driver.fail": "[driver] {name}: FAILED",
        "log.tg.not_configured": "[tg] not configured (set POMO_TG_BOT_TOKEN and POMO_TG_CHAT_ID)",
        "log.tg.sending": "[tg] sending ping…",
        "log.tg.sent": "[tg] sent",
        "log.tg.failed": "[tg] failed: {err}",

        "step2.title": "Step 2: Drivers",
        "step3.title": "Step 3: Apps",
        "step3.auto_install": "Automatic install",
        "step3.install_selected": "Install selected",
        "step3.select_at_least_one": "Select at least one app.",
        "step3.winget_missing": "winget is not available. Install App Installer or use direct installer URLs.",
        "step3.failed_list": "Failed:\n{items}",
        "cat.browser": "BROWSERS",
        "cat.utils": "UTILS",
        "cat.media": "MEDIA",
        "cat.messenger": "MESSENGERS",
        "cat.office": "OFFICE",
        "cat.apps": "APPS",
        "online.title": "Online Windows install",
        "online.subtitle": "Warning: the selected disk will be fully wiped",
        "online.disk": "Install disk",
        "online.win": "Windows version",
        "online.btn.start": "Start install",
        "online.confirm": "THIS WILL ERASE THE DISK. Type WIPE to confirm",
        "online.err.confirm": "Type WIPE to confirm.",
        "online.err.payload": "Set POMO_PAYLOAD_URL in config.py (URL to Pomochnyk.exe).",
        "online.status.downloading": "Downloading Windows...",
        "online.status.mounting": "Mounting ISO...",
        "online.status.starting": "Starting Windows setup...",
        "online.status.reboot": "Setup started. The PC will reboot and installation will begin.",
        # Completion
        "done.title": "Installation complete!",
        "done.system_data": "Your system data:",
        "done.hwid": "System ID:",
        "done.pc_name": "PC name:",
        "done.trial.title": "Trial period: {days} days",
        "done.trial.body": (
            "After the trial period ends, you must activate the system.\n"
            "Contact support to obtain an activation key."
        ),
        "done.promo.applied": "Promo code {promo} applied! 10% discount",
        "done.installed.title": "Installed:",
        "done.installed.drivers": "🔧 Drivers: {items}",
        "done.installed.software": "📦 Apps: {items}",
        "done.installed.none": "No components were installed",
        "done.btn.finish": "Finish",
        "done.reboot.title": "Reboot",
        "done.reboot.body": (
            "To apply all changes, it is recommended to reboot the computer.\n\n"
            "Reboot now?"
        ),
        # Errors
        "err.title": "Error",
        "err.install_failed": "Installation errors:\n\n{errors}",
        "err.unknown": "Unknown error",
    },
}


class LanguageManager(QObject):
    languageChanged = pyqtSignal(str)  # "uk" | "ru"

    def __init__(self):
        super().__init__()
        self._settings = QSettings(ORG_NAME, APP_NAME)
        self._lang = self._normalize_lang(self._settings.value(SETTINGS_KEY_LANG, "system"))

    @staticmethod
    def _normalize_lang(lang) -> str:
        lang = (lang or "system").strip().lower()
        if lang in ("ua", "ukr"):
            lang = "uk"
        if lang not in ("system", "uk", "ru", "en"):
            return "system"
        return lang

    @staticmethod
    def _system_lang() -> str:
        ql = QLocale.system().language()
        if ql == QLocale.Ukrainian:
            return "uk"
        if ql == QLocale.Russian:
            return "ru"
        return "en"

    def get_lang(self) -> str:
        return self._lang

    def set_lang(self, lang: str) -> None:
        lang = self._normalize_lang(lang)
        if lang == self._lang:
            return
        self._lang = lang
        self._settings.setValue(SETTINGS_KEY_LANG, lang)
        self.languageChanged.emit(lang)

    def tr(self, key: str, **kwargs) -> str:
        effective = self._system_lang() if self._lang == "system" else self._lang
        table = STRINGS.get(effective, STRINGS["uk"])
        text = table.get(key) or STRINGS["uk"].get(key) or key
        try:
            return text.format(**kwargs)
        except Exception:
            return text


_manager: LanguageManager | None = None


def get_language_manager() -> LanguageManager:
    global _manager
    if _manager is None:
        _manager = LanguageManager()
    return _manager


def tr(key: str, **kwargs) -> str:
    return get_language_manager().tr(key, **kwargs)

