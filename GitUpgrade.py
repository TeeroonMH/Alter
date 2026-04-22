import os
import re
import sys
import json
import time
import shutil
import tempfile
import subprocess
from pathlib import Path
from typing import Optional, Tuple, Dict, Any

import requests
from tqdm import tqdm
import conf, debug


GITHUB_USER = "TeeroonMH"    
GITHUB_REPO = "Alter"     

ASSET_PATTERN = r".*\.exe$"   
USE_TOKEN = False                  
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")

def get_headers() -> Dict[str, str]:
    """Возвращает заголовки для запросов к GitHub API."""
    headers = {"Accept": "application/vnd.github+json"}
    if USE_TOKEN and GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return headers

def get_latest_release_info() -> Optional[Dict[str, Any]]:
    """
    Получает информацию о последнем релизе из GitHub API.
    Возвращает словарь с данными или None в случае ошибки.
    """
    url = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/releases/latest"
    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        debug.log(f"Error getting release info: {e}", "GitUp")
        return None

def parse_version(version_str: str) -> Tuple[int, ...]:
    """
    Преобразует строку версии (например, 'v1.4.3' или '1.4.3') в кортеж чисел (1, 4, 3).
    Игнорирует суффиксы типа '-beta'.
    """
    match = re.search(r"v?(\d+)\.(\d+)\.(\d+)", version_str)
    if not match:
        return (0, 0, 0)
    return tuple(map(int, match.groups()))

def get_current_version() -> Optional[str]:
    """
    Возвращает текущую версию приложения.
    Использует функцию conf.search(ConfigName="Version"), как указано в задании.
    """
    try:
        version = conf.search(ConfigName="Version")
        return version.strip() if isinstance(version, str) else str(version)
    except Exception as e:
        debug.log(f"{e}", "GitUp")

def check_for_updates() -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Проверяет, доступна ли новая версия.
    Возвращает (есть_обновление, текущая_версия, последняя_версия).
    """
    current_version_str = get_current_version()
    if not current_version_str:
        return False, None, None

    release_info = get_latest_release_info()
    if not release_info:
        return False, current_version_str, None

    latest_version_str = release_info.get("tag_name", "")
    current_version = parse_version(current_version_str)
    latest_version = parse_version(latest_version_str)

    is_update_available = latest_version > current_version
    return is_update_available, current_version_str, latest_version_str

def find_installer_asset(release_info: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Находит первый asset (установщик .exe) в релизе по шаблону ASSET_PATTERN."""
    assets = release_info.get("assets", [])
    pattern = re.compile(ASSET_PATTERN, re.IGNORECASE)
    for asset in assets:
        if pattern.match(asset.get("name", "")):
            return asset
    # Если ничего не найдено по шаблону, вернём первый попавшийся .exe (на всякий случай)
    for asset in assets:
        if asset.get("name", "").lower().endswith(".exe"):
            return asset
    return None

def download_file(url: str, destination: Path, headers: Dict[str, str]) -> bool:
    """
    Скачивает файл с отображением прогресса.
    Возвращает True в случае успеха, False при ошибке.
    """
    try:
        response = requests.get(url, stream=True, headers=headers, timeout=60)
        response.raise_for_status()

        total_size = int(response.headers.get('content-length', 0))
        block_size = 1024 * 8  # 8 КБ

        with tqdm(total=total_size, unit='B', unit_scale=True,
                  desc=destination.name, ascii=True) as progress_bar:
            with open(destination, 'wb') as f:
                for chunk in response.iter_content(chunk_size=block_size):
                    if chunk:
                        f.write(chunk)
                        progress_bar.update(len(chunk))

        # Проверяем, что файл скачался не пустым
        if destination.stat().st_size == 0:
            debug.log("Downloaded file is empty.", "GitUp")
            return False
        return True
    except requests.exceptions.RequestException as e:
        debug.log(f"Error during download: {e}", "GitUp")
        if destination.exists():
            destination.unlink()  # удаляем недокачанный файл
        return False

def download_and_install_update() -> bool:
    """
    Проверяет наличие обновления, скачивает установщик и запускает его.
    Возвращает True, если обновление было установлено, иначе False.
    """
    # 1. Проверяем наличие обновления
    is_available, current_version, latest_version = check_for_updates()
    if not is_available:
        if current_version and latest_version:
            debug.log(f"You have the latest version: {current_version}", "GitUp")
        elif current_version:
            debug.log(f"ℹCurrent version: {current_version}, could not check for updates.", "GitUp")
        else:
            debug.log("Could not determine current version.", "GitUp")
        return False

    debug.log(f"New version available: {current_version} → {latest_version}", "GitUp")

    # 2. Получаем информацию о последнем релизе
    release_info = get_latest_release_info()
    if not release_info:
        return False

    # 3. Находим установщик среди assets
    installer_asset = find_installer_asset(release_info)
    if not installer_asset:
        debug.log("Installer (.exe) not found in the latest release.", "GitUp")
        return False

    download_url = installer_asset.get("browser_download_url")
    if not download_url:
        debug.log("Could not get download link.", "GitUp")
        return False

    # 4. Скачиваем установщик во временную папку
    temp_dir = tempfile.gettempdir()
    installer_name = installer_asset.get("name", "installer.exe")
    installer_path = Path(temp_dir) / f"{int(time.time())}_{installer_name}"

    debug.log(f"⬇️ Downloading {installer_name}...", "GitUp")
    if not download_file(download_url, installer_path, get_headers()):
        return False

    debug.log(f"Installer saved: {installer_path}", "GitUp")

    # 5. Запускаем установщик
    debug.log("Starting installer...", "GitUp")
    try:
        if sys.platform == "win32":
            # На Windows используем subprocess.Popen, чтобы не ждать завершения
            subprocess.Popen([str(installer_path)], shell=True)
            debug.log("Installer started. You can close this application.", "GitUp")
        else:
            debug.log("Automatic .exe startup is only supported on Windows.", "GitUp")
            debug.log(f"Installer is located here: {installer_path}", "GitUp")
            return False
    except Exception as e:
        debug.log(f"Failed to start the installer: {e}", "GitUp")
        return False

    return True