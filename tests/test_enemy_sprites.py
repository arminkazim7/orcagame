"""Requirements referenced by this module: OG-SPRITE-001, OG-SPRITE-002, OG-SPRITE-003, OG-SPRITE-004, OG-SPRITE-005."""

from pathlib import Path
import xml.etree.ElementTree as ET


ENEMY_TYPES = (
    "walker",
    "flyer",
    "shooter",
    "angelfish",
    "clownfish",
    "piranha",
    "swordfish",
    "barracuda",
    "razorfin",
    "lionfish",
    "lanternfish",
    "electricRay",
    "undertowEel",
    "bubbleMine",
    "frostWisp",
)


def test_original_walker_sheet_has_five_rows_of_four_frames():
    path = Path(__file__).parents[1] / "assets" / "enemies" / "walker" / "sheet.svg"
    root = ET.parse(path).getroot()

    assert root.attrib["width"] == "1024"
    assert root.attrib["height"] == "1280"
    frame_svgs = [child for child in root if child.tag.endswith("svg")]
    assert len(frame_svgs) == 20
    assert "idle, move, telegraph, attack, hurt" in "".join(root.itertext())


def test_all_fifteen_original_enemy_sheets_are_packaged_on_the_shared_template():
    asset_root = Path(__file__).parents[1] / "assets" / "enemies"

    for enemy_type in ENEMY_TYPES:
        path = asset_root / enemy_type / "sheet.svg"
        assert path.is_file(), f"Missing original {enemy_type} sprite sheet"
        root = ET.parse(path).getroot()

        assert root.attrib["width"] == "1024"
        assert root.attrib["height"] == "1280"
        frames = [child for child in root if child.tag.endswith("svg")]
        assert len(frames) == 20
        assert "idle, move, telegraph, attack, hurt" in "".join(root.itertext())


from types import SimpleNamespace

import pygame

from orca_game.enemy_sprites import (
    WORLD_FILTERS,
    apply_enemy_colour_filter,
    enemy_filter_parameters,
)


def test_world_enemy_filters_match_javascript_world_index_table():
    for world_index, expected in enumerate(WORLD_FILTERS):
        level = world_index * 3 + 1
        assert enemy_filter_parameters(level, "easy") == (*expected, 1.0)


def test_hard_mode_composes_saturation_and_contrast_with_world_tint():
    assert enemy_filter_parameters(1, "hard") == (0.0, 1.35, 1.1)
    assert enemy_filter_parameters(7, "hard") == (165.0, 1.35, 1.1)
    assert enemy_filter_parameters(19, "hard") == (-65.0, 1.35, 1.1)


def test_enemy_colour_filter_preserves_alpha_and_leaves_world_one_easy_unchanged():
    pygame.init()
    source = pygame.Surface((1, 1), pygame.SRCALPHA)
    source.set_at((0, 0), (180, 90, 40, 123))

    unchanged = apply_enemy_colour_filter(source, 1, "easy")
    tinted = apply_enemy_colour_filter(source, 4, "easy")
    hard = apply_enemy_colour_filter(source, 4, "hard")

    assert unchanged is source
    assert tinted.get_at((0, 0)).a == 123
    assert hard.get_at((0, 0)).a == 123
    assert tinted.get_at((0, 0))[:3] != source.get_at((0, 0))[:3]
    assert hard.get_at((0, 0))[:3] != tinted.get_at((0, 0))[:3]
