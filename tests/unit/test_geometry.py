import pytest

from crystal_scout.gameplay.geometry import Rect, Vec2


def test_vec2_normalized_has_unit_length() -> None:
    # Arrange
    vector = Vec2(3, 4)

    # Act
    normalized = vector.normalized()

    # Assert
    assert normalized.x == pytest.approx(0.6)
    assert normalized.y == pytest.approx(0.8)
    assert normalized.length() == pytest.approx(1.0)


def test_zero_vec2_normalizes_to_zero_vector() -> None:
    # Arrange
    vector = Vec2()

    # Act
    normalized = vector.normalized()

    # Assert
    assert normalized == Vec2()


def test_vec2_can_be_scaled() -> None:
    # Arrange
    vector = Vec2(2, -3)

    # Act
    scaled = vector * 4

    # Assert
    assert scaled == Vec2(8, -12)


def test_rect_exposes_and_updates_edges() -> None:
    # Arrange
    rect = Rect(10, 20, 30, 40)

    # Act / Assert
    assert rect.left == 10
    assert rect.right == 40
    assert rect.top == 20
    assert rect.bottom == 60

    rect.right = 100
    rect.bottom = 120

    assert rect.topleft == (70, 80)
    assert rect.size == (30, 40)


def test_rect_can_be_positioned_by_center() -> None:
    # Arrange
    rect = Rect(0, 0, 20, 10)

    # Act
    rect.center = (50, 40)

    # Assert
    assert rect.topleft == (40, 35)
    assert rect.center == (50, 40)


def test_rect_detects_overlap_but_not_touching_edges() -> None:
    # Arrange
    rect = Rect(10, 10, 20, 20)
    overlapping = Rect(29, 20, 10, 10)
    touching = Rect(30, 20, 10, 10)

    # Act / Assert
    assert rect.intersects(overlapping) is True
    assert rect.intersects(touching) is False
