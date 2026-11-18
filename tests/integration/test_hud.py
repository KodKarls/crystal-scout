from itertools import pairwise

import pygame
import pytest

from crystal_scout.gameplay.level import DEFAULT_LEVEL, create_game_state
from crystal_scout.pygame_app.assets import Assets
from crystal_scout.pygame_app.hud import Hud
from crystal_scout.pygame_app.localization import Localizer
from crystal_scout.pygame_app.renderer import Renderer
from crystal_scout.pygame_app.screen_layout import ScreenLayout
from crystal_scout.pygame_app.theme import HUD_BACKGROUND_COLOR, SCREEN_PANEL_COLOR


@pytest.mark.parametrize(
    ("language", "expected_labels"),
    [
        (
            "pl",
            {
                "KOMNATA 2/3",
                "Stacja zasilania",
                "WYNIK",
                "120 pkt",
                "KRYSZTAŁY",
                "3/6",
                "CZAS",
                "18 s",
                "ENERGIA",
                "2/3",
            },
        ),
        (
            "en",
            {
                "CHAMBER 2/3",
                "Power station",
                "SCORE",
                "120 pts",
                "CRYSTALS",
                "3/6",
                "TIME",
                "18 s",
                "ENERGY",
                "2/3",
            },
        ),
    ],
)
def test_hud_draws_localized_groups_and_three_cached_icons(
    surface: pygame.Surface,
    monkeypatch: pytest.MonkeyPatch,
    language: str,
    expected_labels: set[str],
) -> None:
    # Arrange
    assets = Assets()
    hud = Hud(Localizer(language), assets)
    layout = ScreenLayout(surface.get_size())
    rendered_texts: list[str] = []
    drawn_icons: list[tuple[str, pygame.Rect]] = []
    original_draw_text = hud._draw_text
    original_blit = assets.blit

    def record_text(
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        position: tuple[int, int],
        max_width: int,
    ) -> None:
        rendered_texts.append(text)
        original_draw_text(screen, text, font, color, position, max_width)

    def record_icon(screen: pygame.Surface, name: str, rect: pygame.Rect) -> None:
        drawn_icons.append((name, rect.copy()))
        original_blit(screen, name, rect)

    monkeypatch.setattr(hud, "_draw_text", record_text)
    monkeypatch.setattr(assets, "blit", record_icon)
    surface.fill((7, 11, 15))

    # Act
    hud.draw(
        surface,
        layout,
        score=120,
        remaining_crystals=3,
        total_crystals=6,
        time_left=17.01,
        energy=2,
        level_name="Stacja zasilania",
        level_number=2,
        level_count=3,
    )

    # Assert
    assert set(rendered_texts) == expected_labels
    assert [name for name, _ in drawn_icons] == ["ui_diamond", "ui_hourglass", "ui_heart"]
    assert all(pygame.Rect(layout.hud_rect).contains(rect) for _, rect in drawn_icons)
    assert all(assets.image(name).get_size() == (96, 96) for name, _ in drawn_icons)
    assert surface.get_at((0, 0))[:3] == HUD_BACKGROUND_COLOR
    assert surface.get_at((0, layout.world_rect[1]))[:3] == (7, 11, 15)


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611), (2560, 1080)])
def test_hud_segments_fit_without_changing_the_world(
    screen_size: tuple[int, int], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface(screen_size)
    layout = ScreenLayout(screen_size)
    world_before = layout.world_rect
    drawn_icons: list[pygame.Rect] = []
    assets = Assets()
    hud = Hud(assets=assets)
    real_blit = assets.blit

    def record_icon(screen: pygame.Surface, name: str, rect: pygame.Rect) -> None:
        drawn_icons.append(rect.copy())
        real_blit(screen, name, rect)

    monkeypatch.setattr(assets, "blit", record_icon)
    surface.fill((7, 11, 15))

    # Act
    hud.draw(surface, layout, 20, 4, 6, 3.5, 2, level_name="A custom chamber name")

    # Assert
    assert layout.world_rect == world_before
    assert len(drawn_icons) == 3
    assert all(pygame.Rect(layout.hud_rect).contains(rect) for rect in drawn_icons)
    assert surface.get_at((0, layout.world_rect[1]))[:3] == (7, 11, 15)
    assert surface.get_at((0, 0))[:3] == HUD_BACKGROUND_COLOR
    card_x = layout.scale_ui_rect((24, 12, 1, 1))[0]
    card_y = round(12 * layout.ui_scale)
    assert surface.get_at((card_x, card_y))[:3] == SCREEN_PANEL_COLOR


def test_renderer_shares_assets_and_does_not_change_gameplay_state() -> None:
    # Arrange
    pygame.init()
    renderer = Renderer(pygame.Surface((1280, 720)))
    state = create_game_state(DEFAULT_LEVEL)
    before = (
        state.score,
        state.time_left,
        state.total_crystals,
        len(state.crystals),
        state.player.energy,
    )

    # Act
    renderer.render(state, animation_time=0.0)
    icon_names = ("ui_diamond", "ui_hourglass", "ui_heart")
    hud_sprites = tuple(renderer.assets.image(name) for name in icon_names)
    renderer.render(state, animation_time=0.5)
    after = (
        state.score,
        state.time_left,
        state.total_crystals,
        len(state.crystals),
        state.player.energy,
    )

    # Assert
    assert renderer.hud.assets is renderer.assets
    assert all(
        original is renderer.assets.image(name)
        for original, name in zip(hud_sprites, icon_names, strict=True)
    )
    assert after == before


def test_hud_updates_translations_without_recreating_renderer(surface: pygame.Surface) -> None:
    # Arrange
    localizer = Localizer("pl")
    hud = Hud(localizer)
    labels: list[str] = []
    draw_text = hud._draw_text

    def capture(
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        position: tuple[int, int],
        max_width: int,
    ) -> None:
        labels.append(text)
        draw_text(screen, text, font, color, position, max_width)

    hud._draw_text = capture  # type: ignore[method-assign]
    layout = ScreenLayout(surface.get_size())

    # Act
    hud.draw(surface, layout, 0, 6, 6, 0.0, 3)
    localizer.set_language("en")
    hud.draw(surface, layout, 0, 6, 6, 0.0, 3)

    # Assert
    assert "KOMNATA 1/1" in labels
    assert "CHAMBER 1/1" in labels
    assert "0 s" in labels


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611)])
@pytest.mark.parametrize("language", ["pl", "en"])
def test_localized_hud_text_stays_readable_inside_each_card(
    screen_size: tuple[int, int], language: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface(screen_size)
    layout = ScreenLayout(screen_size)
    hud = Hud(Localizer(language))
    cards = [
        pygame.Rect(layout.scale_hud_rect(rect))
        for rect in (
            (20, 8, 342, 64),
            (372, 8, 166, 64),
            (548, 8, 230, 64),
            (788, 8, 208, 64),
            (1006, 8, 254, 64),
        )
    ]
    drawn_labels: list[tuple[str, str, pygame.Rect]] = []
    real_draw_text = hud._draw_text

    def capture_label(
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        position: tuple[int, int],
        max_width: int,
    ) -> None:
        visible = hud._fit_text(text, font, max_width)
        if visible:
            drawn_labels.append((text, visible, pygame.Rect(position, font.size(visible))))
        real_draw_text(screen, text, font, color, position, max_width)

    monkeypatch.setattr(hud, "_draw_text", capture_label)

    # Act
    hud.draw(
        surface,
        layout,
        score=120,
        remaining_crystals=3,
        total_crystals=6,
        time_left=17.01,
        energy=2,
        level_name="Stacja zasilania",
        level_number=2,
        level_count=3,
    )

    # Assert
    assert len(drawn_labels) == 10  # Two readable labels in each of five cards.
    assert all(original == visible for original, visible, _ in drawn_labels)
    assert all(any(card.contains(bounds) for card in cards) for _, _, bounds in drawn_labels)
    assert all(pygame.Rect(layout.hud_rect).contains(card) for card in cards)
    assert all(left.right < right.left for left, right in pairwise(cards))


@pytest.mark.parametrize("screen_size", [(1280, 720), (1920, 1080), (803, 611)])
def test_long_custom_chamber_name_is_ellipsized_inside_hud(
    screen_size: tuple[int, int], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    pygame.init()
    surface = pygame.Surface(screen_size)
    layout = ScreenLayout(screen_size)
    hud = Hud(Localizer("pl"))
    visible_texts: list[tuple[str, pygame.Rect]] = []
    real_draw_text = hud._draw_text

    def capture(
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        position: tuple[int, int],
        max_width: int,
    ) -> None:
        visible = hud._fit_text(text, font, max_width)
        if visible:
            visible_texts.append((visible, pygame.Rect(position, font.size(visible))))
        real_draw_text(screen, text, font, color, position, max_width)

    monkeypatch.setattr(hud, "_draw_text", capture)

    # Act
    hud.draw(
        surface,
        layout,
        score=10,
        remaining_crystals=2,
        total_crystals=3,
        time_left=31.7,
        energy=1,
        level_name="Komnata o wyjątkowo bardzo bardzo długiej nazwie",
    )

    # Assert
    chamber_text, chamber_bounds = visible_texts[1]
    assert chamber_text.endswith("...")
    assert chamber_bounds.right <= pygame.Rect(layout.scale_hud_rect((20, 8, 342, 64))).right
    assert chamber_bounds.bottom <= layout.hud_rect[3]
