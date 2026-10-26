from enum import StrEnum

import pygame

from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import BACKGROUND_COLOR, HUD_TEXT_COLOR
from crystal_scout.pygame_app.widgets import Button

_ACCENT_COLOR = (106, 222, 198)
_MUTED_COLOR = (145, 170, 192)


class MenuAction(StrEnum):
    START = "start"
    QUIT = "quit"


class MainMenuScreen:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        scale = ScreenLayout(screen.get_size()).ui_scale

        self._title_font = pygame.font.Font(None, max(1, round(84 * scale)))
        self._body_font = pygame.font.Font(None, max(1, round(38 * scale)))
        self._hint_font = pygame.font.Font(None, max(1, round(28 * scale)))

        self.start_button = Button("NOWA GRA", (440, 390, 400, 72), screen.get_size())
        self.quit_button = Button("WYJŚCIE", (440, 486, 400, 72), screen.get_size())
        self.buttons = (self.start_button, self.quit_button)
        self._focus_index = 0
        self.start_button.focused = True

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen
        scale = ScreenLayout(screen.get_size()).ui_scale

        self._title_font = pygame.font.Font(None, max(1, round(84 * scale)))
        self._body_font = pygame.font.Font(None, max(1, round(38 * scale)))
        self._hint_font = pygame.font.Font(None, max(1, round(28 * scale)))

        for button in self.buttons:
            button.resize(screen.get_size())

    def reset_interaction(self) -> None:
        for button in self.buttons:
            button.reset_interaction()

        self._focus_index = 0
        self.start_button.focused = True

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

        for button, action in (
            (self.start_button, MenuAction.START),
            (self.quit_button, MenuAction.QUIT),
        ):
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
        center = (
            self.screen.get_width() // 2,
            round(self.screen.get_height() * height_fraction),
        )
        self.screen.blit(image, image.get_rect(center=center))

    def draw(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)

        self._draw_centered("CRYSTAL SCOUT", self._title_font, 0.27, _ACCENT_COLOR)
        self._draw_centered("Kryształowy Zwiadowca", self._body_font, 0.38, HUD_TEXT_COLOR)

        for button in self.buttons:
            button.draw(self.screen)

        self._draw_centered("STRZAŁKI / ENTER / MYSZ", self._hint_font, 0.86, _MUTED_COLOR)
