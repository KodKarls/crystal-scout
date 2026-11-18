from string import Formatter

import pytest

from crystal_scout.pygame_app.localization import Localizer


def test_all_supported_languages_have_equivalent_text_keys() -> None:
    # Arrange
    localizer = Localizer()
    languages = ("pl", "en")

    # Act
    results = []
    for language in languages:
        localizer.set_language(language)
        results.append(
            (
                localizer.text("menu.start"),
                localizer.text("settings.language"),
                localizer.instructions(),
            )
        )

    # Assert
    for start, language_label, columns in results:
        assert start
        assert language_label
        assert len(columns) == 2
        assert all(len(column) == 3 for column in columns)
        assert all(len(section) == 3 for column in columns for section in column)


def test_switch_updates_all_dynamic_texts_without_state_change() -> None:
    # Arrange
    localizer = Localizer("pl")
    polish_victory = localizer.text("result.won")

    # Act
    localizer.set_language("en")
    menu_start = localizer.text("menu.start")
    settings_title = localizer.text("settings.title")
    hud_status = localizer.text(
        "hud.status",
        level="Mining sector",
        number=1,
        count=3,
        collected=2,
        total=5,
        score=20,
        time=25,
        energy=3,
    )
    translated_level = localizer.level_name("Sektor wydobywczy")
    custom_level = localizer.level_name("User-created map")
    english_victory = localizer.text("result.won")

    # Assert
    assert menu_start == "NEW GAME"
    assert settings_title == "SETTINGS"
    assert hud_status.startswith("Mining sector (1/3)   Crystals: 2/5")
    assert translated_level == "Mining sector"
    assert custom_level == "User-created map"
    assert english_victory != polish_victory


def test_unsupported_language_fails_explicitly() -> None:
    # Arrange
    unsupported_language = "de"

    # Act
    with pytest.raises(ValueError) as error:
        Localizer(unsupported_language)

    # Assert
    assert "Unsupported language" in str(error.value)


def test_missing_translation_fails_explicitly() -> None:
    # Arrange
    localizer = Localizer()
    missing_key = "nonexistent.key"

    # Act
    with pytest.raises(KeyError) as error:
        localizer.text(missing_key)

    # Assert
    assert missing_key in str(error.value)


def test_catalogues_have_identical_keys_and_format_variables() -> None:
    # Arrange
    localizer = Localizer()
    catalogues = localizer._catalogues

    def flatten(node: object, prefix: str = "") -> dict[str, str]:
        if isinstance(node, dict):
            result: dict[str, str] = {}
            for key, value in node.items():
                result.update(flatten(value, f"{prefix}.{key}" if prefix else key))
            return result
        if isinstance(node, list):
            result = {}
            for index, value in enumerate(node):
                result.update(flatten(value, f"{prefix}.{index}"))
            return result
        if not isinstance(node, str):
            raise TypeError(f"Unexpected catalogue value at {prefix}: {type(node)}")
        return {prefix: node}

    def placeholders(value: str) -> set[str]:
        return {name for _, name, _, _ in Formatter().parse(value) if name is not None}

    # Act
    polish = flatten(catalogues["pl"])
    english = flatten(catalogues["en"])
    polish_variables = {key: placeholders(value) for key, value in polish.items()}
    english_variables = {key: placeholders(value) for key, value in english.items()}

    # Assert
    assert polish.keys() == english.keys()
    assert polish_variables == english_variables


def test_malformed_instruction_section_is_rejected() -> None:
    # Arrange
    localizer = Localizer("en")
    localizer._catalogues["en"]["instructions"]["sections"] = [
        [["Heading", "Only one description line"]]
    ]

    # Act
    with pytest.raises(TypeError) as error:
        localizer.instructions()

    # Assert
    assert "exactly three texts" in str(error.value)


def test_non_text_level_translation_is_rejected() -> None:
    # Arrange
    localizer = Localizer("en")
    localizer._catalogues["en"]["levels"]["Sektor wydobywczy"] = 42

    # Act
    with pytest.raises(TypeError) as error:
        localizer.level_name("Sektor wydobywczy")

    # Assert
    assert "Level name is not text" in str(error.value)


def test_graphical_hud_labels_follow_the_selected_language() -> None:
    # Arrange
    localizer = Localizer("pl")
    keys = ("chamber", "score", "points", "crystals", "time", "seconds", "energy")
    values = {"number": 2, "count": 3, "value": 18}

    # Act
    polish = tuple(localizer.text(f"hud.{key}", **values) for key in keys)
    localizer.set_language("en")
    english = tuple(localizer.text(f"hud.{key}", **values) for key in keys)

    # Assert
    assert polish == ("KOMNATA 2/3", "WYNIK", "18 pkt", "KRYSZTAŁY", "CZAS", "18 s", "ENERGIA")
    assert english == ("CHAMBER 2/3", "SCORE", "18 pts", "CRYSTALS", "TIME", "18 s", "ENERGY")
