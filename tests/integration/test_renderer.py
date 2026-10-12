import pygame
import pytest

from crystal_scout.gameplay.level import DEFAULT_LEVEL, create_game_state
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.pygame_app.config import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    DRONE_COLOR,
    GATE_LOCKED_COLOR,
    GATE_OPEN_COLOR,
    HUD_BACKGROUND_COLOR,
    PLAYER_COLOR,
    PLAYER_INVULNERABLE_COLOR,
    RESULT_PANEL_COLOR,
    WALL_COLOR,
)
from crystal_scout.pygame_app.display import DEFAULT_WINDOW_SIZE
from crystal_scout.pygame_app.renderer import Renderer


@pytest.fixture
def renderer() -> Renderer:
    pygame.init()

    return Renderer(pygame.Surface(DEFAULT_WINDOW_SIZE))


def test_renderer_draws_world_entities(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)

    # Act
    renderer.render(state)
    viewport = renderer.viewport
    samples = (
        ((renderer.screen.get_width() - 1, renderer.screen.get_height() - 1), BACKGROUND_COLOR),
        (viewport.project_point(state.player.rect.center), PLAYER_COLOR),
        (viewport.project_point(state.crystals[0].rect.center), CRYSTAL_COLOR),
        (viewport.project_point(state.walls[0].rect.center), WALL_COLOR),
        (pygame.Rect(viewport.project_rect(state.drones[0].rect)).midtop, DRONE_COLOR),
        (pygame.Rect(viewport.project_rect(state.gate)).midtop, GATE_LOCKED_COLOR),
    )

    # Assert
    for point, expected_color in samples:
        assert renderer.screen.get_at(point)[:3] == expected_color


def test_renderer_draws_hud_background(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)

    # Act
    renderer.render(state)
    hud = pygame.Rect(renderer.layout.hud_rect)

    # Assert
    assert renderer.screen.get_at((hud.right - 1, hud.top))[:3] == HUD_BACKGROUND_COLOR


def test_renderer_flashes_invulnerable_player(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    state.player.invulnerability_time_left = 1.0

    # Act
    renderer.render(state)
    player_center = renderer.viewport.project_point(state.player.rect.center)

    # Assert
    assert renderer.screen.get_at(player_center)[:3] == PLAYER_INVULNERABLE_COLOR


def test_renderer_uses_open_gate_color_after_collecting_all_crystals(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    state.crystals.clear()

    # Act
    renderer.render(state)
    gate_rect = pygame.Rect(renderer.viewport.project_rect(state.gate))

    # Assert
    assert renderer.screen.get_at(gate_rect.midtop)[:3] == GATE_OPEN_COLOR


@pytest.mark.parametrize("status", [GameStatus.WON, GameStatus.LOST])
def test_renderer_shows_result_panel_after_mission_ends(
    renderer: Renderer, status: GameStatus
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    state.status = status

    # Act
    renderer.render(state)
    panel = pygame.Rect(renderer.layout.result_panel_rect)
    sample_point = (panel.left + 20, panel.centery)

    # Assert
    assert renderer.screen.get_at(sample_point)[:3] == RESULT_PANEL_COLOR


def test_renderer_scales_world_for_widescreen_surface() -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface((1920, 1080))
    renderer = Renderer(surface)
    state = create_game_state(DEFAULT_LEVEL)

    # Act
    renderer.render(state)

    player_rect = renderer.viewport.project_rect(state.player.rect)
    crystal_center = renderer.viewport.project_point(state.crystals[0].rect.center)
    player_center = pygame.Rect(player_rect).center

    # Assert
    assert renderer.viewport.content_rect == renderer.layout.world_rect
    assert surface.get_at(player_center)[:3] == PLAYER_COLOR
    assert surface.get_at(crystal_center)[:3] == CRYSTAL_COLOR
    assert surface.get_at((0, 0))[:3] == HUD_BACKGROUND_COLOR
    assert surface.get_at((1919, 1079))[:3] == BACKGROUND_COLOR
