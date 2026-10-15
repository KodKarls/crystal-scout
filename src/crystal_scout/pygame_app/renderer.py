import pygame

from crystal_scout.gameplay.model import GameState, GameStatus, LossReason
from crystal_scout.pygame_app.config import (
    BACKGROUND_COLOR,
    CRYSTAL_COLOR,
    DRONE_BORDER_REFERENCE_RADIUS,
    DRONE_COLOR,
    DRONE_INNER_COLOR,
    DRONE_INNER_SCALE,
    GATE_LOCKED_COLOR,
    GATE_OPEN_COLOR,
    GATE_OUTLINE_REFERENCE_WIDTH,
    PLAYER_COLOR,
    PLAYER_FLASH_RATE,
    PLAYER_INVULNERABLE_COLOR,
    RESULT_FONT_SIZE,
    RESULT_PANEL_COLOR,
    RESULT_TEXT_COLOR,
    WALL_COLOR,
)
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.viewport import WorldViewport


class Renderer:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.hud = Hud()
        self.layout = ScreenLayout(screen.get_size())
        self.viewport = WorldViewport(self.layout.world_rect)
        self._result_font_size = RESULT_FONT_SIZE
        self._result_font = pygame.font.Font(None, self._result_font_size)

    def render(
        self,
        state: GameState,
        level_name: str = "",
        level_number: int = 1,
        level_count: int = 1,
    ) -> None:
        self.screen.fill(BACKGROUND_COLOR)

        gate_color = GATE_OPEN_COLOR if state.gate_open else GATE_LOCKED_COLOR
        gate_width = max(1, round(GATE_OUTLINE_REFERENCE_WIDTH * self.layout.ui_scale))
        pygame.draw.rect(
            self.screen,
            gate_color,
            self.viewport.project_rect(state.gate),
            width=gate_width,
            border_radius=gate_width * 2,
        )

        for crystal in state.crystals:
            crystal_rect = pygame.Rect(self.viewport.project_rect(crystal.rect))
            points = [
                crystal_rect.midtop,
                crystal_rect.midright,
                crystal_rect.midbottom,
                crystal_rect.midleft,
            ]
            pygame.draw.polygon(self.screen, CRYSTAL_COLOR, points)

        for wall in state.walls:
            pygame.draw.rect(self.screen, WALL_COLOR, self.viewport.project_rect(wall.rect))

        for drone in state.drones:
            drone_rect = pygame.Rect(self.viewport.project_rect(drone.rect))
            drone_radius = max(1, round(DRONE_BORDER_REFERENCE_RADIUS * self.layout.ui_scale))
            pygame.draw.rect(self.screen, DRONE_COLOR, drone_rect, border_radius=drone_radius)

            inner_width = max(1, round(drone_rect.width * DRONE_INNER_SCALE))
            inner_height = max(1, round(drone_rect.height * DRONE_INNER_SCALE))
            inner_rect = pygame.Rect(0, 0, inner_width, inner_height)
            inner_rect.center = drone_rect.center
            pygame.draw.rect(self.screen, DRONE_INNER_COLOR, inner_rect)

        player_color = PLAYER_COLOR
        if (
            state.player.is_invulnerable
            and int(state.player.invulnerability_time_left * PLAYER_FLASH_RATE) % 2 == 0
        ):
            player_color = PLAYER_INVULNERABLE_COLOR

        pygame.draw.rect(self.screen, player_color, self.viewport.project_rect(state.player.rect))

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

    def _draw_result_panel(self, state: GameState) -> None:
        panel = pygame.Rect(self.layout.result_panel_rect)
        pygame.draw.rect(self.screen, RESULT_PANEL_COLOR, panel, border_radius=12)

        if state.status is GameStatus.LEVEL_COMPLETE:
            message = "Komnata ukończona! Enter - następna"
        elif state.status is GameStatus.WON:
            message = "Wygrana! R - nowa gra"
        elif state.loss_reason is LossReason.ENERGY_DEPLETED:
            message = "Brak energii. R - nowa gra"
        elif state.loss_reason is LossReason.TIME_EXPIRED:
            message = "Czas minął. R - nowa gra"
        else:
            message = "Przegrana. R - nowa gra"

        font_size = max(1, round(RESULT_FONT_SIZE * self.layout.ui_scale))
        if font_size != self._result_font_size:
            self._result_font_size = font_size
            self._result_font = pygame.font.Font(None, font_size)

        image = self._result_font.render(message, True, RESULT_TEXT_COLOR)
        rect = image.get_rect(center=panel.center)
        self.screen.blit(image, rect)
