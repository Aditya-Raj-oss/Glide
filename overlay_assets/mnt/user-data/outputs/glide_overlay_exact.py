"""
GLIDE Overlay - Exact Match Version
Matches your Gemini AI reference images perfectly
"""

import pygame
import math
import random
from typing import List, Tuple

class GlideOverlayExactMatch:
    """
    Exact match to your design references
    - Large horizontal pill (16:9 aspect ratio)
    - Blue glowing circle on left
    - Animated waveform bars on right
    """
    
    def __init__(self, width: int = 1200, height: int = 200):
        """
        Initialize overlay with your exact design
        
        Args:
            width: Window width (default 1200px for HD quality)
            height: Window height (default 200px)
        """
        pygame.init()
        
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Glide - Professional Overlay")
        
        # Color scheme - matching your images exactly
        self.bg_outer = (40, 40, 45)           # Outer background
        self.bg_dark = (20, 20, 25)            # Dark pill background
        self.circle_color = (100, 180, 255)    # Blue circle (exact)
        self.glow_color = (70, 150, 220)       # Glow color (exact)
        self.bar_color = (100, 180, 255)       # Bar color (exact match to circle)
        self.accent_bright = (150, 200, 255)   # Bright accent
        self.icon_color = (20, 20, 30)         # Chat icon color
        
        # Animation parameters
        self.bars: List[float] = [0.0] * 24    # 24 bars (like your images)
        self.target_bars: List[float] = [0.0] * 24
        self.easing_factor = 0.14              # Smooth easing
        self.time = 0
        self.clock = pygame.time.Clock()
        self.fps = 60                          # Smooth 60 FPS
        
        # Layout parameters (optimized for your design)
        self.pill_padding = 15                 # Padding from edges
        self.pill_radius = 50                  # Large rounded corners
        self.circle_radius = 45                # Circle size
        self.circle_x_offset = 80              # Circle position from left
        self.bar_start_x_offset = 160          # Where bars start
        self.bar_spacing_ratio = 0.65          # Bar width ratio
    
    def draw_rounded_rect(self, surface: pygame.Surface, rect: pygame.Rect,
                         radius: int, color: Tuple[int, int, int]):
        """Draw perfectly rounded rectangle"""
        x, y, w, h = rect
        corners = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(corners, color, (0, 0, w, h), border_radius=radius)
        surface.blit(corners, (x, y))
    
    def draw_glow_effect(self, surface: pygame.Surface, x: int, y: int,
                        radius: int, color: tuple, intensity: float = 1.0):
        """Draw professional multi-layer glow effect"""
        glow_surface = pygame.Surface((radius * 6, radius * 6), pygame.SRCALPHA)
        glow_center = radius * 3
        
        # Multiple glow layers for depth
        max_radius = int(radius * 2.5)
        for layer in range(max_radius, 0, -2):
            progress = layer / max_radius
            alpha = int(60 * (1 - progress * progress) * intensity)
            pygame.draw.circle(glow_surface, (*color, alpha),
                             (glow_center, glow_center), layer)
        
        surface.blit(glow_surface, (x - glow_center, y - glow_center))
    
    def draw_circle_with_glow(self, surface: pygame.Surface):
        """Draw glowing circle with chat icon"""
        center_y = self.height // 2
        
        # Pulsing glow intensity
        glow_intensity = 1.0 + 0.25 * math.sin(self.time * 0.04)
        
        # Draw glow layers
        self.draw_glow_effect(surface, self.circle_x_offset, center_y,
                             self.circle_radius + 5, self.glow_color, glow_intensity)
        
        # Draw main circle
        pygame.draw.circle(surface, self.circle_color,
                          (self.circle_x_offset, center_y), self.circle_radius)
        
        # Draw chat bubble icon inside circle
        self._draw_chat_icon(surface, self.circle_x_offset, center_y)
    
    def _draw_chat_icon(self, surface: pygame.Surface, cx: int, cy: int):
        """Draw chat bubble icon inside circle"""
        # Main message bubble
        pygame.draw.rect(surface, self.icon_color,
                        (cx - 16, cy - 10, 22, 12), border_radius=2)
        
        # Reply bubble
        pygame.draw.rect(surface, self.icon_color,
                        (cx + 8, cy + 3, 10, 8), border_radius=2)
        
        # Highlight for 3D effect
        pygame.draw.rect(surface, (150, 200, 255),
                        (cx - 14, cy - 8, 8, 3), border_radius=1)
    
    def update_waveform(self):
        """Update waveform animation with smooth, natural motion"""
        # Generate new targets periodically with smooth curves
        if self.time % 6 == 0:
            for i in range(len(self.target_bars)):
                # Create smooth waveform pattern
                position_factor = i / len(self.target_bars)
                
                # Combination of sine wave + randomness
                wave = 0.5 + 0.35 * math.sin(position_factor * math.pi)
                randomness = random.uniform(-0.3, 0.3)
                
                self.target_bars[i] = max(0.1, min(1.0, wave + randomness * 0.2))
        
        # Smooth easing for natural motion
        for i in range(len(self.bars)):
            self.bars[i] += (self.target_bars[i] - self.bars[i]) * self.easing_factor
            self.bars[i] = max(0.0, min(1.0, self.bars[i]))
    
    def draw_waveform_bars(self, surface: pygame.Surface):
        """Draw animated waveform bars matching your images"""
        num_bars = len(self.bars)
        center_y = self.height // 2
        
        # Calculate spacing
        available_width = self.width - self.bar_start_x_offset - self.pill_padding - 10
        bar_width = available_width / num_bars
        bar_visual_width = bar_width * self.bar_spacing_ratio
        bar_gap = (bar_width - bar_visual_width) / 2
        
        max_height = self.height * 0.65
        
        # Draw each bar
        for i, height_ratio in enumerate(self.bars):
            x = self.bar_start_x_offset + i * bar_width + bar_gap
            bar_height = height_ratio * max_height
            y_top = center_y - bar_height / 2
            
            if bar_height < 1:
                continue
            
            # Draw bar with gradient effect
            self._draw_gradient_bar(surface, x, y_top, bar_visual_width, bar_height)
    
    def _draw_gradient_bar(self, surface: pygame.Surface, x: float, y: float,
                          width: float, height: float):
        """Draw a single bar with professional gradient"""
        if height < 1:
            return
        
        # Gradient effect (darker bottom to lighter top)
        num_steps = max(3, int(height / 3))
        for step in range(num_steps):
            step_y = y + (step * height / num_steps)
            step_height = height / num_steps
            
            # Gradient: bright blue at bottom, lighter at top
            intensity = 0.5 + (step / num_steps) * 0.5
            bar_color = tuple(int(c * intensity) for c in self.bar_color)
            
            pygame.draw.rect(surface, bar_color,
                           (x, step_y, width, step_height), border_radius=1)
        
        # Bright highlight on top
        highlight_height = max(1, height * 0.12)
        pygame.draw.rect(surface, self.accent_bright,
                       (x, y, width * 0.6, highlight_height), border_radius=1)
    
    def draw(self):
        """Render frame - main draw function"""
        # Clear outer background
        self.screen.fill(self.bg_outer)
        
        # Draw main pill container
        pill_rect = pygame.Rect(
            self.pill_padding,
            self.pill_padding,
            self.width - self.pill_padding * 2,
            self.height - self.pill_padding * 2
        )
        self.draw_rounded_rect(self.screen, pill_rect, self.pill_radius, self.bg_dark)
        
        # Draw components
        self.draw_circle_with_glow(self.screen)
        self.draw_waveform_bars(self.screen)
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """Main animation loop"""
        running = True
        
        print("╔════════════════════════════════════════════════╗")
        print("║        GLIDE Overlay - Exact Match Edition     ║")
        print("╚════════════════════════════════════════════════╝\n")
        print("Controls:")
        print("  • ESC   - Exit")
        print("  • SPACE - Save screenshot\n")
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        # Save screenshot
                        filename = f'glide_screenshot_{self.time}.png'
                        pygame.image.save(self.screen, filename)
                        print(f"✓ Saved: {filename}")
            
            # Update
            self.update_waveform()
            self.time += 1
            
            # Draw
            self.draw()
            
            # Frame rate
            self.clock.tick(self.fps)
        
        pygame.quit()
        print("\n✓ Animation stopped. Thank you!")


