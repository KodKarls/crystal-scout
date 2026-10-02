from types import SimpleNamespace
from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.crystal import Crystal
from crystal_scout.gameplay.collision import CollisionSystem
from crystal_scout.player import Player
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.settings import (
    BACKGROUND_COLOR,
    HEIGHT,
    HUD_HEIGHT,
    POINTS_PER_CRYSTAL,
    WIDTH,
)
from crystal_scout.wall import Wall


class FakeKeys:
    def __getitem__(self, key: int) -> bool:
        return False


def fake_keys() -> pygame.key.ScancodeWrapper:
    return cast(pygame.key.ScancodeWrapper, cast(object, FakeKeys()))


def make_game() -> Game:
    game = Game.__new__(Game)
    game.is_running = True

    game.walls = []
    game.wall_rects = []

    game.player_area = pygame.Rect(0, HUD_HEIGHT, WIDTH, HEIGHT - HUD_HEIGHT)

    game.collision_system = cast(CollisionSystem, Mock(spec=CollisionSystem))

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


def test_update_gets_player_movement_and_moves_through_collision_system() -> None:
    # Arrange
    game = make_game()
    player = Mock(spec=Player)
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)

    movement = pygame.Vector2(4, 0)
    player.get_movement.return_value = movement

    collision_system = Mock(spec=CollisionSystem)

    game.player = cast(Player, player)
    game.collision_system = cast(CollisionSystem, collision_system)
    game.crystals = []
    game.score = 0
    keys = fake_keys()
    dt = 0.02

    # Act
    game.update(dt, keys)

    # Assert
    player.get_movement.assert_called_once_with(keys, dt)

    collision_system.move.assert_called_once_with(
        position=player.position,
        rect=player.rect,
        movement=movement,
        obstacles=game.wall_rects,
        bounds=game.player_area,
    )


def test_update_collects_colliding_crystal_and_adds_points() -> None:
    # Arrange
    game = make_game()

    player = Mock(spec=Player)
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)
    player.get_movement.return_value = pygame.Vector2()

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
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)
    player.get_movement.return_value = pygame.Vector2()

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
    player.position = pygame.Vector2(100, 100)
    player.rect = pygame.Rect(100, 100, 64, 64)
    player.get_movement.return_value = pygame.Vector2()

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


def test_draw_renders_background_crystals_walls_player_and_hud() -> None:
    # Arrange
    game = make_game()

    screen = Mock()

    player = Mock(spec=Player)

    first_crystal = Mock(spec=Crystal)
    second_crystal = Mock(spec=Crystal)

    first_wall = Mock(spec=Wall)
    second_wall = Mock(spec=Wall)

    hud = Mock(spec=Hud)

    game.screen = cast(pygame.Surface, screen)

    game.score = 30

    game.player = cast(Player, player)

    game.crystals = cast(list[Crystal], [first_crystal, second_crystal])

    game.walls = cast(list[Wall], [first_wall, second_wall])

    game.total_crystals = 5
    game.hud = cast(Hud, hud)

    # Act
    game.draw()

    # Assert
    screen.fill.assert_called_once_with(BACKGROUND_COLOR)

    first_crystal.draw.assert_called_once_with(screen)
    second_crystal.draw.assert_called_once_with(screen)

    first_wall.draw.assert_called_once_with(screen)
    second_wall.draw.assert_called_once_with(screen)

    player.draw.assert_called_once_with(screen)

    hud.draw.assert_called_once_with(
        screen,
        score=30,
        remaining_crystals=2,
        total_crystals=5,
    )
