"""Regression tests for shared focus behavior and screen-specific actions."""

import pygame
import pytest

from crystal_scout.pygame_app.focus_navigation import FocusNavigator
from crystal_scout.pygame_app.menu import MainMenuScreen, MenuAction
from crystal_scout.pygame_app.pause import PauseAction, PauseScreen
from crystal_scout.pygame_app.preferences import Preferences
from crystal_scout.pygame_app.settings import SettingsAction, SettingsScreen
from crystal_scout.pygame_app.widgets import Button
from crystal_scout.pygame_app.widgets._base import _Control


def _screen(name: str, surface: pygame.Surface) -> MainMenuScreen | PauseScreen | SettingsScreen:
    if name == "menu":
        return MainMenuScreen(surface)
    if name == "pause":
        return PauseScreen(surface)
    return SettingsScreen(surface, Preferences(), ((1280, 720), (1600, 900)))


def _controls(
    screen: MainMenuScreen | PauseScreen | SettingsScreen,
) -> tuple[_Control, ...]:
    if isinstance(screen, SettingsScreen):
        return screen.controls
    return screen.buttons


def _focused_indices(controls: tuple[_Control, ...]) -> list[int]:
    return [index for index, control in enumerate(controls) if control.focused]


def test_focus_navigator_rejects_empty_collection() -> None:
    # Arrange
    controls: tuple[_Control, ...] = ()

    # Act
    with pytest.raises(ValueError) as error:
        FocusNavigator(controls)

    # Assert
    assert str(error.value) == "FocusNavigator requires at least one control"


def test_focus_navigator_rejects_out_of_range_index(surface: pygame.Surface) -> None:
    # Arrange
    button = Button("OK", (440, 282, 400, 70), surface.get_size())
    navigation = FocusNavigator((button,))
    navigation.reset_interaction()

    # Act
    with pytest.raises(IndexError) as error:
        navigation.focus(1)

    # Assert
    assert str(error.value) == "Focus index is out of range"
    assert navigation.index == 0
    assert button.focused


@pytest.mark.parametrize("screen_name", ["menu", "pause", "settings"])
def test_keyboard_focus_wraps_in_all_screens(screen_name: str, surface: pygame.Surface) -> None:
    # Arrange
    screen = _screen(screen_name, surface)
    controls = _controls(screen)
    up = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)
    down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
    initial_focus = _focused_indices(controls)

    # Act
    up_action = screen.handle_event(up)
    focus_after_up = _focused_indices(controls)
    down_action = screen.handle_event(down)
    focus_after_down = _focused_indices(controls)
    next_action = screen.handle_event(down)
    focus_after_next = _focused_indices(controls)

    # Assert
    assert initial_focus == [0]
    assert up_action is None
    assert focus_after_up == [len(controls) - 1]
    assert down_action is None
    assert focus_after_down == [0]
    assert next_action is None
    assert focus_after_next == [1]


@pytest.mark.parametrize("screen_name", ["menu", "pause", "settings"])
def test_mouse_press_focuses_control_without_triggering_its_action(
    screen_name: str, surface: pygame.Surface
) -> None:
    # Arrange
    screen = _screen(screen_name, surface)
    controls = _controls(screen)
    target = controls[-1]
    left_press = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=target.rect.center)
    right_press = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=controls[0].rect.center)
    outside_press = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(0, 0))

    # Act
    action_on_press = screen.handle_event(left_press)
    focus_on_press = _focused_indices(controls)
    action_on_right_click = screen.handle_event(right_press)
    focus_on_right_click = _focused_indices(controls)
    action_on_outside_click = screen.handle_event(outside_press)
    focus_on_outside_click = _focused_indices(controls)

    # Assert
    assert action_on_press is None
    assert focus_on_press == [len(controls) - 1]
    assert action_on_right_click is None
    assert focus_on_right_click == focus_on_press
    assert action_on_outside_click is None
    assert focus_on_outside_click == focus_on_press


