import pygame
import pytest

from crystal_scout.gameplay.level import DEFAULT_LEVEL, create_game_state
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.pygame_app.display import DEFAULT_WINDOW_SIZE
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.pygame_app.theme import HUD_BACKGROUND_COLOR, RESULT_PANEL_COLOR


@pytest.fixture
def renderer() -> Renderer:
    pygame.init()

    return Renderer(pygame.Surface(DEFAULT_WINDOW_SIZE))


def pixels(surface: pygame.Surface, rect: pygame.Rect) -> bytes:
    return pygame.image.tobytes(surface.subsurface(rect), "RGBA")


def test_renderer_draws_world_entities_with_sprite_detail(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    renderer.render(state, animation_time=0.0)

    # Act
    for obj_rect in (
        state.player.rect,
        state.crystals[0].rect,
        state.walls[0].rect,
        state.drones[0].rect,
        state.gate,
    ):
        region = renderer.screen.subsurface(pygame.Rect(renderer.viewport.project_rect(obj_rect)))
        width, height = region.get_size()

        colors = {
            region.get_at((x, y))[:3] for x in range(0, width, 3) for y in range(0, height, 3)
        }

        # Assert
        assert len(colors) >= 3


def test_renderer_draws_hud_background(renderer: Renderer) -> None:
    # Arrange
    renderer.render(create_game_state(DEFAULT_LEVEL), animation_time=0.0)

    # Act
    hud = pygame.Rect(renderer.layout.hud_rect)

    # Assert
    assert renderer.screen.get_at((hud.right - 1, hud.top))[:3] == HUD_BACKGROUND_COLOR


def test_renderer_flashes_invulnerable_player(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    state.player.invulnerability_time_left = 1.0
    rect = pygame.Rect(renderer.viewport.project_rect(state.player.rect))

    # Act
    renderer.render(state, animation_time=0.0)
    flashing = pixels(renderer.screen, rect)
    state.player.invulnerability_time_left = 0.0
    renderer.render(state, animation_time=0.0)

    # Assert
    assert flashing != pixels(renderer.screen, rect)


def test_renderer_uses_open_gate_after_collecting_all_crystals(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    gate = pygame.Rect(renderer.viewport.project_rect(state.gate))

    # Act
    renderer.render(state, animation_time=0.0)
    closed = pixels(renderer.screen, gate)
    state.crystals.clear()
    renderer.render(state, animation_time=0.0)

    # Assert
    assert closed != pixels(renderer.screen, gate)


@pytest.mark.parametrize("status", [GameStatus.WON, GameStatus.LOST])
def test_renderer_shows_result_panel_after_mission_ends(
    renderer: Renderer, status: GameStatus
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    state.status = status

    # Act
    renderer.render(state, animation_time=0.0)
    panel = pygame.Rect(renderer.layout.result_panel_rect)
    sample = (panel.left + 20, panel.centery)

    # Assert
    assert renderer.screen.get_at(sample)[:3] == RESULT_PANEL_COLOR


def test_renderer_scales_world_for_widescreen_surface() -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface((1920, 1080))
    renderer = Renderer(surface)
    state = create_game_state(DEFAULT_LEVEL)

    # Act
    renderer.render(state, animation_time=0.0)
    player = pygame.Rect(renderer.viewport.project_rect(state.player.rect))

    # Assert
    assert renderer.viewport.content_rect == renderer.layout.world_rect
    assert (
        len(
            {
                surface.get_at((x, y))[:3]
                for x in range(player.left, player.right, 8)
                for y in range(player.top, player.bottom, 8)
            }
        )
        >= 3
    )
    assert surface.get_at((0, 0))[:3] == HUD_BACKGROUND_COLOR


def test_drone_animation_changes_presentation_not_world_state(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    drone = state.drones[0]
    position_before = drone.rect.topleft
    rect = pygame.Rect(renderer.viewport.project_rect(drone.rect))

    # Act
    renderer.render(state, animation_time=0.0)
    first = pixels(renderer.screen, rect)
    renderer.render(state, animation_time=0.25)

    # Assert
    assert first != pixels(renderer.screen, rect)
    assert drone.rect.topleft == position_before
