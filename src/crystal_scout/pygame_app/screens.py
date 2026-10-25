from enum import StrEnum


class ScreenId(StrEnum):
    SPLASH = "splash"
    MENU = "menu"
    GAMEPLAY = "gameplay"
    PAUSED = "paused"
    SETTINGS = "settings"
    INSTRUCTIONS = "instructions"
    RESULT = "result"


_ALLOWED_TRANSITIONS: dict[ScreenId, frozenset[ScreenId]] = {
    ScreenId.SPLASH: frozenset({ScreenId.MENU}),
    ScreenId.MENU: frozenset({ScreenId.GAMEPLAY, ScreenId.SETTINGS, ScreenId.INSTRUCTIONS}),
    ScreenId.GAMEPLAY: frozenset({ScreenId.MENU, ScreenId.PAUSED, ScreenId.RESULT}),
    ScreenId.PAUSED: frozenset({ScreenId.GAMEPLAY, ScreenId.SETTINGS, ScreenId.MENU}),
    ScreenId.SETTINGS: frozenset({ScreenId.MENU, ScreenId.PAUSED}),
    ScreenId.INSTRUCTIONS: frozenset({ScreenId.MENU}),
    ScreenId.RESULT: frozenset({ScreenId.GAMEPLAY, ScreenId.MENU}),
}


class ScreenManager:
    def __init__(self) -> None:
        self._current = ScreenId.SPLASH
        self._return_to: ScreenId | None = None

    @property
    def current(self) -> ScreenId:
        return self._current

    def navigate(self, destination: ScreenId) -> None:
        if destination not in _ALLOWED_TRANSITIONS[self._current]:
            raise ValueError(f"Cannot navigate from {self._current} to {destination}")

        if destination in {ScreenId.SETTINGS, ScreenId.INSTRUCTIONS}:
            self._return_to = self._current
        elif self._current in {ScreenId.SETTINGS, ScreenId.INSTRUCTIONS}:
            self._return_to = None

        self._current = destination

    def go_back(self) -> None:
        if self._current not in {ScreenId.SETTINGS, ScreenId.INSTRUCTIONS}:
            raise ValueError("The current screen does not support going back")
        if self._return_to is None:
            raise RuntimeError("Return screen was not set")

        self.navigate(self._return_to)
