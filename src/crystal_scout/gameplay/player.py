from dataclasses import dataclass

from crystal_scout.gameplay.config import (
    MAX_MOVE_DT,
    PLAYER_HITBOX_RADIUS,
    PLAYER_INVULNERABILITY_TIME,
    PLAYER_MAX_ENERGY,
    PLAYER_SIZE,
    PLAYER_SPEED,
)
from crystal_scout.gameplay.geometry import Circle, Rect, Vec2


@dataclass(frozen=True)
class PlayerInput:
    move_x: int = 0
    move_y: int = 0


class Player:
    def __init__(self, position: tuple[float, float]) -> None:
        self.position = Vec2(*position)
        self.rect = Rect(*position, PLAYER_SIZE, PLAYER_SIZE)
        self.energy = PLAYER_MAX_ENERGY
        self.invulnerability_time_left = 0.0

    @property
    def hitbox(self) -> Circle:
        half_size = PLAYER_SIZE / 2

        return Circle(
            Vec2(self.position.x + half_size, self.position.y + half_size),
            PLAYER_HITBOX_RADIUS,
        )

    def set_hitbox_center(self, center: Vec2) -> None:
        """Keep the sprite aligned with the resolved collision center."""

        half_size = PLAYER_SIZE / 2

        self.position.x = center.x - half_size
        self.position.y = center.y - half_size
        self.rect.topleft = (self.position.x, self.position.y)

    @property
    def is_invulnerable(self) -> bool:
        return self.invulnerability_time_left > 0.0

    def update(self, dt: float) -> None:
        self.invulnerability_time_left = max(0.0, self.invulnerability_time_left - dt)

    def get_movement(self, player_input: PlayerInput, dt: float) -> Vec2:
        direction = Vec2(player_input.move_x, player_input.move_y)

        if direction.length_squared() > 0:
            direction = direction.normalized()

        return direction * PLAYER_SPEED * min(dt, MAX_MOVE_DT)

    def take_damage(self) -> None:
        if self.is_invulnerable or self.energy <= 0:
            return

        self.energy -= 1
        self.invulnerability_time_left = PLAYER_INVULNERABILITY_TIME
