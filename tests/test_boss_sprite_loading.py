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


def test_png_boss_sheet_is_preferred_and_sliced_into_24_frames(tmp_path, pygame_surface):
    asset_dir = tmp_path / "coral-warden"
    asset_dir.mkdir()
    sheet = pygame.Surface((2048, 3072), pygame.SRCALPHA)
    sheet.fill((0, 0, 0, 0))
    for row in range(6):
        for column in range(4):
            sheet.fill(
                (30 + row * 20, 40 + column * 20, 180, 255),
                (column * 512, row * 512, 512, 512),
            )
    pygame.image.save(sheet, asset_dir / "sheet.png")

    # A legacy SVG may remain in place; the raster atlas must take precedence.
    (asset_dir / "sheet.svg").write_text("<not an svg>", encoding="utf-8")
    sheets = BossSpriteSheets(asset_root=tmp_path)

    assert sheets.ready("coral-warden"), sheets.error_for("coral-warden")
    assert len(sheets._frames["coral-warden"]) == 6
    assert all(len(row) == 4 for row in sheets._frames["coral-warden"])
    assert sheets._frames["coral-warden"][5][3].get_at((0, 0)) == (130, 100, 180, 255)

def test_coral_warden_ascendant_png_uses_its_six_by_six_template(pygame_surface):
    sheets = BossSpriteSheets()
    boss_id = "coral-warden-ascendant"

    assert sheets.ready(boss_id), sheets.error_for(boss_id)
    assert len(sheets._frames[boss_id]) == 6
    assert all(len(row) == 6 for row in sheets._frames[boss_id])
    # The source atlas is 2048×3072: six columns yield 341/342px cells,
    # not four 512px-wide crops that combine neighboring characters.
    assert {frame.get_width() for row in sheets._frames[boss_id] for frame in row} == {341, 342}
    assert all(frame.get_height() == 512 for row in sheets._frames[boss_id] for frame in row)


def test_six_column_png_cells_are_sliced_independently(tmp_path, pygame_surface):
    asset_dir = tmp_path / "coral-warden-ascendant"
    asset_dir.mkdir()
    sheet = pygame.Surface((2048, 3072), pygame.SRCALPHA)
    for row in range(6):
        for column in range(6):
            left = column * 2048 // 6
            right = (column + 1) * 2048 // 6
            top = row * 3072 // 6
            bottom = (row + 1) * 3072 // 6
            sheet.fill((20 + row * 20, 30 + column * 30, 180, 255),
                       (left, top, right - left, bottom - top))
    pygame.image.save(sheet, asset_dir / "Coral Warden Boss Sprite Sheet.png")

    sheets = BossSpriteSheets(asset_root=tmp_path)
    assert sheets.ready("coral-warden-ascendant"), sheets.error_for("coral-warden-ascendant")
    assert len(sheets._frames["coral-warden-ascendant"][0]) == 6
    for column in range(6):
        frame = sheets._frames["coral-warden-ascendant"][0][column]
        assert frame.get_at((0, 0)) == (20, 30 + column * 30, 180, 255)



def test_ruin_colossus_echo_png_uses_its_six_by_six_template(pygame_surface):
    sheets = BossSpriteSheets()
    boss_id = "ruin-colossus-echo"

    assert sheets.ready(boss_id), sheets.error_for(boss_id)
    assert len(sheets._frames[boss_id]) == 6
    assert all(len(row) == 6 for row in sheets._frames[boss_id])
    # The source atlas is 2048×1536: six columns produce 341/342px
    # cells and six rows produce 256px-tall frames.
    assert {frame.get_width() for row in sheets._frames[boss_id] for frame in row} == {341, 342}
    assert all(frame.get_height() == 256 for row in sheets._frames[boss_id] for frame in row)


def test_ruin_colossus_six_column_png_cells_are_sliced_independently(tmp_path, pygame_surface):
    asset_dir = tmp_path / "ruin-colossus-echo"
    asset_dir.mkdir()
    sheet = pygame.Surface((2048, 1536), pygame.SRCALPHA)
    for row in range(6):
        for column in range(6):
            left = column * 2048 // 6
            right = (column + 1) * 2048 // 6
            top = row * 1536 // 6
            bottom = (row + 1) * 1536 // 6
            sheet.fill((20 + row * 20, 30 + column * 30, 180, 255),
                       (left, top, right - left, bottom - top))
    pygame.image.save(sheet, asset_dir / "Pixel-Art Stone Golem Animation Sheet.png")

    sheets = BossSpriteSheets(asset_root=tmp_path)
    assert sheets.ready("ruin-colossus-echo"), sheets.error_for("ruin-colossus-echo")
    assert len(sheets._frames["ruin-colossus-echo"][0]) == 6
    for column in range(6):
        frame = sheets._frames["ruin-colossus-echo"][0][column]
        assert frame.get_at((0, 0)) == (20, 30 + column * 30, 180, 255)
