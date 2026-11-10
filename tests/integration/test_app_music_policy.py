import pygame
import pytest

from crystal_scout.gameplay.level import LEVELS
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.pygame_app.app import Game
from tests.integration.fakes import FakeAudio
from tests.integration.helpers import enter_game, press_key


@pytest.mark.parametrize("level_count", [1, 2, 4, 5])
def test_music_policy_supports_campaigns_with_different_level_counts(
    fake_audio: FakeAudio, level_count: int
) -> None:
    # Arrange
    levels = tuple(LEVELS[index % len(LEVELS)] for index in range(level_count))
    game = Game(levels=levels)
    pygame.event.clear()
    expected_tracks = [f"start_music:level_{index % 3 + 1:02d}" for index in range(level_count)]

    try:
        # Act
        enter_game(game)
        for _ in range(level_count - 1):
            game.state.status = GameStatus.LEVEL_COMPLETE
            press_key(game, pygame.K_RETURN)
        tracks_before_restart = fake_audio.calls.copy()
        level_at_end = game.campaign.level_index
        current_level_at_end = game.campaign.current_level

        game.state.status = GameStatus.WON
        press_key(game, pygame.K_RETURN)
        level_after_win = game.campaign.level_index

        game.state.status = GameStatus.LOST
        press_key(game, pygame.K_r)
        tracks_after_restart = fake_audio.calls.copy()

        # Assert
        assert tracks_before_restart == ["start_music:menu", "ui_click", *expected_tracks]
        assert level_at_end == level_count - 1
        assert current_level_at_end is levels[-1]
        assert level_after_win == level_at_end
        assert tracks_after_restart == [
            "start_music:menu",
            "ui_click",
            *expected_tracks,
            "start_music:level_01",
        ]
        assert game.campaign.level_index == 0
    finally:
        if pygame.get_init():
            game.shutdown()
