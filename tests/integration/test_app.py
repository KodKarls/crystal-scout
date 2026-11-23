from pathlib import Path

import pygame
import pytest

from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.audio import AudioManager
from crystal_scout.pygame_app.config import GAME_TITLE, SPLASH_DURATION_SECONDS
from crystal_scout.pygame_app.display import DEFAULT_WINDOW_SIZE, DisplaySettings
from crystal_scout.pygame_app.menu import MainMenuScreen
from crystal_scout.pygame_app.pause import PauseScreen
from crystal_scout.pygame_app.player_visual import Facing, PlayerAnimation
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.pygame_app.screens import ScreenId, ScreenManager
from crystal_scout.pygame_app.splash import SplashScreen
from tests.integration.helpers import enter_game, press_key


def test_game_initializes_pygame_display(game: Game) -> None:
    # Arrange
    expected_size = DEFAULT_WINDOW_SIZE

    # Act
    actual_size = game.screen.get_size()
    actual_title = pygame.display.get_caption()[0]

    # Assert
    assert pygame.get_init()
    assert pygame.display.get_init()
    assert actual_size == expected_size
    assert actual_title == GAME_TITLE


def test_real_audio_pause_resume_in_full_game(tmp_path: Path) -> None:
    """Verify the real AudioManager integration with Game."""

    # Arrange
    instance = Game(settings_path=tmp_path / "settings.json")

    # Act / Assert
    try:
        assert isinstance(instance.audio, AudioManager)
        assert instance.audio.enabled

        # Enter gameplay and start the real music backend.
        enter_game(instance)
        assert instance.audio._music_playing is True

        # Pause the game and its music.
        press_key(instance, pygame.K_p)
        assert instance.audio._music_paused is True

        # Resume the game and its music.
        press_key(instance, pygame.K_p)
        assert instance.audio._music_paused is False

    finally:
        instance.shutdown()

    assert pygame.mixer.get_init() is None


@pytest.mark.usefixtures("fake_audio")
def test_game_applies_display_settings() -> None:
    # Arrange
    settings = DisplaySettings(window_size=(1600, 900))

    # Act
    instance = Game(display_settings=settings)

    # Assert
    assert instance.display_settings == settings
    assert instance.screen.get_size() == settings.window_size


@pytest.mark.usefixtures("fake_audio")
def test_game_applies_fullscreen_display_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    set_mode_args: dict[str, object] = {}

    def fake_set_mode(size: tuple[int, int], flags: int = 0) -> pygame.Surface:
        set_mode_args["size"] = size
        set_mode_args["flags"] = flags

        return pygame.Surface(size)

    monkeypatch.setattr(pygame.display, "set_mode", fake_set_mode)
    settings = DisplaySettings(window_size=(1280, 720), fullscreen=True)

    # Act
    instance = Game(display_settings=settings)

    # Assert
    assert instance.display_settings == settings
    assert set_mode_args == {"size": settings.window_size, "flags": pygame.FULLSCREEN}


def test_game_initializes_runtime_components(game: Game) -> None:
    # Arrange
    expected_screen = game.screen

    # Act
    current_screen = game.screen_manager.current

    # Assert
    assert isinstance(game.state, GameState)
    assert isinstance(game.campaign.simulation, GameplaySimulation)
    assert game.campaign.simulation.state is game.state
    assert game.state is game.campaign.state
    assert isinstance(game.renderer, Renderer)
    assert isinstance(game.splash_screen, SplashScreen)
    assert isinstance(game.main_menu_screen, MainMenuScreen)
    assert isinstance(game.pause_screen, PauseScreen)
    assert isinstance(game.screen_manager, ScreenManager)
    assert game.renderer.screen is expected_screen
    assert game.splash_screen.screen is expected_screen
    assert game.main_menu_screen.screen is expected_screen
    assert current_screen is ScreenId.SPLASH
    assert game.is_running is True


def test_quit_event_stops_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.QUIT))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


def test_splash_auto_advances_without_blocking(game: Game) -> None:
    # Arrange
    player_input = PlayerInput()

    # Act
    game.update(SPLASH_DURATION_SECONDS - 0.1, player_input)
    screen_before_timeout = game.screen_manager.current
    game.update(0.1, player_input)

    # Assert
    assert screen_before_timeout is ScreenId.SPLASH
    assert game.screen_manager.current is ScreenId.MENU


def test_splash_can_be_skipped_by_mouse(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(10, 10)))

    # Act
    game.handle_events()

    # Assert
    assert game.screen_manager.current is ScreenId.MENU


def test_switching_from_splash_does_not_forward_queued_keys_to_menu(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    # Act
    game.handle_events()
    screen_after_input = game.screen_manager.current
    running_after_input = game.is_running
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    game.handle_events()

    # Assert
    assert screen_after_input is ScreenId.MENU
    assert running_after_input is True
    assert game.is_running is False


def test_menu_enter_begins_fresh_campaign(game: Game) -> None:
    # Arrange
    previous_campaign = game.campaign
    previous_state = game.state

    # Act
    enter_game(game)

    # Assert
    assert game.campaign is previous_campaign
    assert game.state is not previous_state
    assert game.campaign.level_index == 0
    assert game.state.status is GameStatus.PLAYING


def test_enter_from_menu_restarts_campaign(game: Game) -> None:
    # Arrange
    enter_game(game)
    game.state.score = 40

    # Act
    press_key(game, pygame.K_ESCAPE)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)
    press_key(game, pygame.K_RETURN)

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert game.state.score == 0
    assert game.campaign.level_index == 0


