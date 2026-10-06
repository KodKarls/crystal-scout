from crystal_scout.gameplay.config import CRYSTAL_SIZE
from crystal_scout.gameplay.geometry import Rect


class Crystal:
    def __init__(self, position: tuple[float, float]) -> None:
        self.rect = Rect(0.0, 0.0, CRYSTAL_SIZE, CRYSTAL_SIZE)
        self.rect.center = position

    def collides_with(self, rect: Rect) -> bool:
        return self.rect.intersects(rect)
