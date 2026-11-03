import logging

import pygame

LOGGER = logging.getLogger(__name__)

CURSOR_SIZE = (32, 32)
CURSOR_HOTSPOT = (2, 2)


def create_crystal_cursor_surface() -> pygame.Surface:
    surface = pygame.Surface(CURSOR_SIZE, pygame.SRCALPHA)

    # Dark outline keeps the cursor readable on both light and dark panels.
    pygame.draw.polygon(
        surface,
        (9, 29, 48),
        [(2, 2), (3, 26), (9, 20), (16, 30), (21, 27), (14, 17), (27, 14)],
    )
    pygame.draw.polygon(
        surface,
        (44, 189, 205),
        [(4, 5), (5, 22), (10, 17), (17, 27), (18, 26), (11, 15), (23, 13)],
    )
    pygame.draw.polygon(surface, (137, 244, 241), [(4, 5), (11, 15), (23, 13)])
    pygame.draw.line(surface, (228, 255, 252), (5, 7), (11, 15), 1)
    pygame.draw.line(surface, (10, 88, 115), (11, 15), (17, 26), 1)
    pygame.draw.circle(surface, (245, 255, 255), (4, 5), 2)

    return surface


class MouseCursor:
    def __init__(self) -> None:
        self._cursor = pygame.cursors.Cursor(CURSOR_HOTSPOT, create_crystal_cursor_surface())
        self._visible: bool | None = None
        self.refresh()

    def refresh(self) -> None:
        """Reinstall the cursor after a display mode change."""

        try:
            pygame.mouse.set_cursor(self._cursor)
        except pygame.error:
            # Some SDL backends do not support color cursors. Try a diamond.
            try:
                pygame.mouse.set_cursor(pygame.cursors.Cursor(*pygame.cursors.diamond))
            except pygame.error:
                LOGGER.warning("This display backend does not support custom mouse cursors")

        # Display mode changes can also reset mouse visibility.
        self._visible = None

    def set_visible(self, visible: bool) -> None:
        if visible == self._visible:
            return

        try:
            pygame.mouse.set_visible(visible)
        except pygame.error as error:
            LOGGER.warning("Cannot change mouse cursor visibility: %s", error)
        else:
            self._visible = visible

    def restore(self) -> None:
        """Do not leave the cursor hidden when the game shuts down."""

        self.set_visible(True)
