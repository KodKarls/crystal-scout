"""Focused, backend-free tests for gameplay-to-audio interpretation."""

from dataclasses import FrozenInstanceError

import pytest

from crystal_scout.gameplay.level import LEVELS, create_game_state
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.pygame_app.gameplay_audio import GameplayAudioReactions, GameplayAudioSnapshot
from tests.integration.fakes import FakeAudio


def test_snapshot_keeps_values_when_campaign_mutates_the_same_state() -> None:
    # Arrange
    state = create_game_state(LEVELS[0])
    before = GameplayAudioSnapshot.from_state(state)

    # Act
    state.score += 10
    state.player.energy -= 1
    state.crystals.clear()
    state.status = GameStatus.LEVEL_COMPLETE
    after = GameplayAudioSnapshot.from_state(state)

    # Assert
    assert before.score == 0
    assert before.energy == 3
    assert before.gate_open is False
    assert before.status is GameStatus.PLAYING
    assert after.score == 10
    assert after.energy == 2
    assert after.gate_open is True
    assert after.status is GameStatus.LEVEL_COMPLETE
    with pytest.raises(FrozenInstanceError):
        before.score = 10  # type: ignore[misc]


@pytest.mark.parametrize(
    ("status", "ending"),
    [
        (GameStatus.LEVEL_COMPLETE, "level_complete"),
        (GameStatus.WON, "victory"),
        (GameStatus.LOST, "game_over"),
    ],
)
def test_simultaneous_changes_preserve_reaction_order(status: GameStatus, ending: str) -> None:
    # Arrange
    audio = FakeAudio()
    reactions = GameplayAudioReactions(audio)
    before = GameplayAudioSnapshot(0, 3, False, GameStatus.PLAYING)
    after = GameplayAudioSnapshot(10, 2, True, status)

    # Act
    reactions.react(before, after)

    # Assert
    assert audio.calls == ["crystal", "damage", "gate_open", "stop_music", ending]


def test_identical_snapshots_do_not_trigger_audio() -> None:
    # Arrange
    audio = FakeAudio()
    snapshot = GameplayAudioSnapshot(20, 2, True, GameStatus.PLAYING)
    reactions = GameplayAudioReactions(audio)

    # Act
    reactions.react(snapshot, snapshot)

    # Assert
    assert audio.calls == []


@pytest.mark.parametrize("previous", [GameStatus.LEVEL_COMPLETE, GameStatus.WON, GameStatus.LOST])
def test_status_change_from_nonplaying_does_not_repeat_end_sound(previous: GameStatus) -> None:
    # Arrange
    audio = FakeAudio()
    reactions = GameplayAudioReactions(audio)
    before = GameplayAudioSnapshot(20, 2, True, previous)
    after = GameplayAudioSnapshot(20, 2, True, GameStatus.LOST)

    # Act
    reactions.react(before, after)

    # Assert
    assert audio.calls == []


def test_reduced_score_and_closed_gate_do_not_trigger_collection_sounds() -> None:
    # Arrange
    audio = FakeAudio()
    reactions = GameplayAudioReactions(audio)
    before = GameplayAudioSnapshot(10, 2, True, GameStatus.PLAYING)
    after = GameplayAudioSnapshot(0, 3, False, GameStatus.PLAYING)

    # Act
    reactions.react(before, after)

    # Assert
    assert audio.calls == []
