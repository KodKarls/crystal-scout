import os
from pathlib import Path

import pygame
import pytest

from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.config import GAME_TITLE
from crystal_scout.pygame_app.display import RESOLUTION_PRESETS, DisplaySettings
from crystal_scout.pygame_app.preferences import Preferences, PreferencesStore
from crystal_scout.pygame_app.screens import ScreenId
from crystal_scout.pygame_app.settings import SettingsAction, SettingsScreen
from tests.integration.helpers import click, press_key


def open_settings_from_menu(game: Game) -> None:
    press_key(game, pygame.K_SPACE)
    click(game, game.main_menu_screen.settings_button.rect.center)


def test_settings_keyboard_controls_update_values_and_resize() -> None:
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


@pytest.mark.usefixtures("fake_audio")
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

    press_key(game, pygame.K_ESCAPE)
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


@pytest.mark.usefixtures("fake_audio")
def test_settings_from_pause_never_advance_simulation(tmp_path: Path) -> None:
    # Arrange
    game = Game(settings_path=tmp_path / "settings.json")
    pygame.event.clear()
    press_key(game, pygame.K_SPACE)
    press_key(game, pygame.K_RETURN)
    game.update(0.2, PlayerInput())
    time_before = game.state.time_left
    animation_before = game._animation_time
    original_state = game.state

    # Act
    press_key(game, pygame.K_p)
    click(game, game.pause_screen.settings_button.rect.center)
    opened_screen = game.screen_manager.current
    game.update(20.0, PlayerInput(1, 0))
    press_key(game, pygame.K_ESCAPE)
    paused_screen = game.screen_manager.current
    time_after = game.state.time_left
    animation_after = game._animation_time
    same_state = game.state is original_state
    music_paused = game.audio._music_paused
    press_key(game, pygame.K_p)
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


@pytest.mark.usefixtures("fake_audio")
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


