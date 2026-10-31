"""Reusable Pygame menu controls. Coordinates use the 1280x720 reference canvas."""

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


class Button(_Control):
    def __init__(
        self,
        label: str,
        reference_rect: tuple[int, int, int, int],
        screen_size: tuple[int, int],
    ) -> None:
        super().__init__(reference_rect, screen_size)
        self.label = label

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.disabled:
            return False

        self._handle_hover(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.pressed = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            activated = self.pressed and self.rect.collidepoint(event.pos)
            self.pressed = False
            return activated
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
            self.pressed = True
            return True
        elif event.type == pygame.KEYUP and event.key in {
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_SPACE,
        }:
            self.pressed = False

        return False

    def draw(self, surface: pygame.Surface) -> None:
        self._draw_panel(surface)
        self._draw_text(surface, self.label, self.rect.center)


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
        inset = max(2, round(14 * scale))
        left = self.rect.left + inset
        right = self.rect.right - inset
        middle = self.rect.centery
        progress = round(left + (right - left) * self.value)
        thickness = max(2, round(5 * scale))

        pygame.draw.line(surface, _MUTED, (left, middle), (right, middle), thickness)
        pygame.draw.line(surface, _ACCENT, (left, middle), (progress, middle), thickness)
        pygame.draw.circle(
            surface,
            _DISABLED if self.disabled else HUD_TEXT_COLOR,
            (progress, middle),
            max(4, round(10 * scale)),
        )


class OptionSelector(_Control):
    def __init__(
        self,
        options: tuple[str, ...],
        reference_rect: tuple[int, int, int, int],
        screen_size: tuple[int, int],
        *,
        index: int = 0,
    ) -> None:
        if not options:
            raise ValueError("OptionSelector requires at least one option")

        if not 0 <= index < len(options):
            raise ValueError("Option index is out of range")

        super().__init__(reference_rect, screen_size)

        self.options = options
        self.index = index

    @property
    def value(self) -> str:
        return self.options[self.index]

    def select(self, index: int) -> bool:
        next_index = max(0, min(len(self.options) - 1, index))
        changed = next_index != self.index
        self.index = next_index

        return changed

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.disabled:
            return False

        self._handle_hover(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.pressed = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if not self.pressed or not self.rect.collidepoint(event.pos):
                self.pressed = False
                return False
            self.pressed = False
            if event.pos[0] < self.rect.left + self.rect.width // 4:
                return self.select(self.index - 1)
            if event.pos[0] >= self.rect.right - self.rect.width // 4:
                return self.select(self.index + 1)
            return False
        elif self.focused and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                return self.select(self.index - 1)
            if event.key in (pygame.K_RIGHT, pygame.K_d):
                return self.select(self.index + 1)

        return False

    def draw(self, surface: pygame.Surface) -> None:
        self._draw_panel(surface)
        self._draw_text(surface, "<", (self.rect.left + self.rect.width // 8, self.rect.centery))
        self._draw_text(surface, self.value, self.rect.center)
        self._draw_text(surface, ">", (self.rect.right - self.rect.width // 8, self.rect.centery))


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
        padding = max(2, round(14 * scale))
        size = max(1, min(self.rect.height - 2 * padding, round(30 * scale)))
        square = pygame.Rect(
            self.rect.left + padding,
            self.rect.centery - size // 2,
            size,
            size,
        )
        color = _DISABLED if self.disabled else _ACCENT if self.checked else _PANEL

        pygame.draw.rect(surface, color, square, border_radius=max(1, round(4 * scale)))
        pygame.draw.rect(
            surface,
            _BORDER,
            square,
            width=max(1, round(2 * scale)),
            border_radius=max(1, round(4 * scale)),
        )

        if self.checked:
            tint = _MUTED if self.disabled else _PANEL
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


class LanguageSelector(_Control):
    """Two selectable, scale-aware flag tiles; supports keyboard and pointer."""

    LANGUAGES = ("pl", "en")

    def __init__(
        self,
        reference_rect: tuple[int, int, int, int],
        screen_size: tuple[int, int],
        *,
        language: str = "pl",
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
        radius = max(2, round(10 * scale))

        for index, tile in enumerate(self._tiles()):
            code = self.LANGUAGES[index]
            selected = self.language == code
            pygame.draw.rect(surface, _HOVER if selected else _PANEL, tile, border_radius=radius)
            pygame.draw.rect(
                surface,
                _ACCENT if selected else _BORDER if not self.focused else HUD_TEXT_COLOR,
                tile,
                max(1, round((3 if selected else 2) * scale)),
                border_radius=radius,
            )
            flag = pygame.Rect(0, 0, max(1, round(57 * scale)), max(1, round(35 * scale)))
            flag.midleft = (tile.left + round(14 * scale), tile.centery)
            self._draw_flag(surface, flag, code)
            self._draw_text(
                surface,
                "PL" if code == "pl" else "EN",
                ((flag.right + tile.right) // 2, tile.centery),
                color=HUD_TEXT_COLOR if selected else _MUTED,
            )
