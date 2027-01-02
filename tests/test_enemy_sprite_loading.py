"""Exercise each original enemy SVG with SDL's dummy video driver.

Requirements referenced by this module: OG-SPRITE-001, OG-SPRITE-002, OG-SPRITE-003, OG-SPRITE-004, OG-SPRITE-005.
"""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest
from types import SimpleNamespace

from orca_game.enemy_sprites import ENEMY_TYPES, EnemySpriteSheets


@pytest.fixture(scope="module", autouse=True)
def pygame_surface():
    pygame.init()
    pygame.display.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((1, 1))
    yield
    pygame.display.quit()
    pygame.quit()


@pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
    sheets = EnemySpriteSheets()
    assert sheets.ready(enemy_type), sheets.error_for(enemy_type)

    assert len(sheets._frames[enemy_type]) == 5
    assert all(len(row) == 4 for row in sheets._frames[enemy_type])
    assert sheets._frames[enemy_type][0][0].get_size() == (256, 256)



@pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
def test_each_enemy_type_draws_visible_pixels_in_desktop_and_browser_viewports(
    enemy_type, pygame_surface
):
    sheets = EnemySpriteSheets()

    for width, height in ((960, 540), (1280, 720)):
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        enemy = SimpleNamespace(
            type=enemy_type,
            x=width / 2 - 18,
            y=height / 2 - 18,
            w=36,
            h=36,
            dead=False,
            hit_flash=0.0,
            t=0.75,
            dir=1,
            level=7,
            difficulty_key="hard",
        )

        assert sheets.draw(surface, enemy), sheets.error_for(enemy_type)
        assert pygame.mask.from_surface(surface).count() > 0
