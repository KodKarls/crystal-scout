from dataclasses import dataclass

from crystal_scout.pygame_app.config import (
    HUD_REFERENCE_HEIGHT,
    REFERENCE_SCREEN_SIZE,
    RESULT_PANEL_REFERENCE_SIZE,
)


@dataclass(frozen=True)
class ScreenLayout:
    screen_size: tuple[int, int]

    def __post_init__(self) -> None:
        width, height = self.screen_size

        if width <= 0 or height <= 0:
            raise ValueError("Screen dimensions must be positive")

    @property
    def ui_scale(self) -> float:
        screen_width, screen_height = self.screen_size
        reference_width, reference_height = REFERENCE_SCREEN_SIZE

        return min(screen_width / reference_width, screen_height / reference_height)

    @property
    def hud_rect(self) -> tuple[int, int, int, int]:
        screen_width, _ = self.screen_size
        hud_height = round(HUD_REFERENCE_HEIGHT * self.ui_scale)

        return 0, 0, screen_width, hud_height

    @property
    def world_rect(self) -> tuple[int, int, int, int]:
        screen_width, screen_height = self.screen_size
        _, _, _, hud_height = self.hud_rect

        return 0, hud_height, screen_width, screen_height - hud_height

    def scale_hud_rect(
        self, reference_rect: tuple[int, int, int, int]
    ) -> tuple[int, int, int, int]:
        """Center HUD groups horizontally, but anchor their vertical origin to the top.

        Other UI controls are centered in the reference canvas (including its
        letterboxing). The HUD occupies a separate strip starting at screen y=0.
        """

        _, y, _, _ = reference_rect
        left, _, width, height = self.scale_ui_rect(reference_rect)

        return left, round(y * self.ui_scale), width, height

    @property
    def result_panel_rect(self) -> tuple[int, int, int, int]:
        world_left, world_top, world_width, world_height = self.world_rect
        reference_width, reference_height = RESULT_PANEL_REFERENCE_SIZE
        panel_width = min(world_width, max(1, round(reference_width * self.ui_scale)))
        panel_height = min(world_height, max(1, round(reference_height * self.ui_scale)))
        panel_left = world_left + (world_width - panel_width) // 2
        panel_top = world_top + (world_height - panel_height) // 2

        return panel_left, panel_top, panel_width, panel_height

    def scale_ui_rect(self, reference_rect: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
        x, y, width, height = reference_rect
        reference_width, reference_height = REFERENCE_SCREEN_SIZE
        screen_width, screen_height = self.screen_size

        scale = self.ui_scale
        offset_x = (screen_width - reference_width * scale) / 2
        offset_y = (screen_height - reference_height * scale) / 2

        return (
            round(offset_x + x * scale),
            round(offset_y + y * scale),
            max(1, round(width * scale)),
            max(1, round(height * scale)),
        )
