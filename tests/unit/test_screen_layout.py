import pytest

from crystal_scout.pygame_app.screen_layout import ScreenLayout


def test_reference_screen_layout_separates_hud_from_world() -> None:
    # Arrange / Act
    layout = ScreenLayout((1280, 720))

    # Assert
    assert layout.ui_scale == pytest.approx(1.0)
    assert layout.hud_rect == (0, 0, 1280, 80)
    assert layout.world_rect == (0, 80, 1280, 640)
    assert layout.result_panel_rect == (260, 330, 760, 140)


@pytest.mark.parametrize(
    ("screen_size", "expected_scale", "expected_hud_height", "expected_panel_size"),
    [
        ((1600, 900), 1.25, 100, (950, 175)),
        ((1920, 1080), 1.5, 120, (1140, 210)),
        ((2560, 1440), 2.0, 160, (1520, 280)),
    ],
)
def test_screen_layout_scales_ui_for_supported_resolutions(
    screen_size: tuple[int, int],
    expected_scale: float,
    expected_hud_height: int,
    expected_panel_size: tuple[int, int],
) -> None:
    # Arrange / Act
    layout = ScreenLayout(screen_size)
    screen_width, screen_height = screen_size

    # Assert
    assert layout.ui_scale == pytest.approx(expected_scale)
    assert layout.hud_rect == (0, 0, screen_width, expected_hud_height)
    assert layout.world_rect == (
        0,
        expected_hud_height,
        screen_width,
        screen_height - expected_hud_height,
    )
    assert layout.result_panel_rect[2:] == expected_panel_size


def test_screen_layout_uses_full_width_on_ultrawide_screen() -> None:
    # Arrange / Act
    layout = ScreenLayout((2560, 1080))

    # Assert
    assert layout.ui_scale == pytest.approx(1.5)
    assert layout.hud_rect == (0, 0, 2560, 120)
    assert layout.world_rect == (0, 120, 2560, 960)
    assert layout.result_panel_rect == (710, 495, 1140, 210)


def test_screen_layout_rejects_non_positive_screen_dimensions() -> None:
    with pytest.raises(ValueError, match="Screen dimensions must be positive"):
        ScreenLayout((0, 720))


@pytest.mark.parametrize(
    ("screen_size", "reference_rect", "expected"),
    [
        ((1280, 720), (440, 390, 400, 72), (440, 390, 400, 72)),
        ((1600, 900), (440, 390, 400, 72), (550, 488, 500, 90)),
        ((2560, 1080), (440, 390, 400, 72), (980, 585, 600, 108)),
    ],
)
def test_scale_ui_rect_centers_controls_without_stretching(
    screen_size: tuple[int, int],
    reference_rect: tuple[int, int, int, int],
    expected: tuple[int, int, int, int],
) -> None:
    # Arrange
    layout = ScreenLayout(screen_size)

    # Act
    actual = layout.scale_ui_rect(reference_rect)

    # Assert
    assert actual == expected
