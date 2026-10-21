from dataclasses import dataclass
from math import isclose, isfinite

from crystal_scout.gameplay.config import TILE_WORLD_SIZE
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.player import Player
from crystal_scout.gameplay.wall import Wall


@dataclass(frozen=True)
class WallDefinition:
    position: tuple[float, float]
    size: tuple[float, float]

    def __post_init__(self) -> None:
        if any(dimension <= 0 for dimension in self.size):
            raise ValueError("Wall dimensions must be positive")

        for value in (*self.position, *self.size):
            if not isfinite(value) or not isclose(
                value / TILE_WORLD_SIZE,
                round(value / TILE_WORLD_SIZE),
                rel_tol=0.0,
                abs_tol=1e-9,
            ):
                raise ValueError("Wall geometry must align to the world tile grid")


@dataclass(frozen=True)
class GateDefinition:
    position: tuple[float, float]
    size: tuple[float, float]


@dataclass(frozen=True)
class DroneDefinition:
    position: tuple[float, float]
    axis: PatrolAxis
    lower: float
    upper: float
    speed: float


@dataclass(frozen=True)
class LevelDefinition:
    name: str
    player_spawn: tuple[float, float]
    crystal_positions: tuple[tuple[float, float], ...]
    walls: tuple[WallDefinition, ...]
    gate: GateDefinition
    drones: tuple[DroneDefinition, ...]
    time_limit: float


DEFAULT_LEVEL = LevelDefinition(
    name="Sektor wydobywczy",
    player_spawn=(0.8, 0.4),
    crystal_positions=(
        (1.625, 5.5),
        (4.125, 1.0),
        (6.5, 5.625),
        (10.125, 1.0),
        (11.0, 5.375),
    ),
    walls=(
        WallDefinition(position=(2.5, 1.0), size=(0.5, 3.5)),
        WallDefinition(position=(5.5, 0.0), size=(0.5, 2.5)),
        WallDefinition(position=(8.0, 3.0), size=(2.0, 0.5)),
    ),
    gate=GateDefinition(position=(11.1, 4.1), size=(0.7, 0.7)),
    drones=(
        DroneDefinition(
            position=(3.75, 4.375),
            axis=PatrolAxis.HORIZONTAL,
            lower=3.75,
            upper=7.0,
            speed=1.375,
        ),
        DroneDefinition(
            position=(10.25, 0.875),
            axis=PatrolAxis.VERTICAL,
            lower=0.875,
            upper=4.5,
            speed=1.25,
        ),
    ),
    time_limit=90.0,
)


SECOND_LEVEL = LevelDefinition(
    name="Stacja zasilania",
    player_spawn=(0.8, 0.4),
    crystal_positions=(
        (1.0, 4.9),
        (3.4, 1.1),
        (5.8, 4.8),
        (8.5, 1.2),
        (10.7, 4.9),
        (6.7, 2.5),
    ),
    walls=(
        WallDefinition((2.5, 1.0), (0.5, 3.5)),
        WallDefinition((5.0, 0.0), (0.5, 2.5)),
        WallDefinition((7.5, 3.5), (0.5, 2.5)),
    ),
    gate=GateDefinition((11.1, 4.1), (0.7, 0.7)),
    drones=(
        DroneDefinition(
            (3.5, 4.5),
            PatrolAxis.HORIZONTAL,
            3.5,
            6.5,
            1.3,
        ),
        DroneDefinition(
            (9.3, 1.0),
            PatrolAxis.VERTICAL,
            1.0,
            4.7,
            1.2,
        ),
    ),
    time_limit=100.0,
)


THIRD_LEVEL = LevelDefinition(
    name="Rdzen stacji",
    player_spawn=(0.8, 0.4),
    crystal_positions=(
        (1.3, 5.1),
        (3.5, 0.9),
        (5.8, 5.0),
        (8.9, 0.9),
        (10.9, 5.0),
        (4.4, 3.1),
        (7.0, 2.4),
    ),
    walls=(
        WallDefinition((2.5, 1.5), (0.5, 3.0)),
        WallDefinition((5.0, 0.0), (0.5, 2.0)),
        WallDefinition((8.0, 3.5), (2.0, 0.5)),
    ),
    gate=GateDefinition((11.1, 4.1), (0.7, 0.7)),
    drones=(
        DroneDefinition(
            (3.8, 4.5),
            PatrolAxis.HORIZONTAL,
            3.8,
            7.0,
            1.4,
        ),
        DroneDefinition(
            (10.2, 0.8),
            PatrolAxis.VERTICAL,
            0.8,
            4.7,
            1.3,
        ),
    ),
    time_limit=110.0,
)


LEVELS: tuple[LevelDefinition, ...] = (
    DEFAULT_LEVEL,
    SECOND_LEVEL,
    THIRD_LEVEL,
)


def create_game_state(level: LevelDefinition) -> GameState:
    return GameState(
        player=Player(level.player_spawn),
        gate=Rect(*level.gate.position, *level.gate.size),
        time_left=level.time_limit,
        crystals=[Crystal(position) for position in level.crystal_positions],
        walls=[Wall(wall.position, wall.size) for wall in level.walls],
        drones=[
            Drone(drone.position, drone.axis, drone.lower, drone.upper, drone.speed)
            for drone in level.drones
        ],
    )
