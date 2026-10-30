from pathlib import Path

import pygame
import pytest

from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.display import DisplaySettings
from crystal_scout.pygame_app.preferences import Preferences, PreferencesStore
from crystal_scout.pygame_app.screens import ScreenId
from crystal_scout.pygame_app.settings import SettingsAction, SettingsScreen


def press(game: Game, key: int) -> None:
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def click(game: Game, position: tuple[int, int]) -> None:
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=position))
    game.handle_events()


def open_settings_from_menu(game: Game) -> None:
    press(game, pygame.K_SPACE)
    click(game, game.main_menu_screen.settings_button.rect.center)


def test_settings_controls_support_keyboard_and_pointer() -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface((1280, 720))
    settings = SettingsScreen(surface, Preferences(), ((1280, 720), (1600, 900)))

    # Act
    resolution_action = settings.handle_event(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
    )
    selected_resolution = settings.display_settings.window_size

    settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
    fullscreen_action = settings.handle_event(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
    )
    selected_fullscreen = settings.display_settings.fullscreen

    settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
    music_action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    selected_music_volume = settings.music_slider.value

    settings.resize(pygame.Surface((1920, 1080)))
    resized_selector = settings.resolution_selector.rect.size
    back_action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    # Assert
    assert resolution_action is SettingsAction.DISPLAY
    assert selected_resolution == (1600, 900)
    assert fullscreen_action is SettingsAction.DISPLAY
    assert selected_fullscreen is True
    assert music_action is SettingsAction.MUSIC
    assert selected_music_volume == pytest.approx(0.95)
    assert resized_selector == (675, 90)
    assert back_action is SettingsAction.BACK


def test_settings_menu_changes_volume_and_persists(tmp_path: Path) -> None:
    # Arrange
    settings_path = tmp_path / "settings.json"
    game = Game(settings_path=settings_path)
    pygame.event.clear()
    open_settings_from_menu(game)
    music_position = game.settings_screen.music_slider.rect.center
    sfx_position = game.settings_screen.sfx_slider.rect.topleft

    # Act
    opened_screen = game.screen_manager.current
    click(game, music_position)
    click(game, sfx_position)
    chosen_preferences = game.preferences
    applied_music = game.audio.music_volume
    applied_sfx = game.audio.sfx_volume
    saved_preferences = PreferencesStore(settings_path).load()

    press(game, pygame.K_ESCAPE)
    return_screen = game.screen_manager.current
    game.shutdown()

    next_game = Game(settings_path=settings_path)
    loaded_preferences = next_game.preferences
    next_game.shutdown()

    # Assert
    assert opened_screen is ScreenId.SETTINGS
    assert chosen_preferences.music_volume == pytest.approx(0.5)
    assert chosen_preferences.sfx_volume == pytest.approx(0.0)
    assert applied_music == pytest.approx(0.5)
    assert applied_sfx == pytest.approx(0.0)
    assert saved_preferences == chosen_preferences
    assert return_screen is ScreenId.MENU
    assert loaded_preferences.music_volume == pytest.approx(0.5)
    assert loaded_preferences.sfx_volume == pytest.approx(0.0)


def test_settings_from_pause_never_advance_simulation(tmp_path: Path) -> None:
    # Arrange
    game = Game(settings_path=tmp_path / "settings.json")
    pygame.event.clear()
    press(game, pygame.K_SPACE)
    press(game, pygame.K_RETURN)
    game.update(0.2, PlayerInput())
    time_before = game.state.time_left
    animation_before = game._animation_time
    original_state = game.state

    # Act
    press(game, pygame.K_p)
    click(game, game.pause_screen.settings_button.rect.center)
    opened_screen = game.screen_manager.current
    game.update(20.0, PlayerInput(1, 0))
    press(game, pygame.K_ESCAPE)
    paused_screen = game.screen_manager.current
    time_after = game.state.time_left
    animation_after = game._animation_time
    same_state = game.state is original_state
    music_paused = game.audio._music_paused
    press(game, pygame.K_p)
    resumed_screen = game.screen_manager.current
    music_resumed = not game.audio._music_paused

    # Assert
    assert opened_screen is ScreenId.SETTINGS
    assert paused_screen is ScreenId.PAUSED
    assert same_state
    assert time_after == time_before
    assert animation_after == animation_before
    assert music_paused
    assert resumed_screen is ScreenId.GAMEPLAY
    assert music_resumed


def test_resolution_change_rebinds_all_viewports(tmp_path: Path) -> None:
    # Arrange
    settings_path = tmp_path / "settings.json"
    game = Game(settings_path=settings_path)
    pygame.event.clear()
    open_settings_from_menu(game)
    new_mode = DisplaySettings((1600, 900))

    # Act
    game._apply_display_settings(new_mode)
    saved_mode = PreferencesStore(settings_path).load().display

    # Assert
    assert game.display_settings == new_mode
    assert game.renderer.screen is game.screen
    assert game.renderer.layout.screen_size == (1600, 900)
    assert game.main_menu_screen.screen is game.screen
    assert game.pause_screen.screen is game.screen
    assert game.settings_screen.screen is game.screen
    assert game.instructions_screen.screen is game.screen
    assert game.splash_screen.screen is game.screen
    assert game.settings_screen.back_button.rect.centerx == 800
    assert saved_mode == new_mode


def test_failed_display_mode_keeps_previous_configuration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game = Game(settings_path=tmp_path / "settings.json")
    pygame.event.clear()
    open_settings_from_menu(game)
    original = game.display_settings
    real_set_mode = pygame.display.set_mode

    def set_mode(size: tuple[int, int], flags: int = 0) -> pygame.Surface:
        if size == (1600, 900):
            raise pygame.error("Unsupported mode")
        return real_set_mode(size, flags=flags)

    monkeypatch.setattr(pygame.display, "set_mode", set_mode)

    # Act
    game._apply_display_settings(DisplaySettings((1600, 900)))

    # Assert
    assert game.display_settings == original
    assert game.settings_screen.display_settings == original
    assert "niedostępny" in game.settings_screen.message
    assert game.renderer.screen is game.screen
