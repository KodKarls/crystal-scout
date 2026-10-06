import pytest

from crystal_scout.gameplay.config import POINTS_PER_CRYSTAL
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.player import Player, PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.gameplay.wall import Wall

PLAYER_BOUNDS = Rect(0, 0, 1000, 1000)
PLAYER_POSITION = (100, 100)


def make_simulation(
    *, crystals: list[Crystal] | None = None, walls: list[Wall] | None = None
) -> GameplaySimulation:
    state = GameState(
        player=Player(PLAYER_POSITION),
        crystals=[] if crystals is None else crystals,
        walls=[] if walls is None else walls,
    )

    return GameplaySimulation(state, PLAYER_BOUNDS)


def test_update_moves_player_from_input() -> None:
    # Arrange
    simulation = make_simulation()

    # Act
    simulation.update(0.02, PlayerInput(move_x=1))

    # Assert
    actual_position = (simulation.state.player.position.x, simulation.state.player.position.y)

    assert actual_position == pytest.approx((104.0, 100.0))
    assert simulation.state.player.rect.topleft == (104, 100)


def test_update_respects_walls() -> None:
    # Arrange
    wall = Wall((170, 100), (40, 120))
    simulation = make_simulation(walls=[wall])

    # Act
    simulation.update(0.05, PlayerInput(move_x=1))

    # Assert
    actual_position = (simulation.state.player.position.x, simulation.state.player.position.y)

    assert actual_position == pytest.approx((106.0, 100.0))
    assert simulation.state.player.rect.right == wall.rect.left
    assert not simulation.state.player.rect.intersects(wall.rect)


def test_update_collects_colliding_crystal_and_adds_points() -> None:
    # Arrange
    crystal = Crystal((132, 132))
    simulation = make_simulation(crystals=[crystal])

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == []
    assert simulation.state.score == POINTS_PER_CRYSTAL


def test_update_keeps_non_colliding_crystal_and_score() -> None:
    # Arrange
    crystal = Crystal((400, 400))
    simulation = make_simulation(crystals=[crystal])

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == [crystal]
    assert simulation.state.score == 0


def test_update_collects_multiple_colliding_crystals_in_one_frame() -> None:
    # Arrange
    crystals = [Crystal((120, 120)), Crystal((140, 140))]
    simulation = make_simulation(crystals=crystals)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == []
    assert simulation.state.score == 2 * POINTS_PER_CRYSTAL
