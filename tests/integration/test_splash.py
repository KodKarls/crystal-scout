import pygame
import pytest

from crystal_scout.pygame_app.menu import MainMenuScreen
from crystal_scout.pygame_app.splash import SplashScreen
from crystal_scout.pygame_app.theme import BACKGROUND_COLOR


@pytest.fixture
def surface() -> pygame.Surface:
    pygame.init()

    return pygame.Surface((1280, 720))


def test_splash_finishes_after_duration(surface: pygame.Surface) -> None:
    # Arrange
    splash = SplashScreen(surface, duration=3.0)

    # Act
    before_timeout = splash.update(1.7)
    at_timeout = splash.update(1.3)

    # Assert
    assert before_timeout is False
    assert at_timeout is True
    assert splash.elapsed == pytest.approx(3.0)


def test_splash_ignores_negative_dt(surface: pygame.Surface) -> None:
    # Arrange
    splash = SplashScreen(surface, duration=3.0)

    # Act
    finished = splash.update(-3.0)

    # Assert
    assert finished is False
    assert splash.elapsed == 0.0


def test_splash_rejects_negative_duration(surface: pygame.Surface) -> None:
    # Arrange
    invalid_duration = -0.1

    # Act
    with pytest.raises(ValueError, match="must not be negative"):
        SplashScreen(surface, duration=invalid_duration)

    # Assert
    assert pygame.get_init() is True


@pytest.mark.parametrize("screen_type", [SplashScreen, MainMenuScreen])
def test_start_screens_draw_to_supplied_surface(
    surface: pygame.Surface, screen_type: type[SplashScreen] | type[MainMenuScreen]
) -> None:
    # Arrange
    view = screen_type(surface)
    surface.fill(BACKGROUND_COLOR)
    before = surface.copy()

    # Act
    view.draw()

    # Assert
    assert pygame.image.tostring(surface, "RGB") != pygame.image.tostring(before, "RGB")
