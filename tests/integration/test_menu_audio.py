import pygame

from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.screens import ScreenId
from tests.integration.fakes import FakeAudio
from tests.integration.helpers import press_key


def test_splash_skip_starts_menu_music_once(game_with_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_with_audio

    # Act
    press_key(game, pygame.K_SPACE)
    game.update(5.0, PlayerInput())

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert audio.calls == ["start_music:menu"]


def test_splash_timeout_starts_menu_music(game_with_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_with_audio

    # Act
    game.update(3.0, PlayerInput())

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert audio.calls == ["start_music:menu"]


def test_instructions_button_and_back_play_click(
    game_with_audio: tuple[Game, FakeAudio],
) -> None:
    # Arrange
    game, audio = game_with_audio
    press_key(game, pygame.K_SPACE)
    audio.calls.clear()

    # Act
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)
    press_key(game, pygame.K_ESCAPE)

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert audio.calls == ["ui_click", "ui_click", "start_music:menu"]


def test_start_game_switches_music_after_click(game_with_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_with_audio
    press_key(game, pygame.K_SPACE)
    audio.calls.clear()

    # Act
    press_key(game, pygame.K_RETURN)

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert audio.calls == ["ui_click", "start_music:level_01"]


def test_quit_menu_plays_click(game_with_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_with_audio
    press_key(game, pygame.K_SPACE)
    audio.calls.clear()
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_DOWN)

    # Act
    press_key(game, pygame.K_RETURN)

    # Assert
    assert game.is_running is False
    assert audio.calls == ["ui_click"]
