import pygame

from crystal_scout.pygame_app.config import SPLASH_DURATION_SECONDS
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import BACKGROUND_COLOR, HUD_TEXT_COLOR

_ACCENT_COLOR = (106, 222, 198)
_MUTED_COLOR = (145, 170, 192)


class SplashScreen:
    def __init__(
        self,
        screen: pygame.Surface,
        duration: float = SPLASH_DURATION_SECONDS,
    ) -> None:
        if duration < 0:
            raise ValueError("Splash duration must not be negative")

        self.screen = screen

        self.duration = duration
        self.elapsed = 0.0

        scale = ScreenLayout(screen.get_size()).ui_scale
        self._title_font = pygame.font.Font(None, max(1, round(84 * scale)))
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
        center = (
            self.screen.get_width() // 2,
            round(self.screen.get_height() * height_fraction),
        )
        self.screen.blit(image, image.get_rect(center=center))

    def draw(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)
        self._draw_centered("CRYSTAL SCOUT", self._title_font, 0.44, _ACCENT_COLOR)
        self._draw_centered("Kryształowy Zwiadowca", self._body_font, 0.55, HUD_TEXT_COLOR)
        self._draw_centered(
            "Dowolny klawisz lub kliknięcie - pomiń",
            self._hint_font,
            0.83,
            _MUTED_COLOR,
        )
