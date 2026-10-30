from dataclasses import dataclass, field

import pygame
import pytest

import crystal_scout.pygame_app.app as app_module
from crystal_scout.gameplay.model import GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.screens import ScreenId


@dataclass
class FakeAudio:
    calls: list[str] = field(default_factory=list)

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


def press_key(game: Game, key: int) -> None:
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    game.handle_events()


def enter_game(game: Game) -> None:
    press_key(game, pygame.K_SPACE)
    press_key(game, pygame.K_RETURN)

    assert game.screen_manager.current is ScreenId.GAMEPLAY


@pytest.fixture
def game_audio(monkeypatch: pytest.MonkeyPatch) -> tuple[Game, FakeAudio]:
    fake = FakeAudio()
    monkeypatch.setattr(app_module, "AudioManager", lambda: fake)

    game = Game()
    pygame.event.clear()
    enter_game(game)
    fake.calls.clear()

    return game, fake


def test_crystal_sound_fires_only_when_score_increases(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio

    def collect(_dt: float, _input: PlayerInput) -> None:
        game.state.score += 20

    monkeypatch.setattr(game.campaign, "update", collect)

    # Act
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

    monkeypatch.setattr(game.campaign, "update", take_hit)

    # Act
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

    monkeypatch.setattr(game.campaign, "update", open_gate)

    # Act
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

    monkeypatch.setattr(game.campaign, "update", finish)

    # Act
    game.update(0.02, PlayerInput())
    game.update(0.02, PlayerInput())

    # Assert
    assert audio.calls == ["stop_music", sound]


def test_restart_and_level_advance_resume_music(game_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_audio
    game.state.status = GameStatus.LEVEL_COMPLETE

    # Act
    press_key(game, pygame.K_RETURN)
    calls_after_advance = audio.calls.copy()
    game.state.status = GameStatus.LOST
    press_key(game, pygame.K_r)

    # Assert
    assert calls_after_advance == ["start_music:level_02"]
    assert audio.calls == ["start_music:level_02", "start_music:level_01"]
    assert game.campaign.level_index == 0


def test_game_shuts_down_audio_even_when_update_fails(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio

    def fail(_dt: float, _input: PlayerInput) -> None:
        raise RuntimeError("broken frame")

    monkeypatch.setattr(game, "update", fail)

    # Act
    with pytest.raises(RuntimeError, match="broken frame"):
        game.run()

    # Assert
    assert audio.calls == ["shutdown"]
    assert pygame.get_init() is False


def test_menu_music_starts_on_entry_before_level_music(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    fake = FakeAudio()
    monkeypatch.setattr(app_module, "AudioManager", lambda: fake)

    # Act
    game = Game()
    calls_on_splash = fake.calls.copy()
    pygame.event.clear()
    press_key(game, pygame.K_SPACE)
    calls_in_menu = fake.calls.copy()
    press_key(game, pygame.K_RETURN)

    # Assert
    assert calls_on_splash == []
    assert calls_in_menu == ["start_music:menu"]
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert fake.calls == ["start_music:menu", "ui_click", "start_music:level_01"]


@pytest.mark.parametrize("key", [pygame.K_ESCAPE, pygame.K_p])
def test_pause_and_resume_reuse_music_without_restarting_track(
    game_audio: tuple[Game, FakeAudio], key: int
) -> None:
    # Arrange
    game, audio = game_audio

    # Act
    press_key(game, key)
    calls_while_paused = audio.calls.copy()
    press_key(game, key)

    # Assert
    assert calls_while_paused == ["pause_music"]
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert audio.calls == ["pause_music", "ui_click", "resume_music"]


def test_leaving_gameplay_switches_to_menu_music(game_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_audio

    # Act
    press_key(game, pygame.K_ESCAPE)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)
    calls_in_menu = audio.calls.copy()
    press_key(game, pygame.K_RETURN)

    # Assert
    assert calls_in_menu == ["pause_music", "ui_click", "start_music:menu"]
    assert game.screen_manager.current is ScreenId.GAMEPLAY
    assert audio.calls == [
        "pause_music",
        "ui_click",
        "start_music:menu",
        "ui_click",
        "start_music:level_01",
    ]


def test_menu_updates_do_not_play_gameplay_sounds(
    game_audio: tuple[Game, FakeAudio], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    game, audio = game_audio
    press_key(game, pygame.K_ESCAPE)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_DOWN)
    press_key(game, pygame.K_RETURN)
    audio.calls.clear()

    def change_score(_dt: float, _input: PlayerInput) -> None:
        game.state.score += 10

    monkeypatch.setattr(game.campaign, "update", change_score)

    # Act
    game.update(1.0, PlayerInput())

    # Assert
    assert game.state.score == 0
    assert audio.calls == []


def test_third_chamber_uses_third_track(game_audio: tuple[Game, FakeAudio]) -> None:
    # Arrange
    game, audio = game_audio

    # Act
    for _ in range(2):
        game.state.status = GameStatus.LEVEL_COMPLETE
        press_key(game, pygame.K_RETURN)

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

    # Act
    with pytest.raises(RuntimeError, match="audio cleanup failed"):
        game.shutdown()

    # Assert
    assert audio.calls == ["shutdown"]
    assert pygame.get_init() is False
