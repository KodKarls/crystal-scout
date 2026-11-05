"""Reusable Pygame actions for integration scenarios."""

import pygame

from crystal_scout.pygame_app.app import Game


def press_key(game: Game, key: int) -> None:
    """Deliver one KEYDOWN event through the application's event loop."""

    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def click(game: Game, position: tuple[int, int]) -> None:
    """Deliver a complete left mouse click through the application."""

    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=position))
    game.handle_events()


def enter_game(game: Game) -> None:
    """Skip the splash screen and start a campaign from the main menu."""

    press_key(game, pygame.K_SPACE)
    press_key(game, pygame.K_RETURN)
