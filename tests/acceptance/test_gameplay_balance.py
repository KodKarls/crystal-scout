"""Regression checks for the campaign's timed, avoidable drone patrols."""

from math import hypot

import pytest

from crystal_scout.gameplay.collision import circle_intersects_rect
from crystal_scout.gameplay.config import (
    MAX_MOVE_DT,
    PLAYER_MAX_ENERGY,
    PLAYER_SPEED,
    WORLD_HEIGHT,
    WORLD_WIDTH,
)
from crystal_scout.gameplay.drone import PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.level import LEVELS, LevelDefinition, create_game_state
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.gameplay.simulation import GameplaySimulation

# A route step is 0.1 world unit along the given keyboard direction.
# Waiting before departure models observing the patrols instead of rushing into them.
SAFE_ROUTES = (
    (
        0.3,
        (
            (1, 0, 30),
            (1, 1, 2),
            (0, 1, 17),
            (-1, 1, 10),
            (-1, 0, 9),
            (-1, 1, 9),
            (1, 0, 52),
            (1, 1, 2),
            (1, 0, 16),
            (1, 1, 4),
            (1, 0, 14),
            (1, -1, 6),
            (0, -1, 26),
            (-1, -1, 11),
            (-1, 0, 6),
            (-1, -1, 3),
            (1, 0, 23),
        ),
    ),
    (
        0.6,
        (
            (0, 1, 7),
            (1, 1, 18),
            (1, 0, 9),
            (-1, 0, 9),
            (-1, -1, 7),
            (0, -1, 30),
            (-1, -1, 9),
            (1, 0, 9),
            (1, -1, 2),
            (1, 0, 13),
            (1, 1, 6),
            (0, 1, 11),
            (1, 1, 6),
            (1, 0, 5),
            (1, 1, 5),
            (1, 0, 3),
            (1, 1, 3),
            (0, 1, 8),
            (1, 1, 9),
            (1, 0, 9),
            (1, -1, 2),
            (0, -1, 42),
            (1, -1, 2),
            (0, 1, 14),
            (1, 1, 7),
            (1, 0, 16),
            (0, 1, 23),
            (1, 1, 2),
        ),
    ),
    (
        1.8,
        (
            (1, 0, 8),
            (1, -1, 2),
            (1, 0, 5),
            (1, -1, 19),
            (1, 0, 16),
            (1, 1, 4),
            (0, 1, 4),
            (1, 1, 11),
            (1, 0, 12),
            (1, 1, 1),
            (1, 0, 18),
            (1, -1, 2),
            (0, -1, 15),
            (-1, -1, 11),
            (-1, 0, 22),
            (-1, -1, 4),
            (0, -1, 8),
            (-1, -1, 6),
            (-1, 0, 43),
            (-1, 1, 2),
            (-1, 0, 8),
            (-1, -1, 2),
        ),
    ),
)


def test_campaign_has_expected_time_limits_and_drone_speed_progression() -> None:
    # Arrange
    levels = LEVELS

    # Act
    time_limits = tuple(level.time_limit for level in levels)
    top_speeds = [max(drone.speed for drone in level.drones) for level in levels]
    drone_speeds = [drone.speed for level in levels for drone in level.drones]

    # Assert
    assert time_limits == (26.0, 30.0, 24.0)
    assert top_speeds == sorted(top_speeds)
    assert all(0 < speed < PLAYER_SPEED for speed in drone_speeds)


@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
def test_patrols_stay_in_bounds_and_clear_of_walls(level: LevelDefinition) -> None:
    # Arrange
    state = create_game_state(level)

    # Act / Assert: exercise many reversals, not only the starting positions.
    for _ in range(900):
        for drone in state.drones:
            drone.update(MAX_MOVE_DT)
            position = drone.position.x if drone.axis is PatrolAxis.HORIZONTAL else drone.position.y
            assert drone.lower <= position <= drone.upper
            assert not any(circle_intersects_rect(drone.hitbox, wall.rect) for wall in state.walls)


@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
def test_player_is_safe_during_first_half_second_at_spawn(level: LevelDefinition) -> None:
    # Arrange
    state = create_game_state(level)
    simulation = GameplaySimulation(state, Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT))

    # Act
    for _ in range(10):
        simulation.update(0.05, PlayerInput())

    # Assert
    assert state.player.energy == PLAYER_MAX_ENERGY
    assert state.status is GameStatus.PLAYING


@pytest.mark.parametrize(
    ("level", "departure_delay", "route"),
    [(level, *safe_route) for level, safe_route in zip(LEVELS, SAFE_ROUTES, strict=True)],
    ids=[level.name for level in LEVELS],
)
def test_each_level_has_a_damage_free_route_within_time_limit(
    level: LevelDefinition,
    departure_delay: float,
    route: tuple[tuple[int, int, int], ...],
) -> None:
    # Arrange
    state = create_game_state(level)
    simulation = GameplaySimulation(state, Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT))

    # Act: a stationary observation period, followed by ordinary keyboard inputs.
    for _ in range(round(departure_delay / MAX_MOVE_DT)):
        simulation.update(MAX_MOVE_DT, PlayerInput())

    for dx, dy, steps in route:
        direction = PlayerInput(dx, dy)
        duration = 0.1 * hypot(dx, dy) / PLAYER_SPEED
        subdivisions = 2 if duration > MAX_MOVE_DT else 1

        for _ in range(steps):
            for _ in range(subdivisions):
                simulation.update(duration / subdivisions, direction)

    # Assert: collecting every crystal and reaching the gate never required damage.
    assert state.status is GameStatus.WON
    assert state.player.energy == PLAYER_MAX_ENERGY
    assert state.time_left > 0.0
    assert state.crystals == []
