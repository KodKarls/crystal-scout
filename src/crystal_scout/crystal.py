import pygame

from crystal_scout.settings import (
    CRYSTAL_COLOR,
    CRYSTAL_SIZE,
)


class Crystal:
    def __init__(self, position: tuple[int, int]) -> None:
        self.rect = pygame.Rect(0, 0, CRYSTAL_SIZE, CRYSTAL_SIZE)
        self.rect.center = position

    def collides_with(self, rect: pygame.Rect) -> bool:
        return self.rect.colliderect(rect)

    def draw(self, screen: pygame.Surface) -> None:
        points = [
            self.rect.midtop,
            self.rect.midright,
            self.rect.midbottom,
            self.rect.midleft,
        ]

        pygame.draw.polygon(screen, CRYSTAL_COLOR, points)
