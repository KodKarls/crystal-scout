from math import sqrt

import pytest

from crystal_scout.gameplay.collision import (
    CollisionSystem,
    circle_intersects_rect,
    circles_intersect,
)
from crystal_scout.gameplay.geometry import Circle, Rect, Vec2


@pytest.mark.parametrize(
    ("distance", "expected"),
    [(2.9, True), (3.0, False), (3.1, False)],
)
def test_circles_intersect_only_if_disks_overlap(distance: float, expected: bool) -> None:
    # Arrange
    first = Circle(Vec2(0, 0), 1.0)
    second = Circle(Vec2(distance, 0), 2.0)

    # Act
    result = circles_intersect(first, second)

    # Assert
    assert result is expected


@pytest.mark.parametrize(
    ("center", "expected"),
    [
        ((8.5, 15.0), True),
        ((8.0, 15.0), False),
        ((8.5, 8.5), False),
        ((10.0, 10.0), True),
    ],
)
def test_circle_rect_checks_actual_corner_distance(
    center: tuple[float, float], expected: bool
) -> None:
    # Arrange
    circle = Circle(Vec2(*center), 2.0)
    wall = Rect(10.0, 10.0, 10.0, 10.0)

    # Act
    result = circle_intersects_rect(circle, wall)

    # Assert
    assert result is expected


def test_move_moves_freely_without_obstacle() -> None:
    # Arrange
    system = CollisionSystem()
    circle = Circle(Vec2(20, 30), 2)

    # Act
    result = system.move(circle, Vec2(5, 7), [], Rect(0, 0, 200, 200))

    # Assert
    assert (result.x, result.y) == pytest.approx((25, 37))
    assert circle.center == Vec2(20, 30)


@pytest.mark.parametrize(
    ("center", "movement", "expected"),
    [
        ((5, 15), (10, 0), (8, 15)),
        ((25, 15), (-10, 0), (22, 15)),
        ((15, 5), (0, 10), (15, 8)),
        ((15, 25), (0, -10), (15, 22)),
    ],
)
def test_move_stops_at_wall_from_each_side(
    center: tuple[int, int], movement: tuple[int, int], expected: tuple[int, int]
) -> None:
    # Arrange
    system = CollisionSystem()
    wall = Rect(10, 10, 10, 10)
    circle = Circle(Vec2(*center), 2)

    # Act
    result = system.move(circle, Vec2(*movement), [wall], Rect(0, 0, 50, 50))

    # Assert
    assert (result.x, result.y) == pytest.approx(expected)
    assert not circle_intersects_rect(Circle(result, circle.radius), wall)


def test_move_allows_sliding_along_wall() -> None:
    # Arrange
    system = CollisionSystem()
    wall = Rect(10, 5, 10, 25)
    circle = Circle(Vec2(8, 15), 2)

    # Act
    result = system.move(circle, Vec2(6, 3), [wall], Rect(0, 0, 50, 50))

    # Assert
    assert (result.x, result.y) == pytest.approx((8, 18))
    assert not circle_intersects_rect(Circle(result, circle.radius), wall)


def test_move_uses_rounded_corner_instead_of_a_square_buffer() -> None:
    # Arrange
    system = CollisionSystem()
    wall = Rect(10, 10, 10, 10)
    circle = Circle(Vec2(5, 9), 2)

    # Act
    result = system.move(circle, Vec2(10, 0), [wall], Rect(0, 0, 50, 50))

    # Assert
    assert result.x == pytest.approx(10 - sqrt(3))
    assert result.y == pytest.approx(9)
    assert result.x > 8.0
    assert not circle_intersects_rect(Circle(result, 2), wall)


def test_move_crosses_past_a_corner_without_sticking() -> None:
    # Arrange
    system = CollisionSystem()
    wall = Rect(10, 10, 10, 10)
    circle = Circle(Vec2(8, 7), 2)

    # Act
    result = system.move(circle, Vec2(8, 0), [wall], Rect(0, 0, 50, 50))

    # Assert
    assert (result.x, result.y) == pytest.approx((16, 7))
    assert not circle_intersects_rect(Circle(result, 2), wall)


def test_move_does_not_tunnel_through_a_thin_wall() -> None:
    # Arrange
    system = CollisionSystem()
    wall = Rect(10, 10, 0.1, 10)
    circle = Circle(Vec2(5, 15), 2)

    # Act
    result = system.move(circle, Vec2(30, 0), [wall], Rect(0, 0, 50, 50))

    # Assert
    assert (result.x, result.y) == pytest.approx((8, 15))


@pytest.mark.parametrize(
    ("center", "movement", "expected"),
    [
        ((20, 30), (-50, -50), (12, 22)),
        ((100, 90), (50, 50), (108, 98)),
    ],
)
def test_move_clamps_circle_to_exact_world_bounds(
    center: tuple[int, int], movement: tuple[int, int], expected: tuple[int, int]
) -> None:
    # Arrange
    system = CollisionSystem()
    circle = Circle(Vec2(*center), 2)

    # Act
    result = system.move(circle, Vec2(*movement), [], Rect(10, 20, 100, 80))

    # Assert
    assert (result.x, result.y) == pytest.approx(expected)


def test_move_preserves_fractional_coordinates() -> None:
    # Arrange
    system = CollisionSystem()
    circle = Circle(Vec2(1.4, 1.4), 0.32)

    # Act
    result = system.move(circle, Vec2(0.125, 0.075), [], Rect(0, 0, 12, 6))

    # Assert
    assert (result.x, result.y) == pytest.approx((1.525, 1.475))
