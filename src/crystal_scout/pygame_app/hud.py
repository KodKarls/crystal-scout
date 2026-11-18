import math

import pygame

from crystal_scout.gameplay.config import PLAYER_MAX_ENERGY
from crystal_scout.pygame_app.assets import Assets
from crystal_scout.pygame_app.config import HUD_FONT_SIZE
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import (
    ACCENT_COLOR,
    HUD_BACKGROUND_COLOR,
    HUD_TEXT_COLOR,
    MUTED_COLOR,
    SCREEN_PANEL_BORDER_COLOR,
    SCREEN_PANEL_COLOR,
)

_HUD_GROUPS = (
    (20, 8, 342, 64),  # chamber and name
    (372, 8, 166, 64),  # score
    (548, 8, 230, 64),  # crystals
    (788, 8, 208, 64),  # timer
    (1006, 8, 254, 64),  # energy
)
_HUD_ICONS = ("ui_diamond", "ui_hourglass", "ui_heart")


class Hud:
    def __init__(self, localizer: Localizer | None = None, assets: Assets | None = None) -> None:
        self.localizer = localizer or Localizer()
        self.assets = assets or Assets()
        self._ui_scale = 0.0
        self._label_font: pygame.font.Font
        self._value_font: pygame.font.Font
        self._chamber_font: pygame.font.Font

    def _update_fonts(self, scale: float) -> None:
        if scale == self._ui_scale:
            return

        self._ui_scale = scale
        self._label_font = pygame.font.Font(None, max(1, round(20 * scale)))
        self._value_font = pygame.font.Font(None, max(1, round(HUD_FONT_SIZE * scale)))
        self._chamber_font = pygame.font.Font(None, max(1, round(25 * scale)))

    @staticmethod
    def _draw_text(
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        position: tuple[int, int],
        max_width: int,
    ) -> None:
        """Ellipsize long custom chamber names rather than spill into the next group."""

        if max_width <= 0:
            return
        if font.size(text)[0] > max_width:
            folding_up = "..."
            if font.size(folding_up)[0] > max_width:
                return
            low, high = 0, len(text)
            while low < high:
                middle = (low + high + 1) // 2
                if font.size(text[:middle] + folding_up)[0] <= max_width:
                    low = middle
                else:
                    high = middle - 1
            text = text[:low] + folding_up

        screen.blit(font.render(text, True, color), position)

    def draw(
        self,
        screen: pygame.Surface,
        layout: ScreenLayout,
        score: int,
        remaining_crystals: int,
        total_crystals: int,
        time_left: float,
        energy: int,
        level_name: str = "",
        level_number: int = 1,
        level_count: int = 1,
    ) -> None:
        hud_rect = pygame.Rect(layout.hud_rect)
        pygame.draw.rect(screen, HUD_BACKGROUND_COLOR, hud_rect)
        self._update_fonts(layout.ui_scale)

        groups = []
        for reference_rect in _HUD_GROUPS:
            group = pygame.Rect(layout.scale_ui_rect(reference_rect))
            # scale_ui_rect centers other UI on letterboxed displays, but the HUD
            # is anchored to y=0. Keep its cards inside layout.hud_rect.
            group.top = hud_rect.top + round(reference_rect[1] * layout.ui_scale)
            groups.append(group)
        inset = max(1, round(14 * layout.ui_scale))
        upper_offset = round(9 * layout.ui_scale)
        lower_offset = round(30 * layout.ui_scale)

        for group in groups:
            pygame.draw.rect(screen, SCREEN_PANEL_COLOR, group)
            pygame.draw.rect(
                screen, SCREEN_PANEL_BORDER_COLOR, group, max(1, round(layout.ui_scale))
            )

        room, points, crystals, timer, power = groups
        self._draw_text(
            screen,
            self.localizer.text("hud.chamber", number=level_number, count=level_count),
            self._label_font,
            ACCENT_COLOR,
            (room.left + inset, room.top + upper_offset),
            room.width - 2 * inset,
        )
        self._draw_text(
            screen,
            self.localizer.level_name(level_name),
            self._chamber_font,
            HUD_TEXT_COLOR,
            (room.left + inset, room.top + lower_offset),
            room.width - 2 * inset,
        )

        self._draw_text(
            screen,
            self.localizer.text("hud.score"),
            self._label_font,
            MUTED_COLOR,
            (points.left + inset, points.top + upper_offset),
            points.width - 2 * inset,
        )
        self._draw_text(
            screen,
            self.localizer.text("hud.points", value=score),
            self._value_font,
            HUD_TEXT_COLOR,
            (points.left + inset, points.top + lower_offset),
            points.width - 2 * inset,
        )

        values = (
            (
                crystals,
                _HUD_ICONS[0],
                "hud.crystals",
                f"{total_crystals - remaining_crystals}/{total_crystals}",
            ),
            (
                timer,
                _HUD_ICONS[1],
                "hud.time",
                self.localizer.text("hud.seconds", value=math.ceil(time_left)),
            ),
            (power, _HUD_ICONS[2], "hud.energy", f"{energy}/{PLAYER_MAX_ENERGY}"),
        )
        icon_size = max(1, round(34 * layout.ui_scale))
        icon_gap = max(1, round(10 * layout.ui_scale))
        for group, icon_name, label_key, value in values:
            icon = pygame.Rect(
                group.left + inset,
                group.centery - icon_size // 2,
                icon_size,
                icon_size,
            )
            self.assets.blit(screen, icon_name, icon)
            text_left = icon.right + icon_gap
            max_width = group.right - inset - text_left
            self._draw_text(
                screen,
                self.localizer.text(label_key),
                self._label_font,
                MUTED_COLOR,
                (text_left, group.top + upper_offset),
                max_width,
            )
            self._draw_text(
                screen,
                value,
                self._value_font,
                HUD_TEXT_COLOR,
                (text_left, group.top + lower_offset),
                max_width,
            )
