import pygame

from crystal_scout.pygame_app.config import (
    HUD_BACKGROUND_COLOR,
    HUD_FONT_SIZE,
    HUD_HEIGHT,
    HUD_PADDING,
    HUD_TEXT_COLOR,
    WIDTH,
)


class Hud:
    def __init__(self) -> None:
        self.font = pygame.font.Font(None, HUD_FONT_SIZE)

    def draw(
        self, screen: pygame.Surface, score: int, remaining_crystals: int, total_crystals: int
    ) -> None:
        pygame.draw.rect(screen, HUD_BACKGROUND_COLOR, (0, 0, WIDTH, HUD_HEIGHT))

        collected_crystals = total_crystals - remaining_crystals

        crystal_text = f"Kryształy: {collected_crystals} / {total_crystals}"
        remaining_text = f"Pozostało: {remaining_crystals}"
        score_text = f"Punkty: {score}"

        text = f"| {crystal_text:^25}| {remaining_text:^20}| {score_text:^15}"

        image = self.font.render(text, True, HUD_TEXT_COLOR)
        rect = image.get_rect(midleft=(HUD_PADDING, HUD_HEIGHT // 2))

        screen.blit(image, rect)
