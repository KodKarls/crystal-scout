import pygame
import pytest

from crystal_scout.gameplay.config import PLAYER_MAX_ENERGY, POINTS_PER_CRYSTAL
from crystal_scout.gameplay.geometry import Vec2
from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.config import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    DRONE_COLOR,
    GAME_TITLE,
    GATE_LOCKED_COLOR,
    GATE_OPEN_COLOR,
    HUD_BACKGROUND_COLOR,
    PLAYER_COLOR,
    PLAYER_INVULNERABLE_COLOR,
    RESULT_PANEL_COLOR,
    WALL_COLOR,
)
from crystal_scout.pygame_app.display import DEFAULT_WINDOW_SIZE, DisplaySettings
from crystal_scout.pygame_app.renderer import Renderer


@pytest.fixture
def game() -> Game:
    instance = Game()
    pygame.event.clear()
    return instance


def test_game_initializes_pygame_display(game: Game) -> None:
    # Arrange / Act / Assert
    assert pygame.get_init()
    assert pygame.display.get_init()
    assert game.screen.get_size() == DEFAULT_WINDOW_SIZE
    assert pygame.display.get_caption()[0] == GAME_TITLE


def test_game_applies_display_settings() -> None:
    # Arrange
    settings = DisplaySettings(window_size=(1280, 720))

    # Act
    game = Game(display_settings=settings)

    # Assert
    assert game.display_settings == settings
    assert game.screen.get_size() == (1280, 720)
    assert game.renderer.layout.hud_rect == (0, 0, 1280, 80)
    assert game.renderer.layout.world_rect == (0, 80, 1280, 640)
    assert game.renderer.viewport.content_rect == (0, 80, 1280, 640)


def test_game_applies_fullscreen_display_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    set_mode_args: dict[str, object] = {}

    def fake_set_mode(size: tuple[int, int], flags: int = 0) -> pygame.Surface:
        set_mode_args["size"] = size
        set_mode_args["flags"] = flags

        return pygame.Surface(size)

    monkeypatch.setattr(pygame.display, "set_mode", fake_set_mode)

    settings = DisplaySettings(window_size=(1280, 720), fullscreen=True)

    # Act
    game = Game(display_settings=settings)

    # Assert
    assert game.display_settings == settings
    assert set_mode_args == {"size": (1280, 720), "flags": pygame.FULLSCREEN}


def test_game_wires_gameplay_and_renderer(game: Game) -> None:
    # Arrange / Act / Assert
    assert isinstance(game.state, GameState)
    assert isinstance(game.simulation, GameplaySimulation)
    assert game.simulation.state is game.state
    assert isinstance(game.renderer, Renderer)
    assert game.renderer.screen is game.screen
    assert game.is_running is True


def test_quit_event_stops_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.QUIT))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


def test_escape_stops_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is False


def test_unrelated_event_does_not_stop_game(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))

    # Act
    game.handle_events()

    # Assert
    assert game.is_running is True


def test_r_does_not_restart_while_playing(game: Game) -> None:
    # Arrange
    original_state = game.state
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))

    # Act
    game.handle_events()

    # Assert
    assert game.state is original_state


def test_r_restarts_game_after_win(game: Game) -> None:
    # Arrange
    old_state = game.state
    old_simulation = game.simulation
    game.state.status = GameStatus.WON
    game.state.score = 123
    game.state.time_left = 1.0
    game.state.crystals.clear()
    game.state.player.position = Vec2(5.0, 5.0)
    game.state.player.rect.topleft = (5.0, 5.0)
    game.state.player.energy = 1
    game.state.player.invulnerability_time_left = 1.0
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))

    # Act
    game.handle_events()

    # Assert
    assert game.state is not old_state
    assert game.simulation is not old_simulation
    assert game.simulation.state is game.state
    assert game.state.status is GameStatus.PLAYING
    assert game.state.score == 0
    assert game.state.time_left == pytest.approx(game.level.time_limit)
    assert len(game.state.crystals) == game.state.total_crystals
    assert game.state.player.rect.topleft == pytest.approx((0.8, 0.4))
    assert game.state.player.energy == PLAYER_MAX_ENERGY
    assert game.state.player.invulnerability_time_left == 0.0


def test_r_restarts_game_after_loss(game: Game) -> None:
    # Arrange
    old_state = game.state
    game.state.status = GameStatus.LOST
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))

    # Act
    game.handle_events()

    # Assert
    assert game.state is not old_state
    assert game.state.status is GameStatus.PLAYING


