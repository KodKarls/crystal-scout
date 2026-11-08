import pytest

from crystal_scout.gameplay.geometry import Circle, Rect, Vec2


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

    # Act
    initial_edges = (rect.left, rect.right, rect.top, rect.bottom)
    rect.right = 100
    rect.bottom = 120

    # Assert
    assert initial_edges == (10, 40, 20, 60)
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

    # Act
    overlaps = rect.intersects(overlapping)
    touches = rect.intersects(touching)

    # Assert
    assert overlaps is True
    assert touches is False


def test_circle_stores_center_and_radius() -> None:
    # Arrange
    center = Vec2(1.5, 2.5)

    # Act
    circle = Circle(center, 0.32)

    # Assert
    assert circle.center == center
    assert circle.radius == pytest.approx(0.32)


def test_circle_rejects_nonpositive_radius() -> None:
    # Arrange
    center = Vec2()

    # Act
    with pytest.raises(ValueError, match="positive") as error:
        Circle(center, 0.0)

    # Assert
    assert "positive" in str(error.value)
