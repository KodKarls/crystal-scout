import json
import math
from pathlib import Path
from typing import cast

import pytest

from crystal_scout.pygame_app.display import DisplaySettings, available_resolutions
from crystal_scout.pygame_app.localization import DEFAULT_LANGUAGE
from crystal_scout.pygame_app.preferences import Preferences, PreferencesStore


def test_preferences_round_trip(tmp_path: Path) -> None:
    # Arrange
    store = PreferencesStore(tmp_path / "nested" / "settings.json")
    original = Preferences(DisplaySettings((1600, 900), True), 0.25, 0.8)

    # Act
    store.save(original)
    loaded = store.load()
    saved_data = json.loads(store.path.read_text(encoding="utf-8"))

    # Assert
    assert loaded == original
    assert saved_data["version"] == 1


@pytest.mark.parametrize(
    "contents",
    [
        "not json",
        "{}",
        '{"version": 99}',
        '{"version": 1, "resolution": [-1, 720], "fullscreen": false, '
        '"music_volume": 1, "sfx_volume": 1}',
        '{"version": 1, "resolution": [1280, 720], "fullscreen": "yes", '
        '"music_volume": 1, "sfx_volume": 1}',
        '{"version": 1, "resolution": [1280, 720], "fullscreen": false, '
        '"music_volume": 2, "sfx_volume": 1}',
    ],
)
def test_invalid_file_uses_safe_defaults(tmp_path: Path, contents: str) -> None:
    # Arrange
    path = tmp_path / "settings.json"
    path.write_text(contents, encoding="utf-8")
    store = PreferencesStore(path)

    # Act
    loaded = store.load()

    # Assert
    assert loaded == Preferences()


def test_missing_file_uses_defaults(tmp_path: Path) -> None:
    # Arrange
    store = PreferencesStore(tmp_path / "missing.json")

    # Act
    loaded = store.load()

    # Assert
    assert loaded == Preferences()


@pytest.mark.parametrize("value", [-0.01, 1.01, math.nan, math.inf])
def test_out_of_range_volume_is_rejected(value: float) -> None:
    # Arrange
    invalid_volume = value

    # Act
    with pytest.raises(ValueError) as error:
        Preferences(music_volume=invalid_volume)

    # Assert
    assert "music_volume" in str(error.value)


def test_resolution_options_are_filtered_and_keep_current() -> None:
    # Arrange
    desktop_sizes = ((1920, 1080),)
    current_resolution = (1366, 768)

    # Act
    filtered = available_resolutions(desktop_sizes, current_resolution)
    unfiltered = available_resolutions((), (1280, 720))

    # Assert
    assert filtered == ((1280, 720), (1600, 900), (1920, 1080), (1366, 768))
    assert unfiltered[-1] == (2560, 1440)


def test_language_is_persisted(tmp_path: Path) -> None:
    # Arrange
    store = PreferencesStore(tmp_path / "settings.json")
    preferences = Preferences(language="en")

    # Act
    store.save(preferences)
    loaded = store.load()

    # Assert
    assert loaded.language == "en"


def test_legacy_preferences_use_default_language(tmp_path: Path) -> None:
    # Arrange
    path = tmp_path / "settings.json"
    store = PreferencesStore(path)
    store.save(Preferences(language="en"))
    old_payload = json.loads(path.read_text(encoding="utf-8"))
    del old_payload["language"]
    path.write_text(json.dumps(old_payload), encoding="utf-8")

    # Act
    loaded = store.load()

    # Assert
    assert loaded.language == DEFAULT_LANGUAGE


@pytest.mark.parametrize("language", ["de", "", "EN", None])
def test_unsupported_language_is_rejected(language: str | None) -> None:
    # Arrange
    unsupported_language = language

    # Act
    with pytest.raises(ValueError) as error:
        # Intentionally pass invalid runtime data, including None, to test validation.
        Preferences(language=cast(str, unsupported_language))

    # Assert
    assert "language must be one of the supported languages" in str(error.value)
