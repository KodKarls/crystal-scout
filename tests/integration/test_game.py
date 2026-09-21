import pygame
import pytest

from crystal_scout.game import Game
from crystal_scout.player import Player
from crystal_scout.settings import GAME_TITLE, HEIGHT, WIDTH


@pytest.fixture
def game() -> Game:
    instance = Game()

    pygame.event.clear()

    return instance


def test_game_initializes_pygame_and_player(game: Game) -> None:
    # Arrange / Act / Assert
    assert pygame.get_init()
    assert pygame.display.get_init()

    assert game.screen.get_size() == (WIDTH, HEIGHT)
    assert pygame.display.get_caption()[0] == GAME_TITLE

    assert isinstance(game.player, Player)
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


def test_other_key_does_not_stop_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is True


def test_run_quits_pygame_after_normal_shutdown(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.QUIT))

    # Act
    game.run()

    # Assert
    assert pygame.get_init() is False
