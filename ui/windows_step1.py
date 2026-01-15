# -*- coding: utf-8 -*-
"""
Step 1: Create bootable Windows USB (Win10/Win11 MVP).
"""

from __future__ import annotations

import hashlib
import os
import shutil
import time
from typing import Optional, Tuple

import requests
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QComboBox,
    QPushButton,
    QProgressBar,
    QMessageBox,
)

from config import APP_NAME, WINDOWS_IMAGES, DATA_DIR, DELETE_ISO_AFTER_USB
from core.app_payload import get_payload_exe_path
from core.windows_media import (
    list_usb_volumes,
    get_disk_number_for_drive_letter,
    format_usb_fat32,
    mount_iso_get_drive_letter,
    dismount_iso,
    robocopy_dir,
    split_install_wim_to_swm,
)
from ui.i18n import get_language_manager, tr
from ui.widgets.language_dropdown import LanguageDropdown
from ui.window_utils import lock_window_to_fullscreen
from ui.widgets.ambient_background import AmbientBackground
from ui.widgets.animated_combobox import AnimatedComboBox


def _ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


class Step1Worker(QThread):
    progress = pyqtSignal(str, int)  # message, percent
    finished_ok = pyqtSignal(str)  # iso_path
    finished_err = pyqtSignal(str)

    def __init__(self, usb_drive: str, win_ver: str, edition: str, arch: str):
        super().__init__()
        self.usb_drive = usb_drive  # "E"
        self.win_ver = win_ver
        self.edition = edition
        self.arch = arch

    def run(self):
        try:
            img = WINDOWS_IMAGES.get(self.win_ver, {}).get(self.edition, {}).get(self.arch, {})
            url = (img or {}).get("url") or ""
            sha256 = (img or {}).get("sha256") or ""
            if not url:
                self.finished_err.emit(tr("step1.err.no_image"))
                return

            cache_dir = os.path.join(DATA_DIR, "images")
            _ensure_dir(cache_dir)
            iso_path = os.path.join(cache_dir, f"windows_{self.win_ver}_{self.edition}_{self.arch}.iso")

            self.progress.emit(tr("step1.status.downloading"), 5)
            self._download(url, iso_path, sha256)

            # Resolve disk number and format USB (MVP: FAT32 single partition)
            self.progress.emit(tr("step1.status.formatting"), 20)
            disk_num = get_disk_number_for_drive_letter(self.usb_drive)
            format_usb_fat32(disk_num, label="WINUSB")

            usb_root = f"{self.usb_drive}:\\"
            # Copy our app payload onto USB (so Windows post-install can run Step 2)
            self._copy_payload_to_usb(usb_root)

            self.progress.emit(tr("step1.status.mounting"), 35)
            iso_drive = mount_iso_get_drive_letter(iso_path)
            iso_root = f"{iso_drive}:\\"

            try:
                # If install.wim is too big for FAT32, copy everything except it, then split.
                wim = os.path.join(iso_root, "sources", "install.wim")
                needs_split = False
                if os.path.exists(wim):
                    try:
                        needs_split = os.path.getsize(wim) > 4 * 1024 * 1024 * 1024
                    except Exception:
                        needs_split = False

                self.progress.emit(tr("step1.status.copying"), 55)
                if needs_split:
                    robocopy_dir(iso_root, usb_root, exclude_files=["install.wim"])
                    self.progress.emit(tr("step1.status.splitting"), 75)
                    dst_swm = os.path.join(usb_root, "sources", "install.swm")
                    split_install_wim_to_swm(wim, dst_swm, file_size_mb=3800)
                else:
                    robocopy_dir(iso_root, usb_root)

                # Add post-install autostart (SetupComplete.cmd) to launch Step 2 after Windows install.
                self._write_postinstall(usb_root)

            finally:
                try:
                    dismount_iso(iso_path)
                except Exception:
                    pass

            # Optional: remove cached ISO to save disk space
            if DELETE_ISO_AFTER_USB:
                try:
                    if os.path.exists(iso_path):
                        os.remove(iso_path)
                except Exception:
                    pass

            self.progress.emit(tr("step1.status.done"), 100)
            self.finished_ok.emit(iso_path)

        except Exception as e:
            self.finished_err.emit(str(e))

    def _write_postinstall(self, usb_root: str) -> None:
        """
        Writes sources\\$OEM$\\$$\\Setup\\Scripts\\SetupComplete.cmd that schedules Pomichnyk to run Step 2.
        NOTE: Step 1 also copies the built executable onto the USB at \\Pomochnyk\\Pomochnyk.exe.
        """
        oem_dir = os.path.join(usb_root, "sources", "$OEM$", "$$", "Setup", "Scripts")
        os.makedirs(oem_dir, exist_ok=True)

        # PowerShell payload dropped next to cmd for readability and easier changes.
        ps_path = os.path.join(oem_dir, "pomo_postinstall.ps1")
        cmd_path = os.path.join(oem_dir, "SetupComplete.cmd")

        ps = r"""
$ErrorActionPreference = "SilentlyContinue"

function Find-UsbDrive {
  $vol = Get-Volume | Where-Object { $_.FileSystemLabel -eq "WINUSB" -and $_.DriveLetter } | Select-Object -First 1
  if ($vol) { return ($vol.DriveLetter + ":\") }
  # fallback: look for Pomochnyk folder on removable volumes
  $cands = Get-Volume | Where-Object { $_.DriveType -eq "Removable" -and $_.DriveLetter }
  foreach ($v in $cands) {
    $root = ($v.DriveLetter + ":\")
    if (Test-Path ($root + "Pomochnyk\Pomochnyk.exe")) { return $root }
  }
  return $null
}

$usb = Find-UsbDrive
if (-not $usb) { exit 0 }

$src = Join-Path $usb "Pomochnyk"
$dst = "C:\ProgramData\Pomochnyk"
New-Item -ItemType Directory -Force -Path $dst | Out-Null

if (Test-Path (Join-Path $src "Pomochnyk.exe")) {
  Copy-Item -Recurse -Force $src\* $dst
}

$exe = Join-Path $dst "Pomochnyk.exe"
if (-not (Test-Path $exe)) { exit 0 }

# Create a scheduled task to run at first user logon
$taskName = "Pomochnyk_AfterInstall"
$action = "`"$exe`" --start-step 2"
schtasks /Create /TN $taskName /SC ONLOGON /RL HIGHEST /TR $action /F | Out-Null

exit 0
""".strip()

        cmd = r"""
@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0pomo_postinstall.ps1"
exit /b 0
""".lstrip()

        with open(ps_path, "w", encoding="utf-8") as f:
            f.write(ps)
        with open(cmd_path, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(cmd)

    def _copy_payload_to_usb(self, usb_root: str) -> None:
        """
        Copies packaged Pomochnyk.exe to USB:\\Pomochnyk\\Pomochnyk.exe.
        In dev mode (python), does nothing.
        """
        exe = get_payload_exe_path()
        if not exe:
            return
        dst_dir = os.path.join(usb_root, "Pomochnyk")
        os.makedirs(dst_dir, exist_ok=True)
        dst_exe = os.path.join(dst_dir, "Pomochnyk.exe")
        try:
            shutil.copy2(exe, dst_exe)
        except Exception:
            # non-fatal; postinstall will just not find the payload
            pass

    def _download(self, url: str, out_path: str, sha256_expected: str):
        # If file exists and matches sha256 (when provided), skip download
        if os.path.exists(out_path) and sha256_expected:
            if self._sha256(out_path).lower() == sha256_expected.strip().lower():
                return

        with requests.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length") or 0)
            tmp = out_path + ".part"
            downloaded = 0
            last_emit = time.time()
            h = hashlib.sha256()
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    if not chunk:
                        continue
                    f.write(chunk)
                    downloaded += len(chunk)
                    h.update(chunk)
                    now = time.time()
                    if now - last_emit > 0.3:
                        if total > 0:
                            pct = 5 + int((downloaded / total) * 12)  # 5..17
                        else:
                            pct = 10
                        self.progress.emit(tr("step1.status.downloading"), pct)
                        last_emit = now

            os.replace(tmp, out_path)

        if sha256_expected:
            got = self._sha256(out_path)
            if got.lower() != sha256_expected.strip().lower():
                raise RuntimeError(f"SHA256 mismatch: expected {sha256_expected}, got {got}")

    @staticmethod
    def _sha256(path: str) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()


class WindowsStep1Window(QMainWindow):
    def __init__(
        self,
        mode: str = "auto",
        promo_code: str = "",
        preset: Optional[Tuple[str, str, str]] = None,  # (win_ver, edition, arch)
    ):
        super().__init__()
        self.mode = mode
        self.promo_code = promo_code
        self.preset = preset
        self._lm = get_language_manager()
        self.worker: Optional[Step1Worker] = None

        self.init_ui()
        self._lm.languageChanged.connect(lambda _: self.retranslate_ui())
        self.retranslate_ui()
        self.refresh_usb_list()
        self._apply_preset()

    def init_ui(self):
        self.setWindowTitle(f"{APP_NAME} — Windows")
        lock_window_to_fullscreen(self)

        central = AmbientBackground()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(40, 40, 40, 40)
        root.addStretch(1)

        content = QFrame()
        content.setObjectName("contentRoot")
        content.setProperty("role", "glass")
        root.addWidget(content, 2)
        root.addStretch(1)

        # ensure blobs never appear under the glass card
        central.set_exclude_widget(content, padding=34)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(18)

        top = QHBoxLayout()
        self.btn_back = QPushButton()
        self.btn_back.setProperty("variant", "secondary")
        self.btn_back.setMinimumHeight(36)
        self.btn_back.clicked.connect(self.on_back)
        top.addWidget(self.btn_back, alignment=Qt.AlignLeft)
        top.addStretch()
        self.lang_select = LanguageDropdown()
        top.addWidget(self.lang_select, alignment=Qt.AlignRight)
        layout.addLayout(top)

        self.title = QLabel()
        self.title.setObjectName("title")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Segoe UI", 26, QFont.Bold))
        layout.addWidget(self.title)

        self.subtitle = QLabel()
        self.subtitle.setObjectName("subtitle")
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setFont(QFont("Segoe UI", 13))
        layout.addWidget(self.subtitle)

        # Card: selections
        card = QFrame()
        card.setProperty("role", "card")
        card_l = QVBoxLayout(card)
        card_l.setContentsMargins(16, 16, 16, 16)
        card_l.setSpacing(10)

        # USB row
        usb_row = QHBoxLayout()
        self.usb_label = QLabel()
        self.usb_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        usb_row.addWidget(self.usb_label)
        usb_row.addStretch()
        self.btn_refresh = QPushButton()
        self.btn_refresh.setProperty("variant", "secondary")
        self.btn_refresh.clicked.connect(self.refresh_usb_list)
        usb_row.addWidget(self.btn_refresh)
        card_l.addLayout(usb_row)

        self.usb_combo = AnimatedComboBox()
        self.usb_combo.setMinimumHeight(44)
        card_l.addWidget(self.usb_combo)

        # Windows selection
        grid = QHBoxLayout()

        left = QVBoxLayout()
        self.win_label = QLabel()
        self.win_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        left.addWidget(self.win_label)
        self.win_combo = AnimatedComboBox()
        self.win_combo.setMinimumHeight(44)
        self.win_combo.addItems(["10", "11"])
        self.win_combo.currentTextChanged.connect(self._on_win_changed)
        left.addWidget(self.win_combo)

        mid = QVBoxLayout()
        self.edition_label = QLabel()
        self.edition_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        mid.addWidget(self.edition_label)
        self.edition_combo = AnimatedComboBox()
        self.edition_combo.setMinimumHeight(44)
        mid.addWidget(self.edition_combo)

        right = QVBoxLayout()
        self.arch_label = QLabel()
        self.arch_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        right.addWidget(self.arch_label)
        self.arch_combo = AnimatedComboBox()
        self.arch_combo.setMinimumHeight(44)
        self.arch_combo.addItems(["x64"])
        right.addWidget(self.arch_combo)

        grid.addLayout(left, 2)
        grid.addLayout(mid, 2)
        grid.addLayout(right, 1)
        card_l.addLayout(grid)

        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setObjectName("subtitle")
        card_l.addWidget(self.note)

        layout.addWidget(card)

        # Progress card
        pcard = QFrame()
        pcard.setProperty("role", "card")
        p_l = QVBoxLayout(pcard)
        p_l.setContentsMargins(16, 16, 16, 16)
        p_l.setSpacing(10)

        self.status = QLabel()
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        p_l.addWidget(self.status)

        self.pbar = QProgressBar()
        self.pbar.setRange(0, 100)
        self.pbar.setValue(0)
        self.pbar.setTextVisible(False)
        p_l.addWidget(self.pbar)

        self.hint_boot = QLabel()
        self.hint_boot.setWordWrap(True)
        self.hint_boot.setObjectName("subtitle")
        p_l.addWidget(self.hint_boot)

        layout.addWidget(pcard)

        layout.addStretch()

        # Buttons
        buttons = QHBoxLayout()
        buttons.setSpacing(12)

        self.btn_make = QPushButton()
        self.btn_make.setProperty("variant", "primary")
        self.btn_make.setMinimumHeight(48)
        self.btn_make.clicked.connect(self.on_make_usb)
        buttons.addWidget(self.btn_make, 2)

        self.btn_reboot = QPushButton()
        self.btn_reboot.setProperty("variant", "muted")
        self.btn_reboot.setMinimumHeight(48)
        self.btn_reboot.setEnabled(False)
        self.btn_reboot.clicked.connect(self.on_reboot)
        buttons.addWidget(self.btn_reboot, 1)

        layout.addLayout(buttons)

        self._on_win_changed(self.win_combo.currentText())

    def retranslate_ui(self):
        self.title.setText(tr("step1.title"))
        self.subtitle.setText(tr("step1.subtitle"))
        self.usb_label.setText(tr("step1.usb.title"))
        self.win_label.setText(tr("step1.win.title"))
        self.edition_label.setText(tr("step1.edition.title"))
        self.arch_label.setText(tr("step1.arch.title"))
        self.btn_refresh.setText(tr("common.refresh"))
        self.btn_make.setText(tr("step1.btn.make_usb"))
        self.btn_reboot.setText(tr("step1.btn.reboot"))
        self.btn_back.setText(tr("common.back"))
        self.note.setText(tr("step1.note"))
        if self.pbar.value() <= 0:
            self.status.setText(tr("step1.status.ready"))
        self.hint_boot.setText(tr("step1.hint.boot"))

    def _on_win_changed(self, ver: str):
        self.edition_combo.clear()
        editions = sorted((WINDOWS_IMAGES.get(ver) or {}).keys())
        if not editions:
            editions = ["Pro", "Home"]
        self.edition_combo.addItems(editions)

    def _apply_preset(self):
        if not self.preset:
            return
        win_ver, edition, arch = self.preset
        if win_ver:
            idx = self.win_combo.findText(win_ver)
            if idx >= 0:
                self.win_combo.setCurrentIndex(idx)
        if edition:
            idx = self.edition_combo.findText(edition)
            if idx >= 0:
                self.edition_combo.setCurrentIndex(idx)
        if arch:
            idx = self.arch_combo.findText(arch)
            if idx >= 0:
                self.arch_combo.setCurrentIndex(idx)

    def refresh_usb_list(self):
        self.usb_combo.clear()
        try:
            vols = list_usb_volumes()
        except Exception:
            vols = []
        if not vols:
            self.usb_combo.addItem(tr("step1.usb.none"), "")
            return
        for v in vols:
            self.usb_combo.addItem(v.display_name(), v.drive_letter)

    def _selected_usb(self) -> Tuple[Optional[str], str]:
        dl = (self.usb_combo.currentData() or "").strip().upper()
        text = self.usb_combo.currentText()
        if not dl:
            return None, text
        return dl, text

    def on_make_usb(self):
        dl, usb_text = self._selected_usb()
        if not dl:
            QMessageBox.warning(self, tr("common.warning"), tr("step1.err.no_usb"))
            return

        reply = QMessageBox.question(
            self,
            tr("common.confirm"),
            tr("step1.confirm.format", usb=usb_text),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        win_ver = self.win_combo.currentText().strip()
        edition = self.edition_combo.currentText().strip()
        arch = self.arch_combo.currentText().strip()

        self.btn_make.setEnabled(False)
        self.btn_refresh.setEnabled(False)
        self.btn_reboot.setEnabled(False)
        self.pbar.setValue(0)

        self.worker = Step1Worker(dl, win_ver, edition, arch)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished_ok.connect(self._on_done)
        self.worker.finished_err.connect(self._on_err)
        self.worker.start()

    def _on_progress(self, msg: str, pct: int):
        self.status.setText(msg)
        self.pbar.setValue(max(0, min(100, int(pct))))

    def _on_done(self, iso_path: str):
        self.status.setText(tr("step1.status.done"))
        self.pbar.setValue(100)
        self.btn_reboot.setEnabled(True)
        self.btn_make.setEnabled(True)
        self.btn_refresh.setEnabled(True)

    def _on_err(self, err: str):
        self.status.setText(err)
        self.btn_make.setEnabled(True)
        self.btn_refresh.setEnabled(True)
        QMessageBox.critical(self, tr("err.title"), err)

    def on_reboot(self):
        # Best-effort: open firmware settings (UEFI) and reboot.
        # If firmware ignores, user can use F12 boot menu as shown in hint.
        import subprocess

        subprocess.run("shutdown /r /t 5 /fw", shell=True)

    def on_back(self):
        # return to the main mode selection screen
        from ui.mode_selection import ModeSelectionWindow

        self.hide()
        w = ModeSelectionWindow()
        w.show()
        self.close()

