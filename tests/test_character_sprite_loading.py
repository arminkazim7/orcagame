"""Exercise real SVG loading under SDL's dummy video driver.

Requirements referenced by this module: OG-SPRITE-001, OG-SPRITE-002, OG-SPRITE-003, OG-SPRITE-004, OG-SPRITE-005.
"""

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


def test_all_original_character_sheets_draw_visible_art_pixels(pygame_surface):
    from orca_game.models import Player

    sheets = CharacterSpriteSheets()
    for character in SUPPORTED_CHARACTERS:
        target = pygame.Surface((180, 130), pygame.SRCALPHA)
        player = Player(character_type=character)
        assert sheets.draw(
            target,
            player,
            screen_x=50,
            screen_y=40,
            animation_time=0.25,
        )
        visible = target.get_bounding_rect()
        assert visible.width > 0, f"{character} sprite did not draw visible pixels"
        assert visible.height > 0, f"{character} sprite did not draw visible pixels"
