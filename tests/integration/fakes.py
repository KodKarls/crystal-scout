"""Test doubles shared by integration tests."""

from dataclasses import dataclass, field


@dataclass
class FakeAudio:
    """Record audio calls in the order made by the application."""

    calls: list[str] = field(default_factory=list)
    music_volume: float | None = field(default=None, init=False)
    sfx_volume: float | None = field(default=None, init=False)

    def set_music_volume(self, volume: float) -> None:
        self.music_volume = volume

    def set_sfx_volume(self, volume: float) -> None:
        self.sfx_volume = volume

    def play_sound(self, name: str) -> None:
        self.calls.append(name)

    def start_music(self, track: str) -> None:
        self.calls.append(f"start_music:{track}")

    def stop_music(self) -> None:
        self.calls.append("stop_music")

    def pause_music(self) -> None:
        self.calls.append("pause_music")

    def resume_music(self) -> None:
        self.calls.append("resume_music")

    def shutdown(self) -> None:
        self.calls.append("shutdown")
