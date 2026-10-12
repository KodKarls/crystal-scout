from dataclasses import dataclass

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
    player_spawn: tuple[float, float]
    crystal_positions: tuple[tuple[float, float], ...]
    walls: tuple[WallDefinition, ...]
    gate: GateDefinition
    drones: tuple[DroneDefinition, ...]
    time_limit: float


DEFAULT_LEVEL = LevelDefinition(
    player_spawn=(0.8, 0.4),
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
