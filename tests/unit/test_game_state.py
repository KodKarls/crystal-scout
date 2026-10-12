from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import Player

PLAYER_POSITION = (1.0, 1.0)


def make_state(*, crystals: list[Crystal] | None = None) -> GameState:
    return GameState(
        player=Player(PLAYER_POSITION),
        gate=Rect(10.0, 5.0, 0.7, 0.7),
        time_left=90.0,
        crystals=[] if crystals is None else crystals,
    )


def test_game_state_initializes_default_runtime_state() -> None:
    # Arrange
    state = make_state()

    # Act / Assert
    assert state.crystals == []
    assert state.walls == []
    assert state.drones == []
    assert state.score == 0
    assert state.total_crystals == 0
    assert state.status is GameStatus.PLAYING
    assert state.loss_reason is None


def test_game_states_do_not_share_mutable_collections() -> None:
    # Arrange
    first_state = make_state()
    second_state = make_state()

    # Act / Assert
    assert first_state.crystals is not second_state.crystals
    assert first_state.walls is not second_state.walls
    assert first_state.drones is not second_state.drones


def test_total_crystals_keeps_initial_count_after_collection() -> None:
    # Arrange
    state = make_state(crystals=[Crystal((1.0, 1.0))])

    # Act
    state.crystals.pop()

    # Assert
    assert state.crystals == []
    assert state.total_crystals == 1


def test_gate_opens_after_last_crystal_is_collected() -> None:
    # Arrange
    state = make_state(crystals=[Crystal((1.0, 1.0))])
    assert state.gate_open is False

    # Act
    state.crystals.clear()

    # Assert
    assert state.gate_open is True
