import pygame

from crystal_scout.settings import (
    HEIGHT,
    HUD_HEIGHT,
    MAX_MOVE_DT,
    PLAYER_COLOR,
    PLAYER_POSITION,
    PLAYER_SIZE,
    PLAYER_SPEED,
    WIDTH,
)


class Player:
    def __init__(self, position: tuple[int, int] = PLAYER_POSITION) -> None:
        self.position = pygame.Vector2(position)
        self.rect = pygame.Rect(position, (PLAYER_SIZE, PLAYER_SIZE))

    def update(self, keys: pygame.key.ScancodeWrapper, dt: float) -> None:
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

        movement = direction * PLAYER_SPEED * min(dt, MAX_MOVE_DT)

        self.position += movement
        self.position.x = max(0, min(WIDTH - PLAYER_SIZE, self.position.x))
        self.position.y = max(HUD_HEIGHT, min(HEIGHT - PLAYER_SIZE, self.position.y))
        self.rect.topleft = (round(self.position.x), round(self.position.y))

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, PLAYER_COLOR, self.rect)
