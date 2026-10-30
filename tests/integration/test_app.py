import pygame
import pytest

from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.config import GAME_TITLE, SPLASH_DURATION_SECONDS
from crystal_scout.pygame_app.display import DEFAULT_WINDOW_SIZE, DisplaySettings
from crystal_scout.pygame_app.menu import MainMenuScreen
from crystal_scout.pygame_app.pause import PauseScreen
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.pygame_app.screens import ScreenId, ScreenManager
from crystal_scout.pygame_app.splash import SplashScreen


@pytest.fixture
def game() -> Game:
    instance = Game()
    pygame.event.clear()
    return instance


def press_key(game: Game, key: int) -> None:
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def enter_game(game: Game) -> None:
    press_key(game, pygame.K_SPACE)
    press_key(game, pygame.K_RETURN)

    assert game.screen_manager.current is ScreenId.GAMEPLAY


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


def test_game_applies_display_settings() -> None:
    # Arrange
    settings = DisplaySettings(window_size=(1600, 900))

    # Act
    instance = Game(display_settings=settings)

    # Assert
    assert instance.display_settings == settings
    assert instance.screen.get_size() == settings.window_size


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


@pytest.mark.parametrize("event_type", [pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN])
def test_splash_can_be_skipped(game: Game, event_type: int) -> None:
    # Arrange
    event = (
        pygame.event.Event(event_type, key=pygame.K_SPACE)
        if event_type == pygame.KEYDOWN
        else pygame.event.Event(event_type, button=1, pos=(10, 10))
    )
    pygame.event.post(event)

    # Act
    game.handle_events()

    # Assert
    assert game.screen_manager.current is ScreenId.MENU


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


def test_escape_pauses_gameplay_without_quitting(game: Game) -> None:
    # Arrange
    enter_game(game)
    previous_state = game.state

    # Act
    press_key(game, pygame.K_ESCAPE)

    # Assert
    assert game.screen_manager.current is ScreenId.PAUSED
    assert game.state is previous_state
    assert game.is_running is True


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


def test_menu_does_not_update_after_return_from_gameplay(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    enter_game(game)
    calls: list[float] = []
    monkeypatch.setattr(game.campaign, "update", lambda dt, _input: calls.append(dt))

    # Act
    press_key(game, pygame.K_ESCAPE)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)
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


def test_run_quits_pygame_after_unexpected_error(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    enter_game(game)

    def fail_update(_dt: float, _player_input: PlayerInput) -> None:
        raise RuntimeError("unexpected error")

    monkeypatch.setattr(game, "update", fail_update)

    # Act
    with pytest.raises(RuntimeError, match="unexpected error"):
        game.run()

    # Assert
    assert pygame.get_init() is False
