from dataclasses import dataclass

DEFAULT_WINDOW_SIZE = (1280, 720)

RESOLUTION_PRESETS: tuple[tuple[int, int], ...] = (
    (960, 540),
    (1024, 576),
    DEFAULT_WINDOW_SIZE,
    (1600, 900),
    (1920, 1080),
    (1920, 1200),
    (2560, 1440),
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


def available_resolutions(current: tuple[int, int]) -> tuple[tuple[int, int], ...]:
    """Keep every preset and any previously saved custom resolution."""

    return tuple(dict.fromkeys((*RESOLUTION_PRESETS, current)))


def fit_window_size(requested: tuple[int, int], desktop: tuple[int, int]) -> tuple[int, int]:
    """Leave room for window decorations and the taskbar without stretching."""

    width, height = requested
    desktop_width, desktop_height = desktop
    max_width = max(1, desktop_width - 32)
    max_height = max(1, desktop_height - 80)
    scale = min(1.0, max_width / width, max_height / height)

    return max(1, int(width * scale)), max(1, int(height * scale))
