from enum import StrEnum

import pygame

from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu_art import ACCENT_COLOR, MUTED_COLOR, MenuArtwork
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import HUD_TEXT_COLOR
from crystal_scout.pygame_app.widgets import Button


class MenuAction(StrEnum):
    START = "start"
    INSTRUCTIONS = "instructions"
    SETTINGS = "settings"
    QUIT = "quit"


class MainMenuScreen:
    def __init__(self, screen: pygame.Surface, localizer: Localizer | None = None) -> None:
        self.localizer = localizer or Localizer()
        self.screen = screen
        self.artwork = MenuArtwork(screen.get_size())

        self.start_button = Button("", (440, 282, 400, 70), screen.get_size())
        self.instructions_button = Button("", (440, 367, 400, 70), screen.get_size())
        self.settings_button = Button("", (440, 452, 400, 70), screen.get_size())
        self.quit_button = Button("", (440, 537, 400, 70), screen.get_size())
        self.buttons = (
            self.start_button,
            self.instructions_button,
            self.settings_button,
            self.quit_button,
        )
        self._actions = (
            MenuAction.START,
            MenuAction.INSTRUCTIONS,
            MenuAction.SETTINGS,
            MenuAction.QUIT,
        )
        self._focus_index = 0

        self.resize(screen)
        self.set_language()
        self.reset_interaction()

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.artwork.resize(screen.get_size())
        scale = ScreenLayout(screen.get_size()).ui_scale
        self._title_font = pygame.font.Font(None, max(1, round(88 * scale)))
        self._body_font = pygame.font.Font(None, max(1, round(34 * scale)))
        self._hint_font = pygame.font.Font(None, max(1, round(26 * scale)))

        for button in self.buttons:
            button.resize(screen.get_size())

    def set_language(self) -> None:
        t = self.localizer.text

        self.start_button.label = t("menu.start")
        self.instructions_button.label = t("menu.instructions")
        self.settings_button.label = t("menu.settings")
        self.quit_button.label = t("menu.quit")

    def reset_interaction(self) -> None:
        for button in self.buttons:
            button.reset_interaction()

        self._focus(0)

    def _focus(self, index: int) -> None:
        self._focus_index = index

        for i, button in enumerate(self.buttons):
            button.focused = i == index

    def handle_event(self, event: pygame.event.Event) -> MenuAction | None:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_DOWN, pygame.K_UP):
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

        return None

    def _draw_centered(
        self,
        text: str,
        font: pygame.font.Font,
        height_fraction: float,
        color: tuple[int, int, int],
    ) -> None:
        image = font.render(text, True, color)
        position = (self.screen.get_width() // 2, round(self.screen.get_height() * height_fraction))
        self.screen.blit(image, image.get_rect(center=position))

    def draw(self) -> None:
        self.artwork.draw(self.screen)
        self._draw_centered(
            self.localizer.text("brand.title"), self._title_font, 0.18, ACCENT_COLOR
        )
        self._draw_centered(
            self.localizer.text("brand.subtitle"), self._body_font, 0.28, HUD_TEXT_COLOR
        )

        for button in self.buttons:
            button.draw(self.screen)

        self._draw_centered(self.localizer.text("menu.hint"), self._hint_font, 0.91, MUTED_COLOR)
