import pytest

from crystal_scout.pygame_app.display import (
    DEFAULT_WINDOW_SIZE,
    RESOLUTION_PRESETS,
    DisplaySettings,
    available_resolutions,
    fit_window_size,
)


def test_display_settings_default_to_windowed_default_size() -> None:
    # Arrange / Act
    settings = DisplaySettings()

    # Assert
    assert settings.window_size == DEFAULT_WINDOW_SIZE
    assert settings.fullscreen is False


def test_resolution_presets_define_expected_window_sizes() -> None:
    # Arrange
    expected = (
        (960, 540),
        (1024, 576),
        (1280, 720),
        (1600, 900),
        (1920, 1080),
        (1920, 1200),
        (2560, 1440),
    )

    # Act
    actual = RESOLUTION_PRESETS

    # Assert
    assert actual == expected


def test_display_settings_allow_custom_window_size() -> None:
    # Arrange / Act
    settings = DisplaySettings(window_size=(1400, 900))

    # Assert
    assert settings.window_size == (1400, 900)


@pytest.mark.parametrize(
    "window_size",
    [
        (0, 720),
        (1280, 0),
        (-1, 720),
        (1280, -1),
    ],
)
def test_display_settings_reject_non_positive_window_dimensions(
    window_size: tuple[int, int],
) -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="Window dimensions must be positive"):
        DisplaySettings(window_size=window_size)


@pytest.mark.parametrize("current", RESOLUTION_PRESETS)
def test_available_resolutions_keeps_all_presets_without_duplicates(
    current: tuple[int, int],
) -> None:
    # Arrange
    expected = RESOLUTION_PRESETS

    # Act
    actual = available_resolutions(current)

    # Assert
    assert actual == expected


def test_available_resolutions_keeps_saved_custom_size() -> None:
    # Arrange
    current = (1366, 768)

    # Act
    actual = available_resolutions(current)

    # Assert
    assert actual == (*RESOLUTION_PRESETS, current)


@pytest.mark.parametrize("requested", RESOLUTION_PRESETS)
def test_window_size_is_unchanged_when_it_fits(requested: tuple[int, int]) -> None:
    # Arrange
    desktop = (3840, 2160)

    # Act
    actual = fit_window_size(requested, desktop)

    # Assert
    assert actual == requested


@pytest.mark.parametrize(
    ("requested", "desktop", "expected"),
    [
        ((1280, 720), (1366, 768), (1223, 688)),
        ((1920, 1080), (1920, 1080), (1777, 1000)),
        ((1920, 1200), (1920, 1080), (1600, 1000)),
        ((2560, 1440), (1024, 768), (992, 558)),
    ],
)
def test_window_size_fits_desktop_and_preserves_aspect_ratio(
    requested: tuple[int, int], desktop: tuple[int, int], expected: tuple[int, int]
) -> None:
    # Arrange
    desktop_width, desktop_height = desktop

    # Act
    width, height = fit_window_size(requested, desktop)

    # Assert
    assert (width, height) == expected
    assert width <= desktop_width - 32
    assert height <= desktop_height - 80
    assert width / height == pytest.approx(requested[0] / requested[1], rel=0.002)
