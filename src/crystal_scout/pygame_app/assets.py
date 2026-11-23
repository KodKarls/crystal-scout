from importlib.resources import files
from io import BytesIO

import pygame


class Assets:
    """Own source images and all display-size variants; never touch gameplay state."""

    def __init__(self) -> None:
        self._originals: dict[str, pygame.Surface] = {}
        self._scaled: dict[tuple[str, int, int], pygame.Surface] = {}
        self._flipped: dict[tuple[str, int, int], pygame.Surface] = {}

    def image(self, name: str) -> pygame.Surface:
        """Return a cached RGBA sprite in its native resolution."""

        if name not in self._originals:
            resource = files("crystal_scout.pygame_app").joinpath(
                "resources", "images", f"{name}.png"
            )
            with resource.open("rb") as file:
                surface = pygame.image.load(BytesIO(file.read()), f"{name}.png")

            if pygame.display.get_surface() is not None:
                surface = surface.convert_alpha()
            self._originals[name] = surface

        return self._originals[name]

    def scaled(self, name: str, size: tuple[int, int]) -> pygame.Surface:
        """Return a cached nearest-neighbor variant, maintaining pixel-art edges."""

        width, height = size
        if width <= 0 or height <= 0:
            raise ValueError("Sprite dimensions must be positive")

        key = (name, width, height)
        if key not in self._scaled:
            self._scaled[key] = pygame.transform.scale(self.image(name), size)

        return self._scaled[key]

    def flipped(self, name: str, size: tuple[int, int]) -> pygame.Surface:
        """Cache horizontal mirrors of already-scaled sprites (including walk frames)."""

        width, height = size
        if width <= 0 or height <= 0:
            raise ValueError("Sprite dimensions must be positive")

        key = (name, width, height)
        if key not in self._flipped:
            self._flipped[key] = pygame.transform.flip(self.scaled(name, size), True, False)

        return self._flipped[key]

    def blit(self, screen: pygame.Surface, name: str, rect: pygame.Rect) -> None:
        if rect.width <= 0 or rect.height <= 0:
            return

        screen.blit(self.scaled(name, rect.size), rect.topleft)

    @staticmethod
    def animation_frame(time_seconds: float, frame_count: int, fps: float) -> int:
        """Choose a looping frame using presentation time, not simulation state."""

        if frame_count <= 0 or fps <= 0:
            raise ValueError("Animation parameters must be positive")

        return int(max(0.0, time_seconds) * fps) % frame_count
