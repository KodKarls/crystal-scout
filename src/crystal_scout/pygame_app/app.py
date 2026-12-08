import logging
import os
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
from crystal_scout.pygame_app.display import (
    DisplaySettings,
    available_resolutions,
    fit_window_size,
)
from crystal_scout.pygame_app.gameplay_audio import GameplayAudioReactions, GameplayAudioSnapshot
from crystal_scout.pygame_app.input import read_player_input
from crystal_scout.pygame_app.instructions import InstructionsScreen
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu import MainMenuScreen, MenuAction
from crystal_scout.pygame_app.music_policy import MENU_MUSIC_TRACK, music_track_for_level
from crystal_scout.pygame_app.pause import PauseAction, PauseScreen
from crystal_scout.pygame_app.preferences import Preferences, PreferencesStore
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
        try:
            self.screen = self._set_display_mode(self.display_settings)
        except pygame.error:
            # A saved mode can become unavailable after a monitor change.
            self.preferences = replace(self.preferences, display=DisplaySettings())
            self.screen = self._set_display_mode(self.display_settings)

        self.renderer = Renderer(self.screen, self.localizer)

        self.splash_screen = SplashScreen(self.screen, localizer=self.localizer)
        self.main_menu_screen = MainMenuScreen(self.screen, self.localizer)
        self.instructions_screen = InstructionsScreen(self.screen, self.localizer)
        self.pause_screen = PauseScreen(self.screen, self.localizer)
        self.settings_screen = SettingsScreen(
            self.screen,
            self.preferences,
            self._available_resolutions(),
            self.localizer,
        )
        self.screen_manager = ScreenManager()

        self.clock = pygame.time.Clock()
        self.is_running = True

        self.campaign = Campaign(self.levels)
        self._animation_time = 0.0
        self.audio = AudioManager()
        self.gameplay_audio = GameplayAudioReactions(self.audio)
        self.audio.set_music_volume(self.preferences.music_volume)
        self.audio.set_sfx_volume(self.preferences.sfx_volume)

        self.cursor = MouseCursor()
        self._sync_mouse_cursor()

    @property
    def display_settings(self) -> DisplaySettings:
        """The active display mode has one owner: the current preferences."""

        return self.preferences.display

    @staticmethod
    def _set_display_mode(settings: DisplaySettings) -> pygame.Surface:
        if settings.fullscreen:
            surface = pygame.display.set_mode(settings.window_size, flags=pygame.FULLSCREEN)
        else:
            # Recreate the window so it cannot retain its previous position.
            os.environ["SDL_VIDEO_CENTERED"] = "1"
            if pygame.display.get_surface() is not None:
                pygame.display.quit()
                pygame.display.init()

            desktop = pygame.display.get_desktop_sizes()[0]
            size = fit_window_size(settings.window_size, desktop)
            surface = pygame.display.set_mode(size, display=0)

        pygame.display.set_caption(GAME_TITLE)

        return surface

    def _available_resolutions(self) -> tuple[tuple[int, int], ...]:
        return available_resolutions(self.display_settings.window_size)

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

    def _update_preferences(self, updated: Preferences) -> None:
        """Persist real changes to the single immutable preferences value."""

        if updated != self.preferences:
            self.preferences = updated
            self._save_preferences()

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
        """Rebind every Pygame surface consumer after switching display modes."""

        self.screen = screen
        for view in (
            self.renderer,
            self.splash_screen,
            self.main_menu_screen,
            self.instructions_screen,
            self.pause_screen,
            self.settings_screen,
        ):
            view.resize(screen)

        self.cursor.refresh()
        self._sync_mouse_cursor()

    def _apply_display_settings(self, settings: DisplaySettings) -> None:
        if settings == self.display_settings:
            return

        previous = self.display_settings
        try:
            surface = self._set_display_mode(settings)
        except pygame.error as error:
            LOGGER.warning("Cannot change display mode: %s", error)
            # Some backends invalidate the old surface on a failed mode switch.
            self._bind_screen(self._set_display_mode(previous))
            self.settings_screen.sync(self.preferences)
            self.settings_screen.message = self.localizer.text("settings.display_unavailable")
            return

        self._bind_screen(surface)
        self._update_preferences(replace(self.preferences, display=settings))
        self.settings_screen.set_resolutions(self._available_resolutions(), self.preferences)

    def _apply_language(self, language: str) -> None:
        if language == self.preferences.language:
            return

        self.localizer.set_language(language)
        for view in (
            self.main_menu_screen,
            self.instructions_screen,
            self.pause_screen,
            self.settings_screen,
        ):
            view.set_language()

        self.settings_screen.message = ""
        self._update_preferences(replace(self.preferences, language=language))

    def _handle_settings_action(self, action: SettingsAction) -> None:
        if action in {SettingsAction.BACK, SettingsAction.DISPLAY, SettingsAction.LANGUAGE}:
            self.audio.play_sound("ui_click")

        if action is SettingsAction.BACK:
            self._close_settings()
        elif action is SettingsAction.DISPLAY:
            self._apply_display_settings(self.settings_screen.display_settings)
        elif action is SettingsAction.LANGUAGE:
            self._apply_language(self.settings_screen.language_selector.language)
        elif action is SettingsAction.MUSIC:
            volume = self.settings_screen.music_slider.value
            if volume != self.preferences.music_volume:
                self.audio.set_music_volume(volume)
                self._update_preferences(replace(self.preferences, music_volume=volume))
        elif action is SettingsAction.SFX:
            volume = self.settings_screen.sfx_slider.value
            if volume != self.preferences.sfx_volume:
                self.audio.set_sfx_volume(volume)
                self._update_preferences(replace(self.preferences, sfx_volume=volume))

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
                self._animation_time = 0.0
                self.audio.start_music(music_track_for_level(self.campaign.level_index))

    def _dispatch_screen_event(self, screen: ScreenId, event: pygame.event.Event) -> None:
        """Let only the active screen interpret the incoming input."""

        if screen is ScreenId.SPLASH:
            if event.type in {pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN}:
                self._show_menu()
        elif screen is ScreenId.MENU:
            menu_action = self.main_menu_screen.handle_event(event)
            if menu_action is not None:
                self._handle_menu_action(menu_action)
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)
        elif screen is ScreenId.INSTRUCTIONS:
            if self.instructions_screen.handle_event(event):
                self.audio.play_sound("ui_click")
                self._show_menu()
        elif screen is ScreenId.SETTINGS:
            settings_action = self.settings_screen.handle_event(event)
            if settings_action is not None:
                self._handle_settings_action(settings_action)
        elif screen is ScreenId.PAUSED:
            pause_action = self.pause_screen.handle_event(event)
            if pause_action is not None:
                self._handle_pause_action(pause_action)
        elif screen is ScreenId.GAMEPLAY and event.type == pygame.KEYDOWN:
            self._handle_keydown(event.key)

    def handle_events(self) -> None:
        initial_screen = self.screen_manager.current

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
                break
            if self.screen_manager.current is not initial_screen:
                # Do not deliver queued input to a screen just opened in this frame.
                continue
            self._dispatch_screen_event(initial_screen, event)

        self._sync_mouse_cursor()

    def update(self, dt: float, player_input: PlayerInput) -> None:
        screen = self.screen_manager.current

        if screen is ScreenId.SPLASH:
            if self.splash_screen.update(dt):
                self._show_menu()
            return

        if screen is not ScreenId.GAMEPLAY or self.state.status is not GameStatus.PLAYING:
            return

        before = GameplayAudioSnapshot.from_state(self.state)

        self._animation_time += max(0.0, dt)
        self.campaign.update(dt, player_input)

        self.gameplay_audio.react(before, GameplayAudioSnapshot.from_state(self.state))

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
                paused=screen is ScreenId.PAUSED,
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
