"""Translate gameplay state changes into audio reactions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from crystal_scout.gameplay.model import GameState, GameStatus


class AudioEffects(Protocol):
    """Only the audio operations needed by gameplay reactions."""

    def play_sound(self, name: str) -> None: ...

    def stop_music(self) -> None: ...


_TERMINAL_SOUNDS = {
    GameStatus.LEVEL_COMPLETE: "level_complete",
    GameStatus.WON: "victory",
    GameStatus.LOST: "game_over",
}


@dataclass(frozen=True)
class GameplayAudioSnapshot:
    """Values required to detect sound-worthy changes during one update."""

    score: int
    energy: int
    gate_open: bool
    status: GameStatus

    @classmethod
    def from_state(cls, state: GameState) -> GameplayAudioSnapshot:
        return cls(
            score=state.score,
            energy=state.player.energy,
            gate_open=state.gate_open,
            status=state.status,
        )


class GameplayAudioReactions:
    """Handle audio effects without owning or mutating gameplay state."""

    def __init__(self, audio: AudioEffects) -> None:
        self._audio = audio

    def react(self, before: GameplayAudioSnapshot, after: GameplayAudioSnapshot) -> None:
        if after.score > before.score:
            self._audio.play_sound("crystal")
        if after.energy < before.energy:
            self._audio.play_sound("damage")
        if not before.gate_open and after.gate_open:
            self._audio.play_sound("gate_open")

        if before.status is GameStatus.PLAYING:
            end_sound = _TERMINAL_SOUNDS.get(after.status)
            if end_sound is not None:
                self._audio.stop_music()
                self._audio.play_sound(end_sound)
