"""Exercise each original enemy SVG with SDL's dummy video driver."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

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
