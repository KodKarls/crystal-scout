from dataclasses import dataclass

from crystal_scout.gameplay.config import WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.geometry import Rect


@dataclass(frozen=True)
class WorldViewport:
    screen_rect: tuple[int, int, int, int]

    def __post_init__(self) -> None:
        _, _, width, height = self.screen_rect

        if width <= 0 or height <= 0:
            raise ValueError("Viewport dimensions must be positive")

    @property
    def scale(self) -> float:
        _, _, width, height = self.screen_rect

        return min(width / WORLD_WIDTH, height / WORLD_HEIGHT)

    @property
    def content_origin(self) -> tuple[float, float]:
        left, top, width, height = self.screen_rect
        content_width = WORLD_WIDTH * self.scale
        content_height = WORLD_HEIGHT * self.scale

        return left + (width - content_width) / 2, top + (height - content_height) / 2

    @property
    def content_rect(self) -> tuple[int, int, int, int]:
        origin_x, origin_y = self.content_origin
        width = round(WORLD_WIDTH * self.scale)
        height = round(WORLD_HEIGHT * self.scale)

        return round(origin_x), round(origin_y), width, height

    def project_point(self, point: tuple[float, float]) -> tuple[int, int]:
        origin_x, origin_y = self.content_origin
        x, y = point

        return round(origin_x + x * self.scale), round(origin_y + y * self.scale)

    def project_rect(self, rect: Rect) -> tuple[int, int, int, int]:
        left, top = self.project_point((rect.left, rect.top))
        width = round(rect.width * self.scale)
        height = round(rect.height * self.scale)

        return left, top, width, height
