import pygame

from crystal_scout.gameplay.config import TILE_WORLD_SIZE, WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.drone import PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState, GameStatus, LossReason
from crystal_scout.pygame_app.assets import Assets
from crystal_scout.pygame_app.config import (
    CRYSTAL_ANIMATION_FPS,
    CRYSTAL_ANIMATION_FRAME_COUNT,
    DRONE_ANIMATION_FPS,
    DRONE_ANIMATION_FRAME_COUNT,
    GATE_ANIMATION_FPS,
    GATE_ANIMATION_FRAME_COUNT,
    PLAYER_FLASH_RATE,
    PLAYER_IDLE_ANIMATION_FPS,
    PLAYER_IDLE_ANIMATION_FRAME_COUNT,
    PLAYER_WALK_ANIMATION_FPS,
    PLAYER_WALK_ANIMATION_FRAME_COUNT,
    RESULT_FONT_SIZE,
)
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.player_visual import Facing, PlayerAnimation, PlayerVisualState
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    BACKGROUND_COLOR,
    PLAYER_INVULNERABLE_COLOR,
    RESULT_PANEL_COLOR,
    RESULT_TEXT_COLOR,
)
from crystal_scout.pygame_app.viewport import WorldViewport


class Renderer:
    def __init__(self, screen: pygame.Surface, localizer: Localizer | None = None) -> None:
        self.localizer = localizer or Localizer()
        self.screen = screen
        self.assets = Assets()
        self.hud = Hud(self.localizer, self.assets)
        self._player_visual = PlayerVisualState()
        self.layout = ScreenLayout(screen.get_size())
        self.viewport = WorldViewport(self.layout.world_rect)
        self._result_font_size = RESULT_FONT_SIZE
        self._result_font = pygame.font.Font(None, self._result_font_size)
        self._result_font_key: tuple[str, int, int, int] | None = None

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.layout = ScreenLayout(screen.get_size())
        self.viewport = WorldViewport(self.layout.world_rect)

    def render(
        self,
        state: GameState,
        level_name: str = "",
        level_number: int = 1,
        level_count: int = 1,
        animation_time: float | None = None,
        paused: bool = False,
    ) -> None:
        """Draw one frame; animation_time allows deterministic rendering in tests."""

        if animation_time is None:
            animation_time = pygame.time.get_ticks() / 1000.0

        self.screen.fill(BACKGROUND_COLOR)
        self._draw_floor()

        gate_frame = self.assets.animation_frame(
            animation_time, GATE_ANIMATION_FRAME_COUNT, GATE_ANIMATION_FPS
        )
        gate_name = f"gate_open_{gate_frame}" if state.gate_open else f"gate_closed_{gate_frame}"
        self.assets.blit(
            self.screen, gate_name, pygame.Rect(self.viewport.project_rect(state.gate))
        )

        for crystal in state.crystals:
            # Small per-crystal offsets stop a completely synchronized blinking effect.
            phase = crystal.rect.left * 0.17 + crystal.rect.top * 0.23
            frame = self.assets.animation_frame(
                animation_time + phase, CRYSTAL_ANIMATION_FRAME_COUNT, CRYSTAL_ANIMATION_FPS
            )
            self.assets.blit(
                self.screen,
                f"crystal_{frame}",
                pygame.Rect(self.viewport.project_rect(crystal.rect)),
            )

        for wall in state.walls:
            self._draw_wall(wall.rect)

        for drone in state.drones:
            orientation = "horizontal" if drone.axis is PatrolAxis.HORIZONTAL else "vertical"
            frame = self.assets.animation_frame(
                animation_time, DRONE_ANIMATION_FRAME_COUNT, DRONE_ANIMATION_FPS
            )
            self.assets.blit(
                self.screen,
                f"drone_{orientation}_{frame}",
                pygame.Rect(self.viewport.project_rect(drone.rect)),
            )

        # During pause, keep the last pose and do not consume the movement delta.
        if not paused:
            self._player_visual.observe(state.player, animation_time)

        if self._player_visual.animation is PlayerAnimation.WALK:
            player_frame = self.assets.animation_frame(
                self._player_visual.walk_elapsed(animation_time),
                PLAYER_WALK_ANIMATION_FRAME_COUNT,
                PLAYER_WALK_ANIMATION_FPS,
            )
            player_name = f"player_walk_{player_frame}"
        else:
            player_frame = self.assets.animation_frame(
                animation_time, PLAYER_IDLE_ANIMATION_FRAME_COUNT, PLAYER_IDLE_ANIMATION_FPS
            )
            player_name = f"player_idle_{player_frame}"

        player_rect = pygame.Rect(self.viewport.project_rect(state.player.rect))
        if self._player_visual.facing is Facing.RIGHT:
            player_sprite = self.assets.flipped(player_name, player_rect.size)
        else:
            player_sprite = self.assets.scaled(player_name, player_rect.size)
        if (
            state.player.is_invulnerable
            and int(state.player.invulnerability_time_left * PLAYER_FLASH_RATE) % 2 == 0
        ):
            # Tint only opaque sprite pixels rather than flashing a collision box.
            flash_sprite = player_sprite.copy()
            flash_sprite.fill(PLAYER_INVULNERABLE_COLOR, special_flags=pygame.BLEND_RGB_MAX)
            self.screen.blit(flash_sprite, player_rect)
        else:
            self.screen.blit(player_sprite, player_rect)

        self.hud.draw(
            self.screen,
            self.layout,
            score=state.score,
            remaining_crystals=len(state.crystals),
            total_crystals=state.total_crystals,
            time_left=state.time_left,
            energy=state.player.energy,
            level_name=level_name,
            level_number=level_number,
            level_count=level_count,
        )

        if state.status is not GameStatus.PLAYING:
            self._draw_result_panel(state)

    def _tile_rect(self, column: int, row: int) -> pygame.Rect:
        """Project both tile corners to avoid cumulative pixel rounding."""

        x = column * TILE_WORLD_SIZE
        y = row * TILE_WORLD_SIZE
        left, top = self.viewport.project_point((x, y))
        right, bottom = self.viewport.project_point((x + TILE_WORLD_SIZE, y + TILE_WORLD_SIZE))

        return pygame.Rect(left, top, right - left, bottom - top)

    def _draw_floor(self) -> None:
        original_clip = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(self.viewport.content_rect))
        try:
            for row in range(round(WORLD_HEIGHT / TILE_WORLD_SIZE)):
                for column in range(round(WORLD_WIDTH / TILE_WORLD_SIZE)):
                    name = f"floor_{(column * 3 + row * 5) % 6}"
                    self.assets.blit(self.screen, name, self._tile_rect(column, row))
        finally:
            self.screen.set_clip(original_clip)

    def _draw_wall(self, wall: Rect) -> None:
        """Tile a grid-aligned wall without clipping any sprite fragments."""

        left = round(wall.left / TILE_WORLD_SIZE)
        right = round(wall.right / TILE_WORLD_SIZE)
        top = round(wall.top / TILE_WORLD_SIZE)
        bottom = round(wall.bottom / TILE_WORLD_SIZE)

        for row in range(top, bottom):
            for column in range(left, right):
                name = f"wall_{(column + row) % 8}"
                self.assets.blit(self.screen, name, self._tile_rect(column, row))

    def _draw_result_panel(self, state: GameState) -> None:
        panel = pygame.Rect(self.layout.result_panel_rect)
        pygame.draw.rect(self.screen, RESULT_PANEL_COLOR, panel, border_radius=12)

        if state.status is GameStatus.LEVEL_COMPLETE:
            message = self.localizer.text("result.complete")
        elif state.status is GameStatus.WON:
            message = self.localizer.text("result.won")
        elif state.loss_reason is LossReason.ENERGY_DEPLETED:
            message = self.localizer.text("result.no_energy")
        elif state.loss_reason is LossReason.TIME_EXPIRED:
            message = self.localizer.text("result.time_expired")
        else:
            message = self.localizer.text("result.lost")

        scale = self.layout.ui_scale
        preferred_size = max(1, round(RESULT_FONT_SIZE * scale))
        available_width = max(1, panel.width - 2 * max(1, round(24 * scale)))
        available_height = max(1, panel.height - 2 * max(1, round(14 * scale)))
        font_key = (message, preferred_size, available_width, available_height)
        if self._result_font_key != font_key:
            # Longer English/Polish messages must stay inside the world overlay.
            # Cache the fitted font: terminal screens are drawn every frame.
            font_size = preferred_size
            font = pygame.font.Font(None, font_size)
            while font_size > 1 and (
                font.size(message)[0] > available_width or font.get_height() > available_height
            ):
                font_size -= 1
                font = pygame.font.Font(None, font_size)
            self._result_font_size = font_size
            self._result_font = font
            self._result_font_key = font_key

        image = self._result_font.render(message, True, RESULT_TEXT_COLOR)
        rect = image.get_rect(center=panel.center)
        self.screen.blit(image, rect)
