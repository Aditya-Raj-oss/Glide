# soundwave_widget.py
"""
Animated Soundwave Widget for Glaido
Displays an animated soundwave in the taskbar when recording
"""

import sys
import math
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QApplication
from PyQt5.QtCore import QTimer, Qt, QRect, QPoint
from PyQt5.QtGui import QPainter, QPen, QColor, QBrush
from PyQt5.QtCore import pyqtSignal

class SoundwaveWidget(QWidget):
    """
    Animated soundwave widget that appears when recording
    Shows natural wave motion like the reference image
    """
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.animation_active = False
        self.wave_offset = 0
        self.amplitude = []
        self.setup_animation()
        
    def init_ui(self):
        """Initialize the widget UI"""
        # Window properties
        self.setWindowTitle("Glaido Recording")
        self.setGeometry(100, 100, 400, 100)
        self.setStyleSheet("background-color: white;")
        
        # Set window to stay on top and minimal taskbar presence
        self.setWindowFlags(
            Qt.Window | 
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        
        # Transparent background
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        
        # Initialize wave amplitudes
        self.amplitude = [0.0] * 20  # 20 bars for the wave
        
    def setup_animation(self):
        """Setup the animation timer"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.setInterval(50)  # 50ms = ~20 FPS for smooth animation
        
    def start_recording(self):
        """Start the soundwave animation"""
        self.animation_active = True
        self.timer.start()
        self.show()
        
    def stop_recording(self):
        """Stop the soundwave animation"""
        self.animation_active = False
        self.timer.stop()
        self.hide()
        
    def update_animation(self):
        """Update animation frame"""
        if not self.animation_active:
            return
            
        # Update wave offset for horizontal movement
        self.wave_offset += 2
        if self.wave_offset > 360:
            self.wave_offset = 0
        
        # Generate smooth wave amplitudes using sine waves
        for i in range(len(self.amplitude)):
            # Create multiple sine waves for natural effect
            wave1 = math.sin((i * 0.3 + self.wave_offset * 0.02) * math.pi / 180) * 0.5
            wave2 = math.sin((i * 0.2 + self.wave_offset * 0.015) * math.pi / 180) * 0.3
            wave3 = math.sin((i * 0.1 + self.wave_offset * 0.01) * math.pi / 180) * 0.2
            
            # Combine waves and add randomness
            import random
            combined = (wave1 + wave2 + wave3) * 0.7
            combined += random.uniform(-0.1, 0.1)
            
            # Smoothly interpolate to new value
            self.amplitude[i] += (combined - self.amplitude[i]) * 0.15
            self.amplitude[i] = max(0, min(1, self.amplitude[i]))
        
        self.update()
        
    def paintEvent(self, event):
        """Paint the soundwave animation"""
        if not self.animation_active:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background
        painter.fillRect(self.rect(), QColor(240, 240, 245))
        
        # Widget dimensions
        width = self.width()
        height = self.height()
        center_y = height // 2
        
        # Draw soundwave bars
        bar_width = (width - 40) // len(self.amplitude)
        start_x = 20
        
        for i, amp in enumerate(self.amplitude):
            # Calculate bar properties
            x = start_x + i * bar_width
            bar_height = int(amp * (height - 30))
            
            # Draw bar with gradient effect
            color = QColor(52, 152, 219)  # Blue from reference image
            pen = QPen(color, 3)
            pen.setCapStyle(Qt.RoundCap)
            painter.setPen(pen)
            
            # Draw vertical bar
            painter.drawLine(
                int(x + bar_width // 2),
                center_y - bar_height // 2,
                int(x + bar_width // 2),
                center_y + bar_height // 2
            )
        
        # Draw center dots (like in reference image)
        dot_color = QColor(52, 152, 219)
        painter.fillRect(10, center_y - 2, 4, 4, dot_color)
        painter.fillRect(width - 14, center_y - 2, 4, 4, dot_color)
        
        painter.end()


class TinyAudioVisualizerWidget(QWidget):
    """
    Tiny version of soundwave - for taskbar/notification area
    More compact, shows minimal soundwave
    """
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.animation_active = False
        self.wave_offset = 0
        self.amplitude = []
        self.setup_animation()
        
    def init_ui(self):
        """Initialize tiny widget"""
        self.setWindowTitle("Glaido Recording")
        self.setGeometry(100, 700, 200, 50)  # Small size
        self.setStyleSheet("background-color: rgba(255, 255, 255, 240);")
        
        # Make window frameless, always on top, non-focusable and click-through
        # Qt.Tool keeps it as a small tool-style window that does not appear as a full app window.
        # Qt.WindowStaysOnTopHint keeps it above other windows.
        # Qt.WindowDoesNotAcceptFocus + WA_ShowWithoutActivating prevent it from stealing focus.
        # Qt.WindowTransparentForInput + WA_TransparentForMouseEvents make it click-through.
        flags = (
            Qt.Tool
            | Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.WindowDoesNotAcceptFocus
            | Qt.WindowTransparentForInput
        )
        self.setWindowFlags(flags)
        
        # Visual / interaction attributes
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        
        self.amplitude = [0.0] * 15  # 15 bars for tiny version
        
    def setup_animation(self):
        """Setup animation timer"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.setInterval(40)  # 40ms
        
    def start_recording(self):
        """Start animation"""
        self.animation_active = True
        self.timer.start()
        self.show()
        
    def stop_recording(self):
        """Stop animation"""
        self.animation_active = False
        self.timer.stop()
        self.hide()
        
    def update_animation(self):
        """Update animation"""
        if not self.animation_active:
            return
            
        self.wave_offset += 2
        if self.wave_offset > 360:
            self.wave_offset = 0
        
        # Generate wave amplitudes
        for i in range(len(self.amplitude)):
            wave = math.sin((i * 0.4 + self.wave_offset * 0.025) * math.pi / 180)
            import random
            combined = wave * 0.7 + random.uniform(-0.05, 0.05)
            self.amplitude[i] += (combined - self.amplitude[i]) * 0.2
            self.amplitude[i] = max(0, min(1, self.amplitude[i]))
        
        self.update()
        
    def paintEvent(self, event):
        """Paint tiny soundwave"""
        if not self.animation_active:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Semi-transparent background
        painter.fillRect(self.rect(), QColor(255, 255, 255, 240))
        
        width = self.width()
        height = self.height()
        center_y = height // 2
        
        # Draw compact bars
        bar_width = (width - 20) // len(self.amplitude)
        start_x = 10
        
        for i, amp in enumerate(self.amplitude):
            x = start_x + i * bar_width
            bar_height = int(amp * (height - 10))
            
            # Gradient color effect
            color = QColor(52, 152, 219)
            pen = QPen(color, 2)
            pen.setCapStyle(Qt.RoundCap)
            painter.setPen(pen)
            
            painter.drawLine(
                int(x + bar_width // 2),
                center_y - bar_height // 2,
                int(x + bar_width // 2),
                center_y + bar_height // 2
            )
        
        painter.end()


# Demo/Testing
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Create tiny widget (recommended for use)
    widget = TinyAudioVisualizerWidget()
    widget.start_recording()
    
    sys.exit(app.exec_())
