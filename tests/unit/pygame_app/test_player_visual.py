import pytest

from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.player import Player, PlayerInput
from crystal_scout.gameplay.wall import Wall
from crystal_scout.pygame_app.player_visual import Facing, PlayerAnimation, PlayerVisualState
from tests.unit.gameplay.simulation._factories import make_simulation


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


def test_walk_starts_only_after_real_displacement_and_resets_phase() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player, 3.0)

    # Act
    visuals.observe(player, 4.0)  # Holding a key against a wall has no effect here.
    still_animation = visuals.animation
    player.position.x -= 0.2
    visuals.observe(player, 4.25)

    # Assert
    assert still_animation is PlayerAnimation.IDLE
    assert visuals.animation is PlayerAnimation.WALK
    assert visuals.facing is Facing.LEFT
    assert visuals.walk_elapsed(4.25) == pytest.approx(0.0)
    assert visuals.walk_elapsed(4.50) == pytest.approx(0.25)


def test_vertical_displacement_walks_without_changing_facing() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player, 0.0)
    player.position.x -= 5
    visuals.observe(player, 0.1)

    # Act
    player.position.y += 3
    visuals.observe(player, 0.2)

    # Assert
    assert visuals.facing is Facing.LEFT
    assert visuals.animation is PlayerAnimation.WALK
    assert visuals.walk_elapsed(0.2) == pytest.approx(0.1)


def test_stop_returns_to_idle_but_keeps_facing_and_restarts_walk_cycle() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player, 0.0)
    player.position.x -= 5
    visuals.observe(player, 1.0)

    # Act
    visuals.observe(player, 1.4)
    standing_animation = visuals.animation
    standing_facing = visuals.facing
    player.position.y += 2
    visuals.observe(player, 2.0)

    # Assert
    assert standing_animation is PlayerAnimation.IDLE
    assert standing_facing is Facing.LEFT
    assert visuals.animation is PlayerAnimation.WALK
    assert visuals.walk_elapsed(2.0) == pytest.approx(0.0)


def test_new_player_clears_previous_walk_pose_and_facing() -> None:
    # Arrange
    visuals = PlayerVisualState()
    previous = Player((100, 150))
    visuals.observe(previous, 0.0)
    previous.position.x -= 5
    visuals.observe(previous, 1.0)
    next_player = Player((10, 20))

    # Act
    facing = visuals.observe(next_player, 5.0)

    # Assert
    assert facing is Facing.RIGHT
    assert visuals.animation is PlayerAnimation.IDLE
    assert visuals.walk_elapsed(5.0) == pytest.approx(0.0)
    assert not hasattr(previous, "animation")
    assert not hasattr(next_player, "animation")


def test_blocked_motion_after_walk_returns_to_idle() -> None:
    # Arrange
    visuals = PlayerVisualState()
    player = Player((100, 150))
    visuals.observe(player, 0.0)
    player.position.x += 5
    visuals.observe(player, 0.1)

    # Act
    visuals.observe(player, 0.2)

    # Assert
    assert visuals.animation is PlayerAnimation.IDLE
    assert visuals.facing is Facing.RIGHT


def test_actual_wall_collision_leaves_visual_player_idle() -> None:
    # Arrange
    simulation = make_simulation(
        walls=[Wall((1.9, 1.0), (0.5, 1.5))],
        crystals=[Crystal((4.0, 4.0))],
    )
    visual = PlayerVisualState()
    visual.observe(simulation.state.player)

    # Act
    for frame in range(8):
        simulation.update(0.05, PlayerInput(move_x=1))
        visual.observe(simulation.state.player, frame * 0.05)

    # Assert
    assert simulation.state.player.position.x == pytest.approx(1.18)
    assert visual.animation is PlayerAnimation.IDLE
    assert visual.facing is Facing.RIGHT
