from dataclasses import dataclass

from crystal_scout.pygame_app.config import HUD_REFERENCE_HEIGHT, REFERENCE_SCREEN_SIZE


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
