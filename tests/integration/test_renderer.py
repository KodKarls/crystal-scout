import pygame
import pytest

from crystal_scout.gameplay.geometry import Rect, Vec2
from crystal_scout.gameplay.level import DEFAULT_LEVEL, create_game_state
from crystal_scout.gameplay.model import GameStatus, LossReason
from crystal_scout.pygame_app.display import DEFAULT_WINDOW_SIZE
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.player_visual import Facing, PlayerAnimation
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.pygame_app.theme import HUD_BACKGROUND_COLOR, RESULT_PANEL_COLOR


@pytest.fixture
def renderer() -> Renderer:
    pygame.init()

    return Renderer(pygame.Surface(DEFAULT_WINDOW_SIZE))


def pixels(surface: pygame.Surface, rect: pygame.Rect) -> bytes:
    return pygame.image.tobytes(surface.subsurface(rect), "RGBA")


def test_renderer_uses_native_sprite_when_moving_left_and_preserves_facing_when_still(
    renderer: Renderer, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    original_scaled = renderer.assets.scaled

    def asymmetric_sprite(name: str, size: tuple[int, int]) -> pygame.Surface:
        if not name.startswith("player_"):
            return original_scaled(name, size)
        sprite = pygame.Surface(size)
        sprite.fill((255, 40, 40))
        sprite.fill((40, 40, 255), (size[0] // 2, 0, size[0], size[1]))
        return sprite

    monkeypatch.setattr(renderer.assets, "scaled", asymmetric_sprite)
    renderer.render(state, animation_time=0.0)
    initial_rect = pygame.Rect(renderer.viewport.project_rect(state.player.rect))
    initial_left = renderer.screen.get_at((initial_rect.left + 2, initial_rect.centery))[:3]
    initial_right = renderer.screen.get_at((initial_rect.right - 3, initial_rect.centery))[:3]

    # Act
    center = state.player.hitbox.center
    state.player.set_hitbox_center(Vec2(center.x - 0.2, center.y))
    renderer.render(state, animation_time=0.0)
    player_rect = pygame.Rect(renderer.viewport.project_rect(state.player.rect))
    left_pixel = renderer.screen.get_at((player_rect.left + 2, player_rect.centery))[:3]
    right_pixel = renderer.screen.get_at((player_rect.right - 3, player_rect.centery))[:3]
    renderer.render(state, animation_time=0.0)  # Stop: retain previous direction.

    # Assert
    assert initial_left == (40, 40, 255)  # Initial RIGHT is flipped.
    assert initial_right == (255, 40, 40)
    assert left_pixel == (255, 40, 40)  # LEFT uses the native image.
    assert right_pixel == (40, 40, 255)
    assert renderer.screen.get_at((player_rect.left + 2, player_rect.centery))[:3] == left_pixel
    assert renderer.screen.get_at((player_rect.right - 3, player_rect.centery))[:3] == right_pixel


def test_renderer_turns_right_and_resets_when_player_changes(
    renderer: Renderer, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    original_flip = pygame.transform.flip
    flipped: list[tuple[bool, bool]] = []

    def capture_flip(surface: pygame.Surface, flip_x: bool, flip_y: bool) -> pygame.Surface:
        flipped.append((flip_x, flip_y))
        return original_flip(surface, flip_x, flip_y)

    monkeypatch.setattr(pygame.transform, "flip", capture_flip)
    renderer.render(state, animation_time=0.0)
    center = state.player.hitbox.center
    state.player.set_hitbox_center(Vec2(center.x - 0.2, center.y))
    renderer.render(state, animation_time=0.0)

    # Act
    state.player.set_hitbox_center(Vec2(center.x, center.y))
    renderer.render(state, animation_time=0.0)
    fresh_state = create_game_state(DEFAULT_LEVEL)
    renderer.render(fresh_state, animation_time=0.0)

    # Assert
    # Initial RIGHT, then LEFT (native), then RIGHT and a freshly spawned RIGHT.
    # Idle-0 and Walk-0 each need one mirrored surface; later repeats reuse cache.
    assert flipped == [(True, False), (True, False)]
    assert not hasattr(state.player, "facing")
    assert not hasattr(fresh_state.player, "facing")


def test_renderer_preserves_native_left_facing_during_invulnerability_flash(
    renderer: Renderer, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    flipped: list[bool] = []
    original_flip = pygame.transform.flip

    def capture_flip(surface: pygame.Surface, flip_x: bool, flip_y: bool) -> pygame.Surface:
        flipped.append(flip_x)
        return original_flip(surface, flip_x, flip_y)

    monkeypatch.setattr(pygame.transform, "flip", capture_flip)
    renderer.render(state, animation_time=0.0)
    center = state.player.hitbox.center
    state.player.set_hitbox_center(Vec2(center.x - 0.2, center.y))
    state.player.invulnerability_time_left = 1.0

    # Act
    renderer.render(state, animation_time=0.0)
    state.player.invulnerability_time_left = 0.0
    renderer.render(state, animation_time=0.0)

    # Assert
    assert flipped == [True]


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


@pytest.mark.parametrize("status", [GameStatus.LEVEL_COMPLETE, GameStatus.WON, GameStatus.LOST])
def test_renderer_shows_result_panel_for_finished_gameplay(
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


@pytest.mark.parametrize(
    ("animation_time", "expected_frames"),
    [
        (0.0, (0, 0, 0, 0)),
        (0.25, (1, 1, 2, 0)),
        (0.5, (2, 2, 4, 1)),
        (0.75, (3, 4, 0, 2)),
        (1.0, (0, 5, 2, 3)),
        (1.25, (1, 0, 4, 3)),
        (1.5, (2, 1, 0, 0)),
    ],
)
def test_renderer_preserves_sprite_animation_timing(
    renderer: Renderer,
    monkeypatch: pytest.MonkeyPatch,
    animation_time: float,
    expected_frames: tuple[int, int, int, int],
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    sprite_names: list[str] = []
    original_blit = renderer.assets.blit
    original_scaled = renderer.assets.scaled

    def capture_blit(screen: pygame.Surface, name: str, rect: pygame.Rect) -> None:
        if name.startswith(("gate_", "crystal_", "drone_")):
            sprite_names.append(name)
        original_blit(screen, name, rect)

    def capture_scaled(name: str, size: tuple[int, int]) -> pygame.Surface:
        if name.startswith("player_idle_"):
            sprite_names.append(name)
        return original_scaled(name, size)

    monkeypatch.setattr(renderer.assets, "blit", capture_blit)
    monkeypatch.setattr(renderer.assets, "scaled", capture_scaled)

    # Act
    renderer.render(state, animation_time=animation_time)

    # Assert
    gate_frame, crystal_frame, drone_frame, player_frame = expected_frames
    crystal_sprites = [name for name in sprite_names if name.startswith("crystal_")]
    assert f"gate_closed_{gate_frame}" in sprite_names
    assert crystal_sprites[0] == f"crystal_{crystal_frame}"
    assert f"drone_horizontal_{drone_frame}" in sprite_names
    assert f"player_idle_{player_frame}" in sprite_names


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


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611)])
def test_floor_tiles_share_edges_at_tested_resolutions(
    monkeypatch: pytest.MonkeyPatch, screen_size: tuple[int, int]
) -> None:
    # Arrange
    pygame.init()
    renderer = Renderer(pygame.Surface(screen_size))
    placed: list[pygame.Rect] = []

    def capture_blit(screen: pygame.Surface, name: str, rect: pygame.Rect) -> None:
        assert name.startswith("floor_")
        placed.append(rect.copy())

    monkeypatch.setattr(renderer.assets, "blit", capture_blit)

    # Act
    original_clip = renderer.screen.get_clip()
    renderer._draw_floor()

    # Assert
    assert renderer.screen.get_clip() == original_clip
    assert len(placed) == 24 * 12
    for row in range(12):
        for col in range(24):
            tile = placed[row * 24 + col]
            assert tile.width > 0 and tile.height > 0
            if col > 0:
                assert placed[row * 24 + col - 1].right == tile.left
            if row > 0:
                assert placed[(row - 1) * 24 + col].bottom == tile.top

    first = placed[0]
    last = placed[-1]
    bounds = pygame.Rect(renderer.viewport.content_rect)
    assert first.topleft == bounds.topleft
    assert last.bottomright == bounds.bottomright


def test_wall_uses_only_whole_world_tiles_without_pixel_gaps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    pygame.init()
    renderer = Renderer(pygame.Surface((803, 611)))
    wall = Rect(2.5, 1.0, 1.5, 2.0)  # Three columns and four rows.
    placed: list[tuple[str, pygame.Rect]] = []

    def capture_blit(screen: pygame.Surface, name: str, rect: pygame.Rect) -> None:
        placed.append((name, rect.copy()))

    monkeypatch.setattr(renderer.assets, "blit", capture_blit)

    # Act
    renderer._draw_wall(wall)

    # Assert
    assert len(placed) == 3 * 4
    assert all(name.startswith("wall_") for name, _ in placed)
    for row in range(4):
        for col in range(3):
            tile = placed[row * 3 + col][1]
            assert tile.width > 0 and tile.height > 0
            if col > 0:
                assert placed[row * 3 + col - 1][1].right == tile.left
            if row > 0:
                assert placed[(row - 1) * 3 + col][1].bottom == tile.top

    left, top = renderer.viewport.project_point(wall.topleft)
    right, bottom = renderer.viewport.project_point((wall.right, wall.bottom))
    assert placed[0][1].topleft == (left, top)
    assert placed[-1][1].bottomright == (right, bottom)


def test_adjacent_walls_project_to_identical_shared_pixel_boundary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    pygame.init()
    renderer = Renderer(pygame.Surface((803, 611)))
    rects: list[pygame.Rect] = []

    def capture_blit(screen: pygame.Surface, name: str, rect: pygame.Rect) -> None:
        rects.append(rect.copy())

    monkeypatch.setattr(renderer.assets, "blit", capture_blit)

    # Act
    renderer._draw_wall(Rect(2.5, 1.0, 1.0, 0.5))
    first_wall_tiles = rects.copy()
    rects.clear()
    renderer._draw_wall(Rect(3.5, 1.0, 0.5, 0.5))

    # Assert
    assert first_wall_tiles[-1].right == rects[0].left
    assert first_wall_tiles[-1].top == rects[0].top
    assert first_wall_tiles[-1].bottom == rects[0].bottom


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611)])
@pytest.mark.parametrize("language", ["pl", "en"])
@pytest.mark.parametrize(
    ("status", "reason", "message_key"),
    [
        (GameStatus.LEVEL_COMPLETE, None, "result.complete"),
        (GameStatus.WON, None, "result.won"),
        (GameStatus.LOST, None, "result.lost"),
        (GameStatus.LOST, LossReason.TIME_EXPIRED, "result.time_expired"),
        (GameStatus.LOST, LossReason.ENERGY_DEPLETED, "result.no_energy"),
    ],
)
def test_localized_result_overlay_fits_and_does_not_cover_hud(
    screen_size: tuple[int, int],
    language: str,
    status: GameStatus,
    reason: LossReason | None,
    message_key: str,
) -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface(screen_size)
    localizer = Localizer(language)
    renderer = Renderer(surface, localizer)
    state = create_game_state(DEFAULT_LEVEL)
    renderer.render(state, animation_time=0.0)
    hud_rect = pygame.Rect(renderer.layout.hud_rect)
    original_hud = pygame.image.tobytes(surface.subsurface(hud_rect), "RGB")
    state.status = status
    state.loss_reason = reason

    # Act
    renderer.render(state, animation_time=0.0)
    overlay = pygame.Rect(renderer.layout.result_panel_rect)
    current_hud = pygame.image.tobytes(surface.subsurface(hud_rect), "RGB")
    message = localizer.text(message_key)
    scale = renderer.layout.ui_scale
    horizontal_padding = max(1, round(24 * scale))
    vertical_padding = max(1, round(14 * scale))

    # Assert
    assert renderer.layout.world_rect[1] <= overlay.top
    assert not overlay.colliderect(hud_rect)
    assert current_hud == original_hud
    assert renderer._result_font.size(message)[0] <= overlay.width - 2 * horizontal_padding
    assert renderer._result_font.get_height() <= overlay.height - 2 * vertical_padding
    assert renderer._result_font_size <= round(42 * scale)


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611)])
def test_result_overlay_font_adapts_to_language_without_recreating_renderer(
    screen_size: tuple[int, int],
) -> None:
    # Arrange
    pygame.init()
    localizer = Localizer("en")
    renderer = Renderer(pygame.Surface(screen_size), localizer)
    state = create_game_state(DEFAULT_LEVEL)
    state.status = GameStatus.LEVEL_COMPLETE

    # Act
    renderer.render(state, animation_time=0.0)
    en_width = renderer._result_font.size(localizer.text("result.complete"))[0]
    localizer.set_language("pl")
    renderer.render(state, animation_time=0.0)
    pl_width = renderer._result_font.size(localizer.text("result.complete"))[0]
    panel_width = renderer.layout.result_panel_rect[2]
    inset = max(1, round(24 * renderer.layout.ui_scale))

    # Assert
    assert en_width <= panel_width - 2 * inset
    assert pl_width <= panel_width - 2 * inset
    assert renderer._result_font_key is not None
    assert renderer._result_font_key[0] == localizer.text("result.complete")


