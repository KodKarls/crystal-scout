import pygame
import pytest

from crystal_scout.pygame_app.assets import Assets


def test_image_returns_cached_original() -> None:
    # Arrange
    pygame.init()

    # Act
    assets = Assets()

    # Assert
    assert assets.image("player_idle_0") is assets.image("player_idle_0")
    assert assets.image("player_idle_0").get_size() == (96, 96)


def test_scaled_caches_surfaces_by_name_and_size() -> None:
    # Arrange
    pygame.init()
    assets = Assets()

    # Act
    scaled = assets.scaled("drone_horizontal_0", (40, 40))

    # Assert
    assert scaled is assets.scaled("drone_horizontal_0", (40, 40))
    assert scaled is not assets.scaled("drone_horizontal_0", (60, 60))
    assert scaled is not assets.scaled("drone_horizontal_1", (40, 40))


def test_crystal_has_transparency() -> None:
    # Arrange
    pygame.init()

    # Act
    image = Assets().image("crystal_0")

    # Assert
    assert image.get_at((0, 0)).a == 0
    assert image.get_at((48, 48)).a > 0


def test_animation_frame_wraps_after_full_cycle() -> None:
    # Arrange / Act / Assert
    assert Assets.animation_frame(0.0, 6, 8.0) == 0
    assert Assets.animation_frame(0.25, 6, 8.0) == 2
    assert Assets.animation_frame(0.75, 6, 8.0) == 0


def test_animation_frame_rejects_non_positive_frame_count() -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="positive"):
        Assets.animation_frame(0.0, 0, 8.0)


def test_scaled_rejects_empty_size() -> None:
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="positive"):
        Assets().scaled("crystal_0", (0, 40))


def test_horizontal_flip_is_cached_for_each_sprite_frame_and_size(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    pygame.init()
    assets = Assets()
    original_flip = pygame.transform.flip
    calls: list[tuple[bool, bool]] = []

    def tracked_flip(image: pygame.Surface, horizontal: bool, vertical: bool) -> pygame.Surface:
        calls.append((horizontal, vertical))
        return original_flip(image, horizontal, vertical)

    monkeypatch.setattr(pygame.transform, "flip", tracked_flip)

    # Act
    first = assets.flipped("player_walk_0", (64, 64))
    repeated = assets.flipped("player_walk_0", (64, 64))
    next_frame = assets.flipped("player_walk_1", (64, 64))
    new_size = assets.flipped("player_walk_0", (96, 96))

    # Assert
    assert first is repeated
    assert first is not next_frame
    assert first is not new_size
    assert calls == [(True, False)] * 3


def test_flipped_sprite_is_exact_horizontal_mirror() -> None:
    # Arrange
    pygame.init()
    assets = Assets()
    source = assets.scaled("player_walk_0", (96, 96))

    # Act
    mirrored = assets.flipped("player_walk_0", (96, 96))

    # Assert
    for point in ((0, 0), (9, 42), (22, 30), (60, 65), (95, 95)):
        x, y = point
        assert mirrored.get_at((x, y)) == source.get_at((95 - x, y))


def test_walk_animation_frames_match_original_pixel_art_format() -> None:
    # Arrange
    pygame.init()
    assets = Assets()
    native = assets.image("player_idle_0")

    # Act
    frames = [assets.image(f"player_walk_{index}") for index in range(6)]
    images = [pygame.image.tobytes(frame, "RGBA") for frame in frames]

    # Assert
    assert all(frame.get_size() == native.get_size() == (96, 96) for frame in frames)
    assert len(set(images)) == 6
    assert all(frame.get_at((0, 0)).a == 0 for frame in frames)
    assert all(frame.get_bounding_rect().width > 0 for frame in frames)
