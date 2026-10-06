import pytest

from crystal_scout.gameplay.wall import Wall


def test_wall_initializes_with_world_position_and_size() -> None:
    # Arrange
    position = (2.75, 1.125)
    size = (0.5, 3.625)

    # Act
    wall = Wall(position, size)

    # Assert
    assert wall.rect.topleft == pytest.approx(position)
    assert wall.rect.size == pytest.approx(size)