def test_renderer_chooses_walk_only_when_player_actually_moves(
    renderer: Renderer, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    names: list[str] = []
    original_scaled = renderer.assets.scaled
    original_flipped = renderer.assets.flipped

    def track_scaled(name: str, size: tuple[int, int]) -> pygame.Surface:
        if name.startswith("player_"):
            names.append(name)
        return original_scaled(name, size)

    def track_flipped(name: str, size: tuple[int, int]) -> pygame.Surface:
        if name.startswith("player_"):
            names.append(name)
        return original_flipped(name, size)

    monkeypatch.setattr(renderer.assets, "scaled", track_scaled)
    monkeypatch.setattr(renderer.assets, "flipped", track_flipped)
    renderer.render(state, animation_time=0.0)

    # Act
    center = state.player.hitbox.center
    state.player.set_hitbox_center(Vec2(center.x - 0.2, center.y))
    renderer.render(state, animation_time=1.0)
    center = state.player.hitbox.center
    state.player.set_hitbox_center(Vec2(center.x - 0.2, center.y))
    renderer.render(state, animation_time=1.2)
    walk_animation = renderer._player_visual.animation
    renderer.render(state, animation_time=1.4)  # No displacement, e.g. blocked by a wall.

    # Assert
    assert names[0] == "player_idle_0"
    assert "player_walk_0" in names
    assert "player_walk_1" in names
    assert walk_animation is PlayerAnimation.WALK
    assert names[-1] == "player_idle_0"
    assert renderer._player_visual.facing is Facing.LEFT
    assert renderer._player_visual.animation is PlayerAnimation.IDLE


def test_renderer_vertical_movement_uses_walking_frames(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    renderer.render(state, animation_time=0.0)
    start = state.player.hitbox.center

    # Act
    state.player.set_hitbox_center(Vec2(start.x, start.y + 0.2))
    renderer.render(state, animation_time=0.1)

    # Assert
    assert renderer._player_visual.animation is PlayerAnimation.WALK
    assert renderer._player_visual.facing is Facing.RIGHT


def test_renderer_pause_freezes_walk_pose_and_resumes_in_sync(
    renderer: Renderer, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    names: list[str] = []
    original_scaled = renderer.assets.scaled
    original_flipped = renderer.assets.flipped

    def track_scaled(name: str, size: tuple[int, int]) -> pygame.Surface:
        if name.startswith("player_"):
            names.append(name)
        return original_scaled(name, size)

    def track_flipped(name: str, size: tuple[int, int]) -> pygame.Surface:
        if name.startswith("player_"):
            names.append(name)
        return original_flipped(name, size)

    monkeypatch.setattr(renderer.assets, "scaled", track_scaled)
    monkeypatch.setattr(renderer.assets, "flipped", track_flipped)
    renderer.render(state, animation_time=0.0)
    center = state.player.hitbox.center
    state.player.set_hitbox_center(Vec2(center.x - 0.2, center.y))
    renderer.render(state, animation_time=0.25)
    names.clear()

    # Act
    renderer.render(state, animation_time=0.25, paused=True)
    renderer.render(state, animation_time=0.25, paused=True)
    frozen = names.copy()
    renderer.render(state, animation_time=0.25)

    # Assert
    assert frozen == ["player_walk_0", "player_walk_0"]
    assert names[-1] == "player_idle_0"  # Now stationary, after resuming.
    assert renderer._player_visual.facing is Facing.LEFT


def test_renderer_new_player_returns_to_idle_after_previous_walk(renderer: Renderer) -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    renderer.render(state, animation_time=0.0)
    start = state.player.hitbox.center
    state.player.set_hitbox_center(Vec2(start.x - 0.2, start.y))
    renderer.render(state, animation_time=0.2)
    new_state = create_game_state(DEFAULT_LEVEL)

    # Act
    renderer.render(new_state, animation_time=1.0)

    # Assert
    assert renderer._player_visual.animation is PlayerAnimation.IDLE
    assert renderer._player_visual.facing is Facing.RIGHT
    assert not hasattr(state.player, "animation")
