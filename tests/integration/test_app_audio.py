from dataclasses import dataclass, field

import pygame
import pytest

import crystal_scout.pygame_app.app as app_module
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game


@dataclass
class FakeAudio:
    calls: list[str] = field(default_factory=list)

    def play_sound(self, name: str) -> None:
        self.calls.append(name)

    def start_music(self, track: str) -> None:
        self.calls.append(f"start_music:{track}")

    def stop_music(self) -> None:
        self.calls.append("stop_music")

    def shutdown(self) -> None:
        self.calls.append("shutdown")


@pytest.fixture
def game_audio(monkeypatch: pytest.MonkeyPatch) -> tuple[Game, FakeAudio]:
    fake = FakeAudio()
    monkeypatch.setattr(app_module, "AudioManager", lambda: fake)
    game = Game()

    pygame.event.clear()
    fake.calls.clear()  # Ignore initial music start; focus on the tested action.

    return game, fake


def test_crystal_sound_fires_only_when_score_increases(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio

    def collect(_dt: float, _input: PlayerInput) -> None:
        game.state.score += 20

    # Act
    monkeypatch.setattr(game.campaign, "update", collect)
    game.update(0.02, PlayerInput())
    monkeypatch.setattr(game.campaign, "update", lambda _dt, _input: None)
    game.update(0.02, PlayerInput())

    # Assert
    assert audio.calls == ["crystal"]


def test_damage_sound_requires_actual_energy_loss(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio

    def take_hit(_dt: float, _input: PlayerInput) -> None:
        game.state.player.energy -= 1

    # Act
    monkeypatch.setattr(game.campaign, "update", take_hit)
    game.update(0.02, PlayerInput())
    monkeypatch.setattr(game.campaign, "update", lambda _dt, _input: None)
    game.update(0.02, PlayerInput())

    # Assert
    assert audio.calls == ["damage"]


def test_opening_gate_fires_once(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio

    def open_gate(_dt: float, _input: PlayerInput) -> None:
        game.state.crystals.clear()

    # Act
    monkeypatch.setattr(game.campaign, "update", open_gate)
    game.update(0.02, PlayerInput())
    game.update(0.02, PlayerInput())

    # Assert
    assert audio.calls == ["gate_open"]


@pytest.mark.parametrize(
    ("status", "sound"),
    [
        (GameStatus.LEVEL_COMPLETE, "level_complete"),
        (GameStatus.WON, "victory"),
        (GameStatus.LOST, "game_over"),
    ],
)
def test_terminal_status_plays_once_and_stops_music(
    game_audio: tuple[Game, FakeAudio],
    monkeypatch: pytest.MonkeyPatch,
    status: GameStatus,
    sound: str,
) -> None:
    # Arrange
    game, audio = game_audio

    def finish(_dt: float, _input: PlayerInput) -> None:
        game.state.status = status

    # Act
    monkeypatch.setattr(game.campaign, "update", finish)
    game.update(0.02, PlayerInput())
    game.update(0.02, PlayerInput())

    # Assert
    assert audio.calls == ["stop_music", sound]


def test_restart_and_level_advance_resume_music(game_audio: tuple[Game, FakeAudio]) -> None:
    game, audio = game_audio
    game.state.status = GameStatus.LEVEL_COMPLETE
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    game.handle_events()

    assert audio.calls == ["start_music:level_02"]
    assert game.campaign.level_index == 1

    game.state.status = GameStatus.LOST
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
    game.handle_events()

    assert audio.calls == ["start_music:level_02", "start_music:level_01"]
    assert game.campaign.level_index == 0


def test_game_shuts_down_audio_even_when_update_fails(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio

    def fail(_dt: float, _input: PlayerInput) -> None:
        raise RuntimeError("broken frame")

    # Act
    monkeypatch.setattr(game, "update", fail)

    with pytest.raises(RuntimeError, match="broken frame"):
        game.run()

    # Assert
    assert audio.calls == ["shutdown"]
    assert pygame.get_init() is False


def test_initial_chamber_uses_first_track(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    fake = FakeAudio()
    monkeypatch.setattr(app_module, "AudioManager", lambda: fake)

    # Act
    Game()

    # Assert
    assert fake.calls == ["start_music:level_01"]


def test_third_chamber_uses_third_track(game_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange / Act
    game, audio = game_audio
    for _ in range(2):
        game.state.status = GameStatus.LEVEL_COMPLETE
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        game.handle_events()

    # Assert
    assert game.campaign.level_index == 2
    assert audio.calls == ["start_music:level_02", "start_music:level_03"]


def test_shutdown_quits_pygame_even_when_audio_cleanup_fails(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio

    def fail_shutdown() -> None:
        audio.calls.append("shutdown")
        assert pygame.get_init() is True
        raise RuntimeError("audio cleanup failed")

    monkeypatch.setattr(audio, "shutdown", fail_shutdown)

    # Act / Assert: do not silence the error, but always try pygame.quit().
    with pytest.raises(RuntimeError, match="audio cleanup failed"):
        game.shutdown()

    assert audio.calls == ["shutdown"]
    assert pygame.get_init() is False
