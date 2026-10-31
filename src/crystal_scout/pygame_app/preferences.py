"""Validated, user-local settings; independent of Pygame and gameplay."""

import json
import logging
import math
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

from crystal_scout.pygame_app.display import DisplaySettings
from crystal_scout.pygame_app.localization import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class Preferences:
    display: DisplaySettings = field(default_factory=DisplaySettings)
    music_volume: float = 1.0
    sfx_volume: float = 1.0
    language: str = DEFAULT_LANGUAGE

    def __post_init__(self) -> None:
        if self.language not in SUPPORTED_LANGUAGES:
            raise ValueError("language must be one of the supported languages")
        for name, value in (("music_volume", self.music_volume), ("sfx_volume", self.sfx_volume)):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not 0 <= value <= 1
            ):
                raise ValueError(f"{name} must be between 0 and 1")


def default_preferences_path() -> Path:
    if sys.platform == "win32":
        directory = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    else:
        directory = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")

    return directory / "CrystalScout" / "settings.json"


class PreferencesStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path if path is not None else default_preferences_path()

    def load(self) -> Preferences:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return Preferences()
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            LOGGER.warning("Cannot read preferences %s: %s", self.path, error)
            return Preferences()

        try:
            if (
                not isinstance(data, dict)
                or not isinstance(data.get("version"), int)
                or isinstance(data["version"], bool)
                or data["version"] != 1
            ):
                raise ValueError("Unsupported settings format")
            width, height = data["resolution"]
            fullscreen = data["fullscreen"]
            music = data["music_volume"]
            sfx = data["sfx_volume"]
            language = data.get("language", DEFAULT_LANGUAGE)
            if (
                not all(isinstance(x, int) and not isinstance(x, bool) for x in (width, height))
                or not isinstance(fullscreen, bool)
                or not all(
                    isinstance(x, (int, float)) and not isinstance(x, bool) for x in (music, sfx)
                )
            ):
                raise ValueError("Invalid settings value types")

            return Preferences(
                display=DisplaySettings((width, height), fullscreen),
                music_volume=float(music),
                sfx_volume=float(sfx),
                language=language,
            )
        except (KeyError, TypeError, ValueError) as error:
            LOGGER.warning("Invalid preferences %s: %s", self.path, error)
            return Preferences()

    def save(self, preferences: Preferences) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": 1,
            "resolution": list(preferences.display.window_size),
            "fullscreen": preferences.display.fullscreen,
            "music_volume": preferences.music_volume,
            "sfx_volume": preferences.sfx_volume,
            "language": preferences.language,
        }

        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        temporary.replace(self.path)
