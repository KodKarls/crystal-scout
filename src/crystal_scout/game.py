import pygame

from crystal_scout.settings import (
    BACKGROUND_COLOR,
    FPS,
    GAME_TITLE,
    HEIGHT,
    PLAYER_COLOR,
    PLAYER_POSITION_X,
    PLAYER_POSITION_Y,
    PLAYER_SIZE,
    WIDTH,
)


class Game:
    def __init__(self) -> None:
        pygame.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(GAME_TITLE)

        self.clock = pygame.time.Clock()

        self.player = pygame.Rect(PLAYER_POSITION_X, PLAYER_POSITION_Y, PLAYER_SIZE, PLAYER_SIZE)

        self.is_running = True

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                self.is_running = False

    def draw(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)
        pygame.draw.rect(self.screen, PLAYER_COLOR, self.player)

    def run(self) -> None:
        while self.is_running:
            self.clock.tick(FPS)
            self.handle_events()

            if not self.is_running:
                break

            self.draw()
            pygame.display.flip()

        pygame.quit()
