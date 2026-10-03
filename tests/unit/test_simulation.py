from typing import cast
from unittest.mock import Mock

import pygame

from crystal_scout.crystal import Crystal
from crystal_scout.gameplay.collision import CollisionSystem
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.player import Player, PlayerInput
from crystal_scout.settings import POINTS_PER_CRYSTAL
from crystal_scout.wall import Wall


def make_simulation() -> GameplaySimulation:
    state = GameState(crystals=[], walls=[])
    player_bounds = pygame.Rect(0, 0, 1000, 1000)
    return GameplaySimulation(state, player_bounds)


def test_update_gets_player_movement_and_moves_through_collision_system() -> None:
    # Arrange
    simulation = make_simulation()

    player = Mock(spec=Player)
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)

    movement = pygame.Vector2(4, 0)
    player.get_movement.return_value = movement

    collision_system = Mock(spec=CollisionSystem)

    wall = Mock(spec=Wall)
    wall.rect = pygame.Rect(200, 100, 40, 200)

    simulation.state.player = cast(Player, player)
    simulation.state.walls = cast(list[Wall], [wall])
    simulation.collision_system = cast(CollisionSystem, collision_system)

    player_input = PlayerInput(move_x=1)
    dt = 0.02

    # Act
    simulation.update(dt, player_input)

    # Assert
    player.get_movement.assert_called_once_with(player_input, dt)

    collision_system.move.assert_called_once_with(
        position=player.position,
        rect=player.rect,
        movement=movement,
        obstacles=[wall.rect],
        bounds=simulation.player_bounds,
    )


def test_update_collects_colliding_crystal_and_adds_points() -> None:
    # Arrange
    simulation = make_simulation()

    player = Mock(spec=Player)
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)
    player.get_movement.return_value = pygame.Vector2()

    crystal = Mock(spec=Crystal)
    crystal.collides_with.return_value = True

    simulation.state.player = cast(Player, player)
    simulation.state.crystals = cast(list[Crystal], [crystal])
    simulation.state.score = 0

    # Act
    simulation.update(0.02, PlayerInput())

    # Assert
    crystal.collides_with.assert_called_once_with(player.rect)

    assert simulation.state.crystals == []
    assert simulation.state.score == POINTS_PER_CRYSTAL


def test_update_keeps_non_colliding_crystal_and_score() -> None:
    # Arrange
    simulation = make_simulation()

    player = Mock(spec=Player)
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)
    player.get_movement.return_value = pygame.Vector2()

    crystal = Mock(spec=Crystal)
    crystal.collides_with.return_value = False

    simulation.state.player = cast(Player, player)
    simulation.state.crystals = cast(list[Crystal], [crystal])
    simulation.state.score = 0

    # Act
    simulation.update(0.02, PlayerInput())

    # Assert
    crystal.collides_with.assert_called_once_with(player.rect)

    assert simulation.state.crystals == [crystal]
    assert simulation.state.score == 0


def test_update_collects_multiple_colliding_crystals_in_one_frame() -> None:
    # Arrange
    simulation = make_simulation()

    player = Mock(spec=Player)
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)
    player.get_movement.return_value = pygame.Vector2()

    first_crystal = Mock(spec=Crystal)
    first_crystal.collides_with.return_value = True

    second_crystal = Mock(spec=Crystal)
    second_crystal.collides_with.return_value = True

    simulation.state.player = cast(Player, player)
    simulation.state.crystals = cast(list[Crystal], [first_crystal, second_crystal])
    simulation.state.score = 0

    # Act
    simulation.update(0.02, PlayerInput())

    # Assert
    assert simulation.state.crystals == []
    assert simulation.state.score == 2 * POINTS_PER_CRYSTAL
