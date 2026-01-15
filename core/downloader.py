# -*- coding: utf-8 -*-
"""
Simple file downloader with optional SHA256 verification.
Used for Step 2/3 to fetch installers.
"""

from __future__ import annotations

import hashlib
import os
from typing import Optional, Callable

import requests


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(
    url: str,
    out_path: str,
    expected_sha256: str = "",
    progress_cb: Optional[Callable[[int, int], None]] = None,  # (downloaded, total)
    timeout: int = 30,
) -> str:
    """
    Downloads URL to out_path (atomic via .part). If expected_sha256 provided, verifies it.
    Returns out_path.
    """
    out_path = os.path.abspath(out_path)
    ensure_dir(os.path.dirname(out_path))

    # If already exists and hash matches, skip.
    if os.path.exists(out_path) and expected_sha256:
        if sha256_file(out_path).lower() == expected_sha256.strip().lower():
            return out_path

    tmp = out_path + ".part"
    downloaded = 0

    with requests.get(url, stream=True, timeout=timeout) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length") or 0)
        h = hashlib.sha256()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                f.write(chunk)
                downloaded += len(chunk)
                if expected_sha256:
                    h.update(chunk)
                if progress_cb:
                    progress_cb(downloaded, total)

    os.replace(tmp, out_path)

    if expected_sha256:
        got = sha256_file(out_path) if not expected_sha256 else h.hexdigest()
        if got.lower() != expected_sha256.strip().lower():
            raise RuntimeError(f"SHA256 mismatch: expected {expected_sha256}, got {got}")

    return out_path

