from collections.abc import Sequence

from crystal_scout.gameplay.config import WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.level import LEVELS, LevelDefinition, create_game_state
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation


class Campaign:
    """Own the level sequence and preserve score between fresh level states."""

    def __init__(self, levels: Sequence[LevelDefinition] = LEVELS) -> None:
        if not levels:
            raise ValueError("Campaign requires at least one level")

        self.levels = tuple(levels)
        self.level_index = 0
        self._load_level(score=0)

    @property
    def level_number(self) -> int:
        return self.level_index + 1

    @property
    def level_count(self) -> int:
        return len(self.levels)

    @property
    def current_level(self) -> LevelDefinition:
        return self.levels[self.level_index]

    def _load_level(self, score: int) -> None:
        self.state = create_game_state(self.current_level)
        self.state.score = score

        self.simulation = GameplaySimulation(
            self.state,
            Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT),
        )

    def restart(self) -> None:
        self.level_index = 0
        self._load_level(score=0)

    def advance(self) -> bool:
        if self.state.status is not GameStatus.LEVEL_COMPLETE:
            return False

        score = self.state.score
        self.level_index += 1
        self._load_level(score=score)

        return True

    def update(self, dt: float, player_input: PlayerInput) -> None:
        self.simulation.update(dt, player_input)

        if self.state.status is GameStatus.WON and self.level_index < self.level_count - 1:
            self.state.status = GameStatus.LEVEL_COMPLETE
