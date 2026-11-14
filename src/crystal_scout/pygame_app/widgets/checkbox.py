import pygame

from crystal_scout.pygame_app.config import CONTROL_BORDER_WIDTH, CONTROL_CONTENT_INSET
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    ACCENT_COLOR,
    CONTROL_BORDER_COLOR,
    CONTROL_DISABLED_COLOR,
    CONTROL_PANEL_COLOR,
    MUTED_COLOR,
)
from crystal_scout.pygame_app.widgets._base import _Control


class Checkbox(_Control):
    def __init__(
        self,
        label: str,
        reference_rect: tuple[int, int, int, int],
        screen_size: tuple[int, int],
        *,
        checked: bool = False,
    ) -> None:
        super().__init__(reference_rect, screen_size)

        self.label = label
        self.checked = checked

    def set_checked(self, checked: bool) -> bool:
        changed = self.checked != checked
        self.checked = checked

        return changed

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.disabled:
            return False

        self._handle_hover(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.pressed = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            activated = self.pressed and self.rect.collidepoint(event.pos)
            self.pressed = False
            return self.set_checked(not self.checked) if activated else False
        elif (
            self.focused
            and event.type == pygame.KEYDOWN
            and event.key
            in {
                pygame.K_RETURN,
                pygame.K_KP_ENTER,
                pygame.K_SPACE,
            }
        ):
            if not self.pressed:
                self.pressed = True
                return self.set_checked(not self.checked)
        elif event.type == pygame.KEYUP and event.key in {
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_SPACE,
        }:
            self.pressed = False

        return False

    def draw(self, surface: pygame.Surface) -> None:
        self._draw_panel(surface)

        scale = ScreenLayout(self.screen_size).ui_scale
        padding = max(2, round(CONTROL_CONTENT_INSET * scale))
        size = max(1, min(self.rect.height - 2 * padding, round(30 * scale)))
        square = pygame.Rect(
            self.rect.left + padding,
            self.rect.centery - size // 2,
            size,
            size,
        )
        color = (
            CONTROL_DISABLED_COLOR
            if self.disabled
            else ACCENT_COLOR
            if self.checked
            else CONTROL_PANEL_COLOR
        )

        pygame.draw.rect(surface, color, square, border_radius=max(1, round(4 * scale)))
        pygame.draw.rect(
            surface,
            CONTROL_BORDER_COLOR,
            square,
            width=max(1, round(CONTROL_BORDER_WIDTH * scale)),
            border_radius=max(1, round(4 * scale)),
        )

        if self.checked:
            tint = MUTED_COLOR if self.disabled else CONTROL_PANEL_COLOR
            pygame.draw.lines(
                surface,
                tint,
                False,
                [
                    (square.left + round(size * 0.2), square.centery),
                    (square.left + round(size * 0.42), square.bottom - round(size * 0.2)),
                    (square.right - round(size * 0.15), square.top + round(size * 0.2)),
                ],
                max(1, round(3 * scale)),
            )
        label_center = ((square.right + self.rect.right) // 2, self.rect.centery)
        self._draw_text(surface, self.label, label_center)
