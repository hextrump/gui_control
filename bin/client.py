#!/usr/bin/env python3
"""
Mouse Client v2 - WSL2 side
Provides simple API for mouse control with coordinate calibration
"""

import requests
import io
from PIL import Image
from pathlib import Path
from datetime import datetime

# Server address
SERVER = 'http://172.21.128.1:8765'
SCREENSHOTS_DIR = Path(__file__).parent.parent / 'screenshots'
DEBUG_DIR = SCREENSHOTS_DIR / 'debug'

# Coordinate calibration offset (set by calibration process)
CALIBRATION = {"x": 0, "y": 0}


def _post(endpoint: str, data: dict = None) -> dict:
    resp = requests.post(f'{SERVER}{endpoint}', json=data or {}, timeout=10)
    resp.raise_for_status()
    return resp.json()


def _get(endpoint: str) -> bytes:
    resp = requests.get(f'{SERVER}{endpoint}', timeout=10)
    resp.raise_for_status()
    return resp.content


def _get_json(endpoint: str) -> dict:
    resp = requests.get(f'{SERVER}{endpoint}', timeout=10)
    resp.raise_for_status()
    return resp.json()


# =============================================================================
# Window Management
# =============================================================================

def list_windows() -> list:
    """List all visible windows"""
    data = _get_json('/windows')
    return data.get('windows', [])


def find_window(pattern: str) -> dict:
    """Find window by title pattern (regex)"""
    resp = _post('/window/find', {'pattern': pattern})
    if resp.get('found'):
        return resp['window']
    return None


def get_window_info(hwnd: int) -> dict:
    """Get detailed window info"""
    return _get_json(f'/window/info?hwnd={hwnd}')


# =============================================================================
# Screenshots
# =============================================================================

def screenshot(path: Path = None) -> Path:
    """Take full screen screenshot"""
    if path is None:
        SCREENSHOTS_DIR.mkdir(exist_ok=True)
        path = SCREENSHOTS_DIR / datetime.now().strftime('%Y-%m-%d_%H-%M-%S.png')

    img_data = _get('/screenshot')
    img = Image.open(io.BytesIO(img_data))
    img.save(path)
    return path


def window_screenshot(hwnd: int, path: Path = None) -> Path:
    """Take screenshot of specific window"""
    if path is None:
        DEBUG_DIR.mkdir(parents=True, exist_ok=True)
        path = DEBUG_DIR / f'window_{hwnd}_{datetime.now().strftime("%H%M%S")}.png'

    img_data = _get(f'/window/screenshot?hwnd={hwnd}')
    img = Image.open(io.BytesIO(img_data))
    img.save(path)
    return path


def debug_overlay(hwnd: int, path: Path = None) -> Path:
    """Take screenshot with control bounding boxes"""
    if path is None:
        DEBUG_DIR.mkdir(parents=True, exist_ok=True)
        path = DEBUG_DIR / f'overlay_{datetime.now().strftime("%H%M%S")}.png'

    img_data = _get(f'/debug/overlay?hwnd={hwnd}')
    img = Image.open(io.BytesIO(img_data))
    img.save(path)
    return path


# =============================================================================
# Control Tree
# =============================================================================

def get_controls(hwnd: int) -> dict:
    """Get control tree for window"""
    return _get_json(f'/controls?hwnd={hwnd}')


# =============================================================================
# Mouse Control with Calibration
# =============================================================================

def calibrate(target_x: int, target_y: int, click_result_callback=None):
    """
    Manual calibration: move to target and let user confirm.
    Returns the actual clicked position.
    """
    # This would prompt user to click the actual target
    # For now, just return the target
    return target_x, target_y


def set_calibration(offset_x: int, offset_y: int):
    """Set calibration offset"""
    CALIBRATION["x"] = offset_x
    CALIBRATION["y"] = offset_y


def get_calibration() -> dict:
    return CALIBRATION.copy()


def move(x: int, y: int, duration: float = 0.2):
    """Move mouse to screen coordinates"""
    return _post('/click', {'x': x, 'y': y, 'duration': duration})


def click(x: int, y: int, duration: float = 0.2):
    """Click at screen coordinates"""
    move(x, y, duration)
    return _post('/click', {'x': x, 'y': y})


def position() -> tuple[int, int]:
    """Get current mouse position"""
    data = _get_json('/position')
    return data['x'], data['y']


def health() -> bool:
    """Check if server is running"""
    try:
        return _get_json('/health').get('status') == 'ok'
    except:
        return False


# =============================================================================
# Utility
# =============================================================================

if __name__ == '__main__':
    print(f"Server: {SERVER}")
    print(f"Health: {health()}")
    print(f"Windows: {list_windows()[:5]}")
