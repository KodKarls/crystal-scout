from collections import deque
from math import ceil

import pytest

from crystal_scout.gameplay.collision import circle_intersects_rect, circles_intersect
from crystal_scout.gameplay.config import (
    DRONE_SIZE,
    GATE_ACTIVATION_RADIUS,
    PLAYER_HITBOX_RADIUS,
    PLAYER_SIZE,
    TILE_WORLD_SIZE,
    WORLD_HEIGHT,
    WORLD_WIDTH,
)
from crystal_scout.gameplay.drone import PatrolAxis
from crystal_scout.gameplay.geometry import Circle, Rect, Vec2
from crystal_scout.gameplay.level import (
    DEFAULT_LEVEL,
    LEVELS,
    SECOND_LEVEL,
    THIRD_LEVEL,
    DroneDefinition,
    GateDefinition,
    LevelDefinition,
    WallDefinition,
    create_game_state,
)


def make_level() -> LevelDefinition:
    return LevelDefinition(
        name="Testowa komnata",
        player_spawn=(0.75, 0.5),
        crystal_positions=((1.5, 2.0), (4.0, 5.0)),
        walls=(WallDefinition(position=(2.5, 3.0), size=(0.5, 1.5)),),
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


def make_patrol_rect(definition: DroneDefinition) -> Rect:
    if definition.axis is PatrolAxis.HORIZONTAL:
        return Rect(
            definition.lower,
            definition.position[1],
            definition.upper - definition.lower + DRONE_SIZE,
            DRONE_SIZE,
        )

    return Rect(
        definition.position[0],
        definition.lower,
        DRONE_SIZE,
        definition.upper - definition.lower + DRONE_SIZE,
    )


def walkable_centers(level: LevelDefinition) -> set[tuple[int, int]]:
    """Sample valid player centers in tenths of a world unit (no Pygame)."""

    cells_per_unit = 10
    margin = ceil(PLAYER_SIZE / 2 * cells_per_unit)
    walls = [Rect(*wall.position, *wall.size) for wall in level.walls]

    return {
        (x, y)
        for x in range(margin, round(WORLD_WIDTH * cells_per_unit) - margin + 1)
        for y in range(margin, round(WORLD_HEIGHT * cells_per_unit) - margin + 1)
        if not any(
            circle_intersects_rect(
                Circle(Vec2(x / cells_per_unit, y / cells_per_unit), PLAYER_HITBOX_RADIUS),
                wall,
            )
            for wall in walls
        )
    }


def reachable_centers(
    start: tuple[int, int], walkable: set[tuple[int, int]]
) -> set[tuple[int, int]]:
    reachable = {start}
    pending = deque([start])

    while pending:
        x, y = pending.popleft()
        for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if neighbor in walkable and neighbor not in reachable:
                reachable.add(neighbor)
                pending.append(neighbor)

    return reachable


def test_create_game_state_uses_level_spawn_time_and_gate() -> None:
    # Arrange
    level = make_level()

    # Act
    state = create_game_state(level)

    # Assert
    assert state.player.rect.topleft == pytest.approx(level.player_spawn)
    assert state.gate.topleft == pytest.approx(level.gate.position)
    assert state.gate.size == pytest.approx(level.gate.size)
    assert state.time_left == pytest.approx(level.time_limit)


def test_create_game_state_builds_crystals_and_walls() -> None:
    # Arrange
    level = make_level()

    # Act
    state = create_game_state(level)

    # Assert
    crystal_centers = [crystal.rect.center for crystal in state.crystals]
    for actual, expected in zip(crystal_centers, level.crystal_positions, strict=True):
        assert actual == pytest.approx(expected)

    assert state.total_crystals == len(level.crystal_positions)
    assert state.walls[0].rect.topleft == pytest.approx(level.walls[0].position)
    assert state.walls[0].rect.size == pytest.approx(level.walls[0].size)


def test_create_game_state_builds_drones() -> None:
    # Arrange
    level = make_level()

    # Act
    state = create_game_state(level)

    # Assert
    assert state.drones[0].rect.topleft == pytest.approx(level.drones[0].position)
    assert state.drones[0].axis is level.drones[0].axis
    assert state.drones[0].lower == pytest.approx(level.drones[0].lower)
    assert state.drones[0].upper == pytest.approx(level.drones[0].upper)
    assert state.drones[0].speed == pytest.approx(level.drones[0].speed)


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


@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
def test_campaign_level_entities_fit_world_bounds(level: LevelDefinition) -> None:
    # Arrange
    state = create_game_state(level)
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


@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
def test_campaign_drone_patrols_fit_world_bounds(level: LevelDefinition) -> None:
    # Arrange
    world_bounds = Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT)

    # Act / Assert
    for definition in level.drones:
        patrol_rect = make_patrol_rect(definition)

        assert patrol_rect.left >= world_bounds.left
        assert patrol_rect.right <= world_bounds.right
        assert patrol_rect.top >= world_bounds.top
        assert patrol_rect.bottom <= world_bounds.bottom


