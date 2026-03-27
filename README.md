# Set Mouse

Control Windows mouse from Claude Code running in WSL2.

## Setup

### 1. Windows Side

Open PowerShell and run:

```powershell
# Install dependencies
pip install pyautogui flask pillow

# Start server (keep this window open)
python bin/server.py
```

### 2. WSL2 Side (Claude Code environment)

```bash
# Install dependencies
pip install requests pillow

# Test it works
python -c "from bin.client import screenshot; screenshot(); print('OK')"
```

## Usage

From Claude Code:

```python
from bin.client import move, click, screenshot

# See what you're working with
screenshot()  # saves to /tmp/mouse_screenshot.png
# Use /read to view the image

# Move and click like a human
move(500, 300, duration=1.0)
click(500, 300)

# Or click at current position
click(button='right')  # right click
```

## Quick Start in Claude

```
/read /tmp/mouse_screenshot.png
```

## Troubleshooting

### Connection refused
- Make sure `server.py` is running on Windows
- Check firewall allows port 8765

### "Cannot import PIL"
```bash
pip install pillow
```

### Mouse not moving smoothly
- Increase `duration` parameter
- pyautogui has small random delays built-in by default
