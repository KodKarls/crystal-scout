import pytest

from crystal_scout.gameplay.config import (
    MAX_MOVE_DT,
    PLAYER_POSITION,
    PLAYER_SIZE,
    PLAYER_SPEED,
)
from crystal_scout.gameplay.player import Player, PlayerInput


def test_player_initializes_at_default_position() -> None:
    # Arrange
    player = Player()

    # Act / Assert
    assert (player.position.x, player.position.y) == pytest.approx(PLAYER_POSITION)
    assert player.rect.topleft == pytest.approx(PLAYER_POSITION)
    assert player.rect.size == pytest.approx((PLAYER_SIZE, PLAYER_SIZE))


def test_player_accepts_custom_world_position() -> None:
    # Arrange
    position = (2.5, 3.25)

    # Act
    player = Player(position)

    # Assert
    assert (player.position.x, player.position.y) == pytest.approx(position)
    assert player.rect.topleft == pytest.approx(position)


@pytest.mark.parametrize(
    ("player_input", "expected_direction"),
    [
        (PlayerInput(move_x=-1), (-1, 0)),
        (PlayerInput(move_x=1), (1, 0)),
        (PlayerInput(move_y=-1), (0, -1)),
        (PlayerInput(move_y=1), (0, 1)),
    ],
)
def test_player_moves_in_cardinal_direction(
    player_input: PlayerInput, expected_direction: tuple[int, int]
) -> None:
    # Arrange
    player = Player()
    dt = 0.02

    # Act
    movement = player.get_movement(player_input, dt)

    # Assert
    distance = PLAYER_SPEED * dt

    assert (movement.x, movement.y) == pytest.approx(
        (
            expected_direction[0] * distance,
            expected_direction[1] * distance,
        )
    )


def test_player_does_not_move_without_input() -> None:
    # Arrange
    player = Player()

    # Act
    movement = player.get_movement(PlayerInput(), 0.02)

    # Assert
    assert (movement.x, movement.y) == pytest.approx((0, 0))


def test_diagonal_movement_is_not_faster() -> None:
    # Arrange
    player = Player()
    dt = 0.02

    # Act
    straight_movement = player.get_movement(PlayerInput(move_x=1), dt)
    diagonal_movement = player.get_movement(PlayerInput(move_x=1, move_y=1), dt)

    # Assert
    assert diagonal_movement.length() == pytest.approx(straight_movement.length())


def test_movement_scales_with_dt() -> None:
    # Arrange
    player = Player()
    player_input = PlayerInput(move_x=1)

    # Act
    short_movement = player.get_movement(player_input, 0.01)
    long_movement = player.get_movement(player_input, 0.02)

    # Assert
    assert long_movement.x == pytest.approx(short_movement.x * 2)


def test_dt_is_limited_by_max_move_dt() -> None:
    # Arrange
    player = Player()
    player_input = PlayerInput(move_x=1)

    # Act
    capped_movement = player.get_movement(player_input, MAX_MOVE_DT)
    huge_dt_movement = player.get_movement(player_input, MAX_MOVE_DT * 10)

    # Assert
    assert (huge_dt_movement.x, huge_dt_movement.y) == pytest.approx(
        (capped_movement.x, capped_movement.y)
    )
