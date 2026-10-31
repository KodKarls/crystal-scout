"""Presentation-only translations: no Pygame or gameplay dependencies."""

import json
from importlib.resources import files
from typing import Any

SUPPORTED_LANGUAGES = ("pl", "en")
DEFAULT_LANGUAGE = "en"


class Localizer:
    def __init__(self, language: str = DEFAULT_LANGUAGE) -> None:
        self._catalogues: dict[str, dict[str, Any]] = {}
        for code in SUPPORTED_LANGUAGES:
            resource = files("crystal_scout.pygame_app").joinpath(
                "resources", "i18n", f"{code}.json"
            )
            self._catalogues[code] = json.loads(resource.read_text(encoding="utf-8"))

        self.set_language(language)

    def set_language(self, language: str) -> None:
        if language not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {language!r}")

        self.language = language

    def _lookup(self, key: str) -> Any:
        value: Any = self._catalogues[self.language]
        for segment in key.split("."):
            if not isinstance(value, dict) or segment not in value:
                raise KeyError(f"Missing translation: {self.language}/{key}")
            value = value[segment]

        return value

    def text(self, key: str, **values: object) -> str:
        text = self._lookup(key)
        if not isinstance(text, str):
            raise TypeError(f"Translation is not text: {key}")

        return text.format(**values)

    def instructions(self) -> tuple[tuple[tuple[str, str, str], ...], ...]:
        """Return validated, immutable columns of three instruction lines."""

        columns = self._lookup("instructions.sections")
        if not isinstance(columns, list):
            raise TypeError("Translation is not a list of instruction columns")

        result: list[tuple[tuple[str, str, str], ...]] = []
        for column in columns:
            if not isinstance(column, list):
                raise TypeError("Instruction column is not a list")

            sections: list[tuple[str, str, str]] = []
            for section in column:
                if (
                    not isinstance(section, list)
                    or len(section) != 3
                    or not all(isinstance(line, str) for line in section)
                ):
                    raise TypeError("Instruction section must contain exactly three texts")
                heading, line_one, line_two = section
                sections.append((heading, line_one, line_two))
            result.append(tuple(sections))

        return tuple(result)

    def level_name(self, original_name: str) -> str:
        # LevelDefinition is gameplay data: keep it independent of the locale.
        levels = self._lookup("levels")
        if not isinstance(levels, dict):
            raise TypeError("Translation is not a level-name map")
        name = levels.get(original_name, original_name)
        if not isinstance(name, str):
            raise TypeError(f"Level name is not text: {original_name}")

        return name
