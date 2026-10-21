import pytest

from crystal_scout.gameplay.config import CRYSTAL_SIZE
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.pygame_app.viewport import WorldViewport


def test_world_viewport_fills_reference_world_area() -> None:
    # Arrange / Act
    viewport = WorldViewport((0, 80, 1280, 640))

    # Assert
    assert viewport.scale == pytest.approx(1280 / 12)
    assert viewport.content_origin == pytest.approx((0.0, 80.0))
    assert viewport.content_rect == (0, 80, 1280, 640)


def test_world_viewport_projects_world_rect_to_reference_pixels() -> None:
    # Arrange
    viewport = WorldViewport((0, 80, 1280, 640))
    player_rect = Rect(0.8, 0.4, 0.8, 0.8)

    # Act
    projected = viewport.project_rect(player_rect)

    # Assert
    assert projected == (85, 123, 85, 85)


def test_world_viewport_fills_supported_full_hd_world_area_without_margins() -> None:
    # Arrange / Act
    viewport = WorldViewport((0, 120, 1920, 960))

    # Assert
    assert viewport.scale == pytest.approx(160.0)
    assert viewport.content_rect == viewport.screen_rect
    assert viewport.project_rect(Rect(0.8, 0.4, 0.8, 0.8)) == (128, 184, 128, 128)


def test_world_viewport_scales_rect_size_from_world_dimensions() -> None:
    # Arrange
    viewport = WorldViewport((0, 120, 1920, 960))
    wall_rect = Rect(2.75, 1.125, 0.5, 3.625)
    crystal_rect = Rect(1.0, 1.0, CRYSTAL_SIZE, CRYSTAL_SIZE)

    # Act
    projected_wall = viewport.project_rect(wall_rect)
    projected_crystal = viewport.project_rect(crystal_rect)

    # Assert
    assert projected_wall[2:] == (80, 580)
    assert projected_crystal[2:] == (44, 44)


def test_world_viewport_preserves_aspect_ratio_for_non_standard_area() -> None:
    # Arrange / Act
    viewport = WorldViewport((0, 50, 800, 550))

    # Assert
    assert viewport.scale == pytest.approx(800 / 12)
    assert viewport.content_rect == (0, 125, 800, 400)


def test_world_viewport_preserves_square_shape_at_fractional_scale() -> None:
    # Arrange
    viewport = WorldViewport((0, 50, 800, 550))
    square = Rect(0.8, 0.4, 0.8, 0.8)

    # Act
    _, _, width, height = viewport.project_rect(square)

    # Assert
    assert (width, height) == (53, 53)


def test_world_viewport_rejects_non_positive_dimensions() -> None:
    with pytest.raises(ValueError, match="Viewport dimensions must be positive"):
        WorldViewport((0, 80, 0, 640))


def test_content_rect_matches_projected_world_edges_at_fractional_scale() -> None:
    # Arrange
    viewport = WorldViewport((0, 55, 803, 555))

    # Act
    left, top = viewport.project_point((0.0, 0.0))
    right, bottom = viewport.project_point((12.0, 6.0))

    # Assert
    assert viewport.content_rect == (left, top, right - left, bottom - top)
