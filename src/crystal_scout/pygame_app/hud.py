import math

import pygame

from crystal_scout.pygame_app.config import (
    HUD_BACKGROUND_COLOR,
    HUD_FONT_SIZE,
    HUD_PADDING,
    HUD_TEXT_COLOR,
)
from crystal_scout.pygame_app.screen_layout import ScreenLayout


class Hud:
    def __init__(self) -> None:
        self._font_size = HUD_FONT_SIZE
        self._font = pygame.font.Font(None, self._font_size)

    def draw(
        self,
        screen: pygame.Surface,
        layout: ScreenLayout,
        score: int,
        remaining_crystals: int,
        total_crystals: int,
        time_left: float,
    ) -> None:
        hud_rect = pygame.Rect(layout.hud_rect)
        pygame.draw.rect(screen, HUD_BACKGROUND_COLOR, hud_rect)

        collected_crystals = total_crystals - remaining_crystals

        crystal_text = f"Kryształy: {collected_crystals} / {total_crystals}"
        remaining_text = f"Pozostało: {remaining_crystals}"
        score_text = f"Punkty: {score}"
        time_text = f"Czas: {math.ceil(time_left)} s"
        text = f"| {crystal_text:^25}| {remaining_text:^20}| {score_text:^15}| {time_text:^15}"

        font_size = max(1, round(HUD_FONT_SIZE * layout.ui_scale))
        if font_size != self._font_size:
            self._font_size = font_size
            self._font = pygame.font.Font(None, font_size)

        image = self._font.render(text, True, HUD_TEXT_COLOR)

        padding = round(HUD_PADDING * layout.ui_scale)
        rect = image.get_rect(midleft=(hud_rect.left + padding, hud_rect.centery))
        screen.blit(image, rect)
