import math

import pygame
import pytest

from crystal_scout.pygame_app.audio import AudioManager


def test_audio_volumes_survive_track_changes(real_audio: AudioManager) -> None:
    # Arrange
    audio = real_audio
    # SDL_mixer quantizes volume readback to 1/128 increments.
    mixer_step = 1 / 128

    # Act
    audio.set_music_volume(0.35)
    audio.set_sfx_volume(0.7)
    audio.start_music("menu")
    audio.start_music("level_01")
    audio.pause_music()
    audio.resume_music()
    music_volume = pygame.mixer.music.get_volume()
    sound_volumes = [sound.get_volume() for sound in audio._sounds.values()]

    # Assert
    assert audio.music_volume == pytest.approx(0.35)
    assert music_volume == pytest.approx(0.35, abs=mixer_step)
    assert audio.sfx_volume == pytest.approx(0.7)
    assert all(volume == pytest.approx(0.7, abs=mixer_step) for volume in sound_volumes)


@pytest.mark.parametrize("value", [-0.1, 1.1, math.nan, math.inf])
def test_invalid_audio_volumes_are_rejected(value: float, real_audio: AudioManager) -> None:
    # Arrange
    audio = real_audio

    # Act
    with pytest.raises(ValueError) as music_error:
        audio.set_music_volume(value)
    with pytest.raises(ValueError) as sfx_error:
        audio.set_sfx_volume(value)

    # Assert
    assert "Volume" in str(music_error.value)
    assert "Volume" in str(sfx_error.value)


def test_audio_volume_settings_work_without_audio_device(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    pygame.init()
    pygame.mixer.quit()

    def fail_init() -> None:
        raise pygame.error("No audio device")

    monkeypatch.setattr(pygame.mixer, "init", fail_init)
    audio = AudioManager()

    # Act
    audio.set_music_volume(0.2)
    audio.set_sfx_volume(0.4)

    # Assert
    assert not audio.enabled
    assert audio.music_volume == 0.2
    assert audio.sfx_volume == 0.4
