from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.settings import WALL_COLOR
from crystal_scout.wall import Wall


def test_wall_initializes_with_position_and_size() -> None:
    # Arrange
    position = (220, 170)
    size = (40, 290)

    # Act
    wall = Wall(position, size)

    # Assert
    assert wall.rect.topleft == position
    assert wall.rect.size == size


def test_wall_draws_its_rect(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    wall = Wall((220, 170), (40, 290))

    screen = Mock()
    draw_rect = Mock()

    monkeypatch.setattr(pygame.draw, "rect", draw_rect)

    # Act
    wall.draw(cast(pygame.Surface, screen))

    # Assert
    draw_rect.assert_called_once_with(screen, WALL_COLOR, wall.rect)
