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
    player_spawn=(0.6, 0.6),
    crystal_positions=(
        (1.35, 4.85),
        (4.25, 1.15),
        (6.75, 5.05),
        (8.8, 0.85),
        (10.75, 4.75),
    ),
    # Isolated obstacles introduce walking around a wall without creating a maze.
    walls=(
        WallDefinition(position=(2.5, 1.5), size=(0.5, 2.0)),
        WallDefinition(position=(5.5, 3.5), size=(2.0, 0.5)),
        WallDefinition(position=(9.0, 1.5), size=(0.5, 2.0)),
        WallDefinition(position=(9.0, 4.5), size=(1.0, 0.5)),
    ),
    gate=GateDefinition(position=(10.75, 0.4), size=(0.7, 0.7)),
    drones=(
        DroneDefinition(
            position=(9.9, 3.85),
            axis=PatrolAxis.HORIZONTAL,
            lower=9.9,
            upper=11.0,
            speed=1.4,
        ),
    ),
    time_limit=26.0,
)


SECOND_LEVEL = LevelDefinition(
    name="Stacja zasilania",
    player_spawn=(0.6, 2.5),
    crystal_positions=(
        (1.15, 0.75),
        (3.7, 5.3),
        (4.15, 1.25),
        (6.4, 3.7),
        (8.6, 0.75),
        (10.9, 2.9),
    ),
    walls=(
        WallDefinition(position=(2.5, 1.0), size=(0.5, 3.5)),
        WallDefinition(position=(5.0, 0.0), size=(0.5, 2.5)),
        WallDefinition(position=(5.0, 4.0), size=(0.5, 2.0)),
        WallDefinition(position=(7.5, 1.5), size=(0.5, 3.5)),
        WallDefinition(position=(9.5, 0.0), size=(0.5, 2.5)),
        WallDefinition(position=(9.5, 4.0), size=(0.5, 2.0)),
        WallDefinition(position=(3.0, 4.5), size=(1.5, 0.5)),
        WallDefinition(position=(6.0, 2.5), size=(1.0, 0.5)),
    ),
    gate=GateDefinition(position=(10.75, 5.05), size=(0.7, 0.7)),
    drones=(
        DroneDefinition(
            position=(5.75, 3.6),
            axis=PatrolAxis.HORIZONTAL,
            lower=5.75,
            upper=7.0,
            speed=1.5,
        ),
        DroneDefinition(
            position=(8.7, 2.1),
            axis=PatrolAxis.VERTICAL,
            lower=2.1,
            upper=4.6,
            speed=1.55,
        ),
    ),
    time_limit=30.0,
)


THIRD_LEVEL = LevelDefinition(
    name="Rdzen stacji",
    player_spawn=(0.6, 5.1),
    crystal_positions=(
        (2.0, 1.0),
        (2.0, 5.3),
        (4.45, 3.45),
        (6.5, 0.75),
        (7.5, 5.3),
        (9.7, 2.6),
        (10.8, 5.25),
    ),
    walls=(
        WallDefinition(position=(3.0, 1.5), size=(1.0, 1.0)),
        WallDefinition(position=(7.5, 1.0), size=(1.0, 1.0)),
        WallDefinition(position=(5.0, 4.0), size=(1.0, 0.5)),
        WallDefinition(position=(9.0, 4.5), size=(1.0, 0.5)),
        WallDefinition(position=(5.5, 2.0), size=(0.5, 1.0)),
    ),
    gate=GateDefinition(position=(0.65, 0.45), size=(0.7, 0.7)),
    drones=(
        DroneDefinition(
            position=(1.2, 3.2),
            axis=PatrolAxis.HORIZONTAL,
            lower=1.2,
            upper=10.4,
            speed=1.8,
        ),
        DroneDefinition(
            position=(6.7, 0.6),
            axis=PatrolAxis.VERTICAL,
            lower=0.6,
            upper=5.0,
            speed=1.65,
        ),
        DroneDefinition(
            position=(2.75, 4.65),
            axis=PatrolAxis.HORIZONTAL,
            lower=2.75,
            upper=4.35,
            speed=1.6,
        ),
    ),
    time_limit=24.0,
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
