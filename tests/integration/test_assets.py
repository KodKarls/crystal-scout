import pygame
import pytest

from crystal_scout.pygame_app.assets import Assets


def test_image_returns_cached_original() -> None:
    # Arrange
    pygame.init()

    # Act
    assets = Assets()

    # Assert
    assert assets.image("player_idle_0") is assets.image("player_idle_0")
    assert assets.image("player_idle_0").get_size() == (96, 96)


def test_scaled_caches_surfaces_by_name_and_size() -> None:
    # Arrange
    pygame.init()
    assets = Assets()

    # Act
    scaled = assets.scaled("drone_horizontal_0", (40, 40))

    # Assert
    assert scaled is assets.scaled("drone_horizontal_0", (40, 40))
    assert scaled is not assets.scaled("drone_horizontal_0", (60, 60))
    assert scaled is not assets.scaled("drone_horizontal_1", (40, 40))


def test_crystal_has_transparency() -> None:
    # Arrange
    pygame.init()

    # Act
    image = Assets().image("crystal_0")

    # Assert
    assert image.get_at((0, 0)).a == 0
    assert image.get_at((48, 48)).a > 0


def test_animation_frame_wraps_after_full_cycle() -> None:
    # Arrange / Act / Assert
    assert Assets.animation_frame(0.0, 6, 8.0) == 0
    assert Assets.animation_frame(0.25, 6, 8.0) == 2
    assert Assets.animation_frame(0.75, 6, 8.0) == 0


def test_animation_frame_rejects_non_positive_frame_count() -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="positive"):
        Assets.animation_frame(0.0, 0, 8.0)


def test_scaled_rejects_empty_size() -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="positive"):
        Assets().scaled("crystal_0", (0, 40))
