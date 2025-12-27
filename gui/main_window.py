import customtkinter as ctk
import time
from gui.visualizer import VisualizerWidget
from gui.settings_window import SettingsWindow
from core.config import config_manager
from core.browser import browser_manager
from core.monitor import monitor
from core.audio import audio_analyzer

from core.window import get_active_window_title

class MainWindow(ctk.CTk):
    # ... (init remains same)

    def check_activity_loop(self):
        if not self.monitoring:
            return

        # Core Logic
        keys = monitor.get_and_reset_count()
        
        # --- Window Filtering ---
        if config_manager.get("filtering_enabled", False):
            active_title = get_active_window_title()
            target_apps = config_manager.get("target_apps", [])
            
            # Check if ANY keyword is in the title (case insensitive)
            is_allowed = False
            for app in target_apps:
                if app.lower() in active_title.lower():
                    is_allowed = True
                    break
            
            if not is_allowed and keys > 0:
                # User is typing in a non-allowed window
                # Ignore this activity
                print(f"Ignored activity in: {active_title}")
                keys = 0
                # Could optionally show status "Wrong App"
                self.status_label.configure(text=f"IGNORING: {active_title[:20]}...", text_color="gray")

        # Simplified "Code Spirit" Logic:
        if keys > 0:
            self.last_input_time = time.time()
            if not self.is_active:
                # Resume music!
                self.is_active = True
                self.status_label.configure(text="STATUS: CODING! (Music ON)", text_color="#00ff00")
                browser_manager.play()

        # Check timeout
        timeout = config_manager.get("timeout_sec", 10.0)
        if self.is_active and (time.time() - self.last_input_time > timeout):
            # Stop music!
            self.is_active = False
            self.status_label.configure(text="STATUS: SLACKING... (Music OFF)", text_color="#ff0000")
            browser_manager.pause()

        self.after(500, self.check_activity_loop)

    def on_closing(self):
        monitor.stop()
        audio_analyzer.stop()
        browser_manager.close()
        self.destroy()

if __name__ == "__main__":
    app = MainWindow()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
