import tkinter as tk
import customtkinter as ctk
import math
from core.audio import audio_analyzer
from core.config import config_manager

class VisualizerWidget(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.canvas = tk.Canvas(self, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.bars = []
        self.num_bars = 64
        self.width = 800
        self.height = 300
        
        self.bind("<Configure>", self._on_resize)
        
        self._animate()

    def _on_resize(self, event):
        self.width = event.width
        self.height = event.height
        self.canvas.configure(width=self.width, height=self.height)

    def _hex_to_rgb(self, hex_col):
        hex_col = hex_col.lstrip('#')
        return tuple(int(hex_col[i:i+2], 16) for i in (0, 2, 4))

    def _rgb_to_hex(self, rgb):
        return '#%02x%02x%02x' % rgb

    def _interpolate_color(self, color1, color2, t):
        c1 = self._hex_to_rgb(color1)
        c2 = self._hex_to_rgb(color2)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        return self._rgb_to_hex((r, g, b))

    def _animate(self):
        if not self.winfo_exists():
            return

        settings = config_manager.get_visualizer_settings()
        mode = settings.get("mode", "bars")
        color1 = settings.get("color1", "#00ff00")
        color2 = settings.get("color2", "#0000ff")
        
        spectrum = audio_analyzer.get_spectrum()
        # spectrum is array of 0.0-1.0, len=64
        
        self.canvas.delete("all")
        
        if mode == "bars":
            bar_width = self.width / len(spectrum)
            for i, val in enumerate(spectrum):
                x0 = i * bar_width
                x1 = x0 + bar_width * 0.8
                
                bar_height = val * self.height
                y0 = self.height - bar_height
                y1 = self.height
                
                # Gradient based on height or index? Let's do index for now
                t = i / len(spectrum)
                col = self._interpolate_color(color1, color2, t)
                
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=col, outline="")
                
        elif mode == "line":
            points = []
            bar_width = self.width / len(spectrum)
            for i, val in enumerate(spectrum):
                x = i * bar_width + bar_width/2
                y = self.height - (val * self.height)
                points.extend([x, y])
            
            if len(points) >= 4:
                self.canvas.create_line(points, fill=color1, width=2, smooth=True)

        elif mode == "circle":
            # Simple circle visualizer
            cx, cy = self.width / 2, self.height / 2
            max_radius = min(self.width, self.height) / 2
            base_radius = max_radius * 0.3
            
            points = []
            angle_step = 2 * math.pi / len(spectrum)
            
            # Draw mirrored to close the loop nicely
            # Actually just mapping 0-64 to 0-2pi
            for i, val in enumerate(spectrum):
                angle = i * angle_step - math.pi/2
                r = base_radius + (val * (max_radius - base_radius))
                x = cx + math.cos(angle) * r
                y = cy + math.sin(angle) * r
                points.extend([x, y])
            
            # Close loop
            points.extend(points[0:2])
            
            if len(points) >= 4:
                self.canvas.create_polygon(points, fill=color1, outline=color2, width=2, smooth=True)

        self.after(33, self._animate) # ~30 FPS
