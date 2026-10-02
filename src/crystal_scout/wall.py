import pygame

from crystal_scout.settings import WALL_COLOR


class Wall:
    def __init__(self, position: tuple[int, int], size: tuple[int, int]) -> None:
        self.rect = pygame.Rect(position, size)

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, WALL_COLOR, self.rect)
