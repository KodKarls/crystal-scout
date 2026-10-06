from crystal_scout.gameplay.wall import Wall


def test_wall_initializes_with_position_and_size() -> None:
    # Arrange
    position = (220, 170)
    size = (40, 290)

    # Act
    wall = Wall(position, size)

    # Assert
    assert wall.rect.topleft == position
    assert wall.rect.size == size
