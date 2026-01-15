# -*- coding: utf-8 -*-
"""
Windows installation USB creation helpers (Win10/Win11 MVP).

We intentionally use Windows built-in tools:
- PowerShell: enumerate volumes, mount/dismount ISO
- diskpart: wipe/partition/format USB (requires admin)
- robocopy: copy ISO contents to USB
- dism: split install.wim if needed for FAT32 (requires admin)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class UsbVolume:
    drive_letter: str  # e.g. "E"
    label: str
    size_gb: float

    def display_name(self) -> str:
        lbl = self.label.strip() or "USB"
        return f"{self.drive_letter}:  {lbl}  ({self.size_gb:.1f} GB)"


def _run_powershell(ps: str) -> str:
    # Use -ExecutionPolicy Bypass for environments where policy blocks scripts.
    cp = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        capture_output=True,
        text=True,
        shell=False,
    )
    if cp.returncode != 0:
        err = (cp.stderr or cp.stdout or "").strip()
        raise RuntimeError(f"PowerShell failed: {err}")
    return (cp.stdout or "").strip()


def list_usb_volumes() -> List[UsbVolume]:
    """
    Returns removable volumes with drive letters.
    """
    ps = r"""
$vol = Get-Volume | Where-Object { $_.DriveType -eq 'Removable' -and $_.DriveLetter } |
  Select-Object DriveLetter, FileSystemLabel, Size
$vol | ConvertTo-Json -Depth 3
""".strip()
    out = _run_powershell(ps)
    if not out:
        return []
    data = json.loads(out)
    items = data if isinstance(data, list) else [data]
    res: List[UsbVolume] = []
    for it in items:
        dl = str(it.get("DriveLetter", "")).strip()
        if not dl:
            continue
        size = float(it.get("Size") or 0.0)
        size_gb = size / (1024 ** 3) if size else 0.0
        res.append(
            UsbVolume(
                drive_letter=dl,
                label=str(it.get("FileSystemLabel") or ""),
                size_gb=size_gb,
            )
        )
    # Stable sort by drive letter
    res.sort(key=lambda v: v.drive_letter)
    return res


def get_disk_number_for_drive_letter(drive_letter: str) -> int:
    dl = drive_letter.strip().rstrip(":").upper()
    ps = rf"""
$d = (Get-Partition -DriveLetter {dl} | Get-Disk | Select-Object -First 1 -ExpandProperty Number)
Write-Output $d
""".strip()
    out = _run_powershell(ps).strip()
    if not re.fullmatch(r"\d+", out):
        raise RuntimeError(f"Could not resolve disk number for drive {dl}: {out}")
    return int(out)


def format_usb_fat32(disk_number: int, label: str = "WINUSB") -> None:
    """
    Wipes and formats entire USB as a single FAT32 partition (UEFI-friendly).
    NOTE: Windows typically cannot format FAT32 >32GB. For MVP we keep this and
    show a warning in UI if USB is too large.
    """
    script = "\n".join(
        [
            f"select disk {disk_number}",
            "clean",
            "convert gpt",
            "create partition primary",
            "format fs=fat32 quick label=" + label,
            "assign",
            "exit",
        ]
    )
    _run_diskpart(script)


def _run_diskpart(script_text: str) -> None:
    tmp = os.path.join(os.environ.get("TEMP", "."), "pomo_diskpart.txt")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(script_text)
    cp = subprocess.run(
        ["diskpart", "/s", tmp],
        capture_output=True,
        text=True,
        shell=False,
    )
    if cp.returncode != 0:
        err = (cp.stderr or cp.stdout or "").strip()
        raise RuntimeError(f"diskpart failed: {err}")


def mount_iso_get_drive_letter(iso_path: str) -> str:
    iso_path = os.path.abspath(iso_path)
    ps = rf"""
$img = Mount-DiskImage -ImagePath '{iso_path}' -PassThru
$vol = ($img | Get-Volume | Select-Object -First 1 -ExpandProperty DriveLetter)
Write-Output $vol
""".strip()
    out = _run_powershell(ps).strip()
    if not out or len(out) != 1:
        raise RuntimeError(f"Failed to mount ISO or get drive letter: {out}")
    return out.upper()


def dismount_iso(iso_path: str) -> None:
    iso_path = os.path.abspath(iso_path)
    ps = rf"Dismount-DiskImage -ImagePath '{iso_path}'"
    _run_powershell(ps)


def robocopy_dir(src_root: str, dst_root: str, exclude_files: Optional[List[str]] = None) -> None:
    """
    Copy a directory with robocopy.
    Robocopy exit codes: 0-7 are success (with different meanings).
    """
    exclude_files = exclude_files or []
    cmd = ["robocopy", src_root, dst_root, "/E", "/R:2", "/W:2", "/NFL", "/NDL", "/NJH", "/NJS"]
    if exclude_files:
        cmd += ["/XF"] + exclude_files
    cp = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    if cp.returncode >= 8:
        err = (cp.stderr or cp.stdout or "").strip()
        raise RuntimeError(f"robocopy failed (code {cp.returncode}): {err}")


def split_install_wim_to_swm(src_wim: str, dst_swm_pattern: str, file_size_mb: int = 3800) -> None:
    """
    Split install.wim into install.swm chunks (for FAT32).
    """
    cmd = [
        "dism",
        "/Split-Image",
        f"/ImageFile:{src_wim}",
        f"/SWMFile:{dst_swm_pattern}",
        f"/FileSize:{file_size_mb}",
    ]
    cp = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    if cp.returncode != 0:
        err = (cp.stderr or cp.stdout or "").strip()
        raise RuntimeError(f"DISM split failed: {err}")

