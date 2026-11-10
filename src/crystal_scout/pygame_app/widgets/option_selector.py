import pygame

from crystal_scout.pygame_app.widgets._base import _Control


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
