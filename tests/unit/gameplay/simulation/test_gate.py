"""Opening and activating the gate by reaching its circular center zone."""

import pytest

from crystal_scout.gameplay.collision import circle_intersects_rect
from crystal_scout.gameplay.config import GATE_ACTIVATION_RADIUS
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from tests.unit.gameplay.simulation._factories import PLAYER_POSITION, make_simulation


def test_gate_does_not_win_before_all_crystals_are_collected() -> None:
    # Arrange
    crystal = Crystal((4.0, 4.0))
    gate = Rect(*PLAYER_POSITION, 0.8, 0.8)
    simulation = make_simulation(crystals=[crystal], gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.status is GameStatus.PLAYING


def test_entering_open_gate_wins_mission() -> None:
    # Arrange
    gate = Rect(*PLAYER_POSITION, 0.8, 0.8)
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.gate_open is True
    assert simulation.state.status is GameStatus.WON


def test_touching_open_gate_without_reaching_its_center_does_not_win() -> None:
    # Arrange
    gate = Rect(1.55, 1.1, 0.7, 0.7)
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert circle_intersects_rect(simulation.state.player.hitbox, gate)
    assert simulation.state.status is GameStatus.PLAYING


def test_player_center_inside_gate_but_far_from_middle_does_not_win() -> None:
    # Arrange
    gate = Rect(1.3, 1.2, 0.7, 0.7)
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    cx, cy = simulation.state.player.hitbox.center.x, simulation.state.player.hitbox.center.y
    assert gate.left < cx < gate.right
    assert gate.top < cy < gate.bottom
    assert simulation.state.status is GameStatus.PLAYING


@pytest.mark.parametrize(
    ("offset_x", "offset_y", "expected_status"),
    [
        pytest.param(0.10, 0.0, GameStatus.WON, id="inside-center-zone"),
        pytest.param(GATE_ACTIVATION_RADIUS - 0.01, 0.0, GameStatus.WON, id="inside-radius"),
        pytest.param(GATE_ACTIVATION_RADIUS + 0.01, 0.0, GameStatus.PLAYING, id="outside-radius"),
        pytest.param(0.11, 0.11, GameStatus.PLAYING, id="outside-circle-inside-square"),
    ],
)
def test_gate_activation_uses_circular_center_radius(
    offset_x: float, offset_y: float, expected_status: GameStatus
) -> None:
    # Arrange
    player_center = (PLAYER_POSITION[0] + 0.4, PLAYER_POSITION[1] + 0.4)
    gate = Rect(
        player_center[0] + offset_x - 0.35,
        player_center[1] + offset_y - 0.35,
        0.7,
        0.7,
    )
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.status is expected_status


def test_player_must_move_into_middle_of_open_gate() -> None:
    # Arrange
    gate = Rect(1.28, 1.05, 0.7, 0.7)
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())
    initial_status = simulation.state.status
    simulation.update(0.05, PlayerInput(move_x=1))

    # Assert
    assert initial_status is GameStatus.PLAYING
    assert simulation.state.status is GameStatus.WON
