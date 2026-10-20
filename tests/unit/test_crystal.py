import pytest

from crystal_scout.gameplay.config import CRYSTAL_SIZE
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.geometry import Circle, Vec2


def test_crystal_initializes_centered_at_world_position() -> None:
    # Arrange
    position = (1.625, 5.5)

    # Act
    crystal = Crystal(position)

    # Assert
    assert crystal.rect.center == pytest.approx(position)
    assert crystal.rect.size == pytest.approx((CRYSTAL_SIZE, CRYSTAL_SIZE))


def test_crystal_detects_circle_overlapping_rectangle() -> None:
    # Arrange
    crystal = Crystal((2.0, 2.0))
    hitbox = Circle(Vec2(2.0, 2.0), 0.1)

    # Act
    collides = crystal.collides_with(hitbox)

    # Assert
    assert collides is True


def test_crystal_does_not_collect_when_hitbox_is_distant() -> None:
    # Arrange
    crystal = Crystal((2.0, 2.0))
    hitbox = Circle(Vec2(4.0, 4.0), 0.1)

    # Act
    collides = crystal.collides_with(hitbox)

    # Assert
    assert collides is False


def test_crystal_does_not_collect_on_sprite_only_corner_overlap() -> None:
    # Arrange
    crystal = Crystal((2.0, 2.0))
    hitbox = Circle(Vec2(1.78, 1.78), 0.1)

    # Act
    collides = crystal.collides_with(hitbox)

    # Assert
    assert collides is False
