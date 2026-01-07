"""glide_overlay.py - Glide status pill overlay (tkinter, no external images).

This module implements a tiny always-on-top window that appears just above
the Windows taskbar whenever Glide is recording or processing. It shows a
blue pill with a small animated waveform, inspired by your reference UI.

The public API is intentionally minimal:
- RecordingOverlay.start() -> show + start animation (non-blocking)
- RecordingOverlay.stop()  -> hide + stop animation
"""

from __future__ import annotations

import random
import math
import threading
from typing import List, Optional

import tkinter as tk

# --- Visual design ---------------------------------------------------------

# Brand colors and surfaces (matching "Exact" overlay look).
# We treat the window background as a transparent key color so only the pill
# and animation are visible (no outer gray/black box).
_BRAND_BLUE = "#64B4FF"      # circle + base bar color (100, 180, 255)
_GLOW_BLUE = "#4696DC"       # glow color (70, 150, 220)
_ACCENT_BRIGHT = "#96C8FF"   # highlight (150, 200, 255)
_PILL_BG = "#141419"         # inner pill background (20, 20, 25)
_PILL_BORDER = "#28282D"     # subtle pill edge (40, 40, 45)
_WINDOW_BG = "#11FF11"       # unique key color; made transparent on Windows

# Geometry – compact pill, shorter and lower than before.
_PILL_WIDTH = 320
_PILL_HEIGHT = 72
_PILL_RADIUS = 28
_PILL_MARGIN_BOTTOM = 40  # distance from bottom of screen

# Waveform configuration – slightly fewer bars for the smaller pill.
_BAR_COUNT = 18
# Allow bars to use a bit more of the pill height for clearer visual feedback
# without being full height (keeps a clean, modern look).
_BAR_MAX_HEIGHT = 0.75  # relative to overlay height; actual pixels computed at runtime

# Animation tuning (ported from glide_overlay_exact).
_EASING_FACTOR = 0.14   # lower = smoother, higher = snappier
_TARGET_UPDATE_FRAMES = 6  # update bar targets every N frames


