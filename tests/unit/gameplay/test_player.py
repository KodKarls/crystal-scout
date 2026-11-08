import pytest

from crystal_scout.gameplay.config import (
    MAX_MOVE_DT,
    PLAYER_HITBOX_RADIUS,
    PLAYER_INVULNERABILITY_TIME,
    PLAYER_MAX_ENERGY,
    PLAYER_SIZE,
    PLAYER_SPEED,
)
from crystal_scout.gameplay.geometry import Vec2
from crystal_scout.gameplay.player import Player, PlayerInput

PLAYER_POSITION = (1.0, 1.0)


def test_player_initializes_at_given_position() -> None:
    # Arrange
    position = PLAYER_POSITION

    # Act
    player = Player(position)

    # Assert
    assert (player.position.x, player.position.y) == pytest.approx(PLAYER_POSITION)
    assert player.rect.topleft == pytest.approx(PLAYER_POSITION)
    assert player.rect.size == pytest.approx((PLAYER_SIZE, PLAYER_SIZE))


@pytest.mark.parametrize(
    ("player_input", "expected_direction"),
    [
        (PlayerInput(move_x=-1), (-1, 0)),
        (PlayerInput(move_x=1), (1, 0)),
        (PlayerInput(move_y=-1), (0, -1)),
        (PlayerInput(move_y=1), (0, 1)),
    ],
)
def test_get_movement_uses_requested_cardinal_direction(
    player_input: PlayerInput, expected_direction: tuple[int, int]
) -> None:
    # Arrange
    player = Player(PLAYER_POSITION)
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


def test_get_movement_returns_zero_without_input() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)

    # Act
    movement = player.get_movement(PlayerInput(), 0.02)

    # Assert
    assert (movement.x, movement.y) == pytest.approx((0, 0))


def test_get_movement_normalizes_diagonal_input() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)
    dt = 0.02

    # Act
    straight_movement = player.get_movement(PlayerInput(move_x=1), dt)
    diagonal_movement = player.get_movement(PlayerInput(move_x=1, move_y=1), dt)

    # Assert
    assert diagonal_movement.length() == pytest.approx(straight_movement.length())


def test_get_movement_scales_with_dt() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)
    player_input = PlayerInput(move_x=1)

    # Act
    short_movement = player.get_movement(player_input, 0.01)
    long_movement = player.get_movement(player_input, 0.02)

    # Assert
    assert long_movement.x == pytest.approx(short_movement.x * 2)


def test_get_movement_caps_large_dt() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)
    player_input = PlayerInput(move_x=1)

    # Act
    capped_movement = player.get_movement(player_input, MAX_MOVE_DT)
    huge_dt_movement = player.get_movement(player_input, MAX_MOVE_DT * 10)

    # Assert
    assert (huge_dt_movement.x, huge_dt_movement.y) == pytest.approx(
        (capped_movement.x, capped_movement.y)
    )


def test_player_starts_with_full_energy_and_no_invulnerability() -> None:
    # Arrange
    position = PLAYER_POSITION

    # Act
    player = Player(position)

    # Assert
    assert player.energy == PLAYER_MAX_ENERGY
    assert player.invulnerability_time_left == 0.0
    assert player.is_invulnerable is False


def test_take_damage_reduces_energy_and_starts_invulnerability() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)

    # Act
    player.take_damage()

    # Assert
    assert player.energy == PLAYER_MAX_ENERGY - 1
    assert player.invulnerability_time_left == pytest.approx(PLAYER_INVULNERABILITY_TIME)
    assert player.is_invulnerable is True


def test_take_damage_is_ignored_while_player_is_invulnerable() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)

    # Act
    player.take_damage()
    player.take_damage()

    # Assert
    assert player.energy == PLAYER_MAX_ENERGY - 1


def test_player_update_expires_invulnerability() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)

    # Act
    player.take_damage()
    player.update(PLAYER_INVULNERABILITY_TIME)

    # Assert
    assert player.invulnerability_time_left == 0.0
    assert player.is_invulnerable is False


def test_hitbox_is_centered_inside_smaller_than_sprite() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)

    # Act
    hitbox = player.hitbox

    # Assert
    assert (hitbox.center.x, hitbox.center.y) == pytest.approx(
        (1.0 + PLAYER_SIZE / 2, 1.0 + PLAYER_SIZE / 2)
    )
    assert hitbox.radius == pytest.approx(PLAYER_HITBOX_RADIUS)
    assert hitbox.radius < PLAYER_SIZE / 2


def test_setting_hitbox_center_synchronizes_position_and_sprite() -> None:
    # Arrange
    player = Player(PLAYER_POSITION)
    center = Vec2(3.125, 4.275)

    # Act
    player.set_hitbox_center(center)

    # Assert
    expected = (center.x - PLAYER_SIZE / 2, center.y - PLAYER_SIZE / 2)
    assert player.position.x == pytest.approx(expected[0])
    assert player.position.y == pytest.approx(expected[1])
    assert player.rect.topleft == pytest.approx(expected)
    assert player.hitbox.center == center
