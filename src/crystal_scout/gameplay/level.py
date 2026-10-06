from dataclasses import dataclass

from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.wall import Wall


@dataclass(frozen=True)
class WallDefinition:
    position: tuple[float, float]
    size: tuple[float, float]


@dataclass(frozen=True)
class LevelDefinition:
    crystal_positions: tuple[tuple[float, float], ...]
    walls: tuple[WallDefinition, ...]


DEFAULT_LEVEL = LevelDefinition(
    crystal_positions=(
        (1.625, 5.5),
        (4.125, 1.0),
        (6.5, 5.625),
        (10.125, 1.0),
        (11.0, 5.375),
    ),
    walls=(
        WallDefinition(position=(2.75, 1.125), size=(0.5, 3.625)),
        WallDefinition(position=(5.375, 0.0), size=(0.5, 2.625)),
        WallDefinition(position=(8.0, 3.125), size=(2.25, 0.5)),
    ),
)


def create_game_state(level: LevelDefinition) -> GameState:
    return GameState(
        crystals=[Crystal(position) for position in level.crystal_positions],
        walls=[Wall(wall.position, wall.size) for wall in level.walls],
    )
