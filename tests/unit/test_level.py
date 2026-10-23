import pytest

from crystal_scout.gameplay.drone import PatrolAxis
from crystal_scout.gameplay.level import (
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
