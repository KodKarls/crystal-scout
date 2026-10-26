"""Static, resolution-aware background shared by the application start screens."""

import pygame

from crystal_scout.pygame_app.screen_layout import ScreenLayout

ACCENT_COLOR = (106, 222, 198)
MUTED_COLOR = (145, 170, 192)


class MenuArtwork:
    def __init__(self, screen_size: tuple[int, int]) -> None:
        self.resize(screen_size)

    def resize(self, screen_size: tuple[int, int]) -> None:
        layout = ScreenLayout(screen_size)
        width, height = screen_size
        scale = layout.ui_scale
        background = pygame.Surface(screen_size)

        # Pre-render the gradient instead of drawing hundreds of lines every frame.
        for y in range(height):
            t = y / max(1, height - 1)
            color = (round(9 + 10 * t), round(20 + 12 * t), round(35 + 18 * t))
            pygame.draw.line(background, color, (0, y), (width, y))

        step = max(12, round(64 * scale))
        grid_color = (27, 48, 65)
        for x in range(0, width, step):
            pygame.draw.line(background, grid_color, (x, 0), (x, height), 1)
        for y in range(0, height, step):
            pygame.draw.line(background, grid_color, (0, y), (width, y), 1)

        center = (width // 2, round(height * 0.40))
        for radius in (210, 280, 365):
            pygame.draw.circle(background, (32, 73, 82), center, max(1, round(radius * scale)), 1)

        corners = ((50, 48), (1230, 48), (50, 672), (1230, 672))
        for index, point in enumerate(corners):
            x, y, _, _ = layout.scale_ui_rect((*point, 1, 1))
            dx = 1 if index % 2 == 0 else -1
            dy = 1 if index < 2 else -1
            arm = max(1, round(26 * scale))
            pygame.draw.line(background, ACCENT_COLOR, (x, y), (x + arm * dx, y), 2)
            pygame.draw.line(background, ACCENT_COLOR, (x, y), (x, y + arm * dy), 2)

        self._surface = background

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self._surface, (0, 0))
