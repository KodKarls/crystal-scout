from collections.abc import Generator

import pygame
import pytest

from crystal_scout.gameplay.model import GameStatus
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.cursor import (
    CURSOR_HOTSPOT,
    CURSOR_SIZE,
    MouseCursor,
    create_crystal_cursor_surface,
)
from crystal_scout.pygame_app.pause import PauseAction
from crystal_scout.pygame_app.screens import ScreenId


@pytest.fixture
def game() -> Generator[Game, None, None]:
    # Arrange
    instance = Game()
    pygame.event.clear()

    yield instance

    # Cleanup
    instance.shutdown()


def press_key(game: Game, key: int) -> None:
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def enter_game(game: Game) -> None:
    press_key(game, pygame.K_SPACE)
    press_key(game, pygame.K_RETURN)


def test_crystal_cursor_is_transparent_and_has_visible_tip() -> None:
    # Arrange
    transparent_pixel = (31, 31)
    tip_pixel = (4, 5)

    # Act
    surface = create_crystal_cursor_surface()

    # Assert
    assert surface.get_size() == CURSOR_SIZE
    assert surface.get_at(transparent_pixel).a == 0
    assert surface.get_at(tip_pixel).a == 255
    assert 0 <= CURSOR_HOTSPOT[0] < CURSOR_SIZE[0]
    assert 0 <= CURSOR_HOTSPOT[1] < CURSOR_SIZE[1]


def test_cursor_visible_on_splash(game: Game) -> None:
    # Arrange
    assert game.screen_manager.current is ScreenId.SPLASH

    # Act
    game.draw()

    # Assert
    assert pygame.mouse.get_visible()


def test_cursor_visible_on_menu(game: Game) -> None:
    # Arrange
    assert game.screen_manager.current is ScreenId.SPLASH

    # Act
    press_key(game, pygame.K_SPACE)

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert pygame.mouse.get_visible()


def test_cursor_visible_on_instructions(game: Game) -> None:
    # Arrange
    press_key(game, pygame.K_SPACE)

    # Act
    game.screen_manager.navigate(ScreenId.INSTRUCTIONS)
    game.draw()

    # Assert
    assert game.screen_manager.current is ScreenId.INSTRUCTIONS
    assert pygame.mouse.get_visible()


def test_cursor_visible_on_settings(game: Game) -> None:
    # Arrange
    press_key(game, pygame.K_SPACE)

    # Act
    game._open_settings()
    game.draw()

    # Assert
    assert game.screen_manager.current is ScreenId.SETTINGS
    assert pygame.mouse.get_visible()


def test_cursor_hidden_during_gameplay(game: Game) -> None:
    # Arrange
    assert pygame.mouse.get_visible()

    # Act
    enter_game(game)

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert game.state.status is GameStatus.PLAYING
    assert not pygame.mouse.get_visible()


def test_cursor_returns_when_game_is_paused(game: Game) -> None:
    # Arrange
    enter_game(game)

    # Act
    press_key(game, pygame.K_ESCAPE)

    # Assert
    assert game.screen_manager.current is ScreenId.PAUSED
    assert pygame.mouse.get_visible()


def test_cursor_hides_after_resuming_gameplay(game: Game) -> None:
    # Arrange
    enter_game(game)
    press_key(game, pygame.K_ESCAPE)

    # Act
    game._handle_pause_action(PauseAction.RESUME)
    game.draw()

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert game.state.status is GameStatus.PLAYING
    assert not pygame.mouse.get_visible()


def test_cursor_returns_in_menu_after_leaving_pause(game: Game) -> None:
    # Arrange
    enter_game(game)
    press_key(game, pygame.K_ESCAPE)

    # Act
    game._handle_pause_action(PauseAction.MENU)
    game.draw()

    # Assert
    assert game.screen_manager.current is ScreenId.MENU
    assert pygame.mouse.get_visible()


def test_cursor_visible_in_settings_opened_from_pause(game: Game) -> None:
    # Arrange
    enter_game(game)
    press_key(game, pygame.K_p)

    # Act
    game._open_settings()
    game.draw()

    # Assert
    assert game.screen_manager.current is ScreenId.SETTINGS
    assert pygame.mouse.get_visible()


def test_cursor_remains_visible_after_closing_pause_settings(game: Game) -> None:
    # Arrange
    enter_game(game)
    press_key(game, pygame.K_p)
    game._open_settings()

    # Act
    game._close_settings()
    game.draw()

    # Assert
    assert game.screen_manager.current is ScreenId.PAUSED
    assert pygame.mouse.get_visible()


@pytest.mark.parametrize(
    "status",
    [GameStatus.LEVEL_COMPLETE, GameStatus.WON, GameStatus.LOST],
)
def test_cursor_returns_on_gameplay_results(game: Game, status: GameStatus) -> None:
    # Arrange
    enter_game(game)
    game.state.status = status

    # Act
    game.draw()

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert pygame.mouse.get_visible()


@pytest.mark.parametrize(
    "status",
    [GameStatus.LEVEL_COMPLETE, GameStatus.WON, GameStatus.LOST],
)
def test_cursor_hides_when_gameplay_becomes_active_again(game: Game, status: GameStatus) -> None:
    # Arrange
    enter_game(game)
    game.state.status = status
    game.draw()

    # Act
    game.state.status = GameStatus.PLAYING
    game.draw()

    # Assert
    assert not pygame.mouse.get_visible()


@pytest.mark.parametrize("status", [GameStatus.WON, GameStatus.LOST])
def test_cursor_hides_again_after_restarting_result(game: Game, status: GameStatus) -> None:
    # Arrange
    enter_game(game)
    game.state.status = status
    game.draw()

    # Act
    press_key(game, pygame.K_r)

    # Assert
    assert game.state.status is GameStatus.PLAYING
    assert not pygame.mouse.get_visible()


def test_cursor_reinstalled_after_display_reset(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    calls: list[str] = []
    original_refresh = game.cursor.refresh

    def refresh() -> None:
        calls.append("refresh")
        original_refresh()

    monkeypatch.setattr(game.cursor, "refresh", refresh)
    enter_game(game)

    # Act
    game._bind_screen(pygame.Surface((1280, 720)))

    # Assert
    assert calls == ["refresh"]
    assert not pygame.mouse.get_visible()


def test_cursor_does_not_repeat_visibility_calls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    pygame.init()
    pygame.display.set_mode((200, 100))
    cursor = MouseCursor()
    calls: list[bool] = []
    original_set_visible = pygame.mouse.set_visible

    def set_visible(visible: bool) -> int:
        calls.append(visible)
        return original_set_visible(visible)

    monkeypatch.setattr(pygame.mouse, "set_visible", set_visible)

    # Act
    cursor.set_visible(True)
    cursor.set_visible(True)
    cursor.set_visible(False)
    cursor.set_visible(False)
    cursor.restore()

    # Assert
    assert calls == [True, False, True]


def test_unsupported_custom_cursor_does_not_crash(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    pygame.init()
    pygame.display.set_mode((200, 100))

    def unsupported(_cursor: pygame.cursors.Cursor) -> None:
        raise pygame.error("unsupported cursor")

    monkeypatch.setattr(pygame.mouse, "set_cursor", unsupported)

    # Act
    cursor = MouseCursor()
    cursor.set_visible(False)
    hidden = not pygame.mouse.get_visible()
    cursor.restore()

    # Assert
    assert hidden
    assert pygame.mouse.get_visible()
