import pygame

from crystal_scout.pygame_app.config import SPLASH_DURATION_SECONDS
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.menu_art import MenuArtwork
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import ACCENT_COLOR, HUD_TEXT_COLOR, MUTED_COLOR


class SplashScreen:
    def __init__(
        self,
        screen: pygame.Surface,
        duration: float = SPLASH_DURATION_SECONDS,
        localizer: Localizer | None = None,
    ) -> None:
        if duration < 0:
            raise ValueError("Splash duration must not be negative")

        self.localizer = localizer or Localizer()
        self.duration = duration
        self.elapsed = 0.0
        self.resize(screen)

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.artwork = MenuArtwork(screen.get_size())
        scale = ScreenLayout(screen.get_size()).ui_scale
        self._title_font = pygame.font.Font(None, max(1, round(94 * scale)))
        self._body_font = pygame.font.Font(None, max(1, round(38 * scale)))
        self._hint_font = pygame.font.Font(None, max(1, round(28 * scale)))

    def update(self, dt: float) -> bool:
        """Return True once the introduction should finish."""

        self.elapsed += max(0.0, dt)

        return self.elapsed >= self.duration

    def _draw_centered(
        self,
        text: str,
        font: pygame.font.Font,
        height_fraction: float,
        color: tuple[int, int, int],
    ) -> None:
        image = font.render(text, True, color)
        center = (self.screen.get_width() // 2, round(self.screen.get_height() * height_fraction))
        self.screen.blit(image, image.get_rect(center=center))

    def draw(self) -> None:
        self.artwork.draw(self.screen)
        self._draw_centered(
            self.localizer.text("brand.title"), self._title_font, 0.44, ACCENT_COLOR
        )
        self._draw_centered(
            self.localizer.text("brand.subtitle"), self._body_font, 0.55, HUD_TEXT_COLOR
        )
        self._draw_centered(
            self.localizer.text("splash.skip"),
            self._hint_font,
            0.83,
            MUTED_COLOR,
        )
