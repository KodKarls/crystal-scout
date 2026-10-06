import pytest

from crystal_scout.gameplay.collision import CollisionSystem
from crystal_scout.gameplay.geometry import Rect, Vec2


def test_move_moves_freely_without_obstacle() -> None:
    # Arrange
    collision_system = CollisionSystem()

    position = Vec2(20, 30)
    rect = Rect(20, 30, 10, 10)

    movement = Vec2(5, 7)
    obstacles: list[Rect] = []
    bounds = Rect(0, 0, 200, 200)

    # Act
    collision_system.move(
        position=position, rect=rect, movement=movement, obstacles=obstacles, bounds=bounds
    )

    # Assert
    assert (position.x, position.y) == pytest.approx((25, 37))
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

    precise_position = Vec2(*position)
    rect = Rect(*position, 10, 10)

    wall = Rect(50, 50, 20, 20)
    bounds = Rect(0, 0, 200, 200)

    # Act
    collision_system.move(
        position=precise_position,
        rect=rect,
        movement=Vec2(*movement),
        obstacles=[wall],
        bounds=bounds,
    )

    # Assert
    assert (precise_position.x, precise_position.y) == pytest.approx(expected_position)
    assert rect.topleft == expected_position
    assert not rect.intersects(wall)


def test_move_allows_sliding_along_wall() -> None:
    # Arrange
    collision_system = CollisionSystem()

    position = Vec2(40, 40)
    rect = Rect(40, 40, 10, 10)

    wall = Rect(50, 20, 20, 100)
    bounds = Rect(0, 0, 200, 200)

    # Act
    collision_system.move(
        position=position,
        rect=rect,
        movement=Vec2(10, 8),
        obstacles=[wall],
        bounds=bounds,
    )

    # Assert
    assert (position.x, position.y) == pytest.approx((40, 48))
    assert rect.topleft == (40, 48)
    assert not rect.intersects(wall)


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

    precise_position = Vec2(*position)
    rect = Rect(*position, 10, 10)

    bounds = Rect(10, 20, 100, 80)

    # Act
    collision_system.move(
        position=precise_position,
        rect=rect,
        movement=Vec2(*movement),
        obstacles=[],
        bounds=bounds,
    )

    # Assert
    assert (precise_position.x, precise_position.y) == pytest.approx(expected_position)
    assert rect.topleft == expected_position


def test_move_preserves_fractional_world_position() -> None:
    # Arrange
    collision_system = CollisionSystem()
    position = Vec2(1.0, 1.0)
    rect = Rect(1.0, 1.0, 0.8, 0.8)

    # Act
    collision_system.move(
        position=position,
        rect=rect,
        movement=Vec2(0.125, 0.075),
        obstacles=[],
        bounds=Rect(0.0, 0.0, 12.0, 7.0),
    )

    # Assert
    assert (position.x, position.y) == pytest.approx((1.125, 1.075))
    assert rect.topleft == pytest.approx((1.125, 1.075))
