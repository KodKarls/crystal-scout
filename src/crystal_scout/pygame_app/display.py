from dataclasses import dataclass

from crystal_scout.pygame_app.config import DEFAULT_WINDOW_SIZE

RESOLUTION_PRESETS: tuple[tuple[int, int], ...] = (
    DEFAULT_WINDOW_SIZE,
    (1280, 720),
    (1600, 900),
    (1920, 1080),
)


@dataclass(frozen=True)
class DisplaySettings:
    window_size: tuple[int, int] = DEFAULT_WINDOW_SIZE
    fullscreen: bool = False

    def __post_init__(self) -> None:
        width, height = self.window_size

        if width <= 0 or height <= 0:
            raise ValueError("Window dimensions must be positive")


DEFAULT_DISPLAY_SETTINGS = DisplaySettings()
