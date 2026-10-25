import pytest

from crystal_scout.pygame_app.screens import ScreenId, ScreenManager


def test_screen_manager_starts_on_splash() -> None:
    # Arrange
    manager = ScreenManager()

    # Act
    current = manager.current

    # Assert
    assert current is ScreenId.SPLASH


def test_main_navigation_flow() -> None:
    # Arrange
    manager = ScreenManager()

    # Act
    manager.navigate(ScreenId.MENU)
    manager.navigate(ScreenId.GAMEPLAY)
    manager.navigate(ScreenId.MENU)

    # Assert
    assert manager.current is ScreenId.MENU


def test_pause_and_resume_navigation() -> None:
    # Arrange
    manager = ScreenManager()
    manager.navigate(ScreenId.MENU)
    manager.navigate(ScreenId.GAMEPLAY)

    # Act
    manager.navigate(ScreenId.PAUSED)
    manager.navigate(ScreenId.GAMEPLAY)

    # Assert
    assert manager.current is ScreenId.GAMEPLAY


def test_settings_return_to_menu() -> None:
    # Arrange
    manager = ScreenManager()
    manager.navigate(ScreenId.MENU)
    manager.navigate(ScreenId.SETTINGS)

    # Act
    manager.go_back()

    # Assert
    assert manager.current is ScreenId.MENU


def test_settings_return_to_pause() -> None:
    # Arrange
    manager = ScreenManager()
    manager.navigate(ScreenId.MENU)
    manager.navigate(ScreenId.GAMEPLAY)
    manager.navigate(ScreenId.PAUSED)
    manager.navigate(ScreenId.SETTINGS)

    # Act
    manager.go_back()

    # Assert
    assert manager.current is ScreenId.PAUSED


def test_instructions_return_to_menu() -> None:
    # Arrange
    manager = ScreenManager()
    manager.navigate(ScreenId.MENU)
    manager.navigate(ScreenId.INSTRUCTIONS)

    # Act
    manager.go_back()

    # Assert
    assert manager.current is ScreenId.MENU


def test_result_screen_can_return_to_menu() -> None:
    # Arrange
    manager = ScreenManager()
    manager.navigate(ScreenId.MENU)
    manager.navigate(ScreenId.GAMEPLAY)

    # Act
    manager.navigate(ScreenId.RESULT)
    manager.navigate(ScreenId.MENU)

    # Assert
    assert manager.current is ScreenId.MENU


@pytest.mark.parametrize(
    ("source", "destination"),
    [
        (ScreenId.SPLASH, ScreenId.GAMEPLAY),
        (ScreenId.MENU, ScreenId.PAUSED),
        (ScreenId.MENU, ScreenId.MENU),
    ],
)
def test_invalid_transitions_are_rejected(source: ScreenId, destination: ScreenId) -> None:
    # Arrange
    manager = ScreenManager()
    if source is ScreenId.MENU:
        manager.navigate(ScreenId.MENU)

    # Act
    with pytest.raises(ValueError, match="Cannot navigate"):
        manager.navigate(destination)

    # Assert
    assert manager.current is source


def test_go_back_is_rejected_outside_secondary_screens() -> None:
    # Arrange
    manager = ScreenManager()
    manager.navigate(ScreenId.MENU)

    # Act
    with pytest.raises(ValueError, match="does not support going back"):
        manager.go_back()

    # Assert
    assert manager.current is ScreenId.MENU


def test_back_target_is_cleared_after_return() -> None:
    # Arrange
    manager = ScreenManager()
    manager.navigate(ScreenId.MENU)
    manager.navigate(ScreenId.SETTINGS)

    # Act
    manager.go_back()
    manager.navigate(ScreenId.INSTRUCTIONS)
    manager.go_back()

    # Assert
    assert manager.current is ScreenId.MENU
