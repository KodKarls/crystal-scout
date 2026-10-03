import pygame


class Wall:
    def __init__(self, position: tuple[int, int], size: tuple[int, int]) -> None:
        self.rect = pygame.Rect(position, size)