def test_menu_escape_stops_game(game: Game) -> None:
    # Arrange
    press_key(game, pygame.K_SPACE)

    # Act
    press_key(game, pygame.K_ESCAPE)

    # Assert
    assert game.is_running is False


def test_unrelated_event_does_not_stop_game(game: Game) -> None:
    # Arrange
    press_key(game, pygame.K_SPACE)

    # Act
    press_key(game, pygame.K_a)

    # Assert
    assert game.is_running is True
    assert game.screen_manager.current is ScreenId.MENU


def test_splash_and_menu_do_not_update_simulation(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    calls: list[float] = []
    monkeypatch.setattr(game.campaign, "update", lambda dt, _input: calls.append(dt))

    # Act
    game.update(0.2, PlayerInput(1, 0))
    press_key(game, pygame.K_SPACE)
    game.update(0.2, PlayerInput(1, 0))

    # Assert
    assert calls == []


def test_gameplay_only_updates_while_playing(game: Game, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    enter_game(game)
    calls: list[float] = []
    monkeypatch.setattr(game.campaign, "update", lambda dt, _input: calls.append(dt))

    # Act
    game.update(0.2, PlayerInput())
    game.state.status = GameStatus.LEVEL_COMPLETE
    game.update(0.2, PlayerInput())

    # Assert
    assert calls == [0.2]


def test_r_does_not_restart_while_playing(game: Game) -> None:
    # Arrange
    enter_game(game)
    previous_state = game.state

    # Act
    press_key(game, pygame.K_r)

    # Assert
    assert game.state is previous_state


@pytest.mark.parametrize("status", [GameStatus.WON, GameStatus.LOST])
def test_r_restarts_finished_game(game: Game, status: GameStatus) -> None:
    # Arrange
    enter_game(game)
    previous_campaign = game.campaign
    previous_state = game.state
    previous_simulation = game.campaign.simulation
    game.state.score = 40
    game.state.status = status

    # Act
    press_key(game, pygame.K_r)

    # Assert
    assert game.campaign is previous_campaign
    assert game.state is not previous_state
    assert game.campaign.simulation is not previous_simulation
    assert game.campaign.simulation.state is game.state
    assert game.campaign.level_index == 0
    assert game.state.score == 0
    assert game.state.status is GameStatus.PLAYING


def test_enter_advances_completed_level(game: Game) -> None:
    # Arrange
    enter_game(game)
    game.state.status = GameStatus.LEVEL_COMPLETE
    previous_state = game.state

    # Act
    press_key(game, pygame.K_RETURN)

    # Assert
    assert game.campaign.level_index == 1
    assert game.state is not previous_state
    assert game.state is game.campaign.state
    assert game.campaign.simulation.state is game.state


def test_game_state_reflects_campaign_changes_without_sync(game: Game) -> None:
    # Arrange
    enter_game(game)
    previous_state = game.state
    game.campaign.state.status = GameStatus.LEVEL_COMPLETE

    # Act
    advanced = game.campaign.advance()

    # Assert
    assert advanced is True
    assert game.state is game.campaign.state
    assert game.state is not previous_state
    assert game.campaign.simulation.state is game.state


def test_enter_does_not_advance_playing_level(game: Game) -> None:
    # Arrange
    enter_game(game)

    # Act
    press_key(game, pygame.K_RETURN)

    # Assert
    assert game.campaign.level_index == 0


def test_draw_uses_correct_screen(game: Game, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    calls: list[str] = []
    monkeypatch.setattr(game.splash_screen, "draw", lambda: calls.append("splash"))
    monkeypatch.setattr(game.main_menu_screen, "draw", lambda: calls.append("menu"))
    monkeypatch.setattr(game.renderer, "render", lambda *_args, **_kwargs: calls.append("game"))

    # Act
    game.draw()
    press_key(game, pygame.K_SPACE)
    game.draw()
    press_key(game, pygame.K_RETURN)
    game.draw()

    # Assert
    assert calls == ["splash", "menu", "game"]


def test_run_quits_pygame_after_normal_shutdown(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.QUIT))

    # Act
    game.run()

    # Assert
    assert pygame.get_init() is False


def test_restart_reinitialized_player_walk_animation(game: Game) -> None:
    # Arrange
    enter_game(game)
    game.draw()
    game.update(0.1, PlayerInput(-1, 0))
    game.draw()
    assert game.renderer._player_visual.animation is PlayerAnimation.WALK
    game.state.status = GameStatus.LOST

    # Act
    press_key(game, pygame.K_r)
    game.draw()

    # Assert
    assert game.renderer._player_visual.animation is PlayerAnimation.IDLE
    assert game.renderer._player_visual.facing is Facing.RIGHT
    assert game._animation_time == 0.0


def test_next_level_reinitialized_visual_pose_and_facing(game: Game) -> None:
    # Arrange
    enter_game(game)
    game.draw()
    game.update(0.1, PlayerInput(-1, 0))
    game.draw()
    assert game.renderer._player_visual.animation is PlayerAnimation.WALK
    game.state.status = GameStatus.LEVEL_COMPLETE

    # Act
    press_key(game, pygame.K_RETURN)
    game.draw()

    # Assert
    assert game.campaign.level_index == 1
    assert game.renderer._player_visual.animation is PlayerAnimation.IDLE
    assert game.renderer._player_visual.facing is Facing.RIGHT
    assert game._animation_time == 0.0
