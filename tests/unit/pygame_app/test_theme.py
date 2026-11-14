import pytest

from crystal_scout.pygame_app import config, theme


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("ACCENT_COLOR", (106, 222, 198)),
        ("MUTED_COLOR", (145, 170, 192)),
        ("SCREEN_PANEL_COLOR", (19, 34, 54)),
        ("SCREEN_PANEL_BORDER_COLOR", (73, 122, 139)),
        ("INSTRUCTIONS_PANEL_COLOR", (21, 41, 59)),
        ("INSTRUCTIONS_PANEL_BORDER_COLOR", (63, 105, 122)),
        ("PAUSE_SHADE_COLOR", (6, 12, 24, 190)),
        ("SETTINGS_FEEDBACK_COLOR", (255, 199, 130)),
        ("CONTROL_PANEL_COLOR", (28, 47, 66)),
        ("CONTROL_HOVER_COLOR", (39, 69, 87)),
        ("CONTROL_DISABLED_COLOR", (73, 89, 104)),
        ("CONTROL_BORDER_COLOR", (76, 115, 137)),
    ],
)
def test_shared_palette_keeps_existing_colors(name: str, expected: tuple[int, ...]) -> None:
    # Arrange
    expected_color = expected

    # Act
    actual_color = getattr(theme, name)

    # Assert
    assert actual_color == expected_color


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("SCREEN_PANEL_BORDER_RADIUS", 14),
        ("SCREEN_PANEL_BORDER_WIDTH", 2),
        ("CONTROL_FONT_SIZE", 34),
        ("CONTROL_BORDER_RADIUS", 10),
        ("CONTROL_BORDER_WIDTH", 2),
        ("CONTROL_CONTENT_INSET", 14),
    ],
)
def test_shared_layout_keeps_existing_reference_dimensions(name: str, expected: int) -> None:
    # Arrange
    expected_dimension = expected

    # Act
    actual_dimension = getattr(config, name)

    # Assert
    assert actual_dimension == expected_dimension
