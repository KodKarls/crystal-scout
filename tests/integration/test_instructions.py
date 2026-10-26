import pygame
import pytest

from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.instructions import InstructionsScreen
from crystal_scout.pygame_app.menu import MainMenuScreen, MenuAction
from crystal_scout.pygame_app.screens import ScreenId


@pytest.fixture
def game() -> Game:
    instance = Game()
    pygame.event.clear()
    return instance


def press_key(game: Game, key: int) -> None:
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def open_instructions(game: Game) -> None:
    press_key(game, pygame.K_SPACE)  # Skip splash.
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)
    assert game.screen_manager.current is ScreenId.INSTRUCTIONS


def test_instructions_open_from_main_menu(game: Game) -> None:
    # Arrange
    press_key(game, pygame.K_SPACE)
    initial_campaign_state = game.state

    # Act
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)

    # Assert
    assert game.screen_manager.current is ScreenId.INSTRUCTIONS
    assert game.state is initial_campaign_state
    assert game.instructions_screen.back_button.focused


@pytest.mark.parametrize("key", [pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN])
def test_instructions_keyboard_returns_to_menu(game: Game, key: int) -> None:
    # Arrange
    open_instructions(game)

    # Act
    press_key(game, key)

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert game.main_menu_screen.start_button.focused
    assert game.is_running


def test_instructions_mouse_returns_to_menu(game: Game) -> None:
    # Arrange
    open_instructions(game)
    pos = game.instructions_screen.back_button.rect.center
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))

    # Act
    game.handle_events()

    # Assert
    assert game.screen_manager.current is ScreenId.MENU


def test_instructions_do_not_advance_campaign(game: Game, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    open_instructions(game)
    calls: list[float] = []
    monkeypatch.setattr(game.campaign, "update", lambda dt, _input: calls.append(dt))

    # Act
    game.update(2.0, PlayerInput(1, 0))

    # Assert
    assert calls == []
    assert game.screen_manager.current is ScreenId.INSTRUCTIONS


def test_instruction_screen_scales_and_draws() -> None:
    # Arrange
    pygame.init()
    small_surface = pygame.Surface((1280, 720))
    instructions = InstructionsScreen(small_surface)
    original_button = instructions.back_button.rect.copy()
    larger_surface = pygame.Surface((1920, 1080))

    # Act
    instructions.resize(larger_surface)
    instructions.draw()

    # Assert
    assert original_button.size == (400, 62)
    assert instructions.back_button.rect.size == (600, 93)
    assert instructions.screen is larger_surface
    assert larger_surface.get_at((0, 0))[:3] != (0, 0, 0)


def test_instructions_draw_is_selected_by_game(game: Game, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    open_instructions(game)
    calls: list[str] = []
    monkeypatch.setattr(game.instructions_screen, "draw", lambda: calls.append("instructions"))

    # Act
    game.draw()

    # Assert
    assert calls == ["instructions"]


def test_menu_mouse_and_keyboard_actions_stay_consistent() -> None:
    # Arrange
    pygame.init()
    menu = MainMenuScreen(pygame.Surface((1280, 720)))
    pos = menu.instructions_button.rect.center

    # Act
    menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    mouse_action = menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))
    menu.reset_interaction()
    menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
    keyboard_action = menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))

    # Assert
    assert mouse_action is MenuAction.INSTRUCTIONS
    assert keyboard_action is MenuAction.INSTRUCTIONS
