# Set Mouse Skill

Control mouse on Windows from Claude Code running in WSL2.

## Architecture

```
WSL2 (Claude Code) ──HTTP──▶ Windows Mouse Server (pyautogui)
                              │
                              └── screenshot ──▶ display to user
```

## Setup

### 1. Windows Side (run once)

```powershell
# Install Python dependencies
pip install pyautogui flask pillow

# Start the server (keep this running)
python bin/server.py
```

### 2. WSL2 Side

```bash
# Install Python dependencies
pip install requests pillow

# Test connection
python -c "from bin.client import screenshot; screenshot()"
```

## Usage

```python
from bin.client import move, click, screenshot, drag

# Take screenshot to see current screen
screenshot()

# Move mouse to position (human-like speed)
move(100, 200, duration=0.5)

# Click at position
click(100, 200)

# Right click
click(100, 200, button='right')

# Drag from current position
drag(100, 0, duration=0.5)
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/mouse/move` | POST | Move mouse to x,y |
| `/mouse/click` | POST | Click at x,y |
| `/mouse/drag` | POST | Drag from current pos |
| `/screenshot` | GET | Get PNG screenshot |
