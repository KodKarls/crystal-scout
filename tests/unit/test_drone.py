import pytest

from crystal_scout.gameplay.config import DRONE_SIZE, MAX_MOVE_DT
from crystal_scout.gameplay.drone import Drone, PatrolAxis


def test_drone_initializes_patrol_state() -> None:
    # Arrange
    position = (2.0, 3.0)

    # Act
    drone = Drone(position, PatrolAxis.HORIZONTAL, 1.0, 4.0, 1.5)

    # Assert
    assert (drone.position.x, drone.position.y) == pytest.approx(position)
    assert drone.rect.topleft == pytest.approx(position)
    assert drone.rect.size == pytest.approx((DRONE_SIZE, DRONE_SIZE))
    assert drone.direction == 1


@pytest.mark.parametrize(
    ("axis", "expected_position"),
    [
        (PatrolAxis.HORIZONTAL, (2.03, 3.0)),
        (PatrolAxis.VERTICAL, (2.0, 3.03)),
    ],
)
def test_drone_moves_only_along_patrol_axis(
    axis: PatrolAxis, expected_position: tuple[float, float]
) -> None:
    # Arrange
    drone = Drone((2.0, 3.0), axis, 1.0, 5.0, 1.5)

    # Act
    drone.update(0.02)

    # Assert
    assert (drone.position.x, drone.position.y) == pytest.approx(expected_position)
    assert drone.rect.topleft == pytest.approx(expected_position)


@pytest.mark.parametrize(
    ("position", "direction", "expected_position", "expected_direction"),
    [
        (1.95, 1, 2.0, -1),
        (1.05, -1, 1.0, 1),
    ],
)
def test_drone_turns_at_patrol_bounds(
    position: float,
    direction: int,
    expected_position: float,
    expected_direction: int,
) -> None:
    # Arrange
    drone = Drone((position, 3.0), PatrolAxis.HORIZONTAL, 1.0, 2.0, 2.0)
    drone.direction = direction

    # Act
    drone.update(MAX_MOVE_DT)

    # Assert
    assert drone.position.x == pytest.approx(expected_position)
    assert drone.direction == expected_direction


def test_drone_movement_limits_large_dt() -> None:
    # Arrange
    capped = Drone((2.0, 3.0), PatrolAxis.HORIZONTAL, 1.0, 5.0, 1.0)
    delayed = Drone((2.0, 3.0), PatrolAxis.HORIZONTAL, 1.0, 5.0, 1.0)

    # Act
    capped.update(MAX_MOVE_DT)
    delayed.update(MAX_MOVE_DT * 10)

    # Assert
    assert delayed.position.x == pytest.approx(capped.position.x)
