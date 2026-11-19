import pytest

from crystal_scout.gameplay.player import Player
from crystal_scout.pygame_app.player_visual import Facing, PlayerVisualState


def test_new_player_faces_right_by_default() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))

    # Act
    facing = visuals.observe(player)

    # Assert
    assert facing is Facing.RIGHT
    assert not hasattr(player, "facing")


@pytest.mark.parametrize(
    ("horizontal_change", "expected_facing"),
    [(-10.0, Facing.LEFT), (10.0, Facing.RIGHT)],
)
def test_facing_follows_actual_horizontal_movement(
    horizontal_change: float, expected_facing: Facing
) -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player)

    # Act
    player.position.x += horizontal_change
    facing = visuals.observe(player)

    # Assert
    assert facing is expected_facing


def test_facing_remains_after_stop_and_vertical_movement() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player)
    player.position.x -= 12
    visuals.observe(player)

    # Act
    standing_facing = visuals.observe(player)
    player.position.y += 12
    vertical_facing = visuals.observe(player)

    # Assert
    assert standing_facing is Facing.LEFT
    assert vertical_facing is Facing.LEFT


def test_facing_does_not_change_if_horizontal_movement_is_blocked() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player)

    # Act
    # A collision-resolved position stays the same even if left is held.
    facing = visuals.observe(player)

    # Assert
    assert facing is Facing.RIGHT


def test_new_player_resets_facing_without_reusing_previous_position() -> None:
    # Arrange
    visuals = PlayerVisualState()
    old_player = Player((100, 150))
    visuals.observe(old_player)
    old_player.position.x -= 12
    visuals.observe(old_player)
    new_player = Player((250, 150))

    # Act
    facing_on_spawn = visuals.observe(new_player)
    facing_while_standing = visuals.observe(new_player)

    # Assert
    assert facing_on_spawn is Facing.RIGHT
    assert facing_while_standing is Facing.RIGHT


def test_turning_back_right_replaces_last_left_facing() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player)
    player.position.x -= 10
    visuals.observe(player)

    # Act
    player.position.x += 6
    facing = visuals.observe(player)

    # Assert
    assert facing is Facing.RIGHT
