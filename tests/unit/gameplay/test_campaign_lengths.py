import pytest

from crystal_scout.gameplay.campaign import Campaign
from crystal_scout.gameplay.level import LEVELS
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput


@pytest.mark.parametrize("level_count", [1, 2, 4, 5])
def test_campaign_with_variable_level_count_wins_only_at_final_gate(
    level_count: int,
) -> None:
    # Arrange
    levels = tuple(LEVELS[index % len(LEVELS)] for index in range(level_count))
    campaign = Campaign(levels)
    statuses: list[GameStatus] = []
    advances: list[bool] = []

    # Act
    for level_index in range(level_count):
        state = campaign.state
        state.crystals.clear()
        state.player.position.x = state.gate.x
        state.player.position.y = state.gate.y
        state.player.rect.topleft = state.gate.topleft
        campaign.update(0.0, PlayerInput())
        statuses.append(state.status)

        if level_index < level_count - 1:
            advances.append(campaign.advance())

    final_advance = campaign.advance()

    # Assert
    assert statuses == [GameStatus.LEVEL_COMPLETE] * (level_count - 1) + [GameStatus.WON]
    assert advances == [True] * (level_count - 1)
    assert final_advance is False
    assert campaign.level_count == level_count
    assert campaign.level_index == level_count - 1
    assert campaign.current_level is levels[-1]
