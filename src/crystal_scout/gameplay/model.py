from dataclasses import dataclass, field

from crystal_scout.crystal import Crystal
from crystal_scout.player import Player
from crystal_scout.wall import Wall


def _create_crystals() -> list[Crystal]:
    return [
        Crystal((130, 520)),
        Crystal((330, 160)),
        Crystal((520, 530)),
        Crystal((810, 160)),
        Crystal((880, 510)),
    ]


def _create_walls() -> list[Wall]:
    return [
        Wall((220, 170), (40, 290)),
        Wall((430, 80), (40, 210)),
        Wall((640, 330), (180, 40)),
    ]


@dataclass
class GameState:
    player: Player = field(default_factory=Player)
    crystals: list[Crystal] = field(default_factory=_create_crystals)
    walls: list[Wall] = field(default_factory=_create_walls)
    score: int = 0
    total_crystals: int = field(init=False)

    def __post_init__(self) -> None:
        self.total_crystals = len(self.crystals)
