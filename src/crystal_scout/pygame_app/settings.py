from enum import StrEnum

import pygame

from crystal_scout.pygame_app.config import (
    SCREEN_PANEL_BORDER_RADIUS,
    SCREEN_PANEL_BORDER_WIDTH,
)
from crystal_scout.pygame_app.display import DisplaySettings
from crystal_scout.pygame_app.focus_navigation import FocusNavigator
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu_art import MenuArtwork
from crystal_scout.pygame_app.preferences import Preferences
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    ACCENT_COLOR,
    HUD_TEXT_COLOR,
    MUTED_COLOR,
    SCREEN_PANEL_BORDER_COLOR,
    SCREEN_PANEL_COLOR,
    SETTINGS_FEEDBACK_COLOR,
)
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


# All positions use the 1280 x 720 reference canvas; ScreenLayout scales them.
_SETTINGS_PANEL_RECT = (175, 48, 930, 634)
_SETTINGS_TITLE_POINT = (640, 108)
_SETTINGS_HINT_POINT = (640, 663)
_SETTINGS_LABEL_X = 240
_SETTINGS_VALUE_X = 1038

_RESOLUTION_RECT = (575, 158, 450, 60)
_FULLSCREEN_RECT = (575, 237, 450, 60)
_MUSIC_RECT = (575, 316, 450, 60)
_SFX_RECT = (575, 395, 450, 60)
_LANGUAGE_RECT = (575, 478, 450, 64)
_BACK_RECT = (455, 575, 370, 64)

_SETTINGS_FIELD_LABELS = (
    ("settings.resolution", _RESOLUTION_RECT),
    ("settings.display_mode", _FULLSCREEN_RECT),
    ("settings.music", _MUSIC_RECT),
    ("settings.sfx", _SFX_RECT),
    ("settings.language", _LANGUAGE_RECT),
)


def _reference_center_y(rect: tuple[int, int, int, int]) -> int:
    return rect[1] + rect[3] // 2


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
        self.resolution_selector = OptionSelector(labels, _RESOLUTION_RECT, screen.get_size())
        self.fullscreen_checkbox = Checkbox("", _FULLSCREEN_RECT, screen.get_size())
        self.music_slider = Slider(_MUSIC_RECT, screen.get_size(), step=0.05)
        self.sfx_slider = Slider(_SFX_RECT, screen.get_size(), step=0.05)
        self.language_selector = LanguageSelector(_LANGUAGE_RECT, screen.get_size())
        self.back_button = Button("", _BACK_RECT, screen.get_size())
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
        self._focus_navigation = FocusNavigator(self.controls)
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
        self._focus_navigation.reset_interaction()
        self.message = ""

    def handle_event(self, event: pygame.event.Event) -> SettingsAction | None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return SettingsAction.BACK

        if self._focus_navigation.handle_event(event):
            return None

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

        panel = pygame.Rect(layout.scale_ui_rect(_SETTINGS_PANEL_RECT))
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

        title = self._title_font.render(self.localizer.text("settings.title"), True, ACCENT_COLOR)
        _, title_y, _, _ = layout.scale_ui_rect((*_SETTINGS_TITLE_POINT, 1, 1))
        self.screen.blit(title, title.get_rect(center=(self.screen.get_width() // 2, title_y)))

        for key, reference_rect in _SETTINGS_FIELD_LABELS:
            self._draw_label(
                self.localizer.text(key), _SETTINGS_LABEL_X, _reference_center_y(reference_rect)
            )

        for control in self.controls:
            control.draw(self.screen)

        self._draw_label(
            f"{self.music_slider.value:.0%}", _SETTINGS_VALUE_X, _reference_center_y(_MUSIC_RECT)
        )
        self._draw_label(
            f"{self.sfx_slider.value:.0%}", _SETTINGS_VALUE_X, _reference_center_y(_SFX_RECT)
        )

        hint = self.message or self.localizer.text("settings.hint")
        color = SETTINGS_FEEDBACK_COLOR if self.message else MUTED_COLOR
        image = self._hint_font.render(hint, True, color)
        _, hint_y, _, _ = layout.scale_ui_rect((*_SETTINGS_HINT_POINT, 1, 1))
        self.screen.blit(image, image.get_rect(center=(self.screen.get_width() // 2, hint_y)))
