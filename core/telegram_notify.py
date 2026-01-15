# -*- coding: utf-8 -*-
"""
Optional Telegram bot notifications (registration ping).

Priority for token/chat_id:
1. config.py (TG_BOT_TOKEN, TG_CHAT_ID) - embedded in exe
2. Environment variables (POMO_TG_BOT_TOKEN, POMO_TG_CHAT_ID)
3. Local file DATA_DIR/tg.local.json (for dev/testing)
"""

from __future__ import annotations

import os
import json
from typing import Optional

import requests
from config import DATA_DIR, TG_BOT_TOKEN, TG_CHAT_ID


def _get_token() -> str:
    # 1. Check config.py (embedded in exe)
    if TG_BOT_TOKEN:
        return TG_BOT_TOKEN.strip()
    # 2. Check environment variable
    env = (os.environ.get("POMO_TG_BOT_TOKEN") or "").strip()
    if env:
        return env
    # 3. Fallback: local file DATA_DIR/tg.local.json
    try:
        path = os.path.join(DATA_DIR, "tg.local.json")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return (data.get("token") or "").strip()
    except Exception:
        pass
    return ""


def _get_chat_id() -> str:
    # 1. Check config.py (embedded in exe)
    if TG_CHAT_ID:
        return TG_CHAT_ID.strip()
    # 2. Check environment variable
    env = (os.environ.get("POMO_TG_CHAT_ID") or "").strip()
    if env:
        return env
    # 3. Fallback: local file
    try:
        path = os.path.join(DATA_DIR, "tg.local.json")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return (data.get("chat_id") or "").strip()
    except Exception:
        pass
    return ""


def is_configured() -> bool:
    return bool(_get_token() and _get_chat_id())


def send_message(text: str, parse_mode: Optional[str] = None) -> None:
    token = _get_token()
    chat_id = _get_chat_id()
    if not token or not chat_id:
        raise RuntimeError("Telegram is not configured (set POMO_TG_BOT_TOKEN and POMO_TG_CHAT_ID).")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    r = requests.post(url, json=payload, timeout=15)
    if r.status_code != 200:
        raise RuntimeError(f"Telegram send failed: {r.status_code} {r.text}")

