from collections.abc import Callable

import pygame
import pytest

from crystal_scout.pygame_app.widgets import Button, Checkbox, OptionSelector, Slider


@pytest.fixture
def surface() -> pygame.Surface:
    pygame.init()

    return pygame.Surface((1280, 720))


def mouse_event(event_type: int, pos: tuple[int, int]) -> pygame.event.Event:
    return pygame.event.Event(event_type, button=1, pos=pos)


def key_event(event_type: int, key: int) -> pygame.event.Event:
    return pygame.event.Event(event_type, key=key)


def test_button_activates_only_after_release_inside(surface: pygame.Surface) -> None:
    # Arrange
    button = Button("Nowa gra", (400, 300, 480, 80), surface.get_size())

    # Act
    on_down = button.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (500, 330)))
    was_pressed = button.pressed
    on_up = button.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (500, 330)))

    # Assert
    assert on_down is False
    assert was_pressed is True
    assert on_up is True
    assert button.pressed is False


def test_button_rejects_drag_release_outside(surface: pygame.Surface) -> None:
    # Arrange
    button = Button("Nowa gra", (400, 300, 480, 80), surface.get_size())

    # Act
    button.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (500, 330)))
    activated = button.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (50, 50)))

    # Assert
    assert activated is False
    assert button.pressed is False


def test_button_responds_to_keyboard_only_when_focused(surface: pygame.Surface) -> None:
    # Arrange
    button = Button("Nowa gra", (400, 300, 480, 80), surface.get_size())
    enter = key_event(pygame.KEYDOWN, pygame.K_RETURN)

    # Act
    without_focus = button.handle_event(enter)
    button.focused = True
    with_focus = button.handle_event(enter)
    button.handle_event(key_event(pygame.KEYUP, pygame.K_RETURN))

    # Assert
    assert without_focus is False
    assert with_focus is True
    assert button.pressed is False


def test_button_hover_and_disabled_states(surface: pygame.Surface) -> None:
    # Arrange
    button = Button("Nowa gra", (400, 300, 480, 80), surface.get_size())

    # Act
    button.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(500, 330)))
    hovered = button.hovered
    button.set_disabled(True)
    activated = button.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (500, 330)))
    button.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (500, 330)))

    # Assert
    assert hovered is True
    assert button.hovered is False
    assert button.pressed is False
    assert activated is False


def test_slider_click_drag_and_clamp(surface: pygame.Surface) -> None:
    # Arrange
    slider = Slider((400, 300, 400, 60), surface.get_size(), value=0.5)

    # Act
    slider.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (400, 330)))
    after_click = slider.value
    slider.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(900, 330)))
    after_drag = slider.value
    slider.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (900, 330)))
    released = slider.pressed

    # Assert
    assert after_click == 0.0
    assert after_drag == 1.0
    assert released is False


def test_slider_keyboard_steps_and_bounds(surface: pygame.Surface) -> None:
    # Arrange
    slider = Slider((400, 300, 400, 60), surface.get_size(), value=0.9, step=0.2)
    slider.focused = True

    # Act
    changed = slider.handle_event(key_event(pygame.KEYDOWN, pygame.K_RIGHT))
    at_max = slider.value
    unchanged = slider.handle_event(key_event(pygame.KEYDOWN, pygame.K_RIGHT))
    slider.handle_event(key_event(pygame.KEYDOWN, pygame.K_LEFT))

    # Assert
    assert changed is True
    assert at_max == 1.0
    assert unchanged is False
    assert slider.value == pytest.approx(0.8)


def test_slider_does_not_respond_when_disabled(surface: pygame.Surface) -> None:
    # Arrange
    slider = Slider((400, 300, 400, 60), surface.get_size(), value=0.5)
    slider.focused = True
    slider.set_disabled(True)

    # Act
    changed_by_mouse = slider.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (700, 330)))
    changed_by_keyboard = slider.handle_event(key_event(pygame.KEYDOWN, pygame.K_RIGHT))

    # Assert
    assert changed_by_mouse is False
    assert changed_by_keyboard is False
    assert slider.value == 0.5


def test_option_selector_keyboard_changes_value_without_wraparound(
    surface: pygame.Surface,
) -> None:
    # Arrange
    selector = OptionSelector(
        ("Łatwy", "Normalny", "Trudny"),
        (400, 300, 480, 60),
        surface.get_size(),
        index=1,
    )
    selector.focused = True

    # Act
    selector.handle_event(key_event(pygame.KEYDOWN, pygame.K_LEFT))
    first_value = selector.value
    at_boundary = selector.handle_event(key_event(pygame.KEYDOWN, pygame.K_LEFT))
    selector.handle_event(key_event(pygame.KEYDOWN, pygame.K_RIGHT))

    # Assert
    assert first_value == "Łatwy"
    assert at_boundary is False
    assert selector.value == "Normalny"


def test_option_selector_mouse_arrows(surface: pygame.Surface) -> None:
    # Arrange
    selector = OptionSelector(
        ("1280x720", "1600x900", "1920x1080"),
        (400, 300, 480, 60),
        surface.get_size(),
    )

    # Act
    selector.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (830, 330)))
    changed = selector.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (830, 330)))

    # Assert
    assert changed is True
    assert selector.index == 1
    assert selector.value == "1600x900"
    assert selector.pressed is False


