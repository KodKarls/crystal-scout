import pytest

from crystal_scout.gameplay.config import POINTS_PER_CRYSTAL, WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState, GameStatus, LossReason
from crystal_scout.gameplay.player import Player, PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.gameplay.wall import Wall

PLAYER_BOUNDS = Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT)
PLAYER_POSITION = (1.0, 1.0)
GATE = Rect(10.0, 5.0, 0.7, 0.7)


def make_simulation(
    *,
    crystals: list[Crystal] | None = None,
    walls: list[Wall] | None = None,
    drones: list[Drone] | None = None,
    gate: Rect | None = None,
    time_left: float = 90.0,
) -> GameplaySimulation:
    state = GameState(
        player=Player(PLAYER_POSITION),
        gate=Rect(*GATE.topleft, *GATE.size) if gate is None else gate,
        time_left=time_left,
        crystals=[] if crystals is None else crystals,
        walls=[] if walls is None else walls,
        drones=[] if drones is None else drones,
    )

    return GameplaySimulation(state, PLAYER_BOUNDS)


def make_colliding_drone() -> Drone:
    return Drone((1.1, 1.1), PatrolAxis.HORIZONTAL, 0.0, 10.0, 0.0)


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


def test_update_moves_player_from_input() -> None:
    # Arrange
    simulation = make_simulation(crystals=[Crystal((4.0, 4.0))])

    # Act
    simulation.update(0.02, PlayerInput(move_x=1))

    actual_position = (simulation.state.player.position.x, simulation.state.player.position.y)
    # Assert
    assert actual_position == pytest.approx((1.05, 1.0))
    assert simulation.state.player.rect.topleft == pytest.approx((1.05, 1.0))


def test_update_respects_walls() -> None:
    # Arrange
    wall = Wall((1.9, 1.0), (0.5, 1.5))
    simulation = make_simulation(crystals=[Crystal((4.0, 4.0))], walls=[wall])

    # Act
    simulation.update(0.05, PlayerInput(move_x=1))
    actual_position = (simulation.state.player.position.x, simulation.state.player.position.y)

    # Assert
    assert actual_position == pytest.approx((1.1, 1.0))
    assert simulation.state.player.rect.right == pytest.approx(wall.rect.left)
    assert not simulation.state.player.rect.intersects(wall.rect)


def test_update_collects_colliding_crystal_and_adds_points() -> None:
    # Arrange
    crystal = Crystal((1.4, 1.4))
    simulation = make_simulation(crystals=[crystal])

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == []
    assert simulation.state.score == POINTS_PER_CRYSTAL


def test_update_keeps_non_colliding_crystal_and_score() -> None:
    # Arrange
    crystal = Crystal((4.0, 4.0))
    simulation = make_simulation(crystals=[crystal])

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == [crystal]
    assert simulation.state.score == 0


def test_update_collects_multiple_colliding_crystals_in_one_frame() -> None:
    # Arrange
    crystals = [Crystal((1.2, 1.2)), Crystal((1.6, 1.6))]
    simulation = make_simulation(crystals=crystals)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == []
    assert simulation.state.score == 2 * POINTS_PER_CRYSTAL


def test_update_moves_patrol_drones() -> None:
    # Arrange
    drone = Drone((2.0, 3.0), PatrolAxis.HORIZONTAL, 1.0, 5.0, 1.0)
    simulation = make_simulation(drones=[drone])

    # Act
    simulation.update(0.02, PlayerInput())

    # Assert
    assert drone.position.x == pytest.approx(2.02)
    assert drone.position.y == pytest.approx(3.0)


def test_drone_contact_reduces_player_energy_once() -> None:
    # Arrange
    simulation = make_simulation(drones=[make_colliding_drone()])
    initial_energy = simulation.state.player.energy

    # Act
    simulation.update(0.0, PlayerInput())
    simulation.update(0.1, PlayerInput())

    # Assert
    assert simulation.state.player.energy == initial_energy - 1
    assert simulation.state.player.is_invulnerable is True


def test_player_can_take_damage_again_after_invulnerability_expires() -> None:
    # Arrange
    simulation = make_simulation(drones=[make_colliding_drone()])
    initial_energy = simulation.state.player.energy

    # Act
    simulation.update(0.0, PlayerInput())
    simulation.update(1.5, PlayerInput())

    # Assert
    assert simulation.state.player.energy == initial_energy - 2


def test_zero_energy_loses_mission() -> None:
    # Arrange
    simulation = make_simulation(drones=[make_colliding_drone()])
    simulation.state.player.energy = 1

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.player.energy == 0
    assert simulation.state.status is GameStatus.LOST
    assert simulation.state.loss_reason is LossReason.ENERGY_DEPLETED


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


def test_timeout_takes_priority_over_entering_open_gate() -> None:
    # Arrange
    gate = Rect(*PLAYER_POSITION, 0.8, 0.8)
    simulation = make_simulation(gate=gate, time_left=0.1)

    # Act
    simulation.update(0.1, PlayerInput())

    # Assert
    assert simulation.state.status is GameStatus.LOST
    assert simulation.state.loss_reason is LossReason.TIME_EXPIRED
