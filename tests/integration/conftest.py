"""Shared fixtures for Pygame integration tests."""

# SDL drivers must be configured before importing pygame.

import os
from collections.abc import Iterator
from pathlib import Path

# Select headless SDL backends before importing Pygame or application modules.
# Explicit assignment avoids inheriting a machine-dependent audio/video driver.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import pytest

import crystal_scout.pygame_app.app as app_module
from crystal_scout.pygame_app.app import Game
from crystal_scout.pygame_app.audio import AudioManager
from tests.fakes import FakeAudio
from tests.integration.helpers import enter_game


@pytest.fixture(autouse=True)
def cleanup_pygame(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    # Never read or overwrite the real user's saved display/audio preferences.
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))

    # The dummy driver reports a small desktop; use a fixed desktop that fits all presets.
    # Tests for small monitors override this value explicitly.
    monkeypatch.setattr(pygame.display, "get_desktop_sizes", lambda: [(3840, 2160)])

    yield

    pygame.quit()


@pytest.fixture
def game(fake_audio: FakeAudio) -> Iterator[Game]:
    # Create the application at the splash screen.
    # Depending on fake_audio ensures that AudioManager is patched
    # before Game is constructed.
    instance = Game()
    pygame.event.clear()

    yield instance

    # Cleanup: some tests explicitly stop the application before fixture teardown.
    if pygame.get_init():
        instance.shutdown()


@pytest.fixture
def gameplay_game(game: Game) -> Game:
    # Arrange: pause scenarios start with an active campaign.
    enter_game(game)

    return game


@pytest.fixture
def surface() -> pygame.Surface:
    # Arrange: share a standard test surface between UI component tests.
    pygame.init()

    return pygame.Surface((1280, 720))


@pytest.fixture
def fake_audio(monkeypatch: pytest.MonkeyPatch) -> FakeAudio:
    # Arrange: replace the audio backend before constructing Game.
    audio = FakeAudio()

    monkeypatch.setattr(app_module, "AudioManager", lambda: audio)

    return audio


@pytest.fixture
def game_with_audio(fake_audio: FakeAudio) -> Iterator[tuple[Game, FakeAudio]]:
    # Arrange: preserve calls made when navigating away from the splash screen.
    instance = Game()
    pygame.event.clear()

    yield instance, fake_audio

    if pygame.get_init():
        instance.shutdown()


@pytest.fixture
def game_audio(game_with_audio: tuple[Game, FakeAudio]) -> tuple[Game, FakeAudio]:
    # Arrange: enter gameplay, then discard startup audio calls.
    instance, audio = game_with_audio

    enter_game(instance)
    audio.calls.clear()

    return instance, audio


@pytest.fixture
def real_audio() -> Iterator[AudioManager]:
    """Exercise real SDL_mixer, always stopping it before pygame.quit()."""

    pygame.init()
    audio = AudioManager()
    try:
        yield audio
    finally:
        audio.shutdown()
