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
    x: float
    y: float
    width: float
    height: float

    @property
    def left(self) -> float:
        return self.x

    @left.setter
    def left(self, value: float) -> None:
        self.x = value

    @property
    def right(self) -> float:
        return self.x + self.width

    @right.setter
    def right(self, value: float) -> None:
        self.x = value - self.width

    @property
    def top(self) -> float:
        return self.y

    @top.setter
    def top(self, value: float) -> None:
        self.y = value

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @bottom.setter
    def bottom(self, value: float) -> None:
        self.y = value - self.height

    @property
    def topleft(self) -> tuple[float, float]:
        return self.x, self.y

    @topleft.setter
    def topleft(self, value: tuple[float, float]) -> None:
        self.x, self.y = value

    @property
    def size(self) -> tuple[float, float]:
        return self.width, self.height

    @property
    def center(self) -> tuple[float, float]:
        return self.x + self.width / 2, self.y + self.height / 2

    @center.setter
    def center(self, value: tuple[float, float]) -> None:
        center_x, center_y = value
        self.x = center_x - self.width / 2
        self.y = center_y - self.height / 2

    def intersects(self, other: "Rect") -> bool:
        return (
            self.left < other.right
            and self.right > other.left
            and self.top < other.bottom
            and self.bottom > other.top
        )


@dataclass(frozen=True)
class Circle:
    center: Vec2
    radius: float

    def __post_init__(self) -> None:
        if self.radius <= 0:
            raise ValueError("Circle radius must be positive")
