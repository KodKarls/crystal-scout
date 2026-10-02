from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.player import Player
from crystal_scout.settings import (
    MAX_MOVE_DT,
    PLAYER_COLOR,
    PLAYER_POSITION,
    PLAYER_SIZE,
    PLAYER_SPEED,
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
    player = Player()
    dt = 0.02

    # Act
    movement = player.get_movement(keys(key), dt)

    # Assert
    distance = PLAYER_SPEED * dt

    assert tuple(movement) == pytest.approx(
        (
            expected_direction[0] * distance,
            expected_direction[1] * distance,
        )
    )


@pytest.mark.parametrize(
    "pressed_keys",
    [
        (pygame.K_a, pygame.K_d),
        (pygame.K_w, pygame.K_s),
    ],
)
def test_opposite_keys_cancel_each_other(pressed_keys: tuple[int, int]) -> None:
    # Arrange
    player = Player()

    # Act
    movement = player.get_movement(keys(*pressed_keys), 0.02)

    # Assert
    assert tuple(movement) == pytest.approx((0, 0))


def test_diagonal_movement_is_not_faster() -> None:
    # Arrange
    player = Player()
    dt = 0.02

    # Act
    straight_movement = player.get_movement(keys(pygame.K_d), dt)
    diagonal_movement = player.get_movement(keys(pygame.K_d, pygame.K_s), dt)

    # Assert
    assert diagonal_movement.length() == pytest.approx(straight_movement.length())


def test_movement_scales_with_dt() -> None:
    # Arrange
    player = Player()

    # Act
    short_movement = player.get_movement(keys(pygame.K_d), 0.01)
    long_movement = player.get_movement(keys(pygame.K_d), 0.02)

    # Assert
    assert long_movement.x == pytest.approx(short_movement.x * 2)


def test_dt_is_limited_by_max_move_dt() -> None:
    # Arrange
    player = Player()

    # Act
    capped_movement = player.get_movement(keys(pygame.K_d), MAX_MOVE_DT)
    huge_dt_movement = player.get_movement(keys(pygame.K_d), MAX_MOVE_DT * 10)

    # Assert
    assert tuple(huge_dt_movement) == pytest.approx(tuple(capped_movement))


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
