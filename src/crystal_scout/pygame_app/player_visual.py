from enum import StrEnum

from crystal_scout.gameplay.player import Player


class Facing(StrEnum):
    LEFT = "left"
    RIGHT = "right"


class PlayerVisualState:
    def __init__(self) -> None:
        self.facing = Facing.RIGHT
        self._player: Player | None = None
        self._previous_x: float | None = None

    def observe(self, player: Player) -> Facing:
        """Update facing from actual X displacement, resetting for a new player."""

        current_x = player.position.x

        if player is not self._player:
            self._player = player
            self.facing = Facing.RIGHT
        elif self._previous_x is not None:
            if current_x < self._previous_x:
                self.facing = Facing.LEFT
            elif current_x > self._previous_x:
                self.facing = Facing.RIGHT

        self._previous_x = current_x

        return self.facing
