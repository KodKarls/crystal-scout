import pygame

from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState
from crystal_scout.pygame_app.config import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    PLAYER_COLOR,
    WALL_COLOR,
)
from crystal_scout.pygame_app.hud import Hud


def _to_pygame_rect(rect: Rect) -> pygame.Rect:
    return pygame.Rect(rect.x, rect.y, rect.width, rect.height)


class Renderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.hud = Hud()

    def render(self, state: GameState) -> None:
        self.screen.fill(BACKGROUND_COLOR)

        for crystal in state.crystals:
            crystal_rect = _to_pygame_rect(crystal.rect)
            points = [
                crystal_rect.midtop,
                crystal_rect.midright,
                crystal_rect.midbottom,
                crystal_rect.midleft,
            ]
            pygame.draw.polygon(self.screen, CRYSTAL_COLOR, points)

        for wall in state.walls:
            pygame.draw.rect(self.screen, WALL_COLOR, _to_pygame_rect(wall.rect))

        pygame.draw.rect(self.screen, PLAYER_COLOR, _to_pygame_rect(state.player.rect))

        self.hud.draw(
            self.screen,
            score=state.score,
            remaining_crystals=len(state.crystals),
            total_crystals=state.total_crystals,
        )
