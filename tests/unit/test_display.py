import pytest

from crystal_scout.pygame_app.config import DEFAULT_WINDOW_SIZE
from crystal_scout.pygame_app.display import RESOLUTION_PRESETS, DisplaySettings


def test_display_settings_default_to_windowed_default_size() -> None:
    # Arrange / Act
    settings = DisplaySettings()

    # Assert
    assert settings.window_size == DEFAULT_WINDOW_SIZE
    assert settings.fullscreen is False


def test_resolution_presets_define_expected_window_sizes() -> None:
    # Arrange / Act / Assert
    assert RESOLUTION_PRESETS == (
        (960, 640),
        (1280, 720),
        (1600, 900),
        (1920, 1080),
    )


def test_display_settings_allow_custom_window_size() -> None:
    # Arrange / Act
    settings = DisplaySettings(window_size=(1400, 900))

    # Assert
    assert settings.window_size == (1400, 900)


@pytest.mark.parametrize(
    "window_size",
    [
        (0, 640),
        (960, 0),
        (-1, 640),
        (960, -1),
    ],
)
def test_display_settings_reject_non_positive_window_dimensions(
    window_size: tuple[int, int],
) -> None:
    with pytest.raises(ValueError, match="Window dimensions must be positive"):
        DisplaySettings(window_size=window_size)
