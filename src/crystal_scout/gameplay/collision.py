from crystal_scout.gameplay.geometry import Rect, Vec2


class CollisionSystem:
    def move(
        self, position: Vec2, rect: Rect, movement: Vec2, obstacles: list[Rect], bounds: Rect
    ) -> None:
        self._move_x(position, rect, movement.x, obstacles, bounds)
        self._move_y(position, rect, movement.y, obstacles, bounds)

    def _move_x(
        self,
        position: Vec2,
        rect: Rect,
        movement_x: float,
        obstacles: list[Rect],
        bounds: Rect,
    ) -> None:
        # Ruch poziomy
        position.x += movement_x

        position.x = max(bounds.left, min(bounds.right - rect.width, position.x))

        rect.x = round(position.x)

        for obstacle in obstacles:
            if not rect.intersects(obstacle):
                continue

            if movement_x > 0:
                rect.right = obstacle.left
            elif movement_x < 0:
                rect.left = obstacle.right

            position.x = float(rect.x)

    def _move_y(
        self,
        position: Vec2,
        rect: Rect,
        movement_y: float,
        obstacles: list[Rect],
        bounds: Rect,
    ) -> None:
        # Ruch pionowy.
        position.y += movement_y

        position.y = max(bounds.top, min(bounds.bottom - rect.height, position.y))

        rect.y = round(position.y)

        for obstacle in obstacles:
            if not rect.intersects(obstacle):
                continue

            if movement_y > 0:
                rect.bottom = obstacle.top
            elif movement_y < 0:
                rect.top = obstacle.bottom

            position.y = float(rect.y)
