"""Verify gate activation against the shipped campaign level definitions."""

import pytest

from crystal_scout.gameplay.collision import circle_intersects_rect
from crystal_scout.gameplay.config import WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.geometry import Rect, Vec2
from crystal_scout.gameplay.level import LEVELS, LevelDefinition, create_game_state
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation


@pytest.mark.parametrize("level", LEVELS)
def test_real_level_gate_can_be_activated_at_its_center(level: LevelDefinition) -> None:
    # Arrange
    state = create_game_state(level)
    state.crystals.clear()
    gate_center = Vec2(*state.gate.center)
    state.player.set_hitbox_center(gate_center)
    simulation = GameplaySimulation(state, Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT))

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert state.status is GameStatus.WON
    assert not any(circle_intersects_rect(state.player.hitbox, wall.rect) for wall in state.walls)
    assert state.player.hitbox.center.x + state.player.hitbox.radius <= WORLD_WIDTH
    assert state.player.hitbox.center.y + state.player.hitbox.radius <= WORLD_HEIGHT
