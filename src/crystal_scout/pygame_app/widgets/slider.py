import pygame

from crystal_scout.pygame_app.config import CONTROL_CONTENT_INSET
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    ACCENT_COLOR,
    CONTROL_DISABLED_COLOR,
    HUD_TEXT_COLOR,
    MUTED_COLOR,
)
from crystal_scout.pygame_app.widgets._base import _Control


class Slider(_Control):
    def __init__(
        self,
        reference_rect: tuple[int, int, int, int],
        screen_size: tuple[int, int],
        *,
        value: float = 0.5,
        step: float = 0.05,
    ) -> None:
        if not 0.0 <= value <= 1.0:
            raise ValueError("Slider value must be between 0 and 1")

        if not 0.0 < step <= 1.0:
            raise ValueError("Slider step must be between 0 and 1")

        super().__init__(reference_rect, screen_size)

        self.value = value
        self.step = step

    def set_value(self, value: float) -> bool:
        next_value = max(0.0, min(1.0, value))
        changed = next_value != self.value
        self.value = next_value

        return changed

    def _set_from_pointer(self, x: int) -> bool:
        return self.set_value((x - self.rect.left) / self.rect.width)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.disabled:
            return False

        self._handle_hover(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.pressed = self.rect.collidepoint(event.pos)
            return self._set_from_pointer(event.pos[0]) if self.pressed else False
        if event.type == pygame.MOUSEMOTION and self.pressed:
            return self._set_from_pointer(event.pos[0])
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            changed = self._set_from_pointer(event.pos[0]) if self.pressed else False
            self.pressed = False
            return changed
        if self.focused and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                return self.set_value(self.value - self.step)
            if event.key in (pygame.K_RIGHT, pygame.K_d):
                return self.set_value(self.value + self.step)

        return False

    def draw(self, surface: pygame.Surface) -> None:
        self._draw_panel(surface)

        scale = ScreenLayout(self.screen_size).ui_scale
        inset = max(2, round(CONTROL_CONTENT_INSET * scale))
        left = self.rect.left + inset
        right = self.rect.right - inset
        middle = self.rect.centery
        progress = round(left + (right - left) * self.value)
        thickness = max(2, round(5 * scale))

        pygame.draw.line(surface, MUTED_COLOR, (left, middle), (right, middle), thickness)
        pygame.draw.line(surface, ACCENT_COLOR, (left, middle), (progress, middle), thickness)
        pygame.draw.circle(
            surface,
            CONTROL_DISABLED_COLOR if self.disabled else HUD_TEXT_COLOR,
            (progress, middle),
            max(4, round(10 * scale)),
        )
