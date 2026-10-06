from crystal_scout.gameplay.geometry import Rect


class Wall:
    def __init__(self, position: tuple[float, float], size: tuple[float, float]) -> None:
        self.rect = Rect(*position, *size)
