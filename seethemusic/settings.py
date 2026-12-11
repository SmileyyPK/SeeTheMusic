"""User settings saved as JSON (currently just the interface language).

macOS: ~/Library/Application Support/SeeTheMusic/settings.json
Windows: %APPDATA%\\SeeTheMusic\\settings.json
Other: $XDG_CONFIG_HOME/seethemusic/settings.json
The folder can be overridden with the SEETHEMUSIC_CONFIG_DIR environment variable (used by tests).
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional

from . import i18n

CONFIG_ENV = "SEETHEMUSIC_CONFIG_DIR"


def config_dir() -> Path:
    override = os.environ.get(CONFIG_ENV)
    if override:
        return Path(override)
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "SeeTheMusic"
    if sys.platform.startswith("win"):
        return Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming") / "SeeTheMusic"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "seethemusic"


def settings_path() -> Path:
    return config_dir() / "settings.json"


@dataclass
class Settings:
    language: str = i18n.DEFAULT_LANGUAGE

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Settings":
        """Saved settings; a missing or broken file (or a missing key) gives the defaults (English)."""
        path = path or settings_path()
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        language = data.get("language")
        return cls(language=language if language in i18n.LANGUAGES else i18n.DEFAULT_LANGUAGE)

    def save(self, path: Optional[Path] = None) -> None:
        path = Path(path or settings_path())
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        except OSError:
            pass  # an unwritable settings folder must not break the app
