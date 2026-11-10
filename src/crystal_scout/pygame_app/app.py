import logging
from dataclasses import replace
from pathlib import Path

import pygame

from crystal_scout.gameplay.campaign import Campaign
from crystal_scout.gameplay.level import LEVELS, LevelDefinition
from crystal_scout.gameplay.model import GameState, GameStatus
from crystal_scout.gameplay.player import PlayerInput
from crystal_scout.pygame_app.audio import AudioManager
from crystal_scout.pygame_app.config import FPS, GAME_TITLE
from crystal_scout.pygame_app.cursor import MouseCursor
from crystal_scout.pygame_app.display import DisplaySettings, available_resolutions
from crystal_scout.pygame_app.input import read_player_input
from crystal_scout.pygame_app.instructions import InstructionsScreen
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu import MainMenuScreen, MenuAction
from crystal_scout.pygame_app.music_policy import MENU_MUSIC_TRACK, music_track_for_level
from crystal_scout.pygame_app.pause import PauseAction, PauseScreen
from crystal_scout.pygame_app.preferences import PreferencesStore
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.pygame_app.screens import ScreenId, ScreenManager
from crystal_scout.pygame_app.settings import SettingsAction, SettingsScreen
from crystal_scout.pygame_app.splash import SplashScreen

LOGGER = logging.getLogger(__name__)


