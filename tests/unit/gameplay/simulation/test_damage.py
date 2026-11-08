"""Damage, temporary invulnerability, and loss on zero energy."""

from crystal_scout.gameplay.model import GameStatus, LossReason
from crystal_scout.gameplay.player import PlayerInput
from tests.unit.gameplay.simulation._factories import make_colliding_drone, make_simulation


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
