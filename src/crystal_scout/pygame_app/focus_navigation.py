"""Shared focus movement for screens built from reusable Pygame controls."""

from collections.abc import Sequence

import pygame

from crystal_scout.pygame_app.widgets._base import _Control


class FocusNavigator:
    """Manage focus only."""

    def __init__(self, controls: Sequence[_Control]) -> None:
        if not controls:
            raise ValueError("FocusNavigator requires at least one control")

        self._controls = tuple(controls)
        self.index = 0

    def focus(self, index: int) -> None:
        """Focus one control by its position in the screen's fixed order."""

        if not 0 <= index < len(self._controls):
            raise IndexError("Focus index is out of range")

        self.index = index
        for control_index, control in enumerate(self._controls):
            control.focused = control_index == index

    def reset_interaction(self) -> None:
        """Clear transient control state and focus the first control."""

        for control in self._controls:
            control.reset_interaction()
        self.focus(0)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Update focus; return True only for consumed up/down key presses.

        Mouse presses change focus but must still reach the screen's controls
        so their own press/release and action handling remains unchanged.
        """

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_DOWN, pygame.K_UP):
            direction = 1 if event.key == pygame.K_DOWN else -1
            self.focus((self.index + direction) % len(self._controls))
            return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, control in enumerate(self._controls):
                if control.rect.collidepoint(event.pos):
                    self.focus(index)
                    break

        return False
