import logging
import math
from importlib.resources import files
from io import BytesIO

import pygame

LOGGER = logging.getLogger(__name__)

SOUND_NAMES = frozenset(
    {
        "crystal",
        "damage",
        "gate_open",
        "level_complete",
        "victory",
        "game_over",
        "ui_click",
    }
)

# Music belongs to the Pygame adapter, not to the gameplay model.
# Indices correspond to the three chambers of the current campaign.
MUSIC_TRACKS = ("level_01", "level_02", "level_03")
MENU_MUSIC_TRACK = "menu"


class AudioManager:
    """Cache audio resources and tolerate unavailable audio output devices."""

    def __init__(self) -> None:
        base = files("crystal_scout.pygame_app").joinpath("resources", "audio")

        sound_data = {
            name: base.joinpath("sounds", f"{name}.wav").read_bytes() for name in SOUND_NAMES
        }
        self._music_data = {
            name: base.joinpath("music", f"{name}.ogg").read_bytes()
            for name in (*MUSIC_TRACKS, MENU_MUSIC_TRACK)
        }

        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._enabled = False
        self._music_playing = False
        self._music_paused = False
        self._current_track: str | None = None
        self._music_volume = 1.0
        self._sfx_volume = 1.0

        if pygame.mixer.get_init() is None:
            try:
                pygame.mixer.init()
            except pygame.error as error:
                LOGGER.warning("Audio device unavailable; starting silently: %s", error)
                return

        self._enabled = True
        for name, data in sound_data.items():
            self._sounds[name] = pygame.mixer.Sound(file=BytesIO(data))

        self.set_sfx_volume(self._sfx_volume)
        self.set_music_volume(self._music_volume)

    @property
    def enabled(self) -> bool:
        return self._enabled

    @property
    def music_volume(self) -> float:
        return self._music_volume

    @property
    def sfx_volume(self) -> float:
        return self._sfx_volume

    @staticmethod
    def _check_volume(value: float) -> None:
        if not math.isfinite(value) or not 0.0 <= value <= 1.0:
            raise ValueError("Volume must be between 0 and 1")

    def set_music_volume(self, volume: float) -> None:
        self._check_volume(volume)
        self._music_volume = volume
        if self._enabled:
            pygame.mixer.music.set_volume(volume)

    def set_sfx_volume(self, volume: float) -> None:
        self._check_volume(volume)
        self._sfx_volume = volume
        if self._enabled:
            for sound in self._sounds.values():
                sound.set_volume(volume)

    def play_sound(self, name: str) -> None:
        if name not in SOUND_NAMES:
            raise KeyError(f"Unknown sound: {name}")
        if self._enabled:
            self._sounds[name].play()

    def start_music(self, track: str) -> None:
        if track not in self._music_data:
            raise KeyError(f"Unknown music track: {track}")

        if not self._enabled:
            return

        if self._music_playing and self._current_track == track:
            self.resume_music()
            return

        pygame.mixer.music.load(BytesIO(self._music_data[track]), "ogg")
        pygame.mixer.music.set_volume(self._music_volume)
        pygame.mixer.music.play(loops=-1)
        self._current_track = track
        self._music_playing = True
        self._music_paused = False

    def pause_music(self) -> None:
        if self._enabled and self._music_playing and not self._music_paused:
            pygame.mixer.music.pause()
            self._music_paused = True

    def resume_music(self) -> None:
        if self._enabled and self._music_playing and self._music_paused:
            pygame.mixer.music.unpause()
            self._music_paused = False

    def stop_music(self) -> None:
        if self._enabled:
            pygame.mixer.music.stop()
        self._music_playing = False
        self._music_paused = False
        self._current_track = None

    def shutdown(self) -> None:
        if self._enabled:
            try:
                self.stop_music()
                # Effects use separate mixer channels; stop them explicitly.
                pygame.mixer.stop()
                # Release the streamed OGG and its file resources before quitting SDL_mixer.
                pygame.mixer.music.unload()
            finally:
                pygame.mixer.quit()
                self._enabled = False
