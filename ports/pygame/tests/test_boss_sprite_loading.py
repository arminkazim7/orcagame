"""Exercise original campaign guardian SVG rasterization with SDL's dummy driver."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from orca_game.boss_sprites import BOSS_IDS, BossSpriteSheets
from orca_game.bosses import BossSystem


@pytest.fixture(scope="module", autouse=True)
def pygame_surface():
    pygame.init()
    pygame.display.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((1, 1))
    yield
    pygame.display.quit()
    pygame.quit()


def test_original_coral_warden_svg_rasterizes_to_24_frames(pygame_surface):
    sheets = BossSpriteSheets()
    assert sheets.ready("coral-warden"), sheets.error_for("coral-warden")

    assert len(sheets._frames["coral-warden"]) == 6
    assert all(len(row) == 4 for row in sheets._frames["coral-warden"])
    assert sheets._frames["coral-warden"][0][0].get_size() == (512, 512)



@pytest.mark.parametrize("boss_id", BOSS_IDS)
def test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes(
    boss_id, pygame_surface
):
    sheets = BossSpriteSheets()
    system = BossSystem()

    for width, height in ((960, 540), (1280, 720)):
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        arena = (width * 0.2, height * 0.65, width * 0.6, 210)
        boss = system.spawn(boss_id, "easy", arena)

        assert sheets.draw(surface, boss, 0, 0), sheets.error_for(boss_id)
        assert pygame.mask.from_surface(surface).count() > 0
