import pytest

from crystal_scout.pygame_app.music_policy import MUSIC_TRACKS, music_track_for_level


@pytest.mark.parametrize(
    ("level_index", "expected_track"),
    [
        (0, "level_01"),
        (1, "level_02"),
        (2, "level_03"),
        (3, "level_01"),
        (4, "level_02"),
        (5, "level_03"),
        (9, "level_01"),
    ],
)
def test_level_music_cycles_independently_of_level_count(
    level_index: int, expected_track: str
) -> None:
    # Arrange
    index = level_index

    # Act
    track = music_track_for_level(index)

    # Assert
    assert track == expected_track
    assert track in MUSIC_TRACKS


def test_level_music_rejects_negative_index() -> None:
    # Arrange
    invalid_index = -1

    # Act
    with pytest.raises(ValueError) as error:
        music_track_for_level(invalid_index)

    # Assert
    assert str(error.value) == "Level index must be non-negative"
