import pygame

from crystal_scout.game import Game
from crystal_scout.settings import GAME_TITLE, HEIGHT, PLAYER_SIZE, WIDTH


def test_game_can_initialize_headlessly() -> None:
    # Arrange
    game = Game()

    # Act / Assert
    assert game.is_running
    assert game.screen.get_size() == (WIDTH, HEIGHT)
    assert pygame.display.get_caption()[0] == GAME_TITLE
    assert game.player == pygame.Rect(64, 112, PLAYER_SIZE, PLAYER_SIZE)


def test_game_can_exit_via_quit_event() -> None:
    # Arrange
    game = Game()
    pygame.event.post(pygame.event.Event(pygame.QUIT))

    # Act
    game.run()

    # Assert
    assert game.is_running is False
