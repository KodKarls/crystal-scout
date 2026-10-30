from dataclasses import dataclass, field

import pygame
import pytest

import crystal_scout.pygame_app.app as app_module
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.screens import ScreenId


@dataclass
class FakeAudio:
    calls: list[str] = field(default_factory=list)

    def set_music_volume(self, volume: float) -> None:
        self.music_volume = volume

    def set_sfx_volume(self, volume: float) -> None:
        self.sfx_volume = volume

    def play_sound(self, name: str) -> None:
        self.calls.append(f"sound:{name}")

    def start_music(self, name: str) -> None:
        self.calls.append(f"music:{name}")

    def shutdown(self) -> None:
        self.calls.append("shutdown")


@pytest.fixture
def game_with_audio(monkeypatch: pytest.MonkeyPatch) -> tuple[Game, FakeAudio]:
    audio = FakeAudio()
    monkeypatch.setattr(app_module, "AudioManager", lambda: audio)
    game = Game()
    pygame.event.clear()

    return game, audio


def press_key(game: Game, key: int) -> None:
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def test_splash_skip_starts_menu_music_once(game_with_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_with_audio

    # Act
    press_key(game, pygame.K_SPACE)
    game.update(5.0, app_module.PlayerInput())

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert audio.calls == ["music:menu"]


def test_splash_timeout_starts_menu_music(game_with_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_with_audio

    # Act
    game.update(3.0, app_module.PlayerInput())

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert audio.calls == ["music:menu"]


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
    assert audio.calls == ["sound:ui_click", "sound:ui_click", "music:menu"]


def test_start_game_switches_music_after_click(game_with_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_with_audio
    press_key(game, pygame.K_SPACE)
    audio.calls.clear()

    # Act
    press_key(game, pygame.K_RETURN)

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert audio.calls == ["sound:ui_click", "music:level_01"]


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
    assert audio.calls == ["sound:ui_click"]
