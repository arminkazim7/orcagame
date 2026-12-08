"""Exercise real SVG loading under SDL's dummy video driver."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from orca_game.sprites import CharacterSpriteSheets, SUPPORTED_CHARACTERS


@pytest.fixture(scope="module", autouse=True)
def pygame_surface():
    pygame.init()
    pygame.display.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((1, 1))
    yield
    pygame.display.quit()
    pygame.quit()


@pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
    sheets = CharacterSpriteSheets()
    assert sheets.ready(character), sheets.error_for(character)

    assert len(sheets._frames[character]) == (7 if character == "orca" else 6)
    assert all(len(row) == 4 for row in sheets._frames[character])
    assert sheets._frames[character][0][0].get_size() == (384, 256)
