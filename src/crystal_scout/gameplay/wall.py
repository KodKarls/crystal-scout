from crystal_scout.gameplay.geometry import Rect


class Wall:
    def __init__(self, position: tuple[int, int], size: tuple[int, int]) -> None:
        self.rect = Rect(*position, *size)
