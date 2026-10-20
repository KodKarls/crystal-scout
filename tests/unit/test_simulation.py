import pytest

from crystal_scout.gameplay.collision import circle_intersects_rect
from crystal_scout.gameplay.config import (
    GATE_ACTIVATION_RADIUS,
    PLAYER_HITBOX_RADIUS,
    POINTS_PER_CRYSTAL,
    WORLD_HEIGHT,
    WORLD_WIDTH,
)
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.geometry import Rect, Vec2
from crystal_scout.gameplay.level import LEVELS, LevelDefinition, create_game_state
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
    assert actual_position == pytest.approx((1.125, 1.0))
    assert not circle_intersects_rect(simulation.state.player.hitbox, wall.rect)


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


def test_player_reaches_circle_tangent_to_wall_without_sprite_blocking() -> None:
    # Arrange
    wall = Wall((1.9, 1.0), (0.5, 1.5))
    simulation = make_simulation(walls=[wall], crystals=[Crystal((4, 4))])

    # Act
    for _ in range(5):
        simulation.update(0.05, PlayerInput(move_x=1))

    # Assert
    hitbox = simulation.state.player.hitbox
    assert hitbox.center.x == pytest.approx(wall.rect.left - PLAYER_HITBOX_RADIUS)
    assert not circle_intersects_rect(hitbox, wall.rect)
    assert simulation.state.player.rect.right > wall.rect.left


def test_player_slides_along_wall_without_sticking_at_corner() -> None:
    # Arrange
    wall = Wall((1.9, 1.0), (0.5, 1.5))
    simulation = make_simulation(walls=[wall], crystals=[Crystal((4, 4))])
    for _ in range(5):
        simulation.update(0.05, PlayerInput(move_x=1))
    before = simulation.state.player.position.y

    # Act
    simulation.update(0.05, PlayerInput(move_x=1, move_y=1))

    # Assert
    assert simulation.state.player.position.y > before
    assert not circle_intersects_rect(simulation.state.player.hitbox, wall.rect)


def test_player_and_drone_sprite_corners_do_not_cause_damage() -> None:
    # Arrange
    drone = Drone((1.7, 1.7), PatrolAxis.HORIZONTAL, 1.7, 1.7, 0)
    simulation = make_simulation(drones=[drone], crystals=[Crystal((4, 4))])
    initial_energy = simulation.state.player.energy

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.player.rect.intersects(drone.rect)
    assert simulation.state.player.energy == initial_energy


def test_player_and_drone_hitboxes_do_cause_damage_on_real_contact() -> None:
    # Arrange
    drone = Drone((1.42, 1.42), PatrolAxis.HORIZONTAL, 1.42, 1.42, 0)
    simulation = make_simulation(drones=[drone], crystals=[Crystal((4, 4))])
    initial_energy = simulation.state.player.energy

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.player.energy == initial_energy - 1


def test_player_does_not_collect_crystal_through_sprite_corner() -> None:
    # Arrange
    crystal = Crystal((1.78, 1.78))
    simulation = make_simulation(crystals=[crystal])

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == [crystal]
    assert simulation.state.score == 0


def test_open_gate_does_not_activate_on_sprite_only_corner_overlap() -> None:
    # Arrange
    gate = Rect(1.72, 1.72, 0.2, 0.2)
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.player.rect.intersects(gate)
    assert simulation.state.status is GameStatus.PLAYING


def test_player_circle_stays_exactly_in_world_on_all_edges() -> None:
    # Arrange
    simulation = make_simulation(crystals=[Crystal((4, 4))])
    player = simulation.state.player
    player.set_hitbox_center(Vec2(PLAYER_HITBOX_RADIUS, PLAYER_HITBOX_RADIUS))

    # Act
    simulation.update(0.05, PlayerInput(move_x=-1, move_y=-1))

    # Assert
    assert player.hitbox.center.x - player.hitbox.radius == pytest.approx(0.0)
    assert player.hitbox.center.y - player.hitbox.radius == pytest.approx(0.0)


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


def test_entering_small_central_gate_zone_wins() -> None:
    # Arrange
    gate = Rect(1.15, 1.05, 0.7, 0.7)
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.status is GameStatus.WON


@pytest.mark.parametrize(
    ("offset", "expected_status"),
    [
        (GATE_ACTIVATION_RADIUS - 0.01, GameStatus.WON),
        (GATE_ACTIVATION_RADIUS + 0.01, GameStatus.PLAYING),
    ],
)
def test_gate_activation_uses_a_small_radius_around_center(
    offset: float, expected_status: GameStatus
) -> None:
    # Arrange
    player_center = (PLAYER_POSITION[0] + 0.4, PLAYER_POSITION[1] + 0.4)
    gate = Rect(player_center[0] + offset - 0.35, player_center[1] - 0.35, 0.7, 0.7)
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


def test_gate_central_zone_is_round_not_square() -> None:
    # Arrange
    gate = Rect(1.16, 1.16, 0.7, 0.7)
    simulation = make_simulation(gate=gate)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.status is GameStatus.PLAYING


@pytest.mark.parametrize("level", LEVELS)
def test_real_level_gate_can_be_activated_at_its_center(level: LevelDefinition) -> None:
    # Arrange
    state = create_game_state(level)
    state.crystals.clear()
    gate_center = Vec2(*state.gate.center)
    state.player.set_hitbox_center(gate_center)
    simulation = GameplaySimulation(state, PLAYER_BOUNDS)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert state.status is GameStatus.WON
    assert not any(circle_intersects_rect(state.player.hitbox, wall.rect) for wall in state.walls)
    assert state.player.hitbox.center.x + state.player.hitbox.radius <= WORLD_WIDTH
    assert state.player.hitbox.center.y + state.player.hitbox.radius <= WORLD_HEIGHT
