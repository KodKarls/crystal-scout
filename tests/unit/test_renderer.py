from typing import cast
from unittest.mock import Mock, call

import pygame
import pytest

import crystal_scout.pygame_app.renderer as renderer_module
from crystal_scout.crystal import Crystal
from crystal_scout.gameplay.model import GameState
from crystal_scout.player import Player
from crystal_scout.pygame_app.config import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    PLAYER_COLOR,
    WALL_COLOR,
)
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.wall import Wall


def test_renderer_initializes_hud(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    screen = Mock()
    hud = Mock(spec=Hud)
    create_hud = Mock(return_value=hud)

    monkeypatch.setattr(renderer_module, "Hud", create_hud)

    # Act
    renderer = Renderer(cast(pygame.Surface, screen))

    # Assert
    create_hud.assert_called_once_with()
    assert renderer.screen is screen
    assert renderer.hud is hud


def test_renderer_renders_background_world_and_hud(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    screen = Mock()
    hud = Mock(spec=Hud)

    renderer = Renderer.__new__(Renderer)
    renderer.screen = cast(pygame.Surface, screen)
    renderer.hud = cast(Hud, hud)

    player = Player((20, 100))
    crystal = Crystal((140, 160))
    wall = Wall((220, 170), (40, 290))
    state = GameState(player=player, crystals=[crystal], walls=[wall], score=30)

    draw_rect = Mock()
    draw_polygon = Mock()

    monkeypatch.setattr(pygame.draw, "rect", draw_rect)
    monkeypatch.setattr(pygame.draw, "polygon", draw_polygon)

    crystal_rect = pygame.Rect(
        crystal.rect.x,
        crystal.rect.y,
        crystal.rect.width,
        crystal.rect.height,
    )
    wall_rect = pygame.Rect(wall.rect.x, wall.rect.y, wall.rect.width, wall.rect.height)
    player_rect = pygame.Rect(
        player.rect.x,
        player.rect.y,
        player.rect.width,
        player.rect.height,
    )
    expected_crystal_points = [
        crystal_rect.midtop,
        crystal_rect.midright,
        crystal_rect.midbottom,
        crystal_rect.midleft,
    ]

    # Act
    renderer.render(state)

    # Assert
    screen.fill.assert_called_once_with(BACKGROUND_COLOR)

    draw_polygon.assert_called_once_with(screen, CRYSTAL_COLOR, expected_crystal_points)
    assert draw_rect.call_args_list == [
        call(screen, WALL_COLOR, wall_rect),
        call(screen, PLAYER_COLOR, player_rect),
    ]

    hud.draw.assert_called_once_with(screen, score=30, remaining_crystals=1, total_crystals=1)
