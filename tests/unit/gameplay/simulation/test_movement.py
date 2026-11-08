"""Simulation-driven movement and world-obstacle behavior."""

import pytest

from crystal_scout.gameplay.collision import circle_intersects_rect
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.wall import Wall
from tests.unit.gameplay.simulation._factories import make_simulation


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


def test_update_moves_patrol_drones() -> None:
    # Arrange
    drone = Drone((2.0, 3.0), PatrolAxis.HORIZONTAL, 1.0, 5.0, 1.0)
    simulation = make_simulation(drones=[drone])

    # Act
    simulation.update(0.02, PlayerInput())

    # Assert
    assert drone.position.x == pytest.approx(2.02)
    assert drone.position.y == pytest.approx(3.0)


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
