from types import SimpleNamespace
from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.renderer import Renderer


def make_game() -> Game:
    game = Game.__new__(Game)
    game.is_running = True
    game.state = GameState(crystals=[], walls=[])
    game.simulation = cast(GameplaySimulation, Mock(spec=GameplaySimulation))
    game.renderer = cast(Renderer, Mock(spec=Renderer))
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


def test_update_delegates_to_gameplay_simulation() -> None:
    # Arrange
    game = make_game()

    simulation = Mock(spec=GameplaySimulation)
    game.simulation = cast(GameplaySimulation, simulation)

    player_input = PlayerInput(move_x=1)
    dt = 0.02

    # Act
    game.update(dt, player_input)

    # Assert
    simulation.update.assert_called_once_with(dt, player_input)


def test_draw_delegates_to_renderer() -> None:
    # Arrange
    game = make_game()

    renderer = Mock(spec=Renderer)
    game.renderer = cast(Renderer, renderer)

    # Act
    game.draw()

    # Assert
    renderer.render.assert_called_once_with(game.state)
