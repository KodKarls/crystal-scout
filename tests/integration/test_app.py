import pygame
import pytest

from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.config import GAME_TITLE
from crystal_scout.pygame_app.display import DEFAULT_WINDOW_SIZE, DisplaySettings
from crystal_scout.pygame_app.renderer import Renderer


@pytest.fixture
def game() -> Game:
    instance = Game()
    pygame.event.clear()
    return instance


def test_game_initializes_pygame_display(game: Game) -> None:
    # Arrange / Act / Assert
    assert pygame.get_init()
    assert pygame.display.get_init()
    assert game.screen.get_size() == DEFAULT_WINDOW_SIZE
    assert pygame.display.get_caption()[0] == GAME_TITLE


def test_game_applies_display_settings() -> None:
    # Arrange
    settings = DisplaySettings(window_size=(1600, 900))

    # Act
    game = Game(display_settings=settings)

    # Assert
    assert game.display_settings == settings
    assert game.screen.get_size() == settings.window_size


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
    game = Game(display_settings=settings)

    # Assert
    assert game.display_settings == settings
    assert set_mode_args == {"size": settings.window_size, "flags": pygame.FULLSCREEN}


def test_game_initializes_runtime_components(game: Game) -> None:
    # Arrange / Act / Assert
    assert isinstance(game.state, GameState)
    assert isinstance(game.campaign.simulation, GameplaySimulation)
    assert game.campaign.simulation.state is game.state
    assert game.state is game.campaign.state
    assert isinstance(game.renderer, Renderer)
    assert game.renderer.screen is game.screen
    assert game.is_running is True


def test_quit_event_stops_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.QUIT))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


def test_escape_stops_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


def test_unrelated_event_does_not_stop_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is True


def test_r_does_not_restart_while_playing(game: Game) -> None:
    # Arrange
    original_state = game.state
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))

    # Act
    game.handle_events()

    # Assert
    assert game.state is original_state


@pytest.mark.parametrize("status", [GameStatus.WON, GameStatus.LOST])
def test_r_restarts_finished_game(game: Game, status: GameStatus) -> None:
    # Arrange
    original_campaign = game.campaign
    original_state = game.state
    original_simulation = game.campaign.simulation
    game.state.score = 40
    game.state.status = status
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))

    # Act
    game.handle_events()

    # Assert
    assert game.campaign is original_campaign
    assert game.state is not original_state
    assert game.campaign.simulation is not original_simulation
    assert game.campaign.simulation.state is game.state
    assert game.campaign.level_index == 0
    assert game.state.score == 0
    assert game.state.status is GameStatus.PLAYING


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
    def fail_update(_dt: float, _player_input: PlayerInput) -> None:
        raise RuntimeError("unexpected error")

    monkeypatch.setattr(game, "update", fail_update)

    # Act / Assert
    with pytest.raises(RuntimeError, match="unexpected error"):
        game.run()

    assert pygame.get_init() is False


def test_enter_advances_completed_level(game: Game) -> None:
    # Arrange
    game.state.status = GameStatus.LEVEL_COMPLETE
    previous_state = game.state
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))

    # Act
    game.handle_events()

    # Assert
    assert game.campaign.level_index == 1
    assert game.state is not previous_state
    assert game.state is game.campaign.state
    assert game.campaign.simulation.state is game.state


def test_game_state_reflects_campaign_changes_without_sync(game: Game) -> None:
    # Arrange
    previous_state = game.state
    game.campaign.state.status = GameStatus.LEVEL_COMPLETE

    # Act
    assert game.campaign.advance() is True

    # Assert
    assert game.state is game.campaign.state
    assert game.state is not previous_state
    assert game.campaign.simulation.state is game.state


def test_enter_does_not_advance_playing_level(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))

    # Act
    game.handle_events()

    # Assert
    assert game.campaign.level_index == 0
