"""Standalone instructions screen with one reusable Back button."""

import pygame

from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu_art import MenuArtwork
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    ACCENT_COLOR,
    HUD_TEXT_COLOR,
    INSTRUCTIONS_PANEL_BORDER_COLOR,
    INSTRUCTIONS_PANEL_COLOR,
    MUTED_COLOR,
)
from crystal_scout.pygame_app.widgets import Button


class InstructionsScreen:
    def __init__(self, screen: pygame.Surface, localizer: Localizer | None = None) -> None:
        self.localizer = localizer or Localizer()
        self.back_button = Button("", (440, 618, 400, 62), screen.get_size())
        self.resize(screen)
        self.set_language()
        self.reset_interaction()

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.artwork = MenuArtwork(screen.get_size())

        scale = ScreenLayout(screen.get_size()).ui_scale
        self._title_font = pygame.font.Font(None, max(1, round(63 * scale)))
        self._heading_font = pygame.font.Font(None, max(1, round(30 * scale)))
        self._body_font = pygame.font.Font(None, max(1, round(23 * scale)))
        self._hint_font = pygame.font.Font(None, max(1, round(24 * scale)))

        self.back_button.resize(screen.get_size())

    def set_language(self) -> None:
        self.back_button.label = self.localizer.text("instructions.back")

    def reset_interaction(self) -> None:
        self.back_button.reset_interaction()
        self.back_button.focused = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return True

        return self.back_button.handle_event(event)

    def _blit_text(
        self,
        text: str,
        font: pygame.font.Font,
        pos: tuple[int, int],
        color: tuple[int, int, int],
    ) -> None:
        image = font.render(text, True, color)
        self.screen.blit(image, pos)

    def draw(self) -> None:
        self.artwork.draw(self.screen)
        layout = ScreenLayout(self.screen.get_size())
        scale = layout.ui_scale

        title = self._title_font.render(
            self.localizer.text("instructions.title"), True, ACCENT_COLOR
        )
        title_rect = title.get_rect(center=(self.screen.get_width() // 2, round(95 * scale)))
        self.screen.blit(title, title_rect)

        for column_index, column in enumerate(self.localizer.instructions()):
            x = 105 if column_index == 0 else 665
            panel = pygame.Rect(layout.scale_ui_rect((x, 157, 510, 426)))
            pygame.draw.rect(self.screen, INSTRUCTIONS_PANEL_COLOR, panel, border_radius=12)
            pygame.draw.rect(
                self.screen, INSTRUCTIONS_PANEL_BORDER_COLOR, panel, 2, border_radius=12
            )

            for row_index, (heading, line_one, line_two) in enumerate(column):
                text_x, heading_y, _, _ = layout.scale_ui_rect(
                    (x + 22, 177 + row_index * 139, 1, 1)
                )
                self._blit_text(heading, self._heading_font, (text_x, heading_y), ACCENT_COLOR)
                body_y = heading_y + round(41 * scale)
                self._blit_text(line_one, self._body_font, (text_x, body_y), HUD_TEXT_COLOR)
                self._blit_text(
                    line_two,
                    self._body_font,
                    (text_x, body_y + round(32 * scale)),
                    HUD_TEXT_COLOR,
                )

        self.back_button.draw(self.screen)
        hint = self._hint_font.render(self.localizer.text("instructions.hint"), True, MUTED_COLOR)
        self.screen.blit(
            hint,
            hint.get_rect(center=(self.screen.get_width() // 2, round(700 * scale))),
        )
