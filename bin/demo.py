#!/usr/bin/env python3
"""
Demo: Take screenshot and click somewhere

Run this from WSL2 after starting server.py on Windows
"""

from client import screenshot, move, click, position

def main():
    # 1. See the screen
    print("Taking screenshot...")
    path = screenshot()
    print(f"Screenshot: {path}")

    # 2. Get current mouse position
    x, y = position()
    print(f"Current mouse: ({x}, {y})")

    # 3. Move to a new position (human-like speed)
    print("Moving mouse...")
    move(400, 300, duration=1.0)

    # 4. Click
    print("Clicking...")
    click()

    print("Done!")

if __name__ == '__main__':
    main()
