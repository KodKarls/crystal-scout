"""Mission timer, terminal state, and timeout precedence."""

import pytest

from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameStatus, LossReason
from crystal_scout.gameplay.player import PlayerInput
from tests.unit.gameplay.simulation._factories import PLAYER_POSITION, make_simulation


def test_update_decreases_mission_time() -> None:
    # Arrange
    simulation = make_simulation(time_left=10.0)

    # Act
    simulation.update(0.25, PlayerInput())

    # Assert
    assert simulation.state.time_left == pytest.approx(9.75)
    assert simulation.state.status is GameStatus.PLAYING


def test_update_loses_when_mission_time_reaches_zero() -> None:
    # Arrange
    simulation = make_simulation(time_left=0.1)

    # Act
    simulation.update(0.1, PlayerInput(move_x=1))

    # Assert
    assert simulation.state.time_left == 0.0
    assert simulation.state.status is GameStatus.LOST
    assert simulation.state.loss_reason is LossReason.TIME_EXPIRED
    assert simulation.state.player.rect.topleft == pytest.approx(PLAYER_POSITION)


def test_update_stops_world_after_mission_ends() -> None:
    # Arrange
    crystal = Crystal((1.4, 1.4))
    drone = Drone((4.0, 4.0), PatrolAxis.HORIZONTAL, 3.0, 5.0, 1.0)
    simulation = make_simulation(crystals=[crystal], drones=[drone], time_left=10.0)
    simulation.state.status = GameStatus.WON
    drone_position = drone.rect.topleft

    # Act
    simulation.update(1.0, PlayerInput(move_x=1))

    # Assert
    assert simulation.state.time_left == pytest.approx(10.0)
    assert simulation.state.player.rect.topleft == pytest.approx(PLAYER_POSITION)
    assert simulation.state.crystals == [crystal]
    assert drone.rect.topleft == pytest.approx(drone_position)


def test_timeout_takes_priority_over_entering_open_gate() -> None:
    # Arrange
    gate = Rect(*PLAYER_POSITION, 0.8, 0.8)
    simulation = make_simulation(gate=gate, time_left=0.1)

    # Act
    simulation.update(0.1, PlayerInput())

    # Assert
    assert simulation.state.status is GameStatus.LOST
    assert simulation.state.loss_reason is LossReason.TIME_EXPIRED
