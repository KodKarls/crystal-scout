import pytest

from crystal_scout.gameplay.config import CRYSTAL_SIZE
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


def test_viewport_scales_rect_size_from_world_dimensions() -> None:
    # Arrange
    viewport = Viewport((1280, 720))
    wall_rect = Rect(2.75, 1.125, 0.5, 3.625)
    crystal_rect = Rect(1.0, 1.0, CRYSTAL_SIZE, CRYSTAL_SIZE)

    # Act
    projected_wall = viewport.project_rect(wall_rect)
    projected_crystal = viewport.project_rect(crystal_rect)

    # Assert
    assert projected_wall[2:] == (45, 326)
    assert projected_crystal[2:] == (25, 25)


def test_viewport_preserves_square_shape_at_fractional_scale() -> None:
    # Arrange
    viewport = Viewport((800, 600))
    square = Rect(0.8, 0.4, 0.8, 0.8)

    # Act
    _, _, width, height = viewport.project_rect(square)

    # Assert
    assert (width, height) == (53, 53)


def test_viewport_rejects_non_positive_screen_dimensions() -> None:
    with pytest.raises(ValueError, match="Screen dimensions must be positive"):
        Viewport((0, 640))
