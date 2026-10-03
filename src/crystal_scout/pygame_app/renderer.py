import pygame

from crystal_scout.gameplay.model import GameState
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.settings import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    PLAYER_COLOR,
    WALL_COLOR,
)


class Renderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.hud = Hud()

    def render(self, state: GameState) -> None:
        self.screen.fill(BACKGROUND_COLOR)

        for crystal in state.crystals:
            points = [
                crystal.rect.midtop,
                crystal.rect.midright,
                crystal.rect.midbottom,
                crystal.rect.midleft,
            ]
            pygame.draw.polygon(self.screen, CRYSTAL_COLOR, points)

        for wall in state.walls:
            pygame.draw.rect(self.screen, WALL_COLOR, wall.rect)

        pygame.draw.rect(self.screen, PLAYER_COLOR, state.player.rect)

        self.hud.draw(
            self.screen,
            score=state.score,
            remaining_crystals=len(state.crystals),
            total_crystals=state.total_crystals,
        )
