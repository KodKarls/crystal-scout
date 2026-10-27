import pygame

from crystal_scout.gameplay.campaign import Campaign
from crystal_scout.gameplay.level import LEVELS, LevelDefinition
from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.audio import MENU_MUSIC_TRACK, MUSIC_TRACKS, AudioManager
from crystal_scout.pygame_app.config import FPS, GAME_TITLE
from crystal_scout.pygame_app.display import DEFAULT_DISPLAY_SETTINGS, DisplaySettings
from crystal_scout.pygame_app.input import read_player_input
from crystal_scout.pygame_app.instructions import InstructionsScreen
from crystal_scout.pygame_app.menu import MainMenuScreen, MenuAction
from crystal_scout.pygame_app.pause import PauseAction, PauseScreen
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.pygame_app.screens import ScreenId, ScreenManager
from crystal_scout.pygame_app.splash import SplashScreen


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

        self.splash_screen = SplashScreen(self.screen)
        self.main_menu_screen = MainMenuScreen(self.screen)
        self.instructions_screen = InstructionsScreen(self.screen)
        self.pause_screen = PauseScreen(self.screen)
        self.screen_manager = ScreenManager()

        self.clock = pygame.time.Clock()
        self.is_running = True

        self.campaign = Campaign(self.levels)
        self._animation_time = 0.0
        self.audio = AudioManager()

    @property
    def state(self) -> GameState:
        """Expose the current campaign state without duplicating its ownership."""

        return self.campaign.state

    def start_new_game(self) -> None:
        self.campaign.restart()
        self._animation_time = 0.0
        self.audio.start_music(MUSIC_TRACKS[self.campaign.level_index])

    def _show_menu(self) -> None:
        if self.screen_manager.current is ScreenId.INSTRUCTIONS:
            self.screen_manager.go_back()
        else:
            self.screen_manager.navigate(ScreenId.MENU)

        self.main_menu_screen.reset_interaction()
        self.audio.start_music(MENU_MUSIC_TRACK)

    def _pause_gameplay(self) -> None:
        self.screen_manager.navigate(ScreenId.PAUSED)
        self.pause_screen.reset_interaction()
        self.audio.pause_music()

    def _resume_gameplay(self) -> None:
        self.screen_manager.navigate(ScreenId.GAMEPLAY)
        self.audio.resume_music()

    def _handle_pause_action(self, action: PauseAction) -> None:
        self.audio.play_sound("ui_click")
        if action is PauseAction.RESUME:
            self._resume_gameplay()
        elif action is PauseAction.MENU:
            self._show_menu()

    def _handle_menu_action(self, action: MenuAction) -> None:
        self.audio.play_sound("ui_click")

        if action is MenuAction.START:
            self.start_new_game()
            self.screen_manager.navigate(ScreenId.GAMEPLAY)
        elif action is MenuAction.INSTRUCTIONS:
            self.screen_manager.navigate(ScreenId.INSTRUCTIONS)
            self.instructions_screen.reset_interaction()
        elif action is MenuAction.QUIT:
            self.is_running = False

    def _handle_keydown(self, key: int) -> None:
        screen = self.screen_manager.current

        if screen is ScreenId.MENU:
            if key == pygame.K_ESCAPE:
                self.is_running = False
        elif screen is ScreenId.GAMEPLAY:
            if key in (pygame.K_ESCAPE, pygame.K_p):
                if self.state.status is GameStatus.PLAYING:
                    self._pause_gameplay()
                elif key == pygame.K_ESCAPE:
                    self._show_menu()
            elif key == pygame.K_r and self.state.status in {
                GameStatus.WON,
                GameStatus.LOST,
            }:
                self.start_new_game()
            elif key == pygame.K_RETURN and self.campaign.advance():
                self.audio.start_music(MUSIC_TRACKS[self.campaign.level_index])

    def handle_events(self) -> None:
        initial_screen = self.screen_manager.current

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
                break
            elif self.screen_manager.current is not initial_screen:
                # Never apply queued input to the screen opened by an earlier event.
                continue
            elif self.screen_manager.current is ScreenId.SPLASH and event.type in {
                pygame.KEYDOWN,
                pygame.MOUSEBUTTONDOWN,
            }:
                self._show_menu()
            elif self.screen_manager.current is ScreenId.MENU:
                menu_action = self.main_menu_screen.handle_event(event)
                if menu_action is not None:
                    self._handle_menu_action(menu_action)
                elif event.type == pygame.KEYDOWN:
                    self._handle_keydown(event.key)
            elif self.screen_manager.current is ScreenId.INSTRUCTIONS:
                if self.instructions_screen.handle_event(event):
                    self.audio.play_sound("ui_click")
                    self._show_menu()
            elif self.screen_manager.current is ScreenId.PAUSED:
                pause_action = self.pause_screen.handle_event(event)
                if pause_action is not None:
                    self._handle_pause_action(pause_action)
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

    def update(self, dt: float, player_input: PlayerInput) -> None:
        screen = self.screen_manager.current

        if screen is ScreenId.SPLASH:
            if self.splash_screen.update(dt):
                self._show_menu()
            return

        if screen is not ScreenId.GAMEPLAY or self.state.status is not GameStatus.PLAYING:
            return

        state = self.state
        score_before = state.score
        energy_before = state.player.energy
        gate_was_open = state.gate_open
        status_before = state.status

        self._animation_time += max(0.0, dt)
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
        screen = self.screen_manager.current

        if screen is ScreenId.SPLASH:
            self.splash_screen.draw()
        elif screen is ScreenId.MENU:
            self.main_menu_screen.draw()
        elif screen is ScreenId.INSTRUCTIONS:
            self.instructions_screen.draw()
        elif screen in (ScreenId.GAMEPLAY, ScreenId.PAUSED):
            self.renderer.render(
                self.state,
                level_name=self.campaign.current_level.name,
                level_number=self.campaign.level_number,
                level_count=self.campaign.level_count,
                animation_time=self._animation_time,
            )
            if screen is ScreenId.PAUSED:
                self.pause_screen.draw()
        else:
            raise RuntimeError(f"Screen {screen} is not implemented yet")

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

                player_input = (
                    read_player_input()
                    if self.screen_manager.current is ScreenId.GAMEPLAY
                    else PlayerInput()
                )
                self.update(dt, player_input)

                self.draw()
                pygame.display.flip()
        finally:
            self.shutdown()
