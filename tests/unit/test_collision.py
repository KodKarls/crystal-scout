import pygame
import pytest

from crystal_scout.gameplay.collision import CollisionSystem


def test_move_moves_freely_without_obstacle() -> None:
    # Arrange
    collision_system = CollisionSystem()

    position = pygame.Vector2(20, 30)
    rect = pygame.Rect(20, 30, 10, 10)

    movement = pygame.Vector2(5, 7)
    obstacles: list[pygame.Rect] = []
    bounds = pygame.Rect(0, 0, 200, 200)

    # Act
    collision_system.move(
        position=position, rect=rect, movement=movement, obstacles=obstacles, bounds=bounds
    )

    # Assert
    assert tuple(position) == pytest.approx((25, 37))
    assert rect.topleft == (25, 37)


@pytest.mark.parametrize(
    ("position", "movement", "expected_position"),
    [
        # Uderzenie w ścianę od lewej.
        ((35, 55), (10, 0), (40, 55)),
        # Uderzenie w ścianę od prawej.
        ((75, 55), (-10, 0), (70, 55)),
        # Uderzenie w ścianę od góry.
        ((55, 35), (0, 10), (55, 40)),
        # Uderzenie w ścianę od dołu.
        ((55, 75), (0, -10), (55, 70)),
    ],
)
def test_move_stops_at_obstacle(
    position: tuple[int, int], movement: tuple[int, int], expected_position: tuple[int, int]
) -> None:
    # Arrange
    collision_system = CollisionSystem()

    precise_position = pygame.Vector2(position)
    rect = pygame.Rect(position, (10, 10))

    wall = pygame.Rect(50, 50, 20, 20)
    bounds = pygame.Rect(0, 0, 200, 200)

    # Act
    collision_system.move(
        position=precise_position,
        rect=rect,
        movement=pygame.Vector2(movement),
        obstacles=[wall],
        bounds=bounds,
    )

    # Assert
    assert tuple(precise_position) == pytest.approx(expected_position)
    assert rect.topleft == expected_position
    assert not rect.colliderect(wall)


def test_move_allows_sliding_along_wall() -> None:
    # Arrange
    collision_system = CollisionSystem()

    position = pygame.Vector2(40, 40)
    rect = pygame.Rect(40, 40, 10, 10)

    wall = pygame.Rect(50, 20, 20, 100)
    bounds = pygame.Rect(0, 0, 200, 200)

    # Act
    collision_system.move(
        position=position,
        rect=rect,
        movement=pygame.Vector2(10, 8),
        obstacles=[wall],
        bounds=bounds,
    )

    # Assert
    assert tuple(position) == pytest.approx((40, 48))
    assert rect.topleft == (40, 48)
    assert not rect.colliderect(wall)


@pytest.mark.parametrize(
    ("position", "movement", "expected_position"),
    [
        # Lewa i górna granica.
        ((11, 21), (-50, -50), (10, 20)),
        # Prawa i dolna granica.
        ((99, 89), (50, 50), (100, 90)),
    ],
)
def test_move_stays_inside_bounds(
    position: tuple[int, int], movement: tuple[int, int], expected_position: tuple[int, int]
) -> None:
    # Arrange
    collision_system = CollisionSystem()

    precise_position = pygame.Vector2(position)
    rect = pygame.Rect(position, (10, 10))

    bounds = pygame.Rect(10, 20, 100, 80)

    # Act
    collision_system.move(
        position=precise_position,
        rect=rect,
        movement=pygame.Vector2(movement),
        obstacles=[],
        bounds=bounds,
    )

    # Assert
    assert tuple(precise_position) == pytest.approx(expected_position)
    assert rect.topleft == expected_position
