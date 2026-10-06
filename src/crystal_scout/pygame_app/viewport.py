from dataclasses import dataclass

from crystal_scout.gameplay.config import WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.pygame_app.config import HUD_REFERENCE_HEIGHT, REFERENCE_SIZE


@dataclass(frozen=True)
class Viewport:
    screen_size: tuple[int, int]

    def __post_init__(self) -> None:
        width, height = self.screen_size

        if width <= 0 or height <= 0:
            raise ValueError("Screen dimensions must be positive")

    @property
    def scale(self) -> float:
        screen_width, screen_height = self.screen_size
        reference_width, reference_height = REFERENCE_SIZE

        return min(screen_width / reference_width, screen_height / reference_height)

    @property
    def content_offset(self) -> tuple[float, float]:
        screen_width, screen_height = self.screen_size
        reference_width, reference_height = REFERENCE_SIZE

        content_width = reference_width * self.scale
        content_height = reference_height * self.scale

        return (screen_width - content_width) / 2, (screen_height - content_height) / 2

    @property
    def world_scale(self) -> float:
        reference_width, _ = REFERENCE_SIZE

        return reference_width / WORLD_WIDTH * self.scale

    @property
    def hud_rect(self) -> tuple[int, int, int, int]:
        offset_x, offset_y = self.content_offset
        reference_width, _ = REFERENCE_SIZE

        left = round(offset_x)
        top = round(offset_y)
        right = round(offset_x + reference_width * self.scale)
        bottom = round(offset_y + HUD_REFERENCE_HEIGHT * self.scale)

        return left, top, right - left, bottom - top

    @property
    def world_rect(self) -> tuple[int, int, int, int]:
        offset_x, offset_y = self.content_offset
        left = round(offset_x)
        top = round(offset_y + HUD_REFERENCE_HEIGHT * self.scale)
        right = round(offset_x + WORLD_WIDTH * self.world_scale)
        bottom = round(
            offset_y + HUD_REFERENCE_HEIGHT * self.scale + WORLD_HEIGHT * self.world_scale
        )

        return left, top, right - left, bottom - top

    def project_point(self, point: tuple[float, float]) -> tuple[int, int]:
        world_left, world_top, _, _ = self.world_rect
        x, y = point

        return round(world_left + x * self.world_scale), round(world_top + y * self.world_scale)

    def project_rect(self, rect: Rect) -> tuple[int, int, int, int]:
        left, top = self.project_point((rect.left, rect.top))
        width = round(rect.width * self.world_scale)
        height = round(rect.height * self.world_scale)

        return left, top, width, height
