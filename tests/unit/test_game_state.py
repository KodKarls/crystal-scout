from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.wall import Wall


def test_game_state_starts_with_empty_world() -> None:
    # Arrange / Act
    state = GameState()

    # Assert
    assert state.crystals == []
    assert state.walls == []
    assert state.score == 0
    assert state.total_crystals == 0


def test_game_states_do_not_share_mutable_collections() -> None:
    # Arrange
    first_state = GameState()
    second_state = GameState()

    # Act
    first_state.crystals.append(Crystal((100, 100)))
    first_state.walls.append(Wall((200, 200), (40, 40)))

    # Assert
    assert len(first_state.crystals) == 1
    assert second_state.crystals == []

    assert len(first_state.walls) == 1
    assert second_state.walls == []


def test_total_crystals_keeps_initial_count_after_collection() -> None:
    # Arrange
    state = GameState(crystals=[Crystal((100, 100))])

    # Act
    state.crystals.pop()

    # Assert
    assert state.crystals == []
    assert state.total_crystals == 1
