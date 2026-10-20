from enum import StrEnum

from crystal_scout.gameplay.config import DRONE_HITBOX_RADIUS, DRONE_SIZE, MAX_MOVE_DT
from crystal_scout.gameplay.geometry import Circle, Rect, Vec2


class PatrolAxis(StrEnum):
    HORIZONTAL = "x"
    VERTICAL = "y"


class Drone:
    def __init__(
        self,
        position: tuple[float, float],
        axis: PatrolAxis,
        lower: float,
        upper: float,
        speed: float,
    ) -> None:
        self.position = Vec2(*position)
        self.rect = Rect(*position, DRONE_SIZE, DRONE_SIZE)
        self.axis = axis
        self.lower = lower
        self.upper = upper
        self.speed = speed
        self.direction = 1

    @property
    def hitbox(self) -> Circle:
        half_size = DRONE_SIZE / 2

        return Circle(
            Vec2(self.position.x + half_size, self.position.y + half_size),
            DRONE_HITBOX_RADIUS,
        )

    def update(self, dt: float) -> None:
        distance = self.speed * self.direction * min(dt, MAX_MOVE_DT)

        if self.axis is PatrolAxis.HORIZONTAL:
            self.position.x += distance
            self.position.x, self.direction = self._clamp_patrol_position(self.position.x)
        else:
            self.position.y += distance
            self.position.y, self.direction = self._clamp_patrol_position(self.position.y)

        self.rect.topleft = (self.position.x, self.position.y)

    def _clamp_patrol_position(self, position: float) -> tuple[float, int]:
        if position >= self.upper:
            return self.upper, -1
        if position <= self.lower:
            return self.lower, 1

        return position, self.direction