def test_option_selector_cannot_change_when_disabled(surface: pygame.Surface) -> None:
    # Arrange
    selector = OptionSelector(("A", "B"), (400, 300, 480, 60), surface.get_size())
    selector.focused = True
    selector.set_disabled(True)

    # Act
    changed = selector.handle_event(key_event(pygame.KEYDOWN, pygame.K_RIGHT))

    # Assert
    assert changed is False
    assert selector.value == "A"


@pytest.mark.parametrize(
    "factory",
    [
        lambda size: Button("Start", (400, 300, 480, 60), size),
        lambda size: Slider((400, 300, 480, 60), size),
        lambda size: OptionSelector(("A", "B"), (400, 300, 480, 60), size),
        lambda size: Checkbox("Pełny ekran", (400, 300, 480, 60), size),
    ],
)
def test_all_controls_scale_and_draw(
    surface: pygame.Surface,
    factory: Callable[[tuple[int, int]], Button | Slider | OptionSelector | Checkbox],
) -> None:
    # Arrange
    control = factory(surface.get_size())
    original_rect = control.rect.copy()
    bigger_surface = pygame.Surface((1600, 900))
    bigger_surface.fill((0, 0, 0))

    # Act
    control.resize(bigger_surface.get_size())
    control.draw(bigger_surface)

    # Assert
    assert control.rect.width == round(original_rect.width * 1.25)
    assert control.rect.centerx == 800
    assert bigger_surface.get_at(control.rect.center)[:3] != (0, 0, 0)


@pytest.mark.parametrize(
    ("factory", "message"),
    [
        (lambda size: Button("", (0, 0, 0, 40), size), "dimensions"),
        (lambda size: Slider((0, 0, 100, 40), size, value=1.1), "between 0 and 1"),
        (lambda size: Slider((0, 0, 100, 40), size, step=0), "step"),
        (lambda size: OptionSelector((), (0, 0, 100, 40), size), "at least one"),
        (lambda size: OptionSelector(("A",), (0, 0, 100, 40), size, index=1), "out of range"),
    ],
)
def test_invalid_widget_configuration_is_rejected(
    surface: pygame.Surface,
    factory: Callable[[tuple[int, int]], Button | Slider | OptionSelector | Checkbox],
    message: str,
) -> None:
    # Arrange
    size = surface.get_size()

    # Act
    with pytest.raises(ValueError) as error:
        factory(size)

    # Assert
    assert message in str(error.value)


def test_checkbox_mouse_click_changes_state_on_release(surface: pygame.Surface) -> None:
    # Arrange
    checkbox = Checkbox("Pełny ekran", (400, 300, 480, 60), surface.get_size())

    # Act
    on_press = checkbox.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (500, 330)))
    was_pressed = checkbox.pressed
    on_release = checkbox.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (500, 330)))

    # Assert
    assert on_press is False
    assert was_pressed is True
    assert on_release is True
    assert checkbox.checked is True
    assert checkbox.pressed is False


def test_checkbox_ignores_mouse_release_outside(surface: pygame.Surface) -> None:
    # Arrange
    checkbox = Checkbox("Pełny ekran", (400, 300, 480, 60), surface.get_size())

    # Act
    checkbox.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (500, 330)))
    changed = checkbox.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (50, 50)))

    # Assert
    assert changed is False
    assert checkbox.checked is False
    assert checkbox.pressed is False


def test_checkbox_keyboard_focus_and_key_repeat(surface: pygame.Surface) -> None:
    # Arrange
    checkbox = Checkbox("Pełny ekran", (400, 300, 480, 60), surface.get_size())
    space = key_event(pygame.KEYDOWN, pygame.K_SPACE)

    # Act
    without_focus = checkbox.handle_event(space)
    checkbox.focused = True
    first_press = checkbox.handle_event(space)
    repeated_press = checkbox.handle_event(space)
    checkbox.handle_event(key_event(pygame.KEYUP, pygame.K_SPACE))
    second_press = checkbox.handle_event(space)

    # Assert
    assert without_focus is False
    assert first_press is True
    assert repeated_press is False
    assert second_press is True
    assert checkbox.checked is False


def test_checkbox_does_not_toggle_when_disabled(surface: pygame.Surface) -> None:
    # Arrange
    checkbox = Checkbox("Pełny ekran", (400, 300, 480, 60), surface.get_size())
    checkbox.focused = True
    checkbox.set_disabled(True)

    # Act
    by_mouse = checkbox.handle_event(mouse_event(pygame.MOUSEBUTTONDOWN, (500, 330)))
    checkbox.handle_event(mouse_event(pygame.MOUSEBUTTONUP, (500, 330)))
    by_keyboard = checkbox.handle_event(key_event(pygame.KEYDOWN, pygame.K_RETURN))

    # Assert
    assert by_mouse is False
    assert by_keyboard is False
    assert checkbox.checked is False
    assert checkbox.focused is False


def test_checkbox_resize_preserves_value(surface: pygame.Surface) -> None:
    # Arrange
    checkbox = Checkbox("Pełny ekran", (400, 300, 480, 60), surface.get_size(), checked=True)

    # Act
    checkbox.resize((1920, 1080))
    changed = checkbox.set_checked(False)

    # Assert
    assert checkbox.rect.size == (720, 90)
    assert checkbox.checked is False
    assert changed is True
