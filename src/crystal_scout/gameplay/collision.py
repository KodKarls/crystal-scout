from math import inf, nextafter, sqrt

from crystal_scout.gameplay.geometry import Circle, Rect, Vec2


def circles_intersect(first: Circle, second: Circle) -> bool:
    dx = first.center.x - second.center.x
    dy = first.center.y - second.center.y
    total_radius = first.radius + second.radius

    return dx * dx + dy * dy < total_radius * total_radius


def circle_intersects_rect(circle: Circle, rect: Rect) -> bool:
    closest_x = max(rect.left, min(rect.right, circle.center.x))
    closest_y = max(rect.top, min(rect.bottom, circle.center.y))
    dx = circle.center.x - closest_x
    dy = circle.center.y - closest_y

    return dx * dx + dy * dy < circle.radius * circle.radius


class CollisionSystem:
    def move(
        self,
        hitbox: Circle,
        movement: Vec2,
        obstacles: list[Rect],
        bounds: Rect,
    ) -> Vec2:
        """Return a collision-free circle center, resolving X before Y."""
        center_x = self._move_x(hitbox, movement.x, obstacles, bounds)
        center_y = self._move_y(
            Circle(Vec2(center_x, hitbox.center.y), hitbox.radius),
            movement.y,
            obstacles,
            bounds,
        )

        return Vec2(center_x, center_y)

    def _move_x(
        self, hitbox: Circle, movement_x: float, obstacles: list[Rect], bounds: Rect
    ) -> float:
        start = hitbox.center.x
        target = max(
            bounds.left + hitbox.radius,
            min(bounds.right - hitbox.radius, start + movement_x),
        )

        for obstacle in obstacles:
            vertical_distance = max(
                obstacle.top - hitbox.center.y, hitbox.center.y - obstacle.bottom, 0.0
            )
            if vertical_distance >= hitbox.radius:
                continue

            # True circle/corner geometry, not a rectangularly expanded wall.
            reach = sqrt(hitbox.radius**2 - vertical_distance**2)
            left_limit = obstacle.left - reach
            right_limit = obstacle.right + reach

            if movement_x > 0 and start <= left_limit < target:
                target = nextafter(left_limit, -inf)
            elif movement_x < 0 and target < right_limit <= start:
                target = nextafter(right_limit, inf)

        return target

    def _move_y(
        self, hitbox: Circle, movement_y: float, obstacles: list[Rect], bounds: Rect
    ) -> float:
        start = hitbox.center.y
        target = max(
            bounds.top + hitbox.radius,
            min(bounds.bottom - hitbox.radius, start + movement_y),
        )

        for obstacle in obstacles:
            horizontal_distance = max(
                obstacle.left - hitbox.center.x, hitbox.center.x - obstacle.right, 0.0
            )
            if horizontal_distance >= hitbox.radius:
                continue

            reach = sqrt(hitbox.radius**2 - horizontal_distance**2)
            top_limit = obstacle.top - reach
            bottom_limit = obstacle.bottom + reach

            if movement_y > 0 and start <= top_limit < target:
                target = nextafter(top_limit, -inf)
            elif movement_y < 0 and target < bottom_limit <= start:
                target = nextafter(bottom_limit, inf)

        return target
