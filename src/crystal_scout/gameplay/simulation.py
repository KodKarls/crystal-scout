from crystal_scout.gameplay.collision import (
    CollisionSystem,
    circles_intersect,
)
from crystal_scout.gameplay.config import GATE_ACTIVATION_RADIUS, POINTS_PER_CRYSTAL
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

        new_center = self.collision_system.move(
            hitbox=self.state.player.hitbox,
            movement=movement,
            obstacles=[wall.rect for wall in self.state.walls],
            bounds=self.player_bounds,
        )
        self.state.player.set_hitbox_center(new_center)

        for crystal in self.state.crystals.copy():
            if crystal.collides_with(self.state.player.hitbox):
                self.state.crystals.remove(crystal)
                self.state.score += POINTS_PER_CRYSTAL

        for drone in self.state.drones:
            drone.update(dt)

        for drone in self.state.drones:
            if circles_intersect(self.state.player.hitbox, drone.hitbox):
                self.state.player.take_damage()
                break

        if self.state.player.energy <= 0:
            self.state.status = GameStatus.LOST
            self.state.loss_reason = LossReason.ENERGY_DEPLETED
            return

        if self.state.gate_open and self._player_is_at_gate_center():
            self.state.status = GameStatus.WON

    def _player_is_at_gate_center(self) -> bool:
        player_center = self.state.player.hitbox.center
        gate_center_x, gate_center_y = self.state.gate.center

        dx = player_center.x - gate_center_x
        dy = player_center.y - gate_center_y

        return dx * dx + dy * dy <= GATE_ACTIVATION_RADIUS**2
