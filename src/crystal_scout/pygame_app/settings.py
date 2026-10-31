from enum import StrEnum

import pygame

from crystal_scout.pygame_app.display import DisplaySettings
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu_art import ACCENT_COLOR, MUTED_COLOR, MenuArtwork
from crystal_scout.pygame_app.preferences import Preferences
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import HUD_TEXT_COLOR
from crystal_scout.pygame_app.widgets import (
    Button,
    Checkbox,
    LanguageSelector,
    OptionSelector,
    Slider,
)


class SettingsAction(StrEnum):
    BACK = "back"
    DISPLAY = "display"
    MUSIC = "music"
    SFX = "sfx"
    LANGUAGE = "language"


class SettingsScreen:
    def __init__(
        self,
        screen: pygame.Surface,
        preferences: Preferences,
        resolutions: tuple[tuple[int, int], ...],
        localizer: Localizer | None = None,
    ) -> None:
        if not resolutions:
            raise ValueError("Settings screen requires at least one resolution")

        self.localizer = localizer or Localizer()
        self.screen = screen
        self.resolutions = resolutions
        self.artwork = MenuArtwork(screen.get_size())
        labels = tuple(f"{width} x {height}" for width, height in resolutions)
        self.resolution_selector = OptionSelector(labels, (575, 158, 450, 60), screen.get_size())
        self.fullscreen_checkbox = Checkbox("", (575, 237, 450, 60), screen.get_size())
        self.music_slider = Slider((575, 316, 450, 60), screen.get_size(), step=0.05)
        self.sfx_slider = Slider((575, 395, 450, 60), screen.get_size(), step=0.05)
        self.language_selector = LanguageSelector((575, 478, 450, 64), screen.get_size())
        self.back_button = Button("", (455, 575, 370, 64), screen.get_size())
        self.controls: tuple[
            OptionSelector | Checkbox | Slider | LanguageSelector | Button, ...
        ] = (
            self.resolution_selector,
            self.fullscreen_checkbox,
            self.music_slider,
            self.sfx_slider,
            self.language_selector,
            self.back_button,
        )
        self._actions = (
            SettingsAction.DISPLAY,
            SettingsAction.DISPLAY,
            SettingsAction.MUSIC,
            SettingsAction.SFX,
            SettingsAction.LANGUAGE,
            SettingsAction.BACK,
        )
        self._focus_index = 0
        self.message = ""

        self.resize(screen)
        self.sync(preferences)
        self.set_language()
        self.reset_interaction()

    @property
    def display_settings(self) -> DisplaySettings:
        return DisplaySettings(
            self.resolutions[self.resolution_selector.index], self.fullscreen_checkbox.checked
        )

    def set_language(self) -> None:
        self.fullscreen_checkbox.label = self.localizer.text("settings.fullscreen")
        self.back_button.label = self.localizer.text("settings.back")
        self.language_selector.set_language(self.localizer.language)

    def sync(self, preferences: Preferences) -> None:
        index = self.resolutions.index(preferences.display.window_size)
        self.resolution_selector.select(index)
        self.fullscreen_checkbox.set_checked(preferences.display.fullscreen)
        self.music_slider.set_value(preferences.music_volume)
        self.sfx_slider.set_value(preferences.sfx_volume)
        self.language_selector.set_language(preferences.language)

    def set_resolutions(
        self, resolutions: tuple[tuple[int, int], ...], preferences: Preferences
    ) -> None:
        self.resolutions = resolutions
        self.resolution_selector.options = tuple(
            f"{width} x {height}" for width, height in resolutions
        )
        self.sync(preferences)

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.artwork.resize(screen.get_size())
        scale = ScreenLayout(screen.get_size()).ui_scale
        self._title_font = pygame.font.Font(None, max(1, round(72 * scale)))
        self._label_font = pygame.font.Font(None, max(1, round(32 * scale)))
        self._hint_font = pygame.font.Font(None, max(1, round(24 * scale)))
        for control in self.controls:
            control.resize(screen.get_size())

    def reset_interaction(self) -> None:
        for control in self.controls:
            control.reset_interaction()
        self._focus(0)
        self.message = ""

    def _focus(self, index: int) -> None:
        self._focus_index = index
        for i, control in enumerate(self.controls):
            control.focused = i == index

    def handle_event(self, event: pygame.event.Event) -> SettingsAction | None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return SettingsAction.BACK
            if event.key in (pygame.K_DOWN, pygame.K_UP):
                direction = 1 if event.key == pygame.K_DOWN else -1
                self._focus((self._focus_index + direction) % len(self.controls))
                return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, control in enumerate(self.controls):
                if control.rect.collidepoint(event.pos):
                    self._focus(i)
                    break

        for control, action in zip(self.controls, self._actions, strict=True):
            if control.handle_event(event):
                return action
        return None

    def _draw_label(self, label: str, x: int, y: int) -> None:
        layout = ScreenLayout(self.screen.get_size())
        px, py, _, _ = layout.scale_ui_rect((x, y, 1, 1))
        image = self._label_font.render(label, True, HUD_TEXT_COLOR)
        self.screen.blit(image, image.get_rect(midleft=(px, py)))

    def draw(self) -> None:
        self.artwork.draw(self.screen)
        layout = ScreenLayout(self.screen.get_size())

        panel = pygame.Rect(layout.scale_ui_rect((175, 48, 930, 634)))
        pygame.draw.rect(self.screen, (19, 34, 54), panel, border_radius=14)
        pygame.draw.rect(self.screen, (73, 122, 139), panel, 2, border_radius=14)

        title = self._title_font.render(self.localizer.text("settings.title"), True, ACCENT_COLOR)
        _, title_y, _, _ = layout.scale_ui_rect((640, 108, 1, 1))
        self.screen.blit(title, title.get_rect(center=(self.screen.get_width() // 2, title_y)))

        for key, y in (
            ("settings.resolution", 188),
            ("settings.display_mode", 267),
            ("settings.music", 346),
            ("settings.sfx", 425),
            ("settings.language", 510),
        ):
            self._draw_label(self.localizer.text(key), 240, y)

        for control in self.controls:
            control.draw(self.screen)

        self._draw_label(f"{self.music_slider.value:.0%}", 1038, 346)
        self._draw_label(f"{self.sfx_slider.value:.0%}", 1038, 425)

        hint = self.message or self.localizer.text("settings.hint")
        color = (255, 199, 130) if self.message else MUTED_COLOR
        image = self._hint_font.render(hint, True, color)
        _, hint_y, _, _ = layout.scale_ui_rect((640, 663, 1, 1))
        self.screen.blit(image, image.get_rect(center=(self.screen.get_width() // 2, hint_y)))
