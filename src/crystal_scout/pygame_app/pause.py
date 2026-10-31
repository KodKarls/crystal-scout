from enum import StrEnum

import pygame

from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu_art import ACCENT_COLOR, MUTED_COLOR
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import HUD_TEXT_COLOR
from crystal_scout.pygame_app.widgets import Button


class PauseAction(StrEnum):
    RESUME = "resume"
    SETTINGS = "settings"
    MENU = "menu"


class PauseScreen:
    def __init__(self, screen: pygame.Surface, localizer: Localizer | None = None) -> None:
        self.localizer = localizer or Localizer()
        self.resume_button = Button("", (430, 342, 420, 70), screen.get_size())
        self.settings_button = Button("", (430, 435, 420, 70), screen.get_size())
        self.menu_button = Button("", (430, 528, 420, 70), screen.get_size())

        self.buttons = (self.resume_button, self.settings_button, self.menu_button)
        self._actions = (PauseAction.RESUME, PauseAction.SETTINGS, PauseAction.MENU)
        self._focus_index = 0

        self.resize(screen)
        self.set_language()
        self.reset_interaction()

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen

        layout = ScreenLayout(screen.get_size())
        scale = layout.ui_scale

        self._title_font = pygame.font.Font(None, max(1, round(72 * scale)))
        self._body_font = pygame.font.Font(None, max(1, round(30 * scale)))
        self._hint_font = pygame.font.Font(None, max(1, round(25 * scale)))
        self._shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        self._shade.fill((6, 12, 24, 190))

        for button in self.buttons:
            button.resize(screen.get_size())

    def set_language(self) -> None:
        t = self.localizer.text

        self.resume_button.label = t("pause.resume")
        self.settings_button.label = t("pause.settings")
        self.menu_button.label = t("pause.menu")

    def reset_interaction(self) -> None:
        for button in self.buttons:
            button.reset_interaction()

        self._focus(0)

    def _focus(self, index: int) -> None:
        self._focus_index = index
        for i, button in enumerate(self.buttons):
            button.focused = i == index

    def handle_event(self, event: pygame.event.Event) -> PauseAction | None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                return PauseAction.RESUME
            if event.key in (pygame.K_UP, pygame.K_DOWN):
                direction = 1 if event.key == pygame.K_DOWN else -1
                self._focus((self._focus_index + direction) % len(self.buttons))
                return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, button in enumerate(self.buttons):
                if button.rect.collidepoint(event.pos):
                    self._focus(index)
                    break

        for button, action in zip(self.buttons, self._actions, strict=True):
            if button.handle_event(event):
                return action

        self.settings_button.handle_event(event)
        return None

    def _draw_centered(
        self, text: str, font: pygame.font.Font, y: int, color: tuple[int, int, int]
    ) -> None:
        image = font.render(text, True, color)
        layout = ScreenLayout(self.screen.get_size())
        _, center_y, _, _ = layout.scale_ui_rect((640, y, 1, 1))

        self.screen.blit(image, image.get_rect(center=(self.screen.get_width() // 2, center_y)))

    def draw(self) -> None:
        self.screen.blit(self._shade, (0, 0))
        layout = ScreenLayout(self.screen.get_size())
        panel = pygame.Rect(layout.scale_ui_rect((340, 145, 600, 510)))
        pygame.draw.rect(self.screen, (19, 34, 54), panel, border_radius=14)
        pygame.draw.rect(self.screen, (73, 122, 139), panel, 2, border_radius=14)

        self._draw_centered(self.localizer.text("pause.title"), self._title_font, 230, ACCENT_COLOR)
        self._draw_centered(
            self.localizer.text("pause.description"), self._body_font, 292, HUD_TEXT_COLOR
        )

        for button in self.buttons:
            button.draw(self.screen)

        self._draw_centered(self.localizer.text("pause.hint"), self._hint_font, 634, MUTED_COLOR)