class Game:
    def __init__(
        self,
        levels: tuple[LevelDefinition, ...] = LEVELS,
        display_settings: DisplaySettings | None = None,
        settings_path: Path | None = None,
    ) -> None:
        pygame.init()

        self.levels = levels
        self.preferences_store = PreferencesStore(settings_path)
        self.preferences = self.preferences_store.load()
        if display_settings is not None:
            self.preferences = replace(self.preferences, display=display_settings)
        self.localizer = Localizer(self.preferences.language)
        self.display_settings = self.preferences.display
        display_flags = pygame.FULLSCREEN if self.display_settings.fullscreen else 0
        try:
            self.screen = pygame.display.set_mode(
                self.display_settings.window_size, flags=display_flags
            )
        except pygame.error:
            # A saved mode may no longer be available after changing monitors.
            self.display_settings = DisplaySettings()
            self.preferences = replace(self.preferences, display=self.display_settings)
            self.screen = pygame.display.set_mode(self.display_settings.window_size)
        pygame.display.set_caption(GAME_TITLE)

        self.renderer = Renderer(self.screen, self.localizer)

        self.splash_screen = SplashScreen(self.screen, localizer=self.localizer)
        self.main_menu_screen = MainMenuScreen(self.screen, self.localizer)
        self.instructions_screen = InstructionsScreen(self.screen, self.localizer)
        self.pause_screen = PauseScreen(self.screen, self.localizer)
        self.settings_screen = SettingsScreen(
            self.screen,
            self.preferences,
            available_resolutions(
                tuple(pygame.display.get_desktop_sizes()), self.display_settings.window_size
            ),
            self.localizer,
        )
        self.screen_manager = ScreenManager()

        self.clock = pygame.time.Clock()
        self.is_running = True

        self.campaign = Campaign(self.levels)
        self._animation_time = 0.0
        self.audio = AudioManager()
        self.audio.set_music_volume(self.preferences.music_volume)
        self.audio.set_sfx_volume(self.preferences.sfx_volume)

        self.cursor = MouseCursor()
        self._sync_mouse_cursor()

    @property
    def state(self) -> GameState:
        """Expose the current campaign state without duplicating its ownership."""

        return self.campaign.state

    def _sync_mouse_cursor(self) -> None:
        """Hide the pointer only while the player can actively play."""

        playing = (
            self.screen_manager.current is ScreenId.GAMEPLAY
            and self.state.status is GameStatus.PLAYING
        )
        self.cursor.set_visible(not playing)

    def start_new_game(self) -> None:
        self.campaign.restart()
        self._animation_time = 0.0
        self.audio.start_music(music_track_for_level(self.campaign.level_index))

    def _show_menu(self) -> None:
        if self.screen_manager.current is ScreenId.INSTRUCTIONS:
            self.screen_manager.go_back()
        else:
            self.screen_manager.navigate(ScreenId.MENU)

        self.main_menu_screen.reset_interaction()
        self.audio.start_music(MENU_MUSIC_TRACK)

    def _save_preferences(self) -> None:
        try:
            self.preferences_store.save(self.preferences)
        except OSError as error:
            LOGGER.warning("Cannot save preferences: %s", error)
            self.settings_screen.message = self.localizer.text("settings.save_failed")

    def _open_settings(self) -> None:
        self.screen_manager.navigate(ScreenId.SETTINGS)
        self.settings_screen.sync(self.preferences)
        self.settings_screen.reset_interaction()

    def _close_settings(self) -> None:
        self.screen_manager.go_back()
        if self.screen_manager.current is ScreenId.PAUSED:
            self.pause_screen.reset_interaction()
        else:
            self.main_menu_screen.reset_interaction()

    def _bind_screen(self, screen: pygame.Surface) -> None:
        """Update every screen and hitbox after a Pygame display mode change."""

        self.screen = screen
        self.renderer.resize(screen)
        self.splash_screen.resize(screen)
        self.main_menu_screen.resize(screen)
        self.instructions_screen.resize(screen)
        self.pause_screen.resize(screen)
        self.settings_screen.resize(screen)
        self.cursor.refresh()
        self._sync_mouse_cursor()

    def _apply_display_settings(self, settings: DisplaySettings) -> None:
        if settings == self.display_settings:
            return

        old = self.display_settings
        flags = pygame.FULLSCREEN if settings.fullscreen else 0
        try:
            surface = pygame.display.set_mode(settings.window_size, flags=flags)
        except pygame.error as error:
            LOGGER.warning("Cannot change display mode: %s", error)
            # Restore the previous display: some backends invalidate it on failure.
            old_flags = pygame.FULLSCREEN if old.fullscreen else 0
            self._bind_screen(pygame.display.set_mode(old.window_size, flags=old_flags))
            self.settings_screen.sync(self.preferences)
            self.settings_screen.message = self.localizer.text("settings.display_unavailable")
            return

        self.display_settings = settings
        self.preferences = replace(self.preferences, display=settings)
        self._bind_screen(surface)
        self.settings_screen.set_resolutions(
            available_resolutions(tuple(pygame.display.get_desktop_sizes()), settings.window_size),
            self.preferences,
        )
        self._save_preferences()

    def _apply_language(self, language: str) -> None:
        if language == self.preferences.language:
            return

        self.localizer.set_language(language)
        self.preferences = replace(self.preferences, language=language)
        for screen in (
            self.main_menu_screen,
            self.instructions_screen,
            self.pause_screen,
            self.settings_screen,
        ):
            screen.set_language()

        self.settings_screen.message = ""
        self._save_preferences()

    def _handle_settings_action(self, action: SettingsAction) -> None:
        if action is SettingsAction.BACK:
            self.audio.play_sound("ui_click")
            self._close_settings()
        elif action is SettingsAction.DISPLAY:
            self.audio.play_sound("ui_click")
            self._apply_display_settings(self.settings_screen.display_settings)
        elif action is SettingsAction.LANGUAGE:
            self.audio.play_sound("ui_click")
            self._apply_language(self.settings_screen.language_selector.language)
        elif action is SettingsAction.MUSIC:
            volume = self.settings_screen.music_slider.value
            self.audio.set_music_volume(volume)
            self.preferences = replace(self.preferences, music_volume=volume)
            self._save_preferences()
        elif action is SettingsAction.SFX:
            volume = self.settings_screen.sfx_slider.value
            self.audio.set_sfx_volume(volume)
            self.preferences = replace(self.preferences, sfx_volume=volume)
            self._save_preferences()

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
        elif action is PauseAction.SETTINGS:
            self._open_settings()

    def _handle_menu_action(self, action: MenuAction) -> None:
        self.audio.play_sound("ui_click")

        if action is MenuAction.START:
            self.start_new_game()
            self.screen_manager.navigate(ScreenId.GAMEPLAY)
        elif action is MenuAction.INSTRUCTIONS:
            self.screen_manager.navigate(ScreenId.INSTRUCTIONS)
            self.instructions_screen.reset_interaction()
        elif action is MenuAction.SETTINGS:
            self._open_settings()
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
                self.audio.start_music(music_track_for_level(self.campaign.level_index))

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
            elif self.screen_manager.current is ScreenId.SETTINGS:
                action = self.settings_screen.handle_event(event)
                if action is not None:
                    self._handle_settings_action(action)
            elif self.screen_manager.current is ScreenId.PAUSED:
                pause_action = self.pause_screen.handle_event(event)
                if pause_action is not None:
                    self._handle_pause_action(pause_action)
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

        self._sync_mouse_cursor()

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
        self._sync_mouse_cursor()
        screen = self.screen_manager.current

        if screen is ScreenId.SPLASH:
            self.splash_screen.draw()
        elif screen is ScreenId.MENU:
            self.main_menu_screen.draw()
        elif screen is ScreenId.INSTRUCTIONS:
            self.instructions_screen.draw()
        elif screen is ScreenId.SETTINGS:
            self.settings_screen.draw()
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

    def _restore_cursor_and_quit(self) -> None:
        """Restore the mouse cursor and always quit Pygame."""

        try:
            self.cursor.restore()
        finally:
            pygame.quit()

    def shutdown(self) -> None:
        """Release audio and Pygame resources."""

        try:
            self.audio.shutdown()
        finally:
            self._restore_cursor_and_quit()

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
