"""Guard the dependency boundary between gameplay and the Pygame application."""

import ast
from importlib.util import resolve_name
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = PROJECT_ROOT / "src"
GAMEPLAY_ROOT = SOURCE_ROOT / "crystal_scout" / "gameplay"
FORBIDDEN_PACKAGES = ("pygame", "crystal_scout.pygame_app")


def _find_forbidden_imports(source: str, package: str) -> set[str]:
    """Inspect static imports without importing the inspected module."""

    imported_modules: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            imported_modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = f"{'.' * node.level}{node.module or ''}"
            if node.level:
                module = resolve_name(module, package)
            imported_modules.update(
                module if alias.name == "*" else f"{module}.{alias.name}" for alias in node.names
            )

    return {
        module
        for module in imported_modules
        if any(
            module == forbidden or module.startswith(f"{forbidden}.")
            for forbidden in FORBIDDEN_PACKAGES
        )
    }


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("import pygame", {"pygame"}),
        ("import pygame.display as display", {"pygame.display"}),
        ("from pygame import Surface", {"pygame.Surface"}),
        ("from crystal_scout.pygame_app import app", {"crystal_scout.pygame_app.app"}),
        ("from crystal_scout import pygame_app", {"crystal_scout.pygame_app"}),
        ("from ..pygame_app import app", {"crystal_scout.pygame_app.app"}),
        ("from .. import pygame_app", {"crystal_scout.pygame_app"}),
        ("from .geometry import Vec2", set()),
        ("from crystal_scout.gameplay import collision", set()),
    ],
)
def test_import_guard_recognizes_forbidden_and_allowed_imports(
    source: str, expected: set[str]
) -> None:
    # Arrange
    package = "crystal_scout.gameplay"

    # Act
    forbidden_imports = _find_forbidden_imports(source, package)

    # Assert
    assert forbidden_imports == expected


def test_gameplay_does_not_import_pygame_or_pygame_app() -> None:
    # Arrange
    source_files = sorted(GAMEPLAY_ROOT.rglob("*.py"))

    # Act
    violations: list[str] = []
    for source_file in source_files:
        package = ".".join(source_file.parent.relative_to(SOURCE_ROOT).parts)
        forbidden_imports = _find_forbidden_imports(
            source_file.read_text(encoding="utf-8"), package
        )
        if forbidden_imports:
            file_name = source_file.relative_to(PROJECT_ROOT)
            violations.append(f"{file_name}: {', '.join(sorted(forbidden_imports))}")

    # Assert
    assert source_files, "No gameplay source files found; check the project layout"
    assert not violations, "Gameplay dependency boundary violated:\n" + "\n".join(violations)
