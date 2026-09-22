from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.crystal import Crystal
from crystal_scout.settings import CRYSTAL_COLOR, CRYSTAL_SIZE


def test_crystal_initializes_centered_at_position() -> None:
    # Arrange
    position = (130, 520)

    # Act
    crystal = Crystal(position)

    # Assert
    assert crystal.rect.center == position
    assert crystal.rect.size == (CRYSTAL_SIZE, CRYSTAL_SIZE)


def test_crystal_detects_collision() -> None:
    # Arrange
    crystal = Crystal((100, 100))
    overlapping_rect = pygame.Rect(95, 95, 10, 10)

    # Act
    collides = crystal.collides_with(overlapping_rect)

    # Assert
    assert collides is True


def test_crystal_detects_missing_collision() -> None:
    # Arrange
    crystal = Crystal((100, 100))
    distant_rect = pygame.Rect(300, 300, 10, 10)

    # Act
    collides = crystal.collides_with(distant_rect)

    # Assert
    assert collides is False


def test_crystal_draws_diamond(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    crystal = Crystal((100, 100))
    screen = Mock()
    draw_polygon = Mock()

    monkeypatch.setattr(pygame.draw, "polygon", draw_polygon)

    expected_points = [
        crystal.rect.midtop,
        crystal.rect.midright,
        crystal.rect.midbottom,
        crystal.rect.midleft,
    ]

    # Act
    crystal.draw(cast(pygame.Surface, screen))

    # Assert
    draw_polygon.assert_called_once_with(screen, CRYSTAL_COLOR, expected_points)
