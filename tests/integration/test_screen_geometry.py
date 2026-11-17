"""Reference-space geometry must stay stable across menu, pause, and settings."""

import pygame
import pytest

from crystal_scout.pygame_app.menu import MainMenuScreen
from crystal_scout.pygame_app.pause import PauseScreen
from crystal_scout.pygame_app.preferences import Preferences
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.settings import SettingsScreen


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (2560, 1080)])
def test_menu_pause_and_settings_keep_control_hitboxes(
    screen_size: tuple[int, int],
) -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface(screen_size)
    menu = MainMenuScreen(surface)
    pause = PauseScreen(surface)
    settings = SettingsScreen(surface, Preferences(), ((1280, 720),))
    layout = ScreenLayout(screen_size)
    expected_menu = (
        (440, 282, 400, 70),
        (440, 367, 400, 70),
        (440, 452, 400, 70),
        (440, 537, 400, 70),
    )
    expected_pause = (
        (430, 342, 420, 70),
        (430, 435, 420, 70),
        (430, 528, 420, 70),
    )
    expected_settings = (
        (575, 158, 450, 60),
        (575, 237, 450, 60),
        (575, 316, 450, 60),
        (575, 395, 450, 60),
        (575, 478, 450, 64),
        (455, 575, 370, 64),
    )

    # Act
    menu_rects = tuple(tuple(button.rect) for button in menu.buttons)
    pause_rects = tuple(tuple(button.rect) for button in pause.buttons)
    settings_rects = tuple(tuple(control.rect) for control in settings.controls)

    # Assert
    assert menu_rects == tuple(layout.scale_ui_rect(rect) for rect in expected_menu)
    assert pause_rects == tuple(layout.scale_ui_rect(rect) for rect in expected_pause)
    assert settings_rects == tuple(layout.scale_ui_rect(rect) for rect in expected_settings)


def test_settings_labels_remain_aligned_with_their_controls(
    surface: pygame.Surface, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    settings = SettingsScreen(surface, Preferences(), ((1280, 720),))
    labels: list[tuple[str, int, int]] = []

    def capture_label(label: str, x: int, y: int) -> None:
        labels.append((label, x, y))

    monkeypatch.setattr(settings, "_draw_label", capture_label)
    translate = settings.localizer.text

    # Act
    settings.draw()

    # Assert
    assert labels == [
        (translate("settings.resolution"), 240, 188),
        (translate("settings.display_mode"), 240, 267),
        (translate("settings.music"), 240, 346),
        (translate("settings.sfx"), 240, 425),
        (translate("settings.language"), 240, 510),
        ("100%", 1038, 346),
        ("100%", 1038, 425),
    ]
