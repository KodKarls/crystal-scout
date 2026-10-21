import pytest

from crystal_scout.gameplay.config import (
    DRONE_SIZE,
    TILE_WORLD_SIZE,
    WORLD_HEIGHT,
    WORLD_WIDTH,
)
from crystal_scout.gameplay.drone import PatrolAxis
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.level import (
    DEFAULT_LEVEL,
    LEVELS,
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
    # Arrange
    world_bounds = Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT)

    # Act / Assert
    for definition in DEFAULT_LEVEL.drones:
        patrol_rect = make_patrol_rect(definition)

        assert patrol_rect.left >= world_bounds.left
        assert patrol_rect.right <= world_bounds.right
        assert patrol_rect.top >= world_bounds.top
        assert patrol_rect.bottom <= world_bounds.bottom


def test_default_drone_patrols_do_not_cross_walls() -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)

    # Act
    for definition in DEFAULT_LEVEL.drones:
        patrol_rect = make_patrol_rect(definition)

        # Assert
        assert all(not patrol_rect.intersects(wall.rect) for wall in state.walls)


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


def test_all_campaign_drone_patrols_remain_clear_of_aligned_walls() -> None:
    # Arrange / Act
    for level in LEVELS:
        state = create_game_state(level)
        for drone in level.drones:
            patrol_rect = make_patrol_rect(drone)

            # Assert
            assert all(not patrol_rect.intersects(wall.rect) for wall in state.walls)
