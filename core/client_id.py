# -*- coding: utf-8 -*-
"""
Persistent client ID (not HWID).
Stored locally so it remains stable across runs.
"""

from __future__ import annotations

import os
import uuid

from config import DATA_DIR


CLIENT_ID_FILE = os.path.join(DATA_DIR, "client_id.txt")


def get_or_create_client_id() -> str:
    os.makedirs(DATA_DIR, exist_ok=True)

    try:
        if os.path.exists(CLIENT_ID_FILE):
            with open(CLIENT_ID_FILE, "r", encoding="utf-8") as f:
                cid = (f.read() or "").strip()
                if cid:
                    return cid
    except Exception:
        pass

    cid = str(uuid.uuid4())
    try:
        with open(CLIENT_ID_FILE, "w", encoding="utf-8") as f:
            f.write(cid)
    except Exception:
        # If we can't persist, still return a generated id.
        pass
    return cid