def test_every_campaign_wall_aligns_to_world_grid() -> None:
    # Arrange / Act
    for level in LEVELS:
        for wall in level.walls:
            for value in (*wall.position, *wall.size):
                # Assert
                assert value / TILE_WORLD_SIZE == round(value / TILE_WORLD_SIZE)


@pytest.mark.parametrize(
    ("position", "size"),
    [
        ((2.75, 1.0), (0.5, 1.0)),
        ((2.5, 1.125), (0.5, 1.0)),
        ((2.5, 1.0), (0.75, 1.0)),
        ((2.5, 1.0), (0.5, 1.25)),
        ((float("nan"), 1.0), (0.5, 1.0)),
    ],
)
def test_wall_definition_rejects_off_grid_geometry(
    position: tuple[float, float], size: tuple[float, float]
) -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="world tile grid"):
        WallDefinition(position, size)


@pytest.mark.parametrize("size", [(0.0, 0.5), (0.5, -0.5)])
def test_wall_definition_requires_positive_dimensions(size: tuple[float, float]) -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="positive"):
        WallDefinition((1.0, 1.0), size)


@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
def test_drone_patrols_do_not_cross_walls_or_start_on_player(level: LevelDefinition) -> None:
    # Arrange
    state = create_game_state(level)

    # Act / Assert
    for definition, drone in zip(level.drones, state.drones, strict=True):
        patrol_rect = make_patrol_rect(definition)
        assert all(not patrol_rect.intersects(wall.rect) for wall in state.walls)
        assert not circles_intersect(state.player.hitbox, drone.hitbox)


@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
def test_all_walkable_areas_and_objectives_are_reachable(level: LevelDefinition) -> None:
    # A point-based test would miss corridors too narrow for the player's circular hitbox.
    # The grid's 0.1-unit steps are smaller than the player's normal maximum movement.

    state = create_game_state(level)
    start = (
        round((level.player_spawn[0] + PLAYER_SIZE / 2) * 10),
        round((level.player_spawn[1] + PLAYER_SIZE / 2) * 10),
    )
    walkable = walkable_centers(level)

    assert start in walkable, f"Spawn is blocked: {level.name}"
    assert all(not circle_intersects_rect(state.player.hitbox, wall.rect) for wall in state.walls)

    reachable = reachable_centers(start, walkable)
    assert reachable == walkable, f"Isolated walkable area in: {level.name}"

    for crystal in state.crystals:
        assert not any(crystal.rect.intersects(wall.rect) for wall in state.walls)
        assert any(
            circle_intersects_rect(Circle(Vec2(x / 10, y / 10), PLAYER_HITBOX_RADIUS), crystal.rect)
            for x, y in reachable
        ), f"Unreachable crystal at {crystal.rect.center}: {level.name}"

    assert not any(state.gate.intersects(wall.rect) for wall in state.walls)
    gate_x, gate_y = state.gate.center
    assert any(
        (x / 10 - gate_x) ** 2 + (y / 10 - gate_y) ** 2 <= GATE_ACTIVATION_RADIUS**2
        for x, y in reachable
    ), f"Unreachable gate activation zone: {level.name}"


def test_campaign_rooms_have_distinct_wall_layouts_and_progression() -> None:
    assert len(LEVELS) == 3
    assert len({level.walls for level in LEVELS}) == 3
    assert len({level.player_spawn for level in LEVELS}) == 3
    assert len({level.gate.position for level in LEVELS}) == 3
    assert tuple(len(level.crystal_positions) for level in LEVELS) == (5, 6, 7)
    assert tuple(len(level.drones) for level in LEVELS) == (1, 2, 3)
    assert (DEFAULT_LEVEL, SECOND_LEVEL, THIRD_LEVEL) == LEVELS