@pytest.mark.parametrize("screen_name", ["menu", "pause", "settings"])
def test_reset_clears_focus_pointer_state_and_restores_first_control(
    screen_name: str, surface: pygame.Surface
) -> None:
    # Arrange
    screen = _screen(screen_name, surface)
    controls = _controls(screen)
    screen.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
    for control in controls:
        control.hovered = True
        control.pressed = True
    if isinstance(screen, SettingsScreen):
        screen.message = "Error"

    # Act
    screen.reset_interaction()

    # Assert
    assert _focused_indices(controls) == [0]
    assert all(not control.hovered and not control.pressed for control in controls)
    if isinstance(screen, SettingsScreen):
        assert screen.message == ""


def test_menu_keeps_its_own_keyboard_actions(surface: pygame.Surface) -> None:
    # Arrange
    menu = MainMenuScreen(surface)
    enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
    down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)

    # Act
    start_action = menu.handle_event(enter)
    menu.handle_event(down)
    instructions_action = menu.handle_event(enter)
    escape_action = menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    # Assert
    assert start_action is MenuAction.START
    assert instructions_action is MenuAction.INSTRUCTIONS
    assert escape_action is None


@pytest.mark.parametrize("key", [pygame.K_ESCAPE, pygame.K_p])
def test_pause_shortcuts_still_resume_without_changing_focus(
    key: int, surface: pygame.Surface
) -> None:
    # Arrange
    pause = PauseScreen(surface)
    pause.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
    focused_before = _focused_indices(pause.buttons)

    # Act
    action = pause.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    # Assert
    assert action is PauseAction.RESUME
    assert _focused_indices(pause.buttons) == focused_before


def test_settings_keeps_individual_control_actions(surface: pygame.Surface) -> None:
    # Arrange
    settings = SettingsScreen(surface, Preferences(), ((1280, 720), (1600, 900)))
    down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
    right = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
    enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)

    # Act
    resolution_action = settings.handle_event(right)
    settings.handle_event(down)
    fullscreen_action = settings.handle_event(enter)
    settings.handle_event(down)
    music_action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    settings.handle_event(down)
    sfx_action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    settings.handle_event(down)
    language_action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    settings.handle_event(down)
    back_action = settings.handle_event(enter)

    # Assert
    assert resolution_action is SettingsAction.DISPLAY
    assert settings.resolution_selector.index == 1
    assert fullscreen_action is SettingsAction.DISPLAY
    assert settings.fullscreen_checkbox.checked
    assert music_action is SettingsAction.MUSIC
    assert sfx_action is SettingsAction.SFX
    assert language_action is SettingsAction.LANGUAGE
    assert settings.language_selector.language == "pl"
    assert back_action is SettingsAction.BACK


def test_settings_escape_remains_back_action(surface: pygame.Surface) -> None:
    # Arrange
    settings = SettingsScreen(surface, Preferences(), ((1280, 720),))
    settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))

    # Act
    action = settings.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    # Assert
    assert action is SettingsAction.BACK
    assert settings.fullscreen_checkbox.focused


@pytest.mark.parametrize(
    ("screen_name", "expected_action"),
    [
        ("menu", MenuAction.QUIT),
        ("pause", PauseAction.MENU),
        ("settings", SettingsAction.BACK),
    ],
)
def test_mouse_release_keeps_screen_specific_actions(
    screen_name: str,
    expected_action: MenuAction | PauseAction | SettingsAction,
    surface: pygame.Surface,
) -> None:
    # Arrange
    screen = _screen(screen_name, surface)
    target = _controls(screen)[-1]
    press = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=target.rect.center)
    release = pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=target.rect.center)

    # Act
    pressed_action = screen.handle_event(press)
    released_action = screen.handle_event(release)

    # Assert
    assert pressed_action is None
    assert released_action is expected_action
