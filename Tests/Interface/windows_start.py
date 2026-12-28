# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
"""
Starts the program built for Windows and waits for its main window (used by the build:windows job).

A windowed PyInstaller program shows its errors in a message box and then keeps running, so only
the main window proves that it works.

Usage: python Tests/Interface/windows_start.py dist/OneTimePadUI.exe
"""
import ctypes
import os
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

TITLE = "OTP GTK"
TIMEOUT = 90


def window_titles():
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    titles = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def add_title(window, _):
        text = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(wintypes.HWND(window), text, 256)
        if text.value and user32.IsWindowVisible(wintypes.HWND(window)):
            titles.append(text.value)
        return True

    user32.EnumWindows(add_title, 0)
    return titles


def main(program):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
        # Keep away from the settings of the account that runs this
        environment = dict(os.environ, HOME=home, USERPROFILE=home)
        start = time.monotonic()
        process = subprocess.Popen([os.path.abspath(program)], env=environment)
        titles = []
        try:
            while time.monotonic() - start < TIMEOUT and process.poll() is None:
                titles = window_titles()
                if TITLE in titles:
                    print(f"The main window opened after {time.monotonic() - start:.0f} seconds")
                    return 0
                time.sleep(1)
            settings = os.path.join(home, ".config", "onetimepadui", "one_time_pad_ui.json")
            print(f"No main window. Exit code: {process.poll()}, visible windows: {titles}, "
                  f"settings written: {os.path.exists(settings)}")
            return 1
        finally:
            # The program runs in a child process of the one started here
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
