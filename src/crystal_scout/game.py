import pygame

from crystal_scout.crystal import Crystal
from crystal_scout.hud import Hud
from crystal_scout.player import Player
from crystal_scout.settings import (
    BACKGROUND_COLOR,
    FPS,
    GAME_TITLE,
    HEIGHT,
    POINTS_PER_CRYSTAL,
    WIDTH,
)


class Game:
    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(GAME_TITLE)

        self.player = Player()

        self.crystals = [
            Crystal((130, 520)),
            Crystal((330, 160)),
            Crystal((520, 530)),
            Crystal((810, 160)),
            Crystal((880, 510)),
        ]
        self.total_crystals = len(self.crystals)

        self.score = 0
        self.hud = Hud()

        self.clock = pygame.time.Clock()
        self.is_running = True

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                self.is_running = False

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        self.player.update(keys, dt)

        for crystal in self.crystals.copy():
            if crystal.collides_with(self.player.rect):
                self.crystals.remove(crystal)
                self.score += POINTS_PER_CRYSTAL

    def draw(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)

        for crystal in self.crystals:
            crystal.draw(self.screen)

        self.player.draw(self.screen)

        self.hud.draw(
            self.screen,
            score=self.score,
            remaining_crystals=len(self.crystals),
            total_crystals=self.total_crystals,
        )

    def run(self) -> None:
        while self.is_running:
            dt = self.clock.tick(FPS) / 1000.0

            self.handle_events()

            if not self.is_running:
                break

            keys = pygame.key.get_pressed()
            self.update(dt, keys)

            self.draw()
            pygame.display.flip()

        pygame.quit()
