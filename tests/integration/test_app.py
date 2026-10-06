import pygame
import pytest

from crystal_scout.gameplay.config import POINTS_PER_CRYSTAL
from crystal_scout.gameplay.geometry import Vec2
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.config import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    GAME_TITLE,
    HEIGHT,
    HUD_BACKGROUND_COLOR,
    PLAYER_COLOR,
    WALL_COLOR,
    WIDTH,
)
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
    assert game.screen.get_size() == (WIDTH, HEIGHT)
    assert pygame.display.get_caption()[0] == GAME_TITLE


def test_game_wires_gameplay_and_renderer(game: Game) -> None:
    # Arrange / Act / Assert
    assert isinstance(game.state, GameState)
    assert isinstance(game.simulation, GameplaySimulation)
    assert game.simulation.state is game.state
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


def test_game_update_runs_gameplay_simulation(game: Game) -> None:
    # Arrange
    crystal = game.state.crystals[0]
    game.state.player.position = Vec2(*crystal.rect.topleft)
    game.state.player.rect.topleft = crystal.rect.topleft

    # Act
    game.update(0.0, PlayerInput())

    # Assert
    assert crystal not in game.state.crystals
    assert game.state.score == POINTS_PER_CRYSTAL


def test_game_draw_renders_world(game: Game) -> None:
    # Arrange / Act
    game.draw()

    # Assert
    assert game.screen.get_at((WIDTH - 1, HEIGHT - 1))[:3] == BACKGROUND_COLOR
    assert game.screen.get_at(game.state.player.rect.center)[:3] == PLAYER_COLOR
    assert game.screen.get_at(game.state.crystals[0].rect.center)[:3] == CRYSTAL_COLOR
    assert game.screen.get_at(game.state.walls[0].rect.center)[:3] == WALL_COLOR
    assert game.screen.get_at((WIDTH - 1, 0))[:3] == HUD_BACKGROUND_COLOR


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
