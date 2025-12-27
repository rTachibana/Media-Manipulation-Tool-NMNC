import json
import os
from typing import Dict, Any, List

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "target_url": "https://music.youtube.com",
    "wpm_threshold": 30,  # Action points per minute (approx)
    "timewindow_sec": 3.0, # Check interval
    "timeout_sec": 10.0,   # Seconds of inactivity before pause
    "visualizer": {
        "color1": "#00ff00",
        "color2": "#0000ff",
        "mode": "bars", # bars, line, circle
        "sensitivity": 1.0
    },
    "presets": [
        {
            "name": "Neon Night",
            "color1": "#ff00ff",
            "color2": "#00ffff",
            "mode": "bars"
        },
        {
            "name": "Fire Code",
            "color1": "#ff4400",
            "color2": "#ffff00",
            "mode": "line"
        }
    ],
    "filtering_enabled": False,
    "target_apps": ["Code", "Studio", "Cursor", "Antigravity", "Terminal", "PowerShell", "cmd"]
}

class ConfigManager:
    def __init__(self):
        self.config = DEFAULT_CONFIG.copy()
        self.load_config()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge with default to ensure all keys exist
                    self._deep_merge(self.config, loaded)
            except Exception as e:
                print(f"Error loading config: {e}")

    def save_config(self):
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        return self.config.get(key, default)

    def set(self, key: str, value: Any):
        self.config[key] = value
        self.save_config()

    def _deep_merge(self, base: Dict, update: Dict):
        for k, v in update.items():
            if k in base and isinstance(base[k], dict) and isinstance(v, dict):
                self._deep_merge(base[k], v)
            else:
                base[k] = v

    # Helper methods for nested keys
    def get_visualizer_settings(self) -> Dict:
        return self.config.get("visualizer", {})

    def set_visualizer_setting(self, key: str, value: Any):
        if "visualizer" not in self.config:
            self.config["visualizer"] = {}
        self.config["visualizer"][key] = value
        self.save_config()

config_manager = ConfigManager()
