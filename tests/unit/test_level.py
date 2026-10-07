import pytest

from crystal_scout.gameplay.config import WORLD_HEIGHT, WORLD_WIDTH
from crystal_scout.gameplay.geometry import Rect
from crystal_scout.gameplay.level import (
    DEFAULT_LEVEL,
    LevelDefinition,
    WallDefinition,
    create_game_state,
)


def test_create_game_state_builds_world_from_level_definition() -> None:
    # Arrange
    level = LevelDefinition(
        crystal_positions=((1.5, 2.0), (4.0, 5.0)),
        walls=(
            WallDefinition(
                position=(2.5, 3.0),
                size=(0.5, 1.5),
            ),
        ),
    )

    # Act
    state = create_game_state(level)

    # Assert
    centers = [crystal.rect.center for crystal in state.crystals]
    assert centers[0] == pytest.approx((1.5, 2.0))
    assert centers[1] == pytest.approx((4.0, 5.0))
    assert state.walls[0].rect.topleft == pytest.approx((2.5, 3.0))
    assert state.walls[0].rect.size == pytest.approx((0.5, 1.5))
    assert state.total_crystals == 2


def test_create_game_state_returns_independent_runtime_collections() -> None:
    # Arrange
    level = LevelDefinition(
        crystal_positions=((1.5, 2.0),),
        walls=(
            WallDefinition(
                position=(2.5, 3.0),
                size=(0.5, 1.5),
            ),
        ),
    )
    first_state = create_game_state(level)
    second_state = create_game_state(level)

    # Act
    first_state.crystals.clear()
    first_state.walls.clear()

    # Assert
    assert len(second_state.crystals) == 1
    assert len(second_state.walls) == 1


def test_default_level_fits_world_bounds() -> None:
    # Arrange
    state = create_game_state(DEFAULT_LEVEL)
    world_bounds = Rect(0.0, 0.0, WORLD_WIDTH, WORLD_HEIGHT)
    entity_rects = [state.player.rect]
    entity_rects.extend(crystal.rect for crystal in state.crystals)
    entity_rects.extend(wall.rect for wall in state.walls)

    # Act / Assert
    for rect in entity_rects:
        assert rect.left >= world_bounds.left
        assert rect.right <= world_bounds.right
        assert rect.top >= world_bounds.top
        assert rect.bottom <= world_bounds.bottom
