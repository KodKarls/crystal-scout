from types import SimpleNamespace
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.game import Game
from crystal_scout.settings import BACKGROUND_COLOR, PLAYER_COLOR


def make_game() -> Game:
    game = Game.__new__(Game)
    game.is_running = True

    return game


def test_quit_event_stops_game(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    game = make_game()
    event = SimpleNamespace(type=pygame.QUIT)

    monkeypatch.setattr(pygame.event, "get", lambda: [event])

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


def test_escape_stops_game(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    game = make_game()
    event = SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_ESCAPE)

    monkeypatch.setattr(pygame.event, "get", lambda: [event])

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


@pytest.mark.parametrize(
    "event",
    [
        SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_a),
        SimpleNamespace(type=pygame.MOUSEMOTION),
    ],
)
def test_unrelated_event_does_not_stop_game(
    monkeypatch: pytest.MonkeyPatch, event: SimpleNamespace
) -> None:
    # Arrange
    game = make_game()

    monkeypatch.setattr(pygame.event, "get", lambda: [event])

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is True


def test_draw_renders_background_and_player(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    game = make_game()
    game.screen = Mock()
    game.player = Mock()

    draw_rect = Mock()
    monkeypatch.setattr(pygame.draw, "rect", draw_rect)

    # Act
    game.draw()

    # Assert
    game.screen.fill.assert_called_once_with(BACKGROUND_COLOR)
    draw_rect.assert_called_once_with(game.screen, PLAYER_COLOR, game.player)
