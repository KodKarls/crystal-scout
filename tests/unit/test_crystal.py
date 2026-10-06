import pytest

from crystal_scout.gameplay.config import CRYSTAL_SIZE
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.geometry import Rect


def test_crystal_initializes_centered_at_world_position() -> None:
    # Arrange
    position = (1.625, 5.5)

    # Act
    crystal = Crystal(position)

    # Assert
    assert crystal.rect.center == pytest.approx(position)
    assert crystal.rect.size == pytest.approx((CRYSTAL_SIZE, CRYSTAL_SIZE))


def test_crystal_detects_collision() -> None:
    # Arrange
    crystal = Crystal((2.0, 2.0))
    overlapping_rect = Rect(1.9, 1.9, 0.2, 0.2)

    # Act
    collides = crystal.collides_with(overlapping_rect)

    # Assert
    assert collides is True


def test_crystal_detects_missing_collision() -> None:
    # Arrange
    crystal = Crystal((2.0, 2.0))
    distant_rect = Rect(4.0, 4.0, 0.2, 0.2)

    # Act
    collides = crystal.collides_with(distant_rect)

    # Assert
    assert collides is False
