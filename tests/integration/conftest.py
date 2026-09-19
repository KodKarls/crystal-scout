from collections.abc import Iterator

import pygame
import pytest


@pytest.fixture(autouse=True)
def cleanup_pygame() -> Iterator[None]:
    yield
    pygame.quit()
