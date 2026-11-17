from enum import StrEnum

import pygame

from crystal_scout.pygame_app.config import (
    SCREEN_PANEL_BORDER_RADIUS,
    SCREEN_PANEL_BORDER_WIDTH,
)
from crystal_scout.pygame_app.focus_navigation import FocusNavigator
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    ACCENT_COLOR,
    HUD_TEXT_COLOR,
    MUTED_COLOR,
    PAUSE_SHADE_COLOR,
    SCREEN_PANEL_BORDER_COLOR,
    SCREEN_PANEL_COLOR,
)
from crystal_scout.pygame_app.widgets import Button


class PauseAction(StrEnum):
    RESUME = "resume"
    SETTINGS = "settings"
    MENU = "menu"


# All positions use the 1280 x 720 reference canvas; ScreenLayout scales them.
_PAUSE_PANEL_RECT = (340, 145, 600, 510)
_PAUSE_RESUME_RECT = (430, 342, 420, 70)
_PAUSE_SETTINGS_RECT = (430, 435, 420, 70)
_PAUSE_MENU_RECT = (430, 528, 420, 70)


class PauseScreen:
    def __init__(self, screen: pygame.Surface, localizer: Localizer | None = None) -> None:
        self.localizer = localizer or Localizer()
        self.resume_button = Button("", _PAUSE_RESUME_RECT, screen.get_size())
        self.settings_button = Button("", _PAUSE_SETTINGS_RECT, screen.get_size())
        self.menu_button = Button("", _PAUSE_MENU_RECT, screen.get_size())

        self.buttons = (self.resume_button, self.settings_button, self.menu_button)
        self._actions = (PauseAction.RESUME, PauseAction.SETTINGS, PauseAction.MENU)
        self._focus_navigation = FocusNavigator(self.buttons)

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
        self._shade.fill(PAUSE_SHADE_COLOR)

        for button in self.buttons:
            button.resize(screen.get_size())

    def set_language(self) -> None:
        t = self.localizer.text

        self.resume_button.label = t("pause.resume")
        self.settings_button.label = t("pause.settings")
        self.menu_button.label = t("pause.menu")

    def reset_interaction(self) -> None:
        self._focus_navigation.reset_interaction()

    def handle_event(self, event: pygame.event.Event) -> PauseAction | None:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            return PauseAction.RESUME

        if self._focus_navigation.handle_event(event):
            return None

        for button, action in zip(self.buttons, self._actions, strict=True):
            if button.handle_event(event):
                return action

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
        panel = pygame.Rect(layout.scale_ui_rect(_PAUSE_PANEL_RECT))
        pygame.draw.rect(
            self.screen, SCREEN_PANEL_COLOR, panel, border_radius=SCREEN_PANEL_BORDER_RADIUS
        )
        pygame.draw.rect(
            self.screen,
            SCREEN_PANEL_BORDER_COLOR,
            panel,
            SCREEN_PANEL_BORDER_WIDTH,
            border_radius=SCREEN_PANEL_BORDER_RADIUS,
        )

        self._draw_centered(self.localizer.text("pause.title"), self._title_font, 230, ACCENT_COLOR)
        self._draw_centered(
            self.localizer.text("pause.description"), self._body_font, 292, HUD_TEXT_COLOR
        )

        for button in self.buttons:
            button.draw(self.screen)

        self._draw_centered(self.localizer.text("pause.hint"), self._hint_font, 634, MUTED_COLOR)
