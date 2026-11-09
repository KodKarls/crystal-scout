from importlib.resources import files
from pathlib import Path

import pygame
import pytest

import crystal_scout.pygame_app.audio as audio_module
from crystal_scout.pygame_app.audio import (
    MENU_MUSIC_TRACK,
    MUSIC_TRACKS,
    SOUND_NAMES,
    AudioManager,
)


def test_audio_assets_are_present_in_package() -> None:
    # Arrange
    resources = files("crystal_scout.pygame_app").joinpath("resources", "audio")

    # Act / Assert
    for track in (*MUSIC_TRACKS, MENU_MUSIC_TRACK):
        assert resources.joinpath("music", f"{track}.ogg").read_bytes().startswith(b"OggS")
    for name in SOUND_NAMES:
        assert resources.joinpath("sounds", f"{name}.wav").read_bytes().startswith(b"RIFF")


def test_sound_effects_are_loaded_once_and_reused(real_audio: AudioManager) -> None:
    # Arrange
    audio = real_audio
    cached = audio._sounds["crystal"]

    # Act
    audio.play_sound("crystal")
    audio.play_sound("crystal")

    # Assert
    assert audio.enabled is True
    assert cached is audio._sounds["crystal"]
    assert len(audio._sounds) == len(SOUND_NAMES)
    assert all(effect.get_length() > 0 for effect in audio._sounds.values())


def test_music_can_start_pause_resume_and_stop(real_audio: AudioManager) -> None:
    # Arrange
    audio = real_audio

    # Act / Assert
    audio.start_music("level_01")
    assert audio._music_playing is True
    audio.pause_music()
    assert audio._music_paused is True
    audio.resume_music()
    assert audio._music_paused is False
    audio.stop_music()
    assert audio._music_playing is False
    audio.resume_music()  # A stopped track must not resume.
    assert audio._music_playing is False


def test_audio_shutdown_cleans_up_mixer(real_audio: AudioManager) -> None:
    # Arrange
    audio = real_audio
    audio.start_music("level_01")

    # Act
    audio.shutdown()
    audio.shutdown()

    # Assert
    assert audio.enabled is False
    assert pygame.mixer.get_init() is None


def test_missing_audio_device_runs_silently(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    pygame.init()
    pygame.mixer.quit()

    def fail_init() -> None:
        raise pygame.error("No audio device")

    monkeypatch.setattr(pygame.mixer, "init", fail_init)

    # Act
    audio = AudioManager()
    audio.play_sound("crystal")
    audio.start_music("level_01")
    audio.pause_music()
    audio.resume_music()
    audio.stop_music()
    audio.shutdown()

    # Assert
    assert audio.enabled is False


def test_unknown_sound_raises_even_when_silent(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    pygame.init()
    pygame.mixer.quit()

    def fail_init() -> None:
        raise pygame.error("No audio device")

    monkeypatch.setattr(pygame.mixer, "init", fail_init)
    audio = AudioManager()

    # Act / Assert
    with pytest.raises(KeyError, match="Unknown sound"):
        audio.play_sound("typo")


def test_missing_resource_is_not_hidden_by_silent_mode(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Arrange
    monkeypatch.setattr(audio_module, "files", lambda _package: tmp_path)

    # Act / Assert
    with pytest.raises(FileNotFoundError):
        AudioManager()


def test_music_changes_track_and_reuses_current_track(real_audio: AudioManager) -> None:
    # Arrange
    audio = real_audio

    # Act / Assert
    audio.start_music("level_01")
    assert audio._current_track == "level_01"
    audio.start_music("level_02")
    assert audio._current_track == "level_02"
    audio.start_music("level_03")
    assert audio._current_track == "level_03"
    audio.pause_music()
    audio.start_music("level_03")  # Same track resumes instead of restarting.
    assert audio._music_paused is False
    assert audio._current_track == "level_03"


def test_unknown_music_track_raises_in_silent_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    pygame.init()
    pygame.mixer.quit()

    def fail_init() -> None:
        raise pygame.error("No audio device")

    monkeypatch.setattr(pygame.mixer, "init", fail_init)
    audio = AudioManager()

    # Act / Assert
    with pytest.raises(KeyError, match="Unknown music track"):
        audio.start_music("missing_track")


def test_menu_uses_dedicated_music_file(real_audio: AudioManager) -> None:
    # Arrange
    audio = real_audio
    resources = files("crystal_scout.pygame_app").joinpath("resources", "audio", "music")
    expected_data = resources.joinpath("menu.ogg").read_bytes()

    # Act
    audio.start_music(MENU_MUSIC_TRACK)

    # Assert
    assert audio._current_track == MENU_MUSIC_TRACK
    assert audio._music_playing is True
    assert audio._music_data[MENU_MUSIC_TRACK] == expected_data


def test_menu_music_differs_from_all_level_tracks() -> None:
    # Arrange
    resources = files("crystal_scout.pygame_app").joinpath("resources", "audio", "music")

    # Act
    menu_music = resources.joinpath("menu.ogg").read_bytes()
    level_music = [resources.joinpath(f"{name}.ogg").read_bytes() for name in MUSIC_TRACKS]

    # Assert
    assert MENU_MUSIC_TRACK not in MUSIC_TRACKS
    assert all(menu_music != track for track in level_music)