class RecordingOverlay:
    """Small animated overlay for Glide's recording/processing state.

    This implementation mirrors the "Exact" pygame overlay design using a
    tkinter Canvas, so we keep a single lightweight dependency while matching
    the visual style as closely as possible.
    """

    def __init__(self) -> None:
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._lock = threading.Lock()

        # TK/UI state (only valid inside the UI thread)
        self._root: Optional[tk.Tk] = None
        self._canvas: Optional[tk.Canvas] = None

        # Waveform state (one value per bar)
        self._bars: List[float] = []          # current normalized heights [0, 1]
        self._targets: List[float] = []       # target heights [0, 1]
        self._bar_items: List[int] = []       # rectangle IDs for bar bodies
        self._highlight_items: List[int] = [] # rectangle IDs for bar highlights
        self._frame_counter: int = 0

        # Cached layout values (set in _init_waveform_bars).
        self._wave_center_y: int | None = None
        self._bar_width_px: float | None = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Show overlay and start animation in a background thread.

        Safe to call multiple times; subsequent calls while running are ignored.
        """
        with self._lock:
            if self._running:
                return
            self._running = True

        if self._thread is None or not self._thread.is_alive():
            self._thread = threading.Thread(target=self._run_loop, daemon=True)
            self._thread.start()

    def stop(self) -> None:
        """Request the overlay to hide and stop animating."""
        with self._lock:
            self._running = False
        # The Tk loop checks this flag on every frame and closes the window.

    # ------------------------------------------------------------------
    # Tkinter UI thread
    # ------------------------------------------------------------------

    def _run_loop(self) -> None:
        """Create the Tk window and run the animation loop."""
        try:
            self._root = tk.Tk()
        except Exception as exc:  # pragma: no cover - defensive logging only
            print(f"[Glide][Overlay] Failed to create Tk root: {exc}")
            with self._lock:
                self._running = False
            return

        self._root.title("Glide Overlay")
        self._root.overrideredirect(True)  # No window border/chrome
        self._root.attributes("-topmost", True)
        self._root.configure(bg=_WINDOW_BG)

        # On Windows, make the window background color transparent so only the
        # pill + animation are visible (no outer rectangular box).
        try:
            self._root.attributes("-transparentcolor", _WINDOW_BG)
        except tk.TclError:
            # Fallback: if not supported, we simply keep a solid background.
            pass

        # Compute centered position near bottom of primary display.
        self._root.update_idletasks()
        screen_w = self._root.winfo_screenwidth()
        screen_h = self._root.winfo_screenheight()
        width, height = _PILL_WIDTH, _PILL_HEIGHT
        x = (screen_w - width) // 2
        y = screen_h - height - _PILL_MARGIN_BOTTOM
        self._root.geometry(f"{width}x{height}+{x}+{y}")

        self._canvas = tk.Canvas(
            self._root,
            width=width,
            height=height,
            bg=_WINDOW_BG,
            highlightthickness=0,
            bd=0,
        )
        self._canvas.pack(fill="both", expand=True)

        self._draw_static_elements()
        self._init_waveform_bars()
        self._animate()

        try:
            self._root.mainloop()
        finally:
            # Tk window closed; ensure running flag is reset.
            with self._lock:
                self._running = False

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------

    def _draw_static_elements(self) -> None:
        """Draw pill container and left glowing circle/icon.

        This mirrors the layout from glide_overlay_exact.py:
        - Outer dark background
        - Inner pill with heavy rounding
        - Blue glowing circle on the left with a chat icon shape
        """
        assert self._canvas is not None

        cw = int(self._canvas["width"])  # type: ignore[index]
        ch = int(self._canvas["height"])  # type: ignore[index]
        r = _PILL_RADIUS

        # Pill rectangle fills almost the entire window; the remaining
        # background stays as the transparent key color.
        x0 = 4
        y0 = 4
        x1 = cw - 4
        y1 = ch - 4

        # Body of pill
        self._canvas.create_rectangle(
            x0 + r,
            y0,
            x1 - r,
            y1,
            fill=_PILL_BG,
            outline="",
        )
        self._canvas.create_rectangle(
            x0,
            y0 + r,
            x1,
            y1 - r,
            fill=_PILL_BG,
            outline="",
        )
        # Rounded corners
        self._canvas.create_oval(x0, y0, x0 + 2 * r, y0 + 2 * r, fill=_PILL_BG, outline=_PILL_BORDER)
        self._canvas.create_oval(x1 - 2 * r, y0, x1, y0 + 2 * r, fill=_PILL_BG, outline=_PILL_BORDER)
        self._canvas.create_oval(x0, y1 - 2 * r, x0 + 2 * r, y1, fill=_PILL_BG, outline=_PILL_BORDER)
        self._canvas.create_oval(x1 - 2 * r, y1 - 2 * r, x1, y1, fill=_PILL_BG, outline=_PILL_BORDER)

        pill_center_y = (y0 + y1) // 2

        # --- Left glowing circle (approximate multi-layer glow) ---
        circle_cx = x0 + 70
        circle_radius = 32

        # Outer glow ring (simple approximation; tkinter has no per-shape alpha)
        glow_radius = circle_radius + 14
        self._canvas.create_oval(
            circle_cx - glow_radius,
            pill_center_y - glow_radius,
            circle_cx + glow_radius,
            pill_center_y + glow_radius,
            fill=_GLOW_BLUE,
            outline="",
        )

        # Main blue circle
        self._canvas.create_oval(
            circle_cx - circle_radius,
            pill_center_y - circle_radius,
            circle_cx + circle_radius,
            pill_center_y + circle_radius,
            fill=_BRAND_BLUE,
            outline="",
        )

        # Chat icon inside circle (two rounded rectangles + highlight)
        icon_color = "#14141E"  # dark navy from exact overlay
        # Main bubble
        self._canvas.create_rectangle(
            circle_cx - 16,
            pill_center_y - 10,
            circle_cx + 6,
            pill_center_y + 2,
            fill=icon_color,
            outline="",
            width=0,
        )
        # Reply bubble
        self._canvas.create_rectangle(
            circle_cx + 8,
            pill_center_y + 3,
            circle_cx + 18,
            pill_center_y + 11,
            fill=icon_color,
            outline="",
            width=0,
        )
        # Highlight
        self._canvas.create_rectangle(
            circle_cx - 14,
            pill_center_y - 8,
            circle_cx - 6,
            pill_center_y - 5,
            fill=_ACCENT_BRIGHT,
            outline="",
            width=0,
        )

    def _init_waveform_bars(self) -> None:
        """Create waveform bar rectangles and initialize animation state.

        Layout is based on glide_overlay_exact.py: bars start a bit to the
        right of the circle and fill the remaining pill width.
        """
        assert self._canvas is not None

        cw = int(self._canvas["width"])  # type: ignore[index]
        ch = int(self._canvas["height"])  # type: ignore[index]
        center_y = ch // 2
        self._wave_center_y = center_y

        # Where the circle is placed (keep in sync with _draw_static_elements).
        circle_x = 4 + 56  # x0 + offset (slightly tighter for smaller pill)
        # Bring the waveform a bit closer to the logo while still avoiding
        # overlap with the circle and its glow.
        bar_start_x_offset = circle_x + 28

        available_width = cw - bar_start_x_offset - 16
        bar_width = available_width / _BAR_COUNT
        visual_width = bar_width * 0.65
        gap = (bar_width - visual_width) / 2

        self._bars = [0.0 for _ in range(_BAR_COUNT)]
        self._targets = [0.5 for _ in range(_BAR_COUNT)]
        self._bar_items = []
        self._highlight_items = []
        self._bar_width_px = visual_width

        for i in range(_BAR_COUNT):
            x = bar_start_x_offset + i * bar_width + gap
            # Body rectangle
            body = self._canvas.create_rectangle(
                x,
                center_y,
                x + visual_width,
                center_y,
                fill=_BRAND_BLUE,
                outline="",
            )
            # Highlight rectangle (top cap)
            highlight = self._canvas.create_rectangle(
                x,
                center_y,
                x + visual_width * 0.6,
                center_y,
                fill=_ACCENT_BRIGHT,
                outline="",
            )
            self._bar_items.append(body)
            self._highlight_items.append(highlight)

        self._frame_counter = 0

    # ------------------------------------------------------------------
    # Animation
    # ------------------------------------------------------------------

    def _animate(self) -> None:
        """Advance the waveform animation one frame and re-schedule.

        Logic is ported from GlideOverlayExactMatch.update_waveform and
        draw_waveform_bars, adapted for tkinter.
        """
        with self._lock:
            running = self._running

        if not running:
            # Stop requested: close window if it still exists.
            if self._root is not None:
                try:
                    self._root.destroy()
                except tk.TclError:
                    pass
            return

        assert self._canvas is not None
        assert self._wave_center_y is not None
        assert self._bar_width_px is not None

        self._frame_counter += 1

        # --- Update targets with a smooth synthetic waveform ---
        # We generate a traveling sine wave that flows from the logo side
        # outward. This is purely visual (not audio-reactive) but gives a
        # clean, professional motion.
        if self._frame_counter % _TARGET_UPDATE_FRAMES == 0:
            for i in range(_BAR_COUNT):
                distance = i / max(1, _BAR_COUNT - 1)
                phase = self._frame_counter * 0.2 - i * 0.6
                wave = 0.5 + 0.5 * math.sin(phase)
                envelope = 1.0 - 0.25 * distance
                noise = random.uniform(-0.08, 0.08)
                target = (wave * envelope) + noise
                self._targets[i] = max(0.10, min(1.0, target))

        # --- Ease current values toward targets ---
        for i in range(_BAR_COUNT):
            self._bars[i] += (self._targets[i] - self._bars[i]) * _EASING_FACTOR
            self._bars[i] = max(0.0, min(1.0, self._bars[i]))

        # --- Render bars ---
        cw = int(self._canvas["width"])  # type: ignore[index]
        available_width = cw - (4 + 56 + 28) - 16  # match _init_waveform_bars
        bar_width = available_width / _BAR_COUNT
        visual_width = self._bar_width_px
        gap = (bar_width - visual_width) / 2
        max_height_px = int(_PILL_HEIGHT * _BAR_MAX_HEIGHT)

        for i in range(_BAR_COUNT):
            body_id = self._bar_items[i]
            highlight_id = self._highlight_items[i]

            height_ratio = self._bars[i]
            bar_height = max(1.0, height_ratio * max_height_px)
            center_y = self._wave_center_y
            y_top = center_y - bar_height / 2
            y_bottom = center_y + bar_height / 2

            x = (4 + 56 + 28) + i * bar_width + gap

            # Body rectangle
            self._canvas.coords(body_id, x, y_top, x + visual_width, y_bottom)

            # Gradient approximation: brighten color with bar height.
            base_r, base_g, base_b = (100, 180, 255)
            intensity = 0.5 + 0.5 * height_ratio
            r = int(base_r * intensity)
            g = int(base_g * intensity)
            b = int(base_b * intensity)
            fill = f"#{r:02X}{g:02X}{b:02X}"
            self._canvas.itemconfig(body_id, fill=fill)

            # Highlight cap on top
            highlight_height = max(2.0, bar_height * 0.12)
            self._canvas.coords(
                highlight_id,
                x,
                y_top,
                x + visual_width * 0.6,
                y_top + highlight_height,
            )
            self._canvas.itemconfig(highlight_id, fill=_ACCENT_BRIGHT)

        # Schedule next frame. 45 FPS is a good balance between smooth
        # animation and CPU usage on typical Windows laptops.
        if self._root is not None:
            self._root.after(int(1000 / 45), self._animate)
