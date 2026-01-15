# -*- coding: utf-8 -*-
"""
Online Windows reinstall (no USB): download ISO, mount, run setup with unattend.

Supports full disk wipe via DiskConfiguration/WillWipeDisk=true.

NOTE: This is dangerous. Always require explicit user confirmation and disk selection.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class DiskInfo:
    number: int
    friendly_name: str
    size_gb: float
    bus_type: str

    def display(self) -> str:
        name = self.friendly_name.strip() or "Disk"
        return f"Disk {self.number}: {name} ({self.size_gb:.1f} GB, {self.bus_type})"


def _run_powershell(ps: str) -> str:
    cp = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        capture_output=True,
        text=True,
        shell=False,
    )
    if cp.returncode != 0:
        err = (cp.stderr or cp.stdout or "").strip()
        raise RuntimeError(err or "PowerShell failed")
    return (cp.stdout or "").strip()


def list_disks() -> List[DiskInfo]:
    ps = r"""
$d = Get-Disk | Select-Object Number, FriendlyName, Size, BusType
$d | ConvertTo-Json -Depth 3
""".strip()
    out = _run_powershell(ps)
    if not out:
        return []
    data = json.loads(out)
    items = data if isinstance(data, list) else [data]
    res: List[DiskInfo] = []
    for it in items:
        try:
            num = int(it.get("Number"))
        except Exception:
            continue
        size = float(it.get("Size") or 0.0)
        res.append(
            DiskInfo(
                number=num,
                friendly_name=str(it.get("FriendlyName") or ""),
                size_gb=(size / (1024 ** 3)) if size else 0.0,
                bus_type=str(it.get("BusType") or ""),
            )
        )
    res.sort(key=lambda d: d.number)
    return res


def get_system_disk_number() -> Optional[int]:
    # Resolve disk number for current system drive (usually C:)
    ps = r"""
$dl = $env:SystemDrive.TrimEnd(':')
$num = (Get-Partition -DriveLetter $dl | Get-Disk | Select-Object -First 1 -ExpandProperty Number)
Write-Output $num
""".strip()
    out = _run_powershell(ps).strip()
    try:
        return int(out)
    except Exception:
        return None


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
    _run_powershell(rf"Dismount-DiskImage -ImagePath '{iso_path}'")


def write_unattend_wipe_disk(
    target_disk_number: int,
    download_url: str,
    out_dir: Optional[str] = None,
) -> str:
    """
    Generates an unattend.xml that wipes target disk and downloads Pomochnyk.exe at first logon.
    """
    if out_dir is None:
        out_dir = tempfile.mkdtemp(prefix="pomo_unattend_")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "autounattend.xml")

    # Minimal unattend for wipe + first logon command (download our app and run step 2)
    # NOTE: Partition layout simplified: EFI + MSR + Primary (rest).
    ps_cmd = (
        "powershell -NoProfile -ExecutionPolicy Bypass "
        "-Command \""
        "$dst='C:\\ProgramData\\Pomochnyk';"
        "New-Item -ItemType Directory -Force -Path $dst | Out-Null;"
        "$exe=Join-Path $dst 'Pomochnyk.exe';"
        f"Invoke-WebRequest -UseBasicParsing -Uri '{download_url}' -OutFile $exe;"
        "schtasks /Create /TN Pomochnyk_AfterInstall /SC ONLOGON /RL HIGHEST /TR ('\"'+$exe+'\" --start-step 2') /F | Out-Null;"
        "\""
    )

    xml = f"""<?xml version="1.0" encoding="utf-8"?>
<unattend xmlns="urn:schemas-microsoft-com:unattend">
  <settings pass="windowsPE">
    <component name="Microsoft-Windows-Setup" processorArchitecture="amd64" publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
      <DiskConfiguration>
        <Disk wcm:action="add" wcm:keyValue="{target_disk_number}" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
          <DiskID>{target_disk_number}</DiskID>
          <WillWipeDisk>true</WillWipeDisk>
          <CreatePartitions>
            <CreatePartition wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
              <Order>1</Order>
              <Type>EFI</Type>
              <Size>100</Size>
            </CreatePartition>
            <CreatePartition wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
              <Order>2</Order>
              <Type>MSR</Type>
              <Size>16</Size>
            </CreatePartition>
            <CreatePartition wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
              <Order>3</Order>
              <Type>Primary</Type>
              <Extend>true</Extend>
            </CreatePartition>
          </CreatePartitions>
          <ModifyPartitions>
            <ModifyPartition wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
              <Order>1</Order>
              <PartitionID>1</PartitionID>
              <Format>FAT32</Format>
              <Label>System</Label>
            </ModifyPartition>
            <ModifyPartition wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
              <Order>2</Order>
              <PartitionID>3</PartitionID>
              <Format>NTFS</Format>
              <Label>Windows</Label>
              <Letter>C</Letter>
            </ModifyPartition>
          </ModifyPartitions>
        </Disk>
        <WillShowUI>OnError</WillShowUI>
      </DiskConfiguration>
      <ImageInstall>
        <OSImage>
          <InstallTo>
            <DiskID>{target_disk_number}</DiskID>
            <PartitionID>3</PartitionID>
          </InstallTo>
          <WillShowUI>OnError</WillShowUI>
        </OSImage>
      </ImageInstall>
      <UserData>
        <AcceptEula>true</AcceptEula>
      </UserData>
    </component>
  </settings>

  <settings pass="oobeSystem">
    <component name="Microsoft-Windows-Shell-Setup" processorArchitecture="amd64" publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
      <OOBE>
        <HideEULAPage>true</HideEULAPage>
        <HideWirelessSetupInOOBE>true</HideWirelessSetupInOOBE>
        <ProtectYourPC>3</ProtectYourPC>
      </OOBE>
      <FirstLogonCommands>
        <SynchronousCommand wcm:action="add" wcm:keyValue="1" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
          <Order>1</Order>
          <Description>Pomochnyk post-install</Description>
          <CommandLine>{ps_cmd}</CommandLine>
        </SynchronousCommand>
      </FirstLogonCommands>
    </component>
  </settings>
</unattend>
"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)
    return path


def start_setup_from_mounted_iso(iso_drive_letter: str, unattend_path: str) -> None:
    """
    Starts Windows setup from mounted ISO. This will reboot the machine and continue in setup.
    """
    iso_root = f"{iso_drive_letter}:\\"
    setup = os.path.join(iso_root, "setup.exe")
    if not os.path.exists(setup):
        raise RuntimeError(f"setup.exe not found on {iso_root}")

    # /unattend points to our file. Windows setup will reboot and continue.
    cmd = [setup, "/unattend:" + os.path.abspath(unattend_path)]
    cp = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    if cp.returncode != 0:
        out = (cp.stdout or "") + "\n" + (cp.stderr or "")
        raise RuntimeError(out.strip() or "setup.exe failed")

