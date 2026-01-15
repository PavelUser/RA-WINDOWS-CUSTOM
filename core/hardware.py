# -*- coding: utf-8 -*-
"""
Hardware scanning + Windows version recommendation (Win10/Win11 MVP).
Uses PowerShell/WMI to avoid extra dependencies.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class HardwareInfo:
    cpu_name: str
    cpu_cores: int
    gpu_names: Tuple[str, ...]
    ram_gb: float
    tpm_present: Optional[bool]
    tpm_spec: str
    firmware_type: str  # Uefi/Legacy/Unknown


def _run_powershell_json(ps: str):
    cp = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        capture_output=True,
        text=True,
        shell=False,
    )
    if cp.returncode != 0:
        err = (cp.stderr or cp.stdout or "").strip()
        raise RuntimeError(err or "PowerShell failed")
    out = (cp.stdout or "").strip()
    if not out:
        return None
    return json.loads(out)


def scan_hardware() -> HardwareInfo:
    ps = r"""
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1 Name, NumberOfCores
$gpus = Get-CimInstance Win32_VideoController | Select-Object Name
$cs  = Get-CimInstance Win32_ComputerSystem | Select-Object -First 1 TotalPhysicalMemory
$fw  = (Get-ComputerInfo | Select-Object -ExpandProperty BiosFirmwareType)
$tpm = $null
try { $tpm = Get-Tpm } catch { $tpm = $null }

[PSCustomObject]@{
  cpu_name = $cpu.Name
  cpu_cores = [int]$cpu.NumberOfCores
  gpu_names = @($gpus | ForEach-Object { $_.Name })
  ram_bytes = [double]$cs.TotalPhysicalMemory
  firmware_type = [string]$fw
  tpm_present = if ($tpm) { [bool]$tpm.TpmPresent } else { $null }
  tpm_spec = if ($tpm -and $tpm.SpecVersion) { [string]$tpm.SpecVersion } else { "" }
} | ConvertTo-Json -Depth 3
""".strip()
    d = _run_powershell_json(ps) or {}
    ram_gb = float(d.get("ram_bytes") or 0.0) / (1024 ** 3)
    fw = (d.get("firmware_type") or "Unknown").strip()
    g = d.get("gpu_names") or []
    if isinstance(g, str):
        gpu_names = (g.strip(),) if g.strip() else tuple()
    else:
        gpu_names = tuple([str(x).strip() for x in g if str(x).strip()])
    return HardwareInfo(
        cpu_name=str(d.get("cpu_name") or "").strip(),
        cpu_cores=int(d.get("cpu_cores") or 0),
        gpu_names=gpu_names,
        ram_gb=ram_gb,
        tpm_present=d.get("tpm_present", None),
        tpm_spec=str(d.get("tpm_spec") or ""),
        firmware_type=fw,
    )


def recommend_windows(info: HardwareInfo) -> Tuple[str, str]:
    """
    Returns (win_version, reason_key).
    MVP heuristic:
    - Recommend Win11 if: UEFI + TPM present + >= 8GB RAM + >= 2 cores
    - Else Win10
    """
    is_uefi = info.firmware_type.lower().startswith("uefi")
    has_tpm = bool(info.tpm_present)
    enough_ram = info.ram_gb >= 8.0
    enough_cpu = info.cpu_cores >= 2

    if is_uefi and has_tpm and enough_ram and enough_cpu:
        return "11", "rec.win11"
    return "10", "rec.win10"

