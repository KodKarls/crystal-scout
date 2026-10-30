from dataclasses import dataclass

DEFAULT_WINDOW_SIZE = (1280, 720)

RESOLUTION_PRESETS: tuple[tuple[int, int], ...] = (
    DEFAULT_WINDOW_SIZE,
    (1600, 900),
    (1920, 1080),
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


def available_resolutions(
    desktop_sizes: tuple[tuple[int, int], ...],
    current: tuple[int, int],
) -> tuple[tuple[int, int], ...]:
    """Offer presets fitting the current monitor, plus the active size."""

    if not desktop_sizes:
        allowed = RESOLUTION_PRESETS
    else:
        max_width = max(size[0] for size in desktop_sizes)
        max_height = max(size[1] for size in desktop_sizes)
        allowed = tuple(
            size for size in RESOLUTION_PRESETS if size[0] <= max_width and size[1] <= max_height
        )

    return tuple(dict.fromkeys((*allowed, current)))
