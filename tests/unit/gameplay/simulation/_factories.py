"""Small test builders for GameplaySimulation scenarios."""

from crystal_scout.gameplay.config import WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.drone import Drone, PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState
from crystal_scout.gameplay.player import Player
from crystal_scout.gameplay.simulation import GameplaySimulation
from crystal_scout.gameplay.wall import Wall

PLAYER_BOUNDS = Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT)
PLAYER_POSITION = (1.0, 1.0)
GATE = Rect(10.0, 5.0, 0.7, 0.7)


def make_simulation(
    *,
    crystals: list[Crystal] | None = None,
    walls: list[Wall] | None = None,
    drones: list[Drone] | None = None,
    gate: Rect | None = None,
    time_left: float = 90.0,
) -> GameplaySimulation:
    """Create an isolated world; callers specify only the relevant entities."""

    state = GameState(
        player=Player(PLAYER_POSITION),
        gate=Rect(*GATE.topleft, *GATE.size) if gate is None else gate,
        time_left=time_left,
        crystals=[] if crystals is None else crystals,
        walls=[] if walls is None else walls,
        drones=[] if drones is None else drones,
    )

    return GameplaySimulation(state, PLAYER_BOUNDS)


def make_colliding_drone() -> Drone:
    """Build the stationary drone used by damage and invulnerability scenarios."""

    return Drone((1.1, 1.1), PatrolAxis.HORIZONTAL, 0.0, 10.0, 0.0)
