import pygame

from crystal_scout.pygame_app import theme
from crystal_scout.pygame_app.instructions import InstructionsScreen
from crystal_scout.pygame_app.pause import PauseScreen
from crystal_scout.pygame_app.preferences import Preferences
from crystal_scout.pygame_app.settings import SettingsScreen
from crystal_scout.pygame_app.widgets import Button, Checkbox, Slider


def test_settings_and_pause_panels_keep_the_same_colors(surface: pygame.Surface) -> None:
    # Arrange
    settings = SettingsScreen(surface, Preferences(), ((1280, 720),))
    pause = PauseScreen(surface)

    # Act
    settings.draw()
    settings_fill = surface.get_at((200, 100))[:3]
    settings_border = surface.get_at((175, 100))[:3]
    pause.draw()
    pause_fill = surface.get_at((350, 180))[:3]
    pause_border = surface.get_at((340, 180))[:3]

    # Assert
    assert settings_fill == theme.SCREEN_PANEL_COLOR
    assert settings_border == theme.SCREEN_PANEL_BORDER_COLOR
    assert pause_fill == settings_fill
    assert pause_border == settings_border


def test_instructions_panel_keeps_its_own_palette(surface: pygame.Surface) -> None:
    # Arrange
    instructions = InstructionsScreen(surface)

    # Act
    instructions.draw()
    fill = surface.get_at((115, 200))[:3]
    border = surface.get_at((105, 200))[:3]

    # Assert
    assert fill == theme.INSTRUCTIONS_PANEL_COLOR
    assert border == theme.INSTRUCTIONS_PANEL_BORDER_COLOR


def test_widgets_share_the_control_palette(surface: pygame.Surface) -> None:
    # Arrange
    button = Button("Play", (100, 100, 300, 70), surface.get_size())
    checkbox = Checkbox("Sound", (100, 200, 300, 70), surface.get_size())
    slider = Slider((100, 300, 300, 70), surface.get_size())

    # Act
    button.draw(surface)
    checkbox.draw(surface)
    slider.draw(surface)
    button_color = surface.get_at((110, 135))[:3]
    checkbox_color = surface.get_at((390, 235))[:3]
    slider_color = surface.get_at((110, 310))[:3]

    # Assert
    assert button_color == theme.CONTROL_PANEL_COLOR
    assert checkbox_color == button_color
    assert slider_color == button_color


def test_focused_widget_uses_the_shared_accent(surface: pygame.Surface) -> None:
    # Arrange
    button = Button("Play", (100, 100, 300, 70), surface.get_size())
    button.focused = True

    # Act
    button.draw(surface)
    focus_color = surface.get_at((100, 135))[:3]

    # Assert
    assert focus_color == theme.ACCENT_COLOR
