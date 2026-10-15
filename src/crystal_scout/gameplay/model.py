from dataclasses import dataclass, field
from enum import StrEnum

from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.player import Player
from crystal_scout.gameplay.wall import Wall


class GameStatus(StrEnum):
    PLAYING = "playing"
    LEVEL_COMPLETE = "level_complete"
    WON = "won"
    LOST = "lost"


class LossReason(StrEnum):
    TIME_EXPIRED = "time_expired"
    ENERGY_DEPLETED = "energy_depleted"


@dataclass
class GameState:
    player: Player
    gate: Rect
    time_left: float
    crystals: list[Crystal] = field(default_factory=list)
    walls: list[Wall] = field(default_factory=list)
    drones: list[Drone] = field(default_factory=list)
    score: int = 0
    status: GameStatus = GameStatus.PLAYING
    loss_reason: LossReason | None = None
    total_crystals: int = field(init=False)

    def __post_init__(self) -> None:
        self.total_crystals = len(self.crystals)

    @property
    def gate_open(self) -> bool:
        return not self.crystals
