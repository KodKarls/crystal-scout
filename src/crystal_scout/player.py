from dataclasses import dataclass

import pygame

from crystal_scout.settings import (
    MAX_MOVE_DT,
    PLAYER_COLOR,
    PLAYER_POSITION,
    PLAYER_SIZE,
    PLAYER_SPEED,
)


@dataclass(frozen=True)
class PlayerInput:
    move_x: int = 0
    move_y: int = 0


class Player:
    def __init__(self, position: tuple[int, int] = PLAYER_POSITION) -> None:
        self.position = pygame.Vector2(position)
        self.rect = pygame.Rect(position, (PLAYER_SIZE, PLAYER_SIZE))

    def get_movement(self, player_input: PlayerInput, dt: float) -> pygame.Vector2:
        direction = pygame.Vector2(player_input.move_x, player_input.move_y)

        if direction.length_squared() > 0:
            direction = direction.normalize()

        return direction * PLAYER_SPEED * min(dt, MAX_MOVE_DT)

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, PLAYER_COLOR, self.rect)
