# -*- coding: utf-8 -*-
"""
Winget helpers for installing apps (Step 3).
"""

from __future__ import annotations

import subprocess
from typing import Optional, Callable


def is_winget_available() -> bool:
    try:
        cp = subprocess.run(["winget", "--version"], capture_output=True, text=True, shell=False)
        return cp.returncode == 0
    except Exception:
        return False


def winget_install(winget_id: str) -> None:
    """
    Installs a package by winget ID silently.
    Raises on failure.
    """
    cmd = [
        "winget",
        "install",
        "--id",
        winget_id,
        "--silent",
        "--accept-package-agreements",
        "--accept-source-agreements",
    ]
    cp = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    if cp.returncode != 0:
        out = (cp.stdout or "") + "\n" + (cp.stderr or "")
        raise RuntimeError(out.strip() or f"winget failed for {winget_id}")


def winget_install_stream(winget_id: str, log_cb: Optional[Callable[[str], None]] = None) -> None:
    """
    Installs a package by winget ID, streaming output lines into log_cb.
    """
    cmd = [
        "winget",
        "install",
        "--id",
        winget_id,
        "--silent",
        "--accept-package-agreements",
        "--accept-source-agreements",
    ]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, shell=False)
    assert p.stdout is not None
    for line in p.stdout:
        line = (line or "").rstrip()
        if log_cb and line:
            log_cb(line)
    rc = p.wait()
    if rc != 0:
        raise RuntimeError(f"winget failed for {winget_id} (code {rc})")

