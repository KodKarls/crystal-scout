import pygame

from crystal_scout.settings import (
    MAX_MOVE_DT,
    PLAYER_COLOR,
    PLAYER_POSITION,
    PLAYER_SIZE,
    PLAYER_SPEED,
)


class Player:
    def __init__(self, position: tuple[int, int] = PLAYER_POSITION) -> None:
        self.position = pygame.Vector2(position)
        self.rect = pygame.Rect(position, (PLAYER_SIZE, PLAYER_SIZE))

    def get_movement(self, keys: pygame.key.ScancodeWrapper, dt: float) -> pygame.Vector2:
        direction = pygame.Vector2()

        if keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_s]:
            direction.y += 1

        if direction.length_squared() > 0:
            direction = direction.normalize()

        return direction * PLAYER_SPEED * min(dt, MAX_MOVE_DT)

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, PLAYER_COLOR, self.rect)
