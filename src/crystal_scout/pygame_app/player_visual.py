from enum import StrEnum

from crystal_scout.gameplay.player import Player


class Facing(StrEnum):
    LEFT = "left"
    RIGHT = "right"


class PlayerAnimation(StrEnum):
    IDLE = "idle"
    WALK = "walk"


class PlayerVisualState:
    """Track sprite orientation and pose from collision-resolved world movement."""

    def __init__(self) -> None:
        self.facing = Facing.RIGHT
        self.animation = PlayerAnimation.IDLE
        self._player: Player | None = None
        self._previous_position: tuple[float, float] | None = None
        self._walk_started_at = 0.0

    def observe(self, player: Player, animation_time: float = 0.0) -> Facing:
        """A fresh player starts idle; blocked movement cannot trigger walking."""

        current_position = (player.position.x, player.position.y)

        if player is not self._player:
            self._player = player
            self.facing = Facing.RIGHT
            self.animation = PlayerAnimation.IDLE
            self._walk_started_at = animation_time
        elif self._previous_position is not None:
            previous_x, previous_y = self._previous_position
            displacement_x = current_position[0] - previous_x
            displacement_y = current_position[1] - previous_y

            if displacement_x < 0:
                self.facing = Facing.LEFT
            elif displacement_x > 0:
                self.facing = Facing.RIGHT

            moving = displacement_x != 0 or displacement_y != 0
            if moving and self.animation is not PlayerAnimation.WALK:
                self._walk_started_at = animation_time
            self.animation = PlayerAnimation.WALK if moving else PlayerAnimation.IDLE

        self._previous_position = current_position
        return self.facing

    def walk_elapsed(self, animation_time: float) -> float:
        """Time since the current uninterrupted walk began, clamped to zero."""

        return max(0.0, animation_time - self._walk_started_at)
