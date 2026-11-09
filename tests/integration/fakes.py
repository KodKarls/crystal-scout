"""Test doubles shared by integration tests."""

from dataclasses import dataclass, field


@dataclass
class FakeAudio:
    """Record audio calls in the order made by the application."""

    calls: list[str] = field(default_factory=list)
    music_volume: float | None = field(default=None, init=False)
    sfx_volume: float | None = field(default=None, init=False)
    _music_playing: bool = field(default=False, init=False)
    _music_paused: bool = field(default=False, init=False)

    def set_music_volume(self, volume: float) -> None:
        self.music_volume = volume

    def set_sfx_volume(self, volume: float) -> None:
        self.sfx_volume = volume

    def play_sound(self, name: str) -> None:
        self.calls.append(name)

    def start_music(self, track: str) -> None:
        self.calls.append(f"start_music:{track}")
        self._music_playing = True
        self._music_paused = False

    def stop_music(self) -> None:
        self.calls.append("stop_music")
        self._music_playing = False
        self._music_paused = False

    def pause_music(self) -> None:
        self.calls.append("pause_music")
        if self._music_playing:
            self._music_paused = True

    def resume_music(self) -> None:
        self.calls.append("resume_music")
        if self._music_playing:
            self._music_paused = False

    def shutdown(self) -> None:
        self.calls.append("shutdown")
        self._music_playing = False
        self._music_paused = False
