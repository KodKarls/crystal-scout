import pygame

from crystal_scout.pygame_app.config import (
    CONTROL_BORDER_RADIUS,
    CONTROL_BORDER_WIDTH,
    CONTROL_CONTENT_INSET,
)
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    ACCENT_COLOR,
    CONTROL_BORDER_COLOR,
    CONTROL_HOVER_COLOR,
    CONTROL_PANEL_COLOR,
    HUD_TEXT_COLOR,
    MUTED_COLOR,
)
from crystal_scout.pygame_app.widgets._base import _Control


class LanguageSelector(_Control):
    """Two selectable, scale-aware flag tiles; supports keyboard and pointer."""

    LANGUAGES = ("pl", "en")

    def __init__(
        self,
        reference_rect: tuple[int, int, int, int],
        screen_size: tuple[int, int],
        *,
        language: str = "en",
    ) -> None:
        super().__init__(reference_rect, screen_size)

        self.set_language(language)
        self._pressed_index: int | None = None

    def set_language(self, language: str) -> bool:
        if language not in self.LANGUAGES:
            raise ValueError(f"Unsupported language: {language!r}")

        changed = getattr(self, "language", None) != language
        self.language = language

        return changed

    def reset_interaction(self) -> None:
        super().reset_interaction()
        self._pressed_index = None

    def _tiles(self) -> tuple[pygame.Rect, pygame.Rect]:
        half = self.rect.width // 2
        gap = max(2, round(6 * ScreenLayout(self.screen_size).ui_scale))

        return (
            pygame.Rect(self.rect.left, self.rect.top, half - gap, self.rect.height),
            pygame.Rect(
                self.rect.left + half + gap,
                self.rect.top,
                self.rect.width - half - gap,
                self.rect.height,
            ),
        )

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.disabled:
            return False

        self._handle_hover(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._pressed_index = next(
                (i for i, tile in enumerate(self._tiles()) if tile.collidepoint(event.pos)), None
            )
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            index = self._pressed_index
            self._pressed_index = None
            if index is not None and self._tiles()[index].collidepoint(event.pos):
                return self.set_language(self.LANGUAGES[index])
        elif self.focused and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                return self.set_language("pl")
            if event.key in (pygame.K_RIGHT, pygame.K_d):
                return self.set_language("en")

        return False

    @staticmethod
    def _draw_flag(surface: pygame.Surface, flag: pygame.Rect, language: str) -> None:
        original_clip = surface.get_clip()
        surface.set_clip(flag)
        try:
            x, y, w, h = flag
            if language == "pl":
                pygame.draw.rect(surface, (250, 251, 252), flag)
                pygame.draw.rect(surface, (215, 37, 55), (x, y + h // 2, w, h - h // 2))
            else:
                # Union Jack: diagonal saltires, St George cross and dark-blue field.
                pygame.draw.rect(surface, (23, 44, 108), flag)
                thick = max(3, round(h * 0.22))
                thin = max(2, round(h * 0.10))
                pygame.draw.line(surface, (255, 255, 255), (x, y), (x + w, y + h), thick)
                pygame.draw.line(surface, (255, 255, 255), (x, y + h), (x + w, y), thick)
                pygame.draw.line(surface, (190, 32, 53), (x, y), (x + w, y + h), thin)
                pygame.draw.line(surface, (190, 32, 53), (x, y + h), (x + w, y), thin)
                pygame.draw.rect(
                    surface, (255, 255, 255), (x, y + round(h * 0.34), w, round(h * 0.32))
                )
                pygame.draw.rect(
                    surface, (255, 255, 255), (x + round(w * 0.39), y, round(w * 0.22), h)
                )
                pygame.draw.rect(
                    surface, (190, 32, 53), (x, y + round(h * 0.42), w, round(h * 0.16))
                )
                pygame.draw.rect(
                    surface, (190, 32, 53), (x + round(w * 0.45), y, round(w * 0.1), h)
                )
        finally:
            surface.set_clip(original_clip)

        pygame.draw.rect(surface, (192, 210, 225), flag, max(1, round(h * 0.045)))

    def draw(self, surface: pygame.Surface) -> None:
        scale = ScreenLayout(self.screen_size).ui_scale
        radius = max(2, round(CONTROL_BORDER_RADIUS * scale))

        for index, tile in enumerate(self._tiles()):
            code = self.LANGUAGES[index]
            selected = self.language == code
            tile_color = CONTROL_HOVER_COLOR if selected else CONTROL_PANEL_COLOR
            border_color = (
                ACCENT_COLOR
                if selected
                else HUD_TEXT_COLOR
                if self.focused
                else CONTROL_BORDER_COLOR
            )
            pygame.draw.rect(surface, tile_color, tile, border_radius=radius)
            pygame.draw.rect(
                surface,
                border_color,
                tile,
                max(1, round((3 if selected else CONTROL_BORDER_WIDTH) * scale)),
                border_radius=radius,
            )
            flag = pygame.Rect(0, 0, max(1, round(57 * scale)), max(1, round(35 * scale)))
            flag.midleft = (tile.left + round(CONTROL_CONTENT_INSET * scale), tile.centery)
            self._draw_flag(surface, flag, code)
            self._draw_text(
                surface,
                "PL" if code == "pl" else "EN",
                ((flag.right + tile.right) // 2, tile.centery),
                color=HUD_TEXT_COLOR if selected else MUTED_COLOR,
            )