# Quick presets for different sizes
class SizePresets:
    """Different size presets matching various use cases"""
    
    @staticmethod
    def large():
        """Large HD quality (1200x200) - RECOMMENDED"""
        return GlideOverlayExactMatch(width=1200, height=200)
    
    @staticmethod
    def ultra():
        """Ultra HD quality (1600x250)"""
        return GlideOverlayExactMatch(width=1600, height=250)
    
    @staticmethod
    def medium():
        """Medium quality (900x150)"""
        return GlideOverlayExactMatch(width=900, height=150)
    
    @staticmethod
    def small():
        """Small quality (600x100)"""
        return GlideOverlayExactMatch(width=600, height=100)


if __name__ == "__main__":
    import sys
    
    # Select size preset
    if len(sys.argv) > 1:
        size = sys.argv[1].lower()
        if size == 'ultra':
            overlay = SizePresets.ultra()
        elif size == 'medium':
            overlay = SizePresets.medium()
        elif size == 'small':
            overlay = SizePresets.small()
        else:
            overlay = SizePresets.large()
    else:
        # Default: Large HD quality
        overlay = SizePresets.large()
    
    overlay.run()
    
    # Usage:
    # python glide_overlay_exact.py           # Large (1200x200) - default
    # python glide_overlay_exact.py ultra     # Ultra HD (1600x250)
    # python glide_overlay_exact.py medium    # Medium (900x150)
    # python glide_overlay_exact.py small     # Small (600x100)
