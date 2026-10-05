from typing import cast
from unittest.mock import Mock

import pygame
import pytest

from crystal_scout.pygame_app.config import (
    HUD_BACKGROUND_COLOR,
    HUD_FONT_SIZE,
    HUD_HEIGHT,
    HUD_PADDING,
    HUD_TEXT_COLOR,
    WIDTH,
)
from crystal_scout.pygame_app.hud import Hud


def test_hud_initializes_font(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    font = Mock()
    create_font = Mock(return_value=font)

    monkeypatch.setattr(pygame.font, "Font", create_font)

    # Act
    hud = Hud()

    # Assert
    create_font.assert_called_once_with(None, HUD_FONT_SIZE)
    assert hud.font is font


def test_hud_draws_panel_and_game_status(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    hud = Hud.__new__(Hud)

    font = Mock()
    image = Mock()
    text_rect = Mock()

    font.render.return_value = image
    image.get_rect.return_value = text_rect

    hud.font = cast(pygame.font.Font, font)

    screen = Mock()
    draw_rect = Mock()

    monkeypatch.setattr(pygame.draw, "rect", draw_rect)

    # Act
    hud.draw(cast(pygame.Surface, screen), score=30, remaining_crystals=2, total_crystals=5)

    # Assert
    draw_rect.assert_called_once_with(screen, HUD_BACKGROUND_COLOR, (0, 0, WIDTH, HUD_HEIGHT))

    font.render.assert_called_once()

    rendered_text, antialias, color = font.render.call_args.args

    assert "Kryształy: 3 / 5" in rendered_text
    assert "Pozostało: 2" in rendered_text
    assert "Punkty: 30" in rendered_text
    assert antialias is True
    assert color == HUD_TEXT_COLOR

    image.get_rect.assert_called_once_with(midleft=(HUD_PADDING, HUD_HEIGHT // 2))

    screen.blit.assert_called_once_with(image, text_rect)
