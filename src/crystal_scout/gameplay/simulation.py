from crystal_scout.gameplay.collision import CollisionSystem
from crystal_scout.gameplay.config import POINTS_PER_CRYSTAL
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.model import GameState, GameStatus, LossReason
from crystal_scout.gameplay.player import PlayerInput


class GameplaySimulation:
    def __init__(self, state: GameState, player_bounds: Rect) -> None:
        self.state = state
        self.player_bounds = player_bounds
        self.collision_system = CollisionSystem()

    def update(self, dt: float, player_input: PlayerInput) -> None:
        if self.state.status is not GameStatus.PLAYING:
            return

        self.state.time_left = max(0.0, self.state.time_left - dt)
        if self.state.time_left <= 0.0:
            self.state.status = GameStatus.LOST
            self.state.loss_reason = LossReason.TIME_EXPIRED
            return

        self.state.player.update(dt)
        movement = self.state.player.get_movement(player_input, dt)

        self.collision_system.move(
            position=self.state.player.position,
            rect=self.state.player.rect,
            movement=movement,
            obstacles=[wall.rect for wall in self.state.walls],
            bounds=self.player_bounds,
        )

        for crystal in self.state.crystals.copy():
            if crystal.collides_with(self.state.player.rect):
                self.state.crystals.remove(crystal)
                self.state.score += POINTS_PER_CRYSTAL

        for drone in self.state.drones:
            drone.update(dt)

        for drone in self.state.drones:
            if self.state.player.rect.intersects(drone.rect):
                self.state.player.take_damage()
                break

        if self.state.player.energy <= 0:
            self.state.status = GameStatus.LOST
            self.state.loss_reason = LossReason.ENERGY_DEPLETED
            return

        if self.state.gate_open and self.state.player.rect.intersects(self.state.gate):
            self.state.status = GameStatus.WON
