#!/usr/bin/env python3
"""
Windows Mouse Server v2 - Window Management + Control Tree + Debug Overlay
"""

from flask import Flask, request, send_file, jsonify
import pyautogui
import json
import io
import ctypes
from ctypes import wintypes
from PIL import Image, ImageDraw, ImageFont
import re

app = Flask(__name__)
pyautogui.FAILSAFE = False

# =============================================================================
# Windows API Setup
# =============================================================================
user32 = ctypes.windll.user32
user32.SetProcessDPIAware()

class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]

class RECT(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                ("right", wintypes.LONG), ("bottom", wintypes.LONG)]

def get_cursor_pos():
    pt = POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y

def get_system_dpi():
    """Get system DPI"""
    try:
        return user32.GetDpiForSystem()
    except:
        return 96

def get_window_dpi(hwnd):
    """Get DPI for window"""
    try:
        return user32.GetDpiForWindow(hwnd)
    except:
        return get_system_dpi()

# =============================================================================
# Window Management
# =============================================================================
def list_all_windows():
    """List all visible windows"""
    windows = []

    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)

    @EnumWindowsProc
    def enum_handler(hwnd, lParam):
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buff = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buff, length + 1)
                windows.append((int(hwnd), buff.value))
        return True

    user32.EnumWindows(enum_handler, 0)
    return sorted(windows, key=lambda x: x[1])

def find_window_by_title(pattern):
    """Find first window matching pattern (regex)"""
    for hwnd, title in list_all_windows():
        if re.search(pattern, title, re.IGNORECASE):
            return int(hwnd)
    return None

def get_window_info(hwnd):
    """Get detailed window info"""
    hwnd = int(hwnd)
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))

    length = user32.GetWindowTextLengthW(hwnd)
    title = ""
    if length > 0:
        buff = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buff, length + 1)
        title = buff.value

    class_buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, class_buf, 256)

    dpi = get_window_dpi(hwnd)
    scale = dpi / 96.0

    return {
        "hwnd": hwnd,
        "title": title,
        "class_name": class_buf.value,
        "rect": {
            "left": int(rect.left),
            "top": int(rect.top),
            "right": int(rect.right),
            "bottom": int(rect.bottom),
            "width": int(rect.right - rect.left),
            "height": int(rect.bottom - rect.top)
        },
        "dpi": int(dpi),
        "scale": float(scale)
    }

def get_control_at_point(x, y):
    """Get basic control info at screen coordinates"""
    pt = POINT(int(x), int(y))
    hwnd = user32.WindowFromPoint(pt)
    if hwnd:
        return get_window_info(int(hwnd))
    return None

# =============================================================================
# Screenshot
# =============================================================================
def screenshot_with_cursor(region=None):
    """Take screenshot with cursor indicator"""
    if region:
        img = pyautogui.screenshot(region=region)
    else:
        img = pyautogui.screenshot()

    x, y = get_cursor_pos()
    draw = ImageDraw.Draw(img)
    r = 10
    draw.ellipse([x-r, y-r, x+r, y+r], outline='red', width=2)
    draw.line([x-15, y, x+15, y], fill='red', width=2)
    draw.line([x, y-15, x, y+15], fill='red', width=2)
    return img

def draw_overlay(img, controls, offset_x, offset_y):
    """Draw control bounding boxes on screenshot"""
    img = img.copy()
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 11)
    except:
        font = ImageFont.load_default()

    for ctrl in controls:
        rect = ctrl.get("rect", {})
        if not rect:
            continue

        # Adjust coordinates to screenshot region
        x1 = rect["left"] - offset_x
        y1 = rect["top"] - offset_y
        x2 = rect["right"] - offset_x
        y2 = rect["bottom"] - offset_y

        color = 'yellow'
        draw.rectangle([x1, y1, x2, y2], outline=color, width=2)

        name = ctrl.get("name", "")[:15]
        ctrl_type = ctrl.get("type", "")[:10]
        label = f"{name}|{ctrl_type}"
        draw.text((x1+2, y1+2), label, fill='yellow', font=font)

    return img

# =============================================================================
# Routes
# =============================================================================

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@app.route('/screenshot', methods=['GET'])
def screenshot():
    img = screenshot_with_cursor()
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')

@app.route('/position', methods=['GET'])
def position():
    x, y = get_cursor_pos()
    return jsonify({"x": x, "y": y})

@app.route('/windows', methods=['GET'])
def windows():
    try:
        wins = list_all_windows()
        return jsonify({"windows": [{"hwnd": h, "title": t} for h, t in wins]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/window/find', methods=['POST'])
def window_find():
    try:
        data = request.json
        pattern = data.get('pattern', '')
        hwnd = find_window_by_title(pattern)
        if hwnd:
            info = get_window_info(hwnd)
            return jsonify({"found": True, "window": info})
        return jsonify({"found": False})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/window/info', methods=['GET'])
def window_info():
    try:
        hwnd = request.args.get('hwnd', type=int)
        if not hwnd:
            return jsonify({"error": "hwnd required"}), 400
        info = get_window_info(hwnd)
        return jsonify(info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/window/screenshot', methods=['GET'])
def window_screenshot():
    try:
        hwnd = request.args.get('hwnd', type=int)
        if not hwnd:
            return jsonify({"error": "hwnd required"}), 400

        info = get_window_info(hwnd)
        rect = info["rect"]
        img = screenshot_with_cursor(region=(rect["left"], rect["top"],
                                              rect["right"], rect["bottom"]))
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return send_file(buf, mimetype='image/png')
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/control/at', methods=['GET'])
def control_at():
    """Get control info at screen coordinates"""
    try:
        x = request.args.get('x', type=int)
        y = request.args.get('y', type=int)
        if x is None or y is None:
            return jsonify({"error": "x, y required"}), 400

        info = get_control_at_point(x, y)
        if info:
            return jsonify(info)
        return jsonify({"error": "no control found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/debug/overlay', methods=['GET'])
def debug_overlay():
    """Generate screenshot with control bounding boxes"""
    try:
        hwnd = request.args.get('hwnd', type=int)
        if not hwnd:
            return jsonify({"error": "hwnd required"}), 400

        info = get_window_info(hwnd)
        rect = info["rect"]

        # Get control at window center as demo
        center_x = (rect["left"] + rect["right"]) // 2
        center_y = (rect["top"] + rect["bottom"]) // 2

        controls = [{
            "name": info["title"],
            "type": "Window",
            "rect": rect,
            "click_point": {"x": center_x, "y": center_y}
        }]

        img = screenshot_with_cursor(region=(rect["left"], rect["top"],
                                              rect["right"], rect["bottom"]))
        img = draw_overlay(img, controls, rect["left"], rect["top"])

        buf = io.BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return send_file(buf, mimetype='image/png')
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/click', methods=['POST'])
def click_at():
    try:
        data = request.json
        x = data.get('x')
        y = data.get('y')
        duration = data.get('duration', 0.1)

        if x is None or y is None:
            return jsonify({"error": "x, y required"}), 400

        pyautogui.moveTo(int(x), int(y), duration=float(duration))
        pyautogui.click(int(x), int(y))
        return jsonify({"success": True, "x": x, "y": y})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =============================================================================
# Main
# =============================================================================
if __name__ == '__main__':
    print("Starting Mouse Server v2 on http://localhost:8765")
    app.run(host='0.0.0.0', port=8765, debug=False)
