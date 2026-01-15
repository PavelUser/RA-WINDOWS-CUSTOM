# -*- coding: utf-8 -*-
"""
Helpers for locating the packaged app payload (Pomochnyk.exe) for copying to USB.

In dev (python run), this returns None; in packaged mode (PyInstaller), it points
to the executable path.
"""

from __future__ import annotations

import os
import sys
from typing import Optional


def get_payload_exe_path() -> Optional[str]:
    """
    Returns absolute path to the current executable when running as a packaged app,
    otherwise None.
    """
    if getattr(sys, "frozen", False):
        p = os.path.abspath(sys.executable)
        return p if os.path.exists(p) else None
    return None

