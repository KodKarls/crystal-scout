import pygame
import pytest

from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.pause import PauseAction, PauseScreen
from crystal_scout.pygame_app.screens import ScreenId
from tests.integration.helpers import click, press_key


@pytest.mark.parametrize("key", [pygame.K_ESCAPE, pygame.K_p])
def test_pause_and_resume_keep_the_same_state(gameplay_game: Game, key: int) -> None:
    # Arrange
    game = gameplay_game
    previous_campaign = game.campaign
    previous_state = game.state
    previous_simulation = game.campaign.simulation
    game.update(0.1, PlayerInput())
    previous_time = game.state.time_left

    # Act
    press_key(game, key)
    paused_screen = game.screen_manager.current
    running_while_paused = game.is_running
    game.update(5.0, PlayerInput(1, 0))
    press_key(game, key)

    # Assert
    assert paused_screen is ScreenId.PAUSED
    assert running_while_paused is True
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert game.is_running is True
    assert game.campaign is previous_campaign
    assert game.state is previous_state
    assert game.campaign.simulation is previous_simulation
    assert game.state.time_left == previous_time


def test_pausing_freezes_simulation_and_all_entity_timers(
    gameplay_game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game = gameplay_game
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
    gameplay_game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game = gameplay_game
    times: list[float | None] = []
    paused_values: list[bool] = []

    def capture_render(*_args: object, **kwargs: object) -> None:
        value = kwargs.get("animation_time")
        assert isinstance(value, float)
        times.append(value)
        paused = kwargs.get("paused")
        assert isinstance(paused, bool)
        paused_values.append(paused)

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
    assert paused_values == [True, True, False]


def test_pause_overlay_darkens_gameplay(gameplay_game: Game) -> None:
    # Arrange
    game = gameplay_game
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


def test_mouse_buttons_resume_or_return_to_menu(gameplay_game: Game) -> None:
    # Arrange
    game = gameplay_game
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


def test_pause_keyboard_can_focus_settings_and_menu(gameplay_game: Game) -> None:
    # Arrange
    game = gameplay_game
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


def test_queued_input_does_not_apply_to_resumed_game(gameplay_game: Game) -> None:
    # Arrange
    game = gameplay_game
    press_key(game, pygame.K_p)
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))

    # Act
    game.handle_events()

    # Assert
    assert game.screen_manager.current is ScreenId.GAMEPLAY


def test_terminal_status_does_not_open_pause(gameplay_game: Game) -> None:
    # Arrange
    game = gameplay_game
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


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611)])
@pytest.mark.parametrize("language", ["pl", "en"])
def test_pause_overlay_covers_hud_and_keeps_buttons_below_it(
    gameplay_game: Game, screen_size: tuple[int, int], language: str
) -> None:
    # Arrange
    game = gameplay_game
    game._bind_screen(pygame.Surface(screen_size))
    game._apply_language(language)
    game.draw()
    before = game.screen.get_at((1, 1))[:3]
    hud_bottom = game.renderer.layout.hud_rect[3]

    # Act
    press_key(game, pygame.K_p)
    game.draw()
    paused_color = game.screen.get_at((1, 1))[:3]
    buttons = game.pause_screen.buttons

    # Assert
    assert game.screen_manager.current is ScreenId.PAUSED
    assert game.localizer.language == language
    assert game.pause_screen.resume_button.label == game.localizer.text("pause.resume")
    assert sum(paused_color) < sum(before)
    assert all(button.rect.top >= hud_bottom for button in buttons)
    assert all(button.rect.bottom <= screen_size[1] for button in buttons)
