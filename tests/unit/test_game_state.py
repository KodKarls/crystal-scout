from crystal_scout.crystal import Crystal
from crystal_scout.gameplay.model import GameState
from crystal_scout.player import Player
from crystal_scout.wall import Wall


def test_game_state_creates_initial_world() -> None:
    # Arrange / Act
    state = GameState()

    # Assert
    assert isinstance(state.player, Player)

    assert len(state.crystals) == 5
    assert all(isinstance(crystal, Crystal) for crystal in state.crystals)

    assert len(state.walls) == 3
    assert all(isinstance(wall, Wall) for wall in state.walls)

    assert state.score == 0
    assert state.total_crystals == 5


def test_game_states_do_not_share_mutable_collections() -> None:
    # Arrange
    first_state = GameState()
    second_state = GameState()

    # Act
    first_state.crystals.pop()
    first_state.walls.pop()

    # Assert
    assert len(first_state.crystals) == 4
    assert len(second_state.crystals) == 5

    assert len(first_state.walls) == 2
    assert len(second_state.walls) == 3


def test_total_crystals_keeps_initial_count_after_collection() -> None:
    # Arrange
    state = GameState()

    # Act
    state.crystals.pop()

    # Assert
    assert len(state.crystals) == 4
    assert state.total_crystals == 5