@pytest.mark.usefixtures("fake_audio")
def test_small_desktop_keeps_all_resolution_options(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    monkeypatch.setattr(pygame.display, "get_desktop_sizes", lambda: [(1366, 768)])
    game = Game(settings_path=tmp_path / "settings.json")
    pygame.event.clear()
    open_settings_from_menu(game)
    expected_sizes = RESOLUTION_PRESETS
    selected_sizes = []
    window_sizes = []

    # Act
    press_key(game, pygame.K_LEFT)
    press_key(game, pygame.K_LEFT)
    for index in range(len(expected_sizes)):
        if index:
            press_key(game, pygame.K_RIGHT)
        selected_sizes.append(game.display_settings.window_size)
        window_sizes.append(game.screen.get_size())
    saved_mode = game.preferences_store.load().display

    # Assert
    assert game.settings_screen.resolutions == expected_sizes
    assert tuple(selected_sizes) == expected_sizes
    assert window_sizes[:2] == [(960, 540), (1024, 576)]
    assert all(width <= 1334 and height <= 688 for width, height in window_sizes)
    assert game.settings_screen.display_settings == saved_mode
    assert saved_mode == DisplaySettings((2560, 1440))


@pytest.mark.parametrize("previous_mode", [None, "windowed", "fullscreen"])
def test_windowed_mode_creates_centered_window(
    monkeypatch: pytest.MonkeyPatch, previous_mode: str | None
) -> None:
    # Arrange
    pygame.init()
    if previous_mode is not None:
        flags = pygame.FULLSCREEN if previous_mode == "fullscreen" else 0
        pygame.display.set_mode((960, 540), flags=flags)
    monkeypatch.setenv("SDL_VIDEO_CENTERED", "0")
    monkeypatch.setattr(pygame.display, "get_desktop_sizes", lambda: [(1920, 1080)])
    calls: list[str] = []
    mode_calls: list[tuple[tuple[int, int], int, int, str | None]] = []
    real_quit = pygame.display.quit
    real_init = pygame.display.init
    real_set_mode = pygame.display.set_mode

    def quit_display() -> None:
        calls.append("quit")
        real_quit()

    def init_display() -> None:
        calls.append("init")
        real_init()

    def set_mode(size: tuple[int, int], flags: int = 0, display: int = 0) -> pygame.Surface:
        calls.append("set_mode")
        mode_calls.append((size, flags, display, os.environ.get("SDL_VIDEO_CENTERED")))

        return real_set_mode(size, flags=flags, display=display)

    monkeypatch.setattr(pygame.display, "quit", quit_display)
    monkeypatch.setattr(pygame.display, "init", init_display)
    monkeypatch.setattr(pygame.display, "set_mode", set_mode)
    settings = DisplaySettings((2560, 1440))
    expected_calls = ["set_mode"] if previous_mode is None else ["quit", "init", "set_mode"]

    # Act
    surface = Game._set_display_mode(settings)

    # Assert
    assert calls == expected_calls
    assert mode_calls == [((1777, 1000), 0, 0, "1")]
    assert surface.get_size() == (1777, 1000)
    assert pygame.display.get_caption()[0] == GAME_TITLE


@pytest.mark.usefixtures("fake_audio")
def test_unavailable_saved_display_mode_uses_defaults_but_keeps_other_preferences(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    settings_path = tmp_path / "settings.json"
    saved_preferences = Preferences(
        display=DisplaySettings((1600, 900), fullscreen=True),
        music_volume=0.4,
        language="pl",
    )
    PreferencesStore(settings_path).save(saved_preferences)
    real_set_mode = pygame.display.set_mode

    def set_mode(size: tuple[int, int], flags: int = 0, display: int = 0) -> pygame.Surface:
        if size == (1600, 900):
            raise pygame.error("Saved mode is unavailable")

        return real_set_mode(size, flags=flags, display=display)

    monkeypatch.setattr(pygame.display, "set_mode", set_mode)

    # Act
    game = Game(settings_path=settings_path)
    active_preferences = game.preferences
    screen_size = game.screen.get_size()
    game.shutdown()

    # Assert
    assert active_preferences.display == DisplaySettings()
    assert screen_size == DisplaySettings().window_size
    assert active_preferences.language == "pl"
    assert active_preferences.music_volume == pytest.approx(0.4)
    assert PreferencesStore(settings_path).load() == saved_preferences


@pytest.mark.usefixtures("fake_audio")
def test_reapplying_active_resolution_does_not_recreate_surface_or_save(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    original_surface = game.screen
    saves: list[Preferences] = []
    monkeypatch.setattr(game.preferences_store, "save", saves.append)

    def unexpected_set_mode(*_args: object, **_kwargs: object) -> pygame.Surface:
        raise AssertionError("Active display mode must not be recreated")

    monkeypatch.setattr(pygame.display, "set_mode", unexpected_set_mode)

    # Act
    game._apply_display_settings(game.display_settings)

    # Assert
    assert game.screen is original_surface
    assert saves == []


@pytest.mark.usefixtures("fake_audio")
def test_failed_display_mode_keeps_previous_configuration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game = Game(settings_path=tmp_path / "settings.json")
    pygame.event.clear()
    open_settings_from_menu(game)
    original = game.display_settings
    previous_preferences = game.preferences
    saves: list[Preferences] = []
    monkeypatch.setattr(game.preferences_store, "save", saves.append)
    real_set_mode = pygame.display.set_mode

    def set_mode(size: tuple[int, int], flags: int = 0, display: int = 0) -> pygame.Surface:
        if size == (1600, 900):
            raise pygame.error("Unsupported mode")

        return real_set_mode(size, flags=flags, display=display)

    monkeypatch.setattr(pygame.display, "set_mode", set_mode)

    # Act
    game._apply_display_settings(DisplaySettings((1600, 900)))

    # Assert
    assert game.display_settings == original
    assert game.preferences == previous_preferences
    assert game.screen.get_size() == original.window_size
    assert saves == []
    assert game.settings_screen.display_settings == original
    assert game.settings_screen.message == game.localizer.text("settings.display_unavailable")
    assert game.renderer.screen is game.screen


@pytest.mark.usefixtures("fake_audio")
def test_language_flags_change_all_screens_immediately_and_are_saved(tmp_path: Path) -> None:
    # Arrange
    settings_path = tmp_path / "settings.json"
    PreferencesStore(settings_path).save(Preferences(language="pl"))
    game = Game(settings_path=settings_path)
    pygame.event.clear()
    open_settings_from_menu(game)
    selector = game.settings_screen.language_selector
    initial_language = selector.language
    right_flag = selector._tiles()[1].center

    # Act
    click(game, right_flag)
    saved_language = PreferencesStore(settings_path).load().language
    current_screen = game.screen_manager.current
    selected_language = game.preferences.language
    localizer_language = game.localizer.language
    settings_back_label = game.settings_screen.back_button.label
    menu_start_label = game.main_menu_screen.start_button.label
    instructions_back_label = game.instructions_screen.back_button.label
    pause_resume_label = game.pause_screen.resume_button.label
    same_renderer_localizer = game.renderer.localizer is game.localizer
    same_hud_localizer = game.renderer.hud.localizer is game.localizer
    game.shutdown()

    next_game = Game(settings_path=settings_path)
    reloaded_language = next_game.localizer.language
    reloaded_flag = next_game.settings_screen.language_selector.language
    next_game.shutdown()

    # Assert
    assert initial_language == "pl"
    assert current_screen is ScreenId.SETTINGS
    assert selected_language == "en"
    assert localizer_language == "en"
    assert settings_back_label == "BACK"
    assert menu_start_label == "NEW GAME"
    assert instructions_back_label == "BACK TO MENU"
    assert pause_resume_label == "RESUME"
    assert same_renderer_localizer
    assert same_hud_localizer
    assert saved_language == "en"
    assert reloaded_language == "en"
    assert reloaded_flag == "en"


@pytest.mark.usefixtures("fake_audio")
def test_language_switch_while_paused_keeps_campaign_and_audio_state(tmp_path: Path) -> None:
    # Arrange
    settings_path = tmp_path / "settings.json"
    PreferencesStore(settings_path).save(Preferences(language="pl"))
    game = Game(settings_path=settings_path)
    pygame.event.clear()
    press_key(game, pygame.K_SPACE)
    press_key(game, pygame.K_RETURN)
    game.update(0.2, PlayerInput())
    press_key(game, pygame.K_p)
    click(game, game.pause_screen.settings_button.rect.center)
    state_before = game.state
    snapshot = (
        game.state.score,
        game.state.time_left,
        game.state.player.energy,
        game._animation_time,
        game.campaign.level_index,
    )
    english_flag = game.settings_screen.language_selector._tiles()[1].center

    # Act
    click(game, english_flag)
    game.update(5.0, PlayerInput(1, 0))
    press_key(game, pygame.K_ESCAPE)
    state_after = game.state
    after = (
        game.state.score,
        game.state.time_left,
        game.state.player.energy,
        game._animation_time,
        game.campaign.level_index,
    )
    current_screen = game.screen_manager.current
    resume_label = game.pause_screen.resume_button.label
    music_paused = game.audio._music_paused
    game.shutdown()

    # Assert
    assert state_after is state_before
    assert after == snapshot
    assert current_screen is ScreenId.PAUSED
    assert resume_label == "RESUME"
    assert music_paused


@pytest.mark.usefixtures("fake_audio")
def test_switching_to_selected_language_twice_saves_once(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    saves: list[Preferences] = []
    monkeypatch.setattr(game.preferences_store, "save", saves.append)
    selected_language = "pl" if game.preferences.language == "en" else "en"

    # Act
    game._apply_language(selected_language)
    game._apply_language(selected_language)

    # Assert
    assert game.preferences.language == selected_language
    assert game.localizer.language == selected_language
    assert game.main_menu_screen.start_button.label == game.localizer.text("menu.start")
    assert game.settings_screen.back_button.label == game.localizer.text("settings.back")
    assert saves == [game.preferences]


@pytest.mark.usefixtures("fake_audio")
def test_unchanged_volume_settings_do_not_write_preferences(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    saves: list[Preferences] = []
    monkeypatch.setattr(game.preferences_store, "save", saves.append)
    old_preferences = game.preferences

    # Act
    game._handle_settings_action(SettingsAction.MUSIC)
    game._handle_settings_action(SettingsAction.SFX)

    # Assert
    assert saves == []
    assert game.preferences is old_preferences


def test_language_flags_support_keyboard_and_resize() -> None:
    # Arrange
    pygame.init()
    settings = SettingsScreen(pygame.Surface((1280, 720)), Preferences(), ((1280, 720),))
    initial_language = settings.language_selector.language

    # Act
    for _ in range(4):
        settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))

    polish_action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    polish_language = settings.language_selector.language

    english_action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
    english_language = settings.language_selector.language

    settings.resize(pygame.Surface((1920, 1080)))
    settings.draw()
    resized_dimensions = settings.language_selector.rect.size

    # Assert
    assert initial_language == "en"
    assert polish_action is SettingsAction.LANGUAGE
    assert polish_language == "pl"
    assert english_action is SettingsAction.LANGUAGE
    assert english_language == "en"
    assert resized_dimensions == (675, 96)
