import pygame

from crystal_scout.pygame_app.widgets._base import _Control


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
