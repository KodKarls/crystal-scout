import pygame

from crystal_scout.gameplay.config import WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.level import DEFAULT_LEVEL, LevelDefinition, create_game_state
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.pygame_app.config import FPS, GAME_TITLE
from crystal_scout.pygame_app.display import DEFAULT_DISPLAY_SETTINGS, DisplaySettings
from crystal_scout.pygame_app.input import read_player_input
from crystal_scout.pygame_app.renderer import Renderer


class Game:
    def __init__(
        self,
        level: LevelDefinition = DEFAULT_LEVEL,
        display_settings: DisplaySettings = DEFAULT_DISPLAY_SETTINGS,
    ) -> None:
        pygame.init()

        self.display_settings = display_settings
        display_flags = pygame.FULLSCREEN if display_settings.fullscreen else 0
        self.screen = pygame.display.set_mode(display_settings.window_size, flags=display_flags)
        pygame.display.set_caption(GAME_TITLE)

        self.state = create_game_state(level)
        player_bounds = Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT)
        self.simulation = GameplaySimulation(self.state, player_bounds)
        self.renderer = Renderer(self.screen)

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
        self.renderer.render(self.state)

    def run(self) -> None:
        try:
            while self.is_running:
                dt = self.clock.tick(FPS) / 1000.0

                self.handle_events()

                if not self.is_running:
                    break

                player_input = read_player_input()
                self.update(dt, player_input)

                self.draw()
                pygame.display.flip()
        finally:
            pygame.quit()
