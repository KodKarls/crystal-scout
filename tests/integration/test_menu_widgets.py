import pygame
import pytest

from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.menu import MainMenuScreen, MenuAction
from crystal_scout.pygame_app.screens import ScreenId


@pytest.fixture
def menu() -> MainMenuScreen:
    pygame.init()
    return MainMenuScreen(pygame.Surface((1280, 720)))


def test_menu_keyboard_focus_and_action(menu: MainMenuScreen) -> None:
    # Arrange
    initially_focused = menu.start_button.focused
    down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
    enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)

    # Act
    menu.handle_event(down)
    selected_action = menu.handle_event(enter)

    # Assert
    assert initially_focused is True
    assert menu.instructions_button.focused
    assert not menu.start_button.focused
    assert selected_action is MenuAction.INSTRUCTIONS


def test_menu_mouse_can_start_game(menu: MainMenuScreen) -> None:
    # Arrange
    position = menu.start_button.rect.center

    # Act
    on_press = menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))
    on_release = menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=position))

    # Assert
    assert on_press is None
    assert on_release is MenuAction.START


def test_menu_reset_restores_first_button_focus(menu: MainMenuScreen) -> None:
    # Arrange
    menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))

    # Act
    menu.reset_interaction()

    # Assert
    assert menu.start_button.focused
    assert not menu.quit_button.focused
    assert not menu.quit_button.pressed


@pytest.mark.usefixtures("fake_audio")
def test_game_receives_mouse_start_action() -> None:
    # Arrange
    game = Game()
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    game.handle_events()
    position = game.main_menu_screen.start_button.rect.center
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=position))

    # Act
    game.handle_events()

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert game.campaign.level_index == 0


@pytest.mark.usefixtures("fake_audio")
def test_game_receives_mouse_quit_action() -> None:
    # Arrange
    game = Game()
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    game.handle_events()
    position = game.main_menu_screen.quit_button.rect.center
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=position))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


def test_menu_rebinds_controls_after_resize(menu: MainMenuScreen) -> None:
    # Arrange
    larger_surface = pygame.Surface((1920, 1080))

    # Act
    menu.resize(larger_surface)

    # Assert
    assert menu.screen is larger_surface
    assert menu.start_button.rect.size == (600, 105)
    assert menu.start_button.rect.centerx == 960
