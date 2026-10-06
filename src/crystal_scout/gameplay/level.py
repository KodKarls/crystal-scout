from dataclasses import dataclass

from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.wall import Wall


@dataclass(frozen=True)
class WallDefinition:
    position: tuple[int, int]
    size: tuple[int, int]


@dataclass(frozen=True)
class LevelDefinition:
    crystal_positions: tuple[tuple[int, int], ...]
    walls: tuple[WallDefinition, ...]


DEFAULT_LEVEL = LevelDefinition(
    crystal_positions=(
        (130, 520),
        (330, 160),
        (520, 530),
        (810, 160),
        (880, 510),
    ),
    walls=(
        WallDefinition(position=(220, 170), size=(40, 290)),
        WallDefinition(position=(430, 80), size=(40, 210)),
        WallDefinition(position=(640, 330), size=(180, 40)),
    ),
)


def create_game_state(level: LevelDefinition) -> GameState:
    return GameState(
        crystals=[Crystal(position) for position in level.crystal_positions],
        walls=[Wall(wall.position, wall.size) for wall in level.walls],
    )
