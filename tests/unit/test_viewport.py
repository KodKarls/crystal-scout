import pytest

from crystal_scout.gameplay.geometry import Rect
from crystal_scout.pygame_app.viewport import Viewport


def test_default_viewport_matches_reference_layout() -> None:
    # Arrange / Act
    viewport = Viewport((960, 640))

    # Assert
    assert viewport.scale == pytest.approx(1.0)
    assert viewport.world_scale == pytest.approx(80.0)
    assert viewport.hud_rect == (0, 0, 960, 80)
    assert viewport.world_rect == (0, 80, 960, 560)


def test_viewport_projects_world_rect_to_reference_pixels() -> None:
    # Arrange
    viewport = Viewport((960, 640))
    player_rect = Rect(0.8, 0.4, 0.8, 0.8)

    # Act
    projected = viewport.project_rect(player_rect)

    # Assert
    assert projected == (64, 112, 64, 64)


def test_widescreen_viewport_preserves_aspect_ratio_and_centers_content() -> None:
    # Arrange / Act
    viewport = Viewport((1280, 720))

    # Assert
    assert viewport.scale == pytest.approx(1.125)
    assert viewport.world_scale == pytest.approx(90.0)
    assert viewport.hud_rect == (100, 0, 1080, 90)
    assert viewport.world_rect == (100, 90, 1080, 630)
    assert viewport.project_rect(Rect(0.8, 0.4, 0.8, 0.8)) == (172, 126, 72, 72)


def test_narrower_viewport_letterboxes_complete_reference_layout() -> None:
    # Arrange / Act
    viewport = Viewport((800, 600))

    # Assert
    assert viewport.scale == pytest.approx(800 / 960)
    assert viewport.hud_rect == (0, 33, 800, 67)
    assert viewport.world_rect == (0, 100, 800, 467)


def test_viewport_rejects_non_positive_screen_dimensions() -> None:
    with pytest.raises(ValueError, match="Screen dimensions must be positive"):
        Viewport((0, 640))
