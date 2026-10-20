from crystal_scout.gameplay.collision import circle_intersects_rect
from crystal_scout.gameplay.config import CRYSTAL_SIZE
from crystal_scout.gameplay.geometry import Circle, Rect


class Crystal:
    def __init__(self, position: tuple[float, float]) -> None:
        self.rect = Rect(0.0, 0.0, CRYSTAL_SIZE, CRYSTAL_SIZE)
        self.rect.center = position

    def collides_with(self, hitbox: Circle) -> bool:
        return circle_intersects_rect(hitbox, self.rect)
