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
        ((960, 540), 0.75, 60, (570, 105)),
        ((1024, 576), 0.8, 64, (608, 112)),
        ((1280, 720), 1.0, 80, (760, 140)),
        ((1600, 900), 1.25, 100, (950, 175)),
        ((1920, 1080), 1.5, 120, (1140, 210)),
        ((1920, 1200), 1.5, 120, (1140, 210)),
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


@pytest.mark.parametrize(
    ("screen_size", "expected"),
    [
        ((1280, 720), (20, 8, 342, 64)),
        ((1920, 1080), (30, 12, 513, 96)),
        ((803, 611), (13, 5, 215, 40)),
        ((2560, 1080), (350, 12, 513, 96)),
    ],
)
def test_hud_rect_anchors_to_top_without_changing_centered_controls(
    screen_size: tuple[int, int], expected: tuple[int, int, int, int]
) -> None:
    # Arrange
    layout = ScreenLayout(screen_size)
    reference_card = (20, 8, 342, 64)
    centered_before = layout.scale_ui_rect(reference_card)

    # Act
    hud_card = layout.scale_hud_rect(reference_card)
    centered_after = layout.scale_ui_rect(reference_card)

    # Assert
    assert hud_card == expected
    assert hud_card[0] == centered_before[0]
    assert hud_card[2:] == centered_before[2:]
    assert hud_card[1] + hud_card[3] <= layout.hud_rect[3]
    assert centered_after == centered_before


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611), (2560, 1080)])
def test_world_result_panel_never_intersects_hud(
    screen_size: tuple[int, int],
) -> None:
    # Arrange
    layout = ScreenLayout(screen_size)
    panel_left, panel_top, panel_width, panel_height = layout.result_panel_rect
    world_left, world_top, world_width, world_height = layout.world_rect

    # Act
    panel_right = panel_left + panel_width
    panel_bottom = panel_top + panel_height

    # Assert
    assert panel_top >= layout.hud_rect[3]
    assert world_left <= panel_left < panel_right <= world_left + world_width
    assert world_top <= panel_top < panel_bottom <= world_top + world_height
