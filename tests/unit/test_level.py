from crystal_scout.gameplay.level import LevelDefinition, WallDefinition, create_game_state


def test_create_game_state_builds_world_from_level_definition() -> None:
    # Arrange
    level = LevelDefinition(
        crystal_positions=((120, 180), (320, 420)),
        walls=(
            WallDefinition(
                position=(200, 250),
                size=(40, 120),
            ),
        ),
    )

    # Act
    state = create_game_state(level)

    # Assert
    assert [crystal.rect.center for crystal in state.crystals] == [
        (120, 180),
        (320, 420),
    ]
    assert [(wall.rect.topleft, wall.rect.size) for wall in state.walls] == [
        ((200, 250), (40, 120))
    ]
    assert state.total_crystals == 2


def test_create_game_state_returns_independent_runtime_collections() -> None:
    # Arrange
    level = LevelDefinition(
        crystal_positions=((120, 180),),
        walls=(
            WallDefinition(
                position=(200, 250),
                size=(40, 120),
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
