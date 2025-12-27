import customtkinter as ctk
from core.config import config_manager

class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.title("Settings - No Music, No Code")
        self.geometry("400x500")
        self.resizable(False, False)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- General Settings ---
        ctk.CTkLabel(self, text="General Settings", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        ctk.CTkLabel(self, text="Target URL:").grid(row=1, column=0, sticky="e", padx=10)
        self.url_entry = ctk.CTkEntry(self, width=200)
        self.url_entry.grid(row=1, column=1, sticky="w", padx=10)
        self.url_entry.insert(0, config_manager.get("target_url"))

        ctk.CTkLabel(self, text="Activity Threshold (Keys/Window):").grid(row=2, column=0, sticky="e", padx=10)
        self.threshold_entry = ctk.CTkEntry(self, width=60)
        self.threshold_entry.grid(row=2, column=1, sticky="w", padx=10)
        self.threshold_entry.insert(0, str(config_manager.get("wpm_threshold")))

        ctk.CTkLabel(self, text="Timeout (Seconds):").grid(row=3, column=0, sticky="e", padx=10)
        self.timeout_entry = ctk.CTkEntry(self, width=60)
        self.timeout_entry.grid(row=3, column=1, sticky="w", padx=10)
        self.timeout_entry.insert(0, str(config_manager.get("timeout_sec")))

        # --- Visualizer Settings ---
        ctk.CTkLabel(self, text="Visualizer Settings", font=("Arial", 16, "bold")).grid(row=4, column=0, columnspan=2, pady=10)

        vis_conf = config_manager.get_visualizer_settings()

        ctk.CTkLabel(self, text="Mode:").grid(row=5, column=0, sticky="e", padx=10)
        self.mode_var = ctk.StringVar(value=vis_conf.get("mode", "bars"))
        self.mode_menu = ctk.CTkOptionMenu(self, variable=self.mode_var, values=["bars", "line", "circle"])
        self.mode_menu.grid(row=5, column=1, sticky="w", padx=10)

        ctk.CTkLabel(self, text="Color 1 (Hex):").grid(row=6, column=0, sticky="e", padx=10)
        self.color1_entry = ctk.CTkEntry(self, width=100)
        self.color1_entry.grid(row=6, column=1, sticky="w", padx=10)
        self.color1_entry.insert(0, vis_conf.get("color1", "#00ff00"))

        ctk.CTkLabel(self, text="Color 2 (Hex):").grid(row=7, column=0, sticky="e", padx=10)
        self.color2_entry = ctk.CTkEntry(self, width=100)
        self.color2_entry.grid(row=7, column=1, sticky="w", padx=10)
        self.color2_entry.insert(0, vis_conf.get("color2", "#0000ff"))

        # --- Presets ---
        ctk.CTkLabel(self, text="Presets", font=("Arial", 16, "bold")).grid(row=8, column=0, columnspan=2, pady=10)
        
        self.preset_menu = ctk.CTkOptionMenu(self, values=self._get_preset_names(), command=self._load_preset)
        self.preset_menu.grid(row=9, column=0, columnspan=2, pady=5)
        self.preset_menu.set("Load Preset...")

        # --- App Filtering ---
        ctk.CTkLabel(self, text="App Monitoring", font=("Arial", 16, "bold")).grid(row=10, column=0, columnspan=2, pady=10)
        
        self.filter_var = ctk.BooleanVar(value=config_manager.get("filtering_enabled", False))
        self.filter_chk = ctk.CTkCheckBox(self, text="Enable App Filtering", variable=self.filter_var)
        self.filter_chk.grid(row=11, column=0, columnspan=2, pady=5)

        ctk.CTkLabel(self, text="Allowed Keywords (comma sep):").grid(row=12, column=0, columnspan=2, pady=2)
        self.apps_entry = ctk.CTkEntry(self, width=300)
        self.apps_entry.grid(row=13, column=0, columnspan=2, pady=5, padx=20)
        
        current_apps = config_manager.get("target_apps", [])
        self.apps_entry.insert(0, ", ".join(current_apps))

        # --- Save ---
        ctk.CTkButton(self, text="Save & Close", command=self._save).grid(row=14, column=0, columnspan=2, pady=20)

    def _get_preset_names(self):
        presets = config_manager.get("presets", [])
        return [p["name"] for p in presets]

    def _load_preset(self, name):
        presets = config_manager.get("presets", [])
        for p in presets:
            if p["name"] == name:
                self.color1_entry.delete(0, "end")
                self.color1_entry.insert(0, p.get("color1", "#ffffff"))
                self.color2_entry.delete(0, "end")
                self.color2_entry.insert(0, p.get("color2", "#ffffff"))
                self.mode_var.set(p.get("mode", "bars"))
                break

    def _save(self):
        config_manager.set("target_url", self.url_entry.get())
        try:
            config_manager.set("wpm_threshold", int(self.threshold_entry.get()))
            config_manager.set("timeout_sec", float(self.timeout_entry.get()))
        except ValueError:
            pass # Ignore invalid numbers for now
            
        config_manager.set_visualizer_setting("mode", self.mode_var.get())
        config_manager.set_visualizer_setting("color1", self.color1_entry.get())
        config_manager.set_visualizer_setting("color2", self.color2_entry.get())
        
        config_manager.set("filtering_enabled", self.filter_var.get())
        raw_apps = self.apps_entry.get().split(",")
        cleaned_apps = [app.strip() for app in raw_apps if app.strip()]
        config_manager.set("target_apps", cleaned_apps)

        # Trigger explicit save
        config_manager.save_config()
        self.destroy()
