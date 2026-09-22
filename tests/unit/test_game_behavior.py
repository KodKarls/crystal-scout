from types import SimpleNamespace
from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.crystal import Crystal
from crystal_scout.game import Game
from crystal_scout.player import Player
from crystal_scout.settings import (
    BACKGROUND_COLOR,
    POINTS_PER_CRYSTAL,
    POINTS_TEXT_COLOR,
)


class FakeKeys:
    def __getitem__(self, key: int) -> bool:
        return False


def fake_keys() -> pygame.key.ScancodeWrapper:
    return cast(pygame.key.ScancodeWrapper, cast(object, FakeKeys()))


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


def test_update_updates_player() -> None:
    # Arrange
    game = make_game()
    player = Mock(spec=Player)
    player.rect = pygame.Rect(0, 0, 64, 64)
    game.player = cast(Player, player)
    game.crystals = []
    game.score = 0
    keys = fake_keys()
    dt = 0.02

    # Act
    game.update(dt, keys)

    # Assert
    player.update.assert_called_once_with(keys, dt)


def test_update_collects_colliding_crystal_and_adds_points() -> None:
    # Arrange
    game = make_game()
    player = Mock(spec=Player)
    player.rect = pygame.Rect(100, 100, 64, 64)
    crystal = Mock(spec=Crystal)
    crystal.collides_with.return_value = True

    game.player = cast(Player, player)
    game.crystals = cast(list[Crystal], [crystal])
    game.score = 0

    # Act
    game.update(0.02, fake_keys())

    # Assert
    crystal.collides_with.assert_called_once_with(player.rect)
    assert game.crystals == []
    assert game.score == POINTS_PER_CRYSTAL


def test_update_keeps_non_colliding_crystal_and_score() -> None:
    # Arrange
    game = make_game()
    player = Mock(spec=Player)
    player.rect = pygame.Rect(100, 100, 64, 64)
    crystal = Mock(spec=Crystal)
    crystal.collides_with.return_value = False

    game.player = cast(Player, player)
    game.crystals = cast(list[Crystal], [crystal])
    game.score = 0

    # Act
    game.update(0.02, fake_keys())

    # Assert
    crystal.collides_with.assert_called_once_with(player.rect)
    assert game.crystals == [crystal]
    assert game.score == 0


def test_update_collects_multiple_colliding_crystals_in_one_frame() -> None:
    # Arrange
    game = make_game()
    player = Mock(spec=Player)
    player.rect = pygame.Rect(100, 100, 64, 64)

    first_crystal = Mock(spec=Crystal)
    first_crystal.collides_with.return_value = True
    second_crystal = Mock(spec=Crystal)
    second_crystal.collides_with.return_value = True

    game.player = cast(Player, player)
    game.crystals = cast(list[Crystal], [first_crystal, second_crystal])
    game.score = 0

    # Act
    game.update(0.02, fake_keys())

    # Assert
    assert game.crystals == []
    assert game.score == 2 * POINTS_PER_CRYSTAL


def test_draw_renders_background_score_crystals_and_player() -> None:
    # Arrange
    game = make_game()
    screen = Mock()
    score_font = Mock()
    rendered_text = Mock()
    score_font.render.return_value = rendered_text
    player = Mock(spec=Player)
    first_crystal = Mock(spec=Crystal)
    second_crystal = Mock(spec=Crystal)

    game.screen = cast(pygame.Surface, screen)
    game.score_font = cast(pygame.font.Font, score_font)
    game.score = 30
    game.player = cast(Player, player)
    game.crystals = cast(list[Crystal], [first_crystal, second_crystal])

    # Act
    game.draw()

    # Assert
    screen.fill.assert_called_once_with(BACKGROUND_COLOR)
    score_font.render.assert_called_once_with("Punkty: 30", True, POINTS_TEXT_COLOR)
    screen.blit.assert_called_once_with(rendered_text, (20, 20))
    first_crystal.draw.assert_called_once_with(screen)
    second_crystal.draw.assert_called_once_with(screen)
    player.draw.assert_called_once_with(screen)
