"""Music selection rules for campaigns of any length, independent of Pygame."""

MUSIC_TRACKS = ("level_01", "level_02", "level_03")
MENU_MUSIC_TRACK = "menu"


def music_track_for_level(level_index: int) -> str:
    """Cycle available level tracks by zero-based level index.

    Longer campaigns reuse tracks from the start; shorter ones use only the
    first tracks. The menu track never belongs to the level rotation.
    """

    if level_index < 0:
        raise ValueError("Level index must be non-negative")

    return MUSIC_TRACKS[level_index % len(MUSIC_TRACKS)]
