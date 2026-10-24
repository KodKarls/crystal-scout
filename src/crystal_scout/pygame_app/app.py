import pygame

from crystal_scout.gameplay.campaign import Campaign
from crystal_scout.gameplay.level import LEVELS, LevelDefinition
from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.audio import MUSIC_TRACKS, AudioManager
from crystal_scout.pygame_app.config import FPS, GAME_TITLE
from crystal_scout.pygame_app.display import DEFAULT_DISPLAY_SETTINGS, DisplaySettings
from crystal_scout.pygame_app.input import read_player_input
from crystal_scout.pygame_app.renderer import Renderer


class Game:
    def __init__(
        self,
        levels: tuple[LevelDefinition, ...] = LEVELS,
        display_settings: DisplaySettings = DEFAULT_DISPLAY_SETTINGS,
    ) -> None:
        pygame.init()

        self.levels = levels
        self.display_settings = display_settings
        display_flags = pygame.FULLSCREEN if display_settings.fullscreen else 0
        self.screen = pygame.display.set_mode(display_settings.window_size, flags=display_flags)
        pygame.display.set_caption(GAME_TITLE)

        self.renderer = Renderer(self.screen)
        self.clock = pygame.time.Clock()
        self.is_running = True

        self.campaign = Campaign(self.levels)
        self.audio = AudioManager()
        self.audio.start_music(MUSIC_TRACKS[self.campaign.level_index])

    @property
    def state(self) -> GameState:
        """Expose the current campaign state without duplicating its ownership."""
        return self.campaign.state

    def start_new_game(self) -> None:
        self.campaign.restart()
        self.audio.start_music(MUSIC_TRACKS[self.campaign.level_index])

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.is_running = False
                elif event.key == pygame.K_r and self.state.status in {
                    GameStatus.WON,
                    GameStatus.LOST,
                }:
                    self.start_new_game()
                elif event.key == pygame.K_RETURN and self.campaign.advance():
                    self.audio.start_music(MUSIC_TRACKS[self.campaign.level_index])

    def update(self, dt: float, player_input: PlayerInput) -> None:
        state = self.state
        score_before = state.score
        energy_before = state.player.energy
        gate_was_open = state.gate_open
        status_before = state.status

        self.campaign.update(dt, player_input)

        if state.score > score_before:
            self.audio.play_sound("crystal")
        if state.player.energy < energy_before:
            self.audio.play_sound("damage")
        if not gate_was_open and state.gate_open:
            self.audio.play_sound("gate_open")

        if status_before is GameStatus.PLAYING:
            end_sound = {
                GameStatus.LEVEL_COMPLETE: "level_complete",
                GameStatus.WON: "victory",
                GameStatus.LOST: "game_over",
            }.get(state.status)
            if end_sound is not None:
                self.audio.stop_music()
                self.audio.play_sound(end_sound)

    def draw(self) -> None:
        self.renderer.render(
            self.state,
            level_name=self.campaign.current_level.name,
            level_number=self.campaign.level_number,
            level_count=self.campaign.level_count,
        )

    def shutdown(self) -> None:
        """Release audio first, and always attempt to release Pygame."""

        try:
            self.audio.shutdown()
        finally:
            pygame.quit()

    def run(self) -> None:
        try:
            while self.is_running:
                dt = self.clock.tick(FPS) / 1000.0

                self.handle_events()

                if not self.is_running:
                    break

                player_input = read_player_input()
                self.update(dt, player_input)

                self.draw()
                pygame.display.flip()
        finally:
            self.shutdown()
