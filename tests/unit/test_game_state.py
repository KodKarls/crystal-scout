from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import Player
from crystal_scout.gameplay.wall import Wall


def make_state(*, crystals: list[Crystal] | None = None) -> GameState:
    return GameState(
        player=Player(),
        gate=Rect(10.0, 5.0, 0.7, 0.7),
        time_left=90.0,
        crystals=[] if crystals is None else crystals,
    )


def test_game_state_starts_with_expected_mission_state() -> None:
    # Arrange / Act
    state = make_state()

    # Assert
    assert state.crystals == []
    assert state.walls == []
    assert state.drones == []
    assert state.score == 0
    assert state.total_crystals == 0
    assert state.time_left == 90.0
    assert state.status is GameStatus.PLAYING
    assert state.loss_reason is None


def test_game_states_do_not_share_mutable_collections() -> None:
    # Arrange
    first_state = make_state()
    second_state = make_state()

    # Act
    first_state.crystals.append(Crystal((1.0, 1.0)))
    first_state.walls.append(Wall((2.0, 2.0), (0.5, 0.5)))
    first_state.drones.append(Drone((3.0, 3.0), PatrolAxis.HORIZONTAL, 2.0, 4.0, 1.0))

    # Assert
    assert len(first_state.crystals) == 1
    assert second_state.crystals == []
    assert len(first_state.walls) == 1
    assert second_state.walls == []
    assert len(first_state.drones) == 1
    assert second_state.drones == []


def test_total_crystals_keeps_initial_count_after_collection() -> None:
    # Arrange
    state = make_state(crystals=[Crystal((1.0, 1.0))])

    # Act
    state.crystals.pop()

    # Assert
    assert state.crystals == []
    assert state.total_crystals == 1


def test_gate_is_open_only_after_all_crystals_are_collected() -> None:
    # Arrange
    state = make_state(crystals=[Crystal((1.0, 1.0))])

    # Assert
    assert state.gate_open is False

    # Act
    state.crystals.clear()

    assert state.gate_open is True
