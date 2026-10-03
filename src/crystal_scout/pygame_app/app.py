import pygame

from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.player import PlayerInput
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.pygame_app.input import read_player_input
from crystal_scout.settings import (
    BACKGROUND_COLOR,
    FPS,
    GAME_TITLE,
    HEIGHT,
    HUD_HEIGHT,
    WIDTH,
)


class Game:
    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(GAME_TITLE)

        self.state = GameState()
        player_bounds = pygame.Rect(0, HUD_HEIGHT, WIDTH, HEIGHT - HUD_HEIGHT)
        self.simulation = GameplaySimulation(self.state, player_bounds)

        self.hud = Hud()

        self.clock = pygame.time.Clock()
        self.is_running = True

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                self.is_running = False

    def update(self, dt: float, player_input: PlayerInput) -> None:
        self.simulation.update(dt, player_input)

    def draw(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)

        for crystal in self.state.crystals:
            crystal.draw(self.screen)

        for wall in self.state.walls:
            wall.draw(self.screen)

        self.state.player.draw(self.screen)

        self.hud.draw(
            self.screen,
            score=self.state.score,
            remaining_crystals=len(self.state.crystals),
            total_crystals=self.state.total_crystals,
        )

    def run(self) -> None:
        while self.is_running:
            dt = self.clock.tick(FPS) / 1000.0

            self.handle_events()

            if not self.is_running:
                break

            player_input = read_player_input()
            self.update(dt, player_input)

            self.draw()
            pygame.display.flip()

        pygame.quit()
