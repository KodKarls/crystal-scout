"""Regression tests for the split widget modules and their public imports."""

import pygame
import pytest

from crystal_scout.pygame_app.widgets import (
    Button,
    Checkbox,
    LanguageSelector,
    OptionSelector,
    Slider,
)
from crystal_scout.pygame_app.widgets._base import _Control
from crystal_scout.pygame_app.widgets.button import Button as ButtonModule
from crystal_scout.pygame_app.widgets.checkbox import Checkbox as CheckboxModule
from crystal_scout.pygame_app.widgets.language_selector import LanguageSelector as LanguageModule
from crystal_scout.pygame_app.widgets.option_selector import OptionSelector as OptionModule
from crystal_scout.pygame_app.widgets.slider import Slider as SliderModule


@pytest.mark.parametrize(
    ("public_class", "module_class"),
    [
        (Button, ButtonModule),
        (Checkbox, CheckboxModule),
        (LanguageSelector, LanguageModule),
        (OptionSelector, OptionModule),
        (Slider, SliderModule),
    ],
)
def test_public_widget_imports_preserve_class_identity(
    public_class: type[_Control], module_class: type[_Control]
) -> None:
    # Arrange
    expected_base_class = _Control

    # Act
    same_class = public_class is module_class
    shares_base = issubclass(public_class, expected_base_class)

    # Assert
    assert same_class
    assert shares_base


def test_language_selector_mouse_switches_only_after_release_on_same_tile(
    surface: pygame.Surface,
) -> None:
    # Arrange
    selector = LanguageSelector((400, 300, 480, 70), surface.get_size())
    polish_tile, english_tile = selector._tiles()
    default_language = selector.language

    # Act
    pressed = selector.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=polish_tile.center)
    )
    language_during_press = selector.language

    released = selector.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=polish_tile.center)
    )
    language_after_release = selector.language

    selector.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=english_tile.center)
    )
    released_outside = selector.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=polish_tile.center)
    )
    language_after_invalid_release = selector.language

    selector.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=english_tile.center)
    )
    released_on_english = selector.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=english_tile.center)
    )

    # Assert
    assert default_language == "en"
    assert pressed is False
    assert language_during_press == "en"
    assert released is True
    assert language_after_release == "pl"
    assert released_outside is False
    assert language_after_invalid_release == "pl"
    assert released_on_english is True
    assert selector.language == "en"
    assert selector._pressed_index is None


def test_language_selector_keyboard_and_disabled_state(surface: pygame.Surface) -> None:
    # Arrange
    selector = LanguageSelector((400, 300, 480, 70), surface.get_size(), language="en")
    left = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)
    right = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)

    # Act
    without_focus = selector.handle_event(left)
    selector.focused = True
    to_polish = selector.handle_event(left)
    repeated = selector.handle_event(left)
    selector.set_disabled(True)
    while_disabled = selector.handle_event(right)

    # Assert
    assert without_focus is False
    assert to_polish is True
    assert repeated is False
    assert while_disabled is False
    assert selector.language == "pl"
    assert selector.focused is False


def test_language_selector_resize_and_draw_preserve_selection_and_clip(
    surface: pygame.Surface,
) -> None:
    # Arrange
    selector = LanguageSelector((400, 300, 480, 70), surface.get_size(), language="en")
    resized_surface = pygame.Surface((1600, 900))
    clipping_region = pygame.Rect(200, 100, 1200, 700)
    resized_surface.set_clip(clipping_region)

    # Act
    selector.resize(resized_surface.get_size())
    selector.draw(resized_surface)

    # Assert
    assert selector.language == "en"
    assert selector.rect.width == 600
    assert selector.rect.centerx == 800
    assert resized_surface.get_clip() == clipping_region


def test_language_selector_rejects_unknown_language(surface: pygame.Surface) -> None:
    # Arrange
    unsupported_language = "de"

    # Act
    with pytest.raises(ValueError) as error:
        LanguageSelector((400, 300, 480, 70), surface.get_size(), language=unsupported_language)

    # Assert
    assert str(error.value) == "Unsupported language: 'de'"
