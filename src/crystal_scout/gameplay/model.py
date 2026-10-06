from dataclasses import dataclass, field

from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.player import Player
from crystal_scout.gameplay.wall import Wall


@dataclass
class GameState:
    player: Player = field(default_factory=Player)
    crystals: list[Crystal] = field(default_factory=list)
    walls: list[Wall] = field(default_factory=list)
    score: int = 0
    total_crystals: int = field(init=False)

    def __post_init__(self) -> None:
        self.total_crystals = len(self.crystals)
