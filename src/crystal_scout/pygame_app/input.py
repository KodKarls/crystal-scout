import pygame

from crystal_scout.gameplay.player import PlayerInput


def read_player_input() -> PlayerInput:
    keys = pygame.key.get_pressed()

    move_x = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
    move_y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])

    return PlayerInput(move_x, move_y)
