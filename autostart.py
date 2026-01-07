# autostart.py
"""Windows autostart helper for Glaido.

This manages a Run key under:
HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run
"""

import sys
import os
import platform

try:
    import winreg  # type: ignore[attr-defined]
except ImportError:  # Non-Windows or minimal environment
    winreg = None

RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE_NAME = "GlaidoWindows"


def _is_windows() -> bool:
    return platform.system().lower().startswith("win") and winreg is not None


def enable_autostart(app_path: str | None = None) -> None:
    """Enable autostart for the current user.

    app_path: optional explicit path to executable/script. If omitted,
    uses sys.argv[0].
    """
    if not _is_windows():
        return

    path = app_path or os.path.abspath(sys.argv[0])

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE)
    except FileNotFoundError:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH)

    with key:
        winreg.SetValueEx(key, VALUE_NAME, 0, winreg.REG_SZ, f'"{path}"')


def disable_autostart() -> None:
    """Disable autostart for the current user."""
    if not _is_windows():
        return

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE)
    except FileNotFoundError:
        return

    with key:
        try:
            winreg.DeleteValue(key, VALUE_NAME)
        except FileNotFoundError:
            pass
