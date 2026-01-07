"""glide_tray.py - System tray icon using pystray (non-Qt).

Tiny tray icon with Start/Stop and Quit actions, delegating to the
VoiceToTextApp controller via a simple callback interface.
"""

import threading
from typing import Optional
from pathlib import Path

import pystray
from PIL import Image, ImageDraw


BRAND_NAME = "Glide"


def _load_logo(size: int = 16) -> Image.Image:
    """Try to load a branded logo from Icon/; fallback to blue dot if not found."""
    base_dir = Path(__file__).resolve().parent
    icon_dir = base_dir / "Icon"
    candidates = [
        icon_dir / "Glide_logo-removebg-preview.png",  # preferred: no background
        icon_dir / "Glide logo.ico",
    ]

    for logo_path in candidates:
        if logo_path.exists():
            try:
                img = Image.open(str(logo_path)).convert("RGBA")
                return img.resize((size, size), Image.LANCZOS)
            except Exception:
                continue

    # Fallback: simple blue dot
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    r = size // 2 - 2
    cx = cy = size // 2
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(52, 152, 219, 255))
    return image


class TrayController:
    """Pystray-based tray icon wrapper.

    Expects an object with methods:
      - start_hotkey_listener()
      - stop_hotkey_listener()
      - shutdown()
    """

    def __init__(self, app_ref):
        self.app_ref = app_ref
        self._icon: Optional[pystray.Icon] = None
        self._thread: Optional[threading.Thread] = None

    def start(self):
        """Start tray icon in a background thread."""
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        image = _load_logo()
        menu = pystray.Menu(
            pystray.MenuItem("Start listening", self._on_start_listening),
            pystray.MenuItem("Stop listening", self._on_stop_listening),
            pystray.MenuItem("Quit", self._on_quit),
        )
        self._icon = pystray.Icon(BRAND_NAME, image, BRAND_NAME, menu)
        self._icon.run()

    def _on_start_listening(self, icon, item):  # noqa: ARG002
        if self.app_ref is not None:
            self.app_ref.start_hotkey_listener()

    def _on_stop_listening(self, icon, item):  # noqa: ARG002
        if self.app_ref is not None:
            self.app_ref.stop_hotkey_listener()

    def _on_quit(self, icon, item):  # noqa: ARG002
        if self.app_ref is not None:
            self.app_ref.shutdown()
        if self._icon is not None:
            self._icon.stop()

    def stop(self):
        if self._icon is not None:
            self._icon.stop()
