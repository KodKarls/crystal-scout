import pytest

from crystal_scout.gameplay.campaign import Campaign
from crystal_scout.gameplay.config import PLAYER_MAX_ENERGY, POINTS_PER_CRYSTAL
from crystal_scout.gameplay.level import DEFAULT_LEVEL, LEVELS
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput


def test_campaign_requires_a_level() -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="at least one level"):
        Campaign(())


def test_campaign_starts_at_first_level() -> None:
    # Arrange / Act
    campaign = Campaign()

    # Assert
    assert campaign.level_index == 0
    assert campaign.level_number == 1
    assert campaign.level_count == 3
    assert campaign.current_level is DEFAULT_LEVEL
    assert campaign.simulation.state is campaign.state


def test_gate_completes_nonfinal_level() -> None:
    # Arrange
    campaign = Campaign()
    campaign.state.crystals.clear()
    campaign.state.player.position.x = campaign.state.gate.x
    campaign.state.player.position.y = campaign.state.gate.y
    campaign.state.player.rect.topleft = campaign.state.gate.topleft

    # Act
    campaign.update(0, PlayerInput())

    # Assert
    assert campaign.state.status is GameStatus.LEVEL_COMPLETE


def test_enter_transition_preserves_score_and_rebuilds_level() -> None:
    # Arrange
    campaign = Campaign()
    previous_state = campaign.state
    campaign.state.score = POINTS_PER_CRYSTAL * 5
    campaign.state.status = GameStatus.LEVEL_COMPLETE

    # Act / Assert
    assert campaign.advance() is True
    assert campaign.level_index == 1
    assert campaign.state is not previous_state
    assert campaign.simulation.state is campaign.state
    assert campaign.state.score == 5 * POINTS_PER_CRYSTAL
    assert campaign.state.player.energy == PLAYER_MAX_ENERGY
    assert campaign.state.time_left == LEVELS[1].time_limit
    assert len(campaign.state.crystals) == len(LEVELS[1].crystal_positions)


def test_cannot_advance_while_playing_or_after_loss() -> None:
    # Arrange
    campaign = Campaign()

    # Act / Assert
    assert campaign.advance() is False

    campaign.state.status = GameStatus.LOST
    assert campaign.advance() is False
    assert campaign.level_index == 0


def test_last_level_gate_wins_campaign() -> None:
    # Arrange
    campaign = Campaign()
    for _ in range(campaign.level_count - 1):
        campaign.state.status = GameStatus.LEVEL_COMPLETE
        assert campaign.advance()

    # Act
    campaign.state.crystals.clear()
    campaign.state.player.position.x = campaign.state.gate.x
    campaign.state.player.position.y = campaign.state.gate.y
    campaign.state.player.rect.topleft = campaign.state.gate.topleft

    campaign.update(0.0, PlayerInput())

    # Assert
    assert campaign.state.status is GameStatus.WON
    assert campaign.advance() is False


def test_restart_resets_score_and_level_index() -> None:
    # Arrange
    campaign = Campaign()
    campaign.state.status = GameStatus.LEVEL_COMPLETE
    campaign.advance()
    campaign.state.score = 100

    # Act
    campaign.restart()

    # Assert
    assert campaign.level_index == 0
    assert campaign.state.score == 0
    assert campaign.state.status is GameStatus.PLAYING
    assert campaign.state.player.energy == PLAYER_MAX_ENERGY
