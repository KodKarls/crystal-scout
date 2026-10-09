import pytest

from crystal_scout.gameplay.config import DRONE_SIZE, WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.drone import PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.level import (
    DEFAULT_LEVEL,
    DroneDefinition,
    GateDefinition,
    LevelDefinition,
    WallDefinition,
    create_game_state,
)


def make_level() -> LevelDefinition:
    return LevelDefinition(
        crystal_positions=((1.5, 2.0), (4.0, 5.0)),
        walls=(
            WallDefinition(
                position=(2.5, 3.0),
                size=(0.5, 1.5),
            ),
        ),
        gate=GateDefinition(position=(10.5, 4.5), size=(0.7, 0.7)),
        drones=(
            DroneDefinition(
                position=(6.0, 3.0),
                axis=PatrolAxis.HORIZONTAL,
                lower=5.0,
                upper=7.0,
                speed=1.25,
            ),
        ),
        time_limit=45.0,
    )


def test_create_game_state_builds_world_from_level_definition() -> None:
    # Arrange
    level = make_level()

    # Act
    state = create_game_state(level)

    centers = [crystal.rect.center for crystal in state.crystals]
    # Assert
    assert centers[0] == pytest.approx((1.5, 2.0))
    assert centers[1] == pytest.approx((4.0, 5.0))
    assert state.walls[0].rect.topleft == pytest.approx((2.5, 3.0))
    assert state.walls[0].rect.size == pytest.approx((0.5, 1.5))
    assert state.gate.topleft == pytest.approx((10.5, 4.5))
    assert state.gate.size == pytest.approx((0.7, 0.7))
    assert state.drones[0].rect.topleft == pytest.approx((6.0, 3.0))
    assert state.drones[0].axis is PatrolAxis.HORIZONTAL
    assert state.drones[0].lower == pytest.approx(5.0)
    assert state.drones[0].upper == pytest.approx(7.0)
    assert state.drones[0].speed == pytest.approx(1.25)
    assert state.time_left == pytest.approx(45.0)
    assert state.total_crystals == 2


def test_create_game_state_returns_independent_runtime_state() -> None:
    # Arrange
    level = make_level()
    first_state = create_game_state(level)
    second_state = create_game_state(level)

    # Act
    first_state.crystals.clear()
    first_state.walls.clear()
    first_state.drones[0].direction = -1
    first_state.gate.x = 0.0
    first_state.time_left = 1.0

    # Assert
    assert len(second_state.crystals) == 2
    assert len(second_state.walls) == 1
    assert second_state.drones[0].direction == 1
    assert second_state.gate.x == pytest.approx(10.5)
    assert second_state.time_left == pytest.approx(45.0)


def test_default_level_entities_fit_world_bounds() -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    world_bounds = Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT)
    entity_rects = [state.player.rect, state.gate]
    entity_rects.extend(crystal.rect for crystal in state.crystals)
    entity_rects.extend(wall.rect for wall in state.walls)
    entity_rects.extend(drone.rect for drone in state.drones)

    # Act / Assert
    for rect in entity_rects:
        assert rect.left >= world_bounds.left
        assert rect.right <= world_bounds.right
        assert rect.top >= world_bounds.top
        assert rect.bottom <= world_bounds.bottom


def test_default_drone_patrols_fit_world_bounds() -> None:
    # Act / Assert
    for definition in DEFAULT_LEVEL.drones:
        if definition.axis is PatrolAxis.HORIZONTAL:
            assert 0.0 <= definition.lower <= definition.upper <= WORLD_WIDTH
        else:
            assert 0.0 <= definition.lower <= definition.upper <= WORLD_HEIGHT


def test_default_drone_patrols_do_not_cross_walls() -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)

    # Act
    for drone, definition in zip(state.drones, DEFAULT_LEVEL.drones, strict=True):
        if definition.axis is PatrolAxis.HORIZONTAL:
            patrol_rect = Rect(
                definition.lower,
                drone.rect.y,
                definition.upper - definition.lower + DRONE_SIZE,
                DRONE_SIZE,
            )
        else:
            patrol_rect = Rect(
                drone.rect.x,
                definition.lower,
                DRONE_SIZE,
                definition.upper - definition.lower + DRONE_SIZE,
            )

        # Assert
        assert all(not patrol_rect.intersects(wall.rect) for wall in state.walls)
