import pygame

from crystal_scout.player import Player
from crystal_scout.settings import (
    BACKGROUND_COLOR,
    FPS,
    GAME_TITLE,
    HEIGHT,
    WIDTH,
)


class Game:
    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(GAME_TITLE)

        self.player = Player()

        self.clock = pygame.time.Clock()
        self.is_running = True

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                self.is_running = False

    def draw(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)
        self.player.draw(self.screen)

    def run(self) -> None:
        while self.is_running:
            dt = self.clock.tick(FPS) / 1000.0

            self.handle_events()

            if not self.is_running:
                break

            keys = pygame.key.get_pressed()
            self.player.update(keys, dt)

            self.draw()
            pygame.display.flip()

        pygame.quit()
