from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.player import Player
from crystal_scout.settings import (
    HEIGHT,
    HUD_HEIGHT,
    MAX_MOVE_DT,
    PLAYER_COLOR,
    PLAYER_POSITION,
    PLAYER_SIZE,
    PLAYER_SPEED,
    WIDTH,
)


class FakeKeys:
    def __init__(self, *pressed_keys: int) -> None:
        self.pressed_keys = set(pressed_keys)

    def __getitem__(self, key: int) -> bool:
        return key in self.pressed_keys


def keys(*pressed_keys: int) -> pygame.key.ScancodeWrapper:
    return cast(pygame.key.ScancodeWrapper, cast(object, FakeKeys(*pressed_keys)))


def test_player_initializes_at_default_position() -> None:
    # Arrange
    player = Player()

    # Act / Assert
    assert tuple(player.position) == pytest.approx(PLAYER_POSITION)
    assert player.rect.topleft == PLAYER_POSITION
    assert player.rect.size == (PLAYER_SIZE, PLAYER_SIZE)


def test_player_accepts_custom_position() -> None:
    # Arrange
    position = (200, 300)

    # Act
    player = Player(position)

    # Assert
    assert tuple(player.position) == pytest.approx(position)
    assert player.rect.topleft == position


@pytest.mark.parametrize(
    ("key", "expected_direction"),
    [
        (pygame.K_a, (-1, 0)),
        (pygame.K_d, (1, 0)),
        (pygame.K_w, (0, -1)),
        (pygame.K_s, (0, 1)),
    ],
)
def test_player_moves_in_cardinal_direction(key: int, expected_direction: tuple[int, int]) -> None:
    # Arrange
    player = Player((300, 300))
    dt = 0.02

    # Act
    player.update(keys(key), dt)

    distance = PLAYER_SPEED * dt

    expected_x = 300 + expected_direction[0] * distance
    expected_y = 300 + expected_direction[1] * distance

    # Assert
    assert player.position.x == pytest.approx(expected_x)
    assert player.position.y == pytest.approx(expected_y)


@pytest.mark.parametrize(
    "pressed_keys",
    [
        (pygame.K_a, pygame.K_d),
        (pygame.K_w, pygame.K_s),
    ],
)
def test_opposite_keys_cancel_each_other(pressed_keys: tuple[int, int]) -> None:
    # Arrange
    player = Player((300, 300))
    start = player.position.copy()

    # Act
    player.update(keys(*pressed_keys), 0.02)

    # Assert
    assert player.position == start


def test_diagonal_movement_is_not_faster() -> None:
    # Arrange
    start = pygame.Vector2(300, 300)

    straight_player = Player((300, 300))
    diagonal_player = Player((300, 300))

    dt = 0.02

    # Act
    straight_player.update(keys(pygame.K_d), dt)
    diagonal_player.update(keys(pygame.K_d, pygame.K_s), dt)

    straight_distance = straight_player.position.distance_to(start)
    diagonal_distance = diagonal_player.position.distance_to(start)

    # Assert
    assert diagonal_distance == pytest.approx(straight_distance)


def test_movement_scales_with_dt() -> None:
    # Arrange
    short_frame_player = Player((300, 300))
    long_frame_player = Player((300, 300))

    # Act
    short_frame_player.update(keys(pygame.K_d), 0.01)
    long_frame_player.update(keys(pygame.K_d), 0.02)

    short_distance = short_frame_player.position.x - 300
    long_distance = long_frame_player.position.x - 300

    # Assert
    assert long_distance == pytest.approx(short_distance * 2)


def test_dt_is_limited_by_max_move_dt() -> None:
    # Arrange
    capped_player = Player((300, 300))
    huge_dt_player = Player((300, 300))

    # Act
    capped_player.update(keys(pygame.K_d), MAX_MOVE_DT)

    huge_dt_player.update(keys(pygame.K_d), MAX_MOVE_DT * 10)

    # Assert
    assert huge_dt_player.position == capped_player.position


@pytest.mark.parametrize(
    ("position", "key", "expected_position"),
    [
        (
            (1, 200),
            pygame.K_a,
            (0, 200),
        ),
        (
            (WIDTH - PLAYER_SIZE - 1, 200),
            pygame.K_d,
            (WIDTH - PLAYER_SIZE, 200),
        ),
        (
            (200, HUD_HEIGHT + 1),
            pygame.K_w,
            (200, HUD_HEIGHT),
        ),
        (
            (200, HEIGHT - PLAYER_SIZE - 1),
            pygame.K_s,
            (200, HEIGHT - PLAYER_SIZE),
        ),
    ],
)
def test_player_stays_inside_play_area(
    position: tuple[int, int], key: int, expected_position: tuple[int, int]
) -> None:
    # Arrange
    player = Player(position)

    # Act
    player.update(keys(key), MAX_MOVE_DT)

    # Assert
    assert tuple(player.position) == pytest.approx(expected_position)


def test_rect_follows_precise_position() -> None:
    # Arrange
    player = Player((64, 112))

    # Act
    player.update(keys(pygame.K_d), 0.003)

    # Assert
    assert player.position.x == pytest.approx(64.6)
    assert player.rect.x == round(player.position.x)
    assert player.rect.y == round(player.position.y)


def test_player_draws_its_rect(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    player = Player()
    screen = Mock()
    draw_rect = Mock()

    monkeypatch.setattr(pygame.draw, "rect", draw_rect)

    # Act
    player.draw(screen)

    # Assert
    draw_rect.assert_called_once_with(screen, PLAYER_COLOR, player.rect)
