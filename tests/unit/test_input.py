from typing import cast

import pygame
import pytest

from crystal_scout.player import PlayerInput
from crystal_scout.pygame_app.input import read_player_input


class FakeKeys:
    def __init__(self, *pressed_keys: int) -> None:
        self.pressed_keys = set(pressed_keys)

    def __getitem__(self, key: int) -> bool:
        return key in self.pressed_keys


def fake_keys(*pressed_keys: int) -> pygame.key.ScancodeWrapper:
    return cast(pygame.key.ScancodeWrapper, cast(object, FakeKeys(*pressed_keys)))


@pytest.mark.parametrize(
    ("pressed_keys", "expected_input"),
    [
        ((pygame.K_a,), PlayerInput(move_x=-1)),
        ((pygame.K_d,), PlayerInput(move_x=1)),
        ((pygame.K_w,), PlayerInput(move_y=-1)),
        ((pygame.K_s,), PlayerInput(move_y=1)),
        ((pygame.K_d, pygame.K_s), PlayerInput(move_x=1, move_y=1)),
    ],
)
def test_read_player_input_maps_pressed_keys_to_movement_intent(
    monkeypatch: pytest.MonkeyPatch, pressed_keys: tuple[int, ...], expected_input: PlayerInput
) -> None:
    # Arrange
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: fake_keys(*pressed_keys))

    # Act
    player_input = read_player_input()

    # Assert
    assert player_input == expected_input


@pytest.mark.parametrize(
    "pressed_keys",
    [
        (pygame.K_a, pygame.K_d),
        (pygame.K_w, pygame.K_s),
    ],
)
def test_opposite_keys_cancel_each_other(
    monkeypatch: pytest.MonkeyPatch, pressed_keys: tuple[int, int]
) -> None:
    # Arrange
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: fake_keys(*pressed_keys))

    # Act
    player_input = read_player_input()

    # Assert
    assert player_input == PlayerInput()


def test_no_pressed_keys_returns_neutral_input(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: fake_keys())

    # Act
    player_input = read_player_input()

    # Assert
    assert player_input == PlayerInput()
