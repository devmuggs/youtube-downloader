import yaml
from typing import Any


class Settings:
    """Class to manage application settings."""

    def __init__(self, config_file: str = "settings.yml"):
        self.config_file = config_file
        self.settings = {
            "logs": {
                "output_dir": "logs",
                "level": "info",
            },
            "downloads": {
                "output_dir": "downloads",
                "default_format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "max_concurrent_downloads": 3,
            },
        }
        self.load_settings()

    def load_settings(self) -> None:
        """Load settings from the YAML configuration file."""
        try:
            with open(self.config_file, "r") as file:
                self.settings = yaml.safe_load(file) or {}
        except FileNotFoundError:
            self.settings = {}

    def save_settings(self) -> None:
        """Save settings to the YAML configuration file."""
        with open(self.config_file, "w") as file:
            yaml.safe_dump(self.settings, file)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value by key."""
        keys = key.split(".")
        d = self.settings
        for k in keys:
            if isinstance(d, dict) and k in d:
                d = d[k]
            else:
                return default
        return d

    def set(self, key: str, value: Any) -> None:
        """Set a setting value by key."""

        # key = downloads.output_dir -> {'downloads': {'output_dir': value}}
        # apply the value to nested dictionary without removing other keys

        keys = key.split(".")
        d = self.settings
        for k in keys[:-1]:
            d = d.setdefault(k, {})
        d[keys[-1]] = value

        self.save_settings()


settings = Settings()
