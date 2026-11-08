"""Hitbox and collision boundaries across world entities."""

import pytest

from crystal_scout.gameplay.collision import circle_intersects_rect
from crystal_scout.gameplay.config import PLAYER_HITBOX_RADIUS
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.geometry import Rect, Vec2
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.wall import Wall
from tests.unit.gameplay.simulation._factories import make_simulation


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
