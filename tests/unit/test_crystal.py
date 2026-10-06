from crystal_scout.gameplay.config import CRYSTAL_SIZE
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.geometry import Rect


def test_crystal_initializes_centered_at_position() -> None:
    # Arrange
    position = (130, 520)

    # Act
    crystal = Crystal(position)

    # Assert
    assert crystal.rect.center == position
    assert crystal.rect.size == (CRYSTAL_SIZE, CRYSTAL_SIZE)


def test_crystal_detects_collision() -> None:
    # Arrange
    crystal = Crystal((100, 100))
    overlapping_rect = Rect(95, 95, 10, 10)

    # Act
    collides = crystal.collides_with(overlapping_rect)

    # Assert
    assert collides is True


def test_crystal_detects_missing_collision() -> None:
    # Arrange
    crystal = Crystal((100, 100))
    distant_rect = Rect(300, 300, 10, 10)

    # Act
    collides = crystal.collides_with(distant_rect)

    # Assert
    assert collides is False
