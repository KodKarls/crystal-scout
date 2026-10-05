import pygame
import pytest

from crystal_scout.crystal import Crystal
from crystal_scout.gameplay.config import POINTS_PER_CRYSTAL
from crystal_scout.gameplay.geometry import Vec2
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.player import Player, PlayerInput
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
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.wall import Wall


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


def test_game_creates_initial_world(game: Game) -> None:
    # Arrange / Act / Assert
    assert isinstance(game.state, GameState)
    assert isinstance(game.state.player, Player)

    assert len(game.state.crystals) == 5
    assert all(isinstance(crystal, Crystal) for crystal in game.state.crystals)
    assert game.state.total_crystals == 5

    assert len(game.state.walls) == 3
    assert all(isinstance(wall, Wall) for wall in game.state.walls)

    assert isinstance(game.simulation, GameplaySimulation)
    assert game.simulation.state is game.state

    assert isinstance(game.renderer, Renderer)
    assert isinstance(game.renderer.hud, Hud)

    assert game.state.score == 0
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


def test_game_collects_crystal_and_updates_score(game: Game) -> None:
    # Arrange
    crystal = game.state.crystals[0]
    game.state.player.position = Vec2(*crystal.rect.topleft)
    game.state.player.rect.topleft = crystal.rect.topleft

    # Act
    game.update(0.0, PlayerInput())

    # Assert
    assert crystal not in game.state.crystals
    assert len(game.state.crystals) == 4
    assert game.state.score == POINTS_PER_CRYSTAL


def test_update_does_not_collect_crystal_without_collision(game: Game) -> None:
    # Arrange
    crystals_before = game.state.crystals.copy()

    # Act
    game.update(0.0, PlayerInput())

    # Assert
    assert game.state.crystals == crystals_before
    assert game.state.score == 0


def test_draw_renders_world(game: Game) -> None:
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
