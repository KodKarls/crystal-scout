import pygame

from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import HUD_TEXT_COLOR

_ACCENT = (106, 222, 198)
_MUTED = (145, 170, 192)
_PANEL = (28, 47, 66)
_HOVER = (39, 69, 87)
_DISABLED = (73, 89, 104)
_BORDER = (76, 115, 137)


class _Control:
    """Shared sizing, focus and pointer state."""

    def __init__(
        self,
        reference_rect: tuple[int, int, int, int],
        screen_size: tuple[int, int],
    ) -> None:
        if reference_rect[2] <= 0 or reference_rect[3] <= 0:
            raise ValueError("Control dimensions must be positive")

        self.reference_rect = reference_rect
        self.screen_size = screen_size
        self.disabled = False
        self.focused = False
        self.hovered = False
        self.pressed = False

        self.resize(screen_size)

    def resize(self, screen_size: tuple[int, int]) -> None:
        """Update hitboxes and font sizes after a display resolution change."""

        self.screen_size = screen_size
        self.hovered = False
        self.pressed = False

        layout = ScreenLayout(screen_size)
        self.rect = pygame.Rect(layout.scale_ui_rect(self.reference_rect))
        self._font = pygame.font.Font(None, max(1, round(34 * layout.ui_scale)))

    def set_disabled(self, disabled: bool) -> None:
        self.disabled = disabled

        if disabled:
            self.reset_interaction()

    def reset_interaction(self) -> None:
        self.focused = False
        self.hovered = False
        self.pressed = False

    def _handle_hover(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = not self.disabled and self.rect.collidepoint(event.pos)

    def _draw_panel(self, surface: pygame.Surface) -> None:
        if self.disabled:
            color = _DISABLED
        elif self.hovered or self.pressed:
            color = _HOVER
        else:
            color = _PANEL

        border = _ACCENT if self.focused and not self.disabled else _BORDER
        scale = ScreenLayout(self.screen_size).ui_scale
        radius = max(2, round(10 * scale))

        pygame.draw.rect(surface, color, self.rect, border_radius=radius)
        pygame.draw.rect(
            surface,
            border,
            self.rect,
            width=max(1, round(2 * scale)),
            border_radius=radius,
        )

    def _draw_text(
        self,
        surface: pygame.Surface,
        text: str,
        center: tuple[int, int],
        *,
        color: tuple[int, int, int] | None = None,
    ) -> None:
        tint = color if color is not None else _MUTED if self.disabled else HUD_TEXT_COLOR
        image = self._font.render(text, True, tint)
        surface.blit(image, image.get_rect(center=center))
