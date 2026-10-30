import pygame
import pytest

from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.pause import PauseAction, PauseScreen
from crystal_scout.pygame_app.screens import ScreenId


@pytest.fixture
def game() -> Game:
    instance = Game()

    pygame.event.clear()
    press_key(instance, pygame.K_SPACE)
    press_key(instance, pygame.K_RETURN)
    assert instance.screen_manager.current is ScreenId.GAMEPLAY

    return instance


def press_key(game: Game, key: int) -> None:
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def click(game: Game, position: tuple[int, int]) -> None:
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=position))
    game.handle_events()


@pytest.mark.parametrize("key", [pygame.K_ESCAPE, pygame.K_p])
def test_pause_and_resume_keep_the_same_state(game: Game, key: int) -> None:
    # Arrange
    previous_campaign = game.campaign
    previous_state = game.state
    previous_simulation = game.campaign.simulation
    game.update(0.1, PlayerInput())
    previous_time = game.state.time_left

    # Act
    press_key(game, key)
    game.update(5.0, PlayerInput(1, 0))
    press_key(game, key)

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert game.campaign is previous_campaign
    assert game.state is previous_state
    assert game.campaign.simulation is previous_simulation
    assert game.state.time_left == previous_time


def test_pausing_freezes_simulation_and_all_entity_timers(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    state = game.state
    state.player.invulnerability_time_left = 0.8
    game.update(0.1, PlayerInput())
    time_before = state.time_left
    position_before = state.player.rect.topleft
    drone_positions = [drone.rect.topleft for drone in state.drones]
    protection_before = state.player.invulnerability_time_left
    calls: list[float] = []
    monkeypatch.setattr(game.campaign, "update", lambda dt, _inputs: calls.append(dt))

    # Act
    press_key(game, pygame.K_ESCAPE)
    game.update(9.0, PlayerInput(1, 1))

    # Assert
    assert calls == []
    assert state.time_left == time_before
    assert state.player.rect.topleft == position_before
    assert [drone.rect.topleft for drone in state.drones] == drone_positions
    assert state.player.invulnerability_time_left == protection_before


def test_paused_world_uses_frozen_animation_time(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    times: list[float | None] = []

    def capture_render(*_args: object, **kwargs: object) -> None:
        value = kwargs.get("animation_time")
        assert isinstance(value, float)
        times.append(value)

    monkeypatch.setattr(game.renderer, "render", capture_render)
    game.update(0.25, PlayerInput())
    press_key(game, pygame.K_p)

    # Act
    game.draw()
    game.update(10.0, PlayerInput())
    game.draw()
    press_key(game, pygame.K_p)
    game.update(0.25, PlayerInput())
    game.draw()

    # Assert
    assert times == pytest.approx([0.25, 0.25, 0.5])


def test_pause_overlay_darkens_gameplay(game: Game) -> None:
    # Arrange
    game.draw()
    point = (24, 110)
    before = game.screen.get_at(point)[:3]

    # Act
    press_key(game, pygame.K_ESCAPE)
    game.draw()
    after = game.screen.get_at(point)[:3]

    # Assert
    assert after != before
    assert sum(after) < sum(before)


def test_mouse_buttons_resume_or_return_to_menu(game: Game) -> None:
    # Arrange
    state = game.state
    press_key(game, pygame.K_ESCAPE)

    # Act
    click(game, game.pause_screen.resume_button.rect.center)
    resumed = game.screen_manager.current
    press_key(game, pygame.K_p)
    click(game, game.pause_screen.menu_button.rect.center)

    # Assert
    assert resumed is ScreenId.GAMEPLAY
    assert game.screen_manager.current is ScreenId.MENU
    assert game.state is state


def test_settings_button_opens_settings_and_returns_to_pause(game: Game) -> None:
    # Arrange
    state = game.state
    press_key(game, pygame.K_ESCAPE)

    # Act
    click(game, game.pause_screen.settings_button.rect.center)
    opened = game.screen_manager.current
    game.update(10.0, PlayerInput(1, 0))
    press_key(game, pygame.K_ESCAPE)

    # Assert
    assert opened is ScreenId.SETTINGS
    assert game.screen_manager.current is ScreenId.PAUSED
    assert game.state is state


def test_pause_keyboard_can_focus_settings_and_menu(game: Game) -> None:
    # Arrange
    press_key(game, pygame.K_ESCAPE)

    # Act
    press_key(game, pygame.K_DOWN)
    settings_focused = game.pause_screen.settings_button.focused
    press_key(game, pygame.K_RETURN)
    opened = game.screen_manager.current
    press_key(game, pygame.K_ESCAPE)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)

    # Assert
    assert settings_focused is True
    assert opened is ScreenId.SETTINGS
    assert game.screen_manager.current is ScreenId.MENU


def test_queued_input_does_not_apply_to_resumed_game(game: Game) -> None:
    # Arrange
    press_key(game, pygame.K_p)
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))

    # Act
    game.handle_events()

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY


def test_terminal_status_does_not_open_pause(game: Game) -> None:
    # Arrange
    game.state.status = GameStatus.WON

    # Act
    press_key(game, pygame.K_p)

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY


def test_pause_screen_recalculates_hitboxes_after_resize() -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface((1280, 720))
    pause = PauseScreen(surface)

    # Act
    larger = pygame.Surface((1920, 1080))
    pause.resize(larger)
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, button=1, pos=pause.resume_button.rect.center
    )
    pause.handle_event(event)
    selected = pause.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pause.resume_button.rect.center)
    )

    # Assert
    assert pause.screen is larger
    assert pause.resume_button.rect.size == (630, 105)
    assert selected is PauseAction.RESUME
