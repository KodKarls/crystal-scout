from crystal_scout.gameplay.geometry import Rect
from crystal_scout.settings import CRYSTAL_SIZE


class Crystal:
    def __init__(self, position: tuple[int, int]) -> None:
        self.rect = Rect(0, 0, CRYSTAL_SIZE, CRYSTAL_SIZE)
        self.rect.center = position

    def collides_with(self, rect: Rect) -> bool:
        return self.rect.intersects(rect)
