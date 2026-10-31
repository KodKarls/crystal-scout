import math

import pygame

from crystal_scout.pygame_app.config import (
    HUD_FONT_SIZE,
    HUD_PADDING,
)
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    HUD_BACKGROUND_COLOR,
    HUD_TEXT_COLOR,
)


class Hud:
    def __init__(self, localizer: Localizer | None = None) -> None:
        self.localizer = localizer or Localizer()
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
        energy: int,
        level_name: str = "",
        level_number: int = 1,
        level_count: int = 1,
    ) -> None:
        hud_rect = pygame.Rect(layout.hud_rect)
        pygame.draw.rect(screen, HUD_BACKGROUND_COLOR, hud_rect)

        collected_crystals = total_crystals - remaining_crystals
        text = self.localizer.text(
            "hud.status",
            level=self.localizer.level_name(level_name),
            number=level_number,
            count=level_count,
            collected=collected_crystals,
            total=total_crystals,
            score=score,
            time=math.ceil(time_left),
            energy=energy,
        )

        font_size = max(1, round(HUD_FONT_SIZE * layout.ui_scale))
        if font_size != self._font_size:
            self._font_size = font_size
            self._font = pygame.font.Font(None, font_size)

        image = self._font.render(text, True, HUD_TEXT_COLOR)

        padding = round(HUD_PADDING * layout.ui_scale)
        rect = image.get_rect(midleft=(hud_rect.left + padding, hud_rect.centery))
        screen.blit(image, rect)
