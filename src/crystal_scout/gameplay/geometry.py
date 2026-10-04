from dataclasses import dataclass
from math import sqrt


@dataclass
class Vec2:
    x: float = 0.0
    y: float = 0.0

    def length_squared(self) -> float:
        return self.x * self.x + self.y * self.y

    def length(self) -> float:
        return sqrt(self.length_squared())

    def normalized(self) -> "Vec2":
        length = self.length()

        if length == 0:
            return Vec2()

        return Vec2(self.x / length, self.y / length)

    def __mul__(self, scalar: float) -> "Vec2":
        return Vec2(self.x * scalar, self.y * scalar)


@dataclass
class Rect:
    x: int
    y: int
    width: int
    height: int

    @property
    def left(self) -> int:
        return self.x

    @left.setter
    def left(self, value: int) -> None:
        self.x = value

    @property
    def right(self) -> int:
        return self.x + self.width

    @right.setter
    def right(self, value: int) -> None:
        self.x = value - self.width

    @property
    def top(self) -> int:
        return self.y

    @top.setter
    def top(self, value: int) -> None:
        self.y = value

    @property
    def bottom(self) -> int:
        return self.y + self.height

    @bottom.setter
    def bottom(self, value: int) -> None:
        self.y = value - self.height

    @property
    def topleft(self) -> tuple[int, int]:
        return self.x, self.y

    @topleft.setter
    def topleft(self, value: tuple[int, int]) -> None:
        self.x, self.y = value

    @property
    def size(self) -> tuple[int, int]:
        return self.width, self.height

    @property
    def center(self) -> tuple[int, int]:
        return self.x + self.width // 2, self.y + self.height // 2

    @center.setter
    def center(self, value: tuple[int, int]) -> None:
        center_x, center_y = value
        self.x = center_x - self.width // 2
        self.y = center_y - self.height // 2

    def intersects(self, other: "Rect") -> bool:
        return (
            self.left < other.right
            and self.right > other.left
            and self.top < other.bottom
            and self.bottom > other.top
        )