def test_game_update_runs_gameplay_simulation(game: Game) -> None:
    # Arrange
    crystal = game.state.crystals[0]
    game.state.player.position = Vec2(*crystal.rect.topleft)
    game.state.player.rect.topleft = crystal.rect.topleft

    # Act
    game.update(0.0, PlayerInput())

    # Assert
    assert crystal not in game.state.crystals
    assert game.state.score == POINTS_PER_CRYSTAL


def test_game_draw_renders_world_through_viewport(game: Game) -> None:
    # Arrange / Act
    game.draw()

    # Assert
    viewport = game.renderer.viewport
    screen_width, screen_height = game.screen.get_size()
    player_center = viewport.project_point(game.state.player.rect.center)
    crystal_center = viewport.project_point(game.state.crystals[0].rect.center)
    wall_center = viewport.project_point(game.state.walls[0].rect.center)
    drone_rect = pygame.Rect(viewport.project_rect(game.state.drones[0].rect))
    gate_rect = pygame.Rect(viewport.project_rect(game.state.gate))
    hud_left, hud_top, hud_width, _ = game.renderer.layout.hud_rect

    assert game.screen.get_at((screen_width - 1, screen_height - 1))[:3] == BACKGROUND_COLOR
    assert game.screen.get_at(player_center)[:3] == PLAYER_COLOR
    assert game.screen.get_at(crystal_center)[:3] == CRYSTAL_COLOR
    assert game.screen.get_at(wall_center)[:3] == WALL_COLOR
    assert game.screen.get_at(drone_rect.midtop)[:3] == DRONE_COLOR
    assert game.screen.get_at(gate_rect.midtop)[:3] == GATE_LOCKED_COLOR
    assert game.screen.get_at((hud_left + hud_width - 1, hud_top))[:3] == HUD_BACKGROUND_COLOR


def test_game_draw_flashes_player_while_invulnerable(game: Game) -> None:
    # Arrange
    game.state.player.invulnerability_time_left = 1.0

    # Act
    game.draw()

    # Assert
    player_center = game.renderer.viewport.project_point(game.state.player.rect.center)
    assert game.screen.get_at(player_center)[:3] == PLAYER_INVULNERABLE_COLOR


def test_game_draw_uses_open_gate_color_after_collecting_all_crystals(game: Game) -> None:
    # Arrange
    game.state.crystals.clear()

    # Act
    game.draw()

    # Assert
    gate_rect = pygame.Rect(game.renderer.viewport.project_rect(game.state.gate))
    assert game.screen.get_at(gate_rect.midtop)[:3] == GATE_OPEN_COLOR


@pytest.mark.parametrize("status", [GameStatus.WON, GameStatus.LOST])
def test_game_draw_shows_result_panel_after_mission_ends(game: Game, status: GameStatus) -> None:
    # Arrange
    game.state.status = status

    # Act
    game.draw()

    # Assert
    panel = pygame.Rect(game.renderer.layout.result_panel_rect)
    sample_point = (panel.left + 20, panel.centery)
    assert game.screen.get_at(sample_point)[:3] == RESULT_PANEL_COLOR


def test_renderer_scales_world_for_widescreen_surface(game: Game) -> None:
    # Arrange
    surface = pygame.Surface((1920, 1080))
    renderer = Renderer(surface)

    # Act
    renderer.render(game.state)

    # Assert
    player_rect = renderer.viewport.project_rect(game.state.player.rect)
    crystal_center = renderer.viewport.project_point(game.state.crystals[0].rect.center)
    player_center = pygame.Rect(player_rect).center

    assert renderer.layout.hud_rect == (0, 0, 1920, 120)
    assert renderer.layout.world_rect == (0, 120, 1920, 960)
    assert renderer.viewport.content_rect == renderer.layout.world_rect

    assert surface.get_at(player_center)[:3] == PLAYER_COLOR
    assert surface.get_at(crystal_center)[:3] == CRYSTAL_COLOR
    assert surface.get_at((0, 0))[:3] == HUD_BACKGROUND_COLOR
    assert surface.get_at((1919, 1079))[:3] == BACKGROUND_COLOR


def test_run_quits_pygame_after_normal_shutdown(game: Game) -> None:
    # Arrange
    pygame.event.post(pygame.event.Event(pygame.QUIT))

    # Act
    game.run()

    # Assert
    assert pygame.get_init() is False


def test_run_quits_pygame_after_unexpected_error(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    def fail_update(_dt: float, _player_input: PlayerInput) -> None:
        raise RuntimeError("unexpected error")

    monkeypatch.setattr(game, "update", fail_update)

    # Act / Assert
    with pytest.raises(RuntimeError, match="unexpected error"):
        game.run()

    assert pygame.get_init() is False
