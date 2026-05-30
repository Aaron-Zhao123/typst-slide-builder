"""Cross-platform helpers: open URLs in Chrome, open files, find tools."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys


def is_darwin() -> bool:
    return sys.platform == "darwin"


def is_windows() -> bool:
    return os.name == "nt"


def open_in_chrome(url: str) -> bool:
    """Open `url` in Google Chrome if possible, else the default browser.

    Returns True if a launch command was issued successfully.
    """
    try:
        if is_darwin():
            # -a targets Chrome specifically; falls back to `open` default below.
            r = subprocess.run(
                ["open", "-a", "Google Chrome", url],
                capture_output=True,
            )
            if r.returncode == 0:
                return True
            subprocess.run(["open", url], check=False)
            return True
        if is_windows():
            chrome = shutil.which("chrome") or shutil.which("chrome.exe")
            if chrome:
                subprocess.Popen([chrome, url])
                return True
            os.startfile(url)  # type: ignore[attr-defined]
            return True
        # Linux / other
        for exe in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
            path = shutil.which(exe)
            if path:
                subprocess.Popen([path, url])
                return True
        if shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", url])
            return True
    except Exception:
        pass
    return False


def open_file(path: str) -> bool:
    """Open a file (e.g. a PDF) with the OS default application."""
    try:
        if is_darwin():
            subprocess.run(["open", path], check=False)
            return True
        if is_windows():
            os.startfile(path)  # type: ignore[attr-defined]
            return True
        if shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", path])
            return True
    except Exception:
        pass
    return False


def have(tool: str) -> bool:
    """True if an executable is on PATH."""
    return shutil.which(tool) is not None
