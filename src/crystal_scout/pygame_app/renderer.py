import pygame

from crystal_scout.gameplay.model import GameState
from crystal_scout.pygame_app.config import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    PLAYER_COLOR,
    WALL_COLOR,
)
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.viewport import WorldViewport


class Renderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.hud = Hud()
        self.layout = ScreenLayout(screen.get_size())
        self.viewport = WorldViewport(self.layout.world_rect)

    def render(self, state: GameState) -> None:
        self.layout = ScreenLayout(self.screen.get_size())
        self.viewport = WorldViewport(self.layout.world_rect)
        self.screen.fill(BACKGROUND_COLOR)

        for crystal in state.crystals:
            crystal_rect = pygame.Rect(self.viewport.project_rect(crystal.rect))
            points = [
                crystal_rect.midtop,
                crystal_rect.midright,
                crystal_rect.midbottom,
                crystal_rect.midleft,
            ]
            pygame.draw.polygon(self.screen, CRYSTAL_COLOR, points)

        for wall in state.walls:
            pygame.draw.rect(self.screen, WALL_COLOR, self.viewport.project_rect(wall.rect))

        pygame.draw.rect(self.screen, PLAYER_COLOR, self.viewport.project_rect(state.player.rect))

        self.hud.draw(
            self.screen,
            self.layout,
            score=state.score,
            remaining_crystals=len(state.crystals),
            total_crystals=state.total_crystals,
        )
