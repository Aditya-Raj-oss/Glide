"""exact_overlay_adapter.py

RecordingOverlay implementation that reuses the visual from
`cluade pill animation/New folder/files_3/glide_overlay_exact.py`.

We keep the same simple interface used by `main.py`:

    overlay = RecordingOverlay()
    overlay.start()  # non-blocking
    overlay.stop()   # hide / stop animation

Internally this spawns the pygame-based overlay in a background process so
we get *exactly* the same look you previewed, without rewriting the
animation in tkinter.
"""

from __future__ import annotations

import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Optional


class RecordingOverlay:
    """Thin wrapper around the `glide_overlay_exact.py` pygame overlay.

    - `start()` launches `python glide_overlay_exact.py small` in a
      background process (only once, even if called multiple times).
    - `stop()` requests that process to terminate.
    """

    def __init__(self) -> None:
        self._thread: Optional[threading.Thread] = None
        self._proc: Optional[subprocess.Popen[bytes]] = None
        self._running: bool = False
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Start the overlay process in the background (non-blocking)."""
        with self._lock:
            if self._running:
                # Already running; nothing to do.
                return
            self._running = True

        if self._thread is None or not self._thread.is_alive():
            self._thread = threading.Thread(target=self._run_proc_loop, daemon=True)
            self._thread.start()

    def stop(self) -> None:
        """Stop the overlay process if it is running."""
        with self._lock:
            self._running = False

        # The background thread will see `_running = False` and terminate
        # the subprocess cleanly.

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run_proc_loop(self) -> None:
        """Launch and manage the pygame overlay subprocess.

        This keeps the child process alive while `_running` is True, and
        terminates it when `stop()` is called or when the child exits.
        """
        # Resolve path to glide_overlay_exact.py in the dedicated
        # glide_exact_overlay folder inside the project root. This keeps
        # the animation safe even if you clean up other experimental
        # folders.
        base_dir = Path(__file__).resolve().parent
        script_path = base_dir / "overlay_assets" / "glide_overlay_exact.py"

        if not script_path.exists():
            print(f"[Glide][Overlay] Exact overlay script not found at: {script_path}")
            with self._lock:
                self._running = False
            return

        try:
            # Use the current Python interpreter so we stay in the same venv.
            self._proc = subprocess.Popen(
                [sys.executable, str(script_path), "small"],
                cwd=str(script_path.parent),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception as exc:  # pragma: no cover - defensive
            print(f"[Glide][Overlay] Failed to launch exact overlay: {exc}")
            with self._lock:
                self._running = False
            return

        # Main supervision loop
        try:
            while True:
                with self._lock:
                    running = self._running

                if not running:
                    break

                if self._proc is None:
                    break

                # Child exited on its own
                if self._proc.poll() is not None:
                    break

                time.sleep(0.1)
        finally:
            # Ensure child is terminated
            if self._proc is not None and self._proc.poll() is None:
                try:
                    self._proc.terminate()
                except Exception:
                    pass
            self._proc = None
            with self._lock:
                self._running = False
