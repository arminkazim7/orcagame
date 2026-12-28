from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from orca_game.bosses import BOSS_DEFINITIONS, BossSystem
from orca_game.boss_sprites import (
    BOSS_IDS, BOSS_SPRITE_IDS, STATE_ROWS, BossSpriteSheets, choose_boss_animation, choose_boss_state
)


def spawn_coral_warden():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", (3300, 480, 1500, 210))
    return system, boss


def test_all_seven_original_campaign_boss_sheets_are_packaged():
    root_dir = Path(__file__).parents[1] / "assets" / "bosses"
    assert set(BOSS_IDS) == set(BOSS_DEFINITIONS)
    # Seven campaign guardians, seven Echo guardians and the Convergence finale.
    assert len(BOSS_SPRITE_IDS) == len(BOSS_DEFINITIONS) + 7 + 1

    for boss_id in BOSS_SPRITE_IDS:
        path = root_dir / boss_id / "sheet.svg"
        assert path.is_file(), f"Missing original {boss_id} sprite sheet"
        root = ET.parse(path).getroot()
        assert root.attrib["width"] == "2048"
        assert root.attrib["height"] == "3072"
        frame_svgs = [child for child in root if child.tag.endswith("svg")]
        assert len(frame_svgs) == 24


def test_boss_sprite_rows_match_original_manifest():
    assert STATE_ROWS == {
        "idle": 0,
        "move": 1,
        "telegraph": 2,
        "attack": 3,
        "hurt": 4,
        "defeat": 5,
    }


def test_boss_animation_state_uses_damage_and_attack_priority():
    _, boss = spawn_coral_warden()
    assert choose_boss_state(boss) == "move"

    boss.attack_timer = 0.1
    assert choose_boss_state(boss) == "telegraph"

    boss.dash_state = {"phase": "telegraph", "timer": 0.5}
    assert choose_boss_state(boss) == "telegraph"

    boss.hit_flash = 0.1
    assert choose_boss_state(boss) == "hurt"

    boss.defeated = True
    assert choose_boss_state(boss) == "defeat"


@pytest.mark.parametrize("boss_id", BOSS_IDS)
def test_each_campaign_boss_can_be_spawned_and_has_original_sprite_metadata(boss_id):
    system = BossSystem()
    boss = system.spawn(boss_id, "easy", (3300, 480, 1500, 210))

    assert boss.id == boss_id
    assert boss.max_health == BOSS_DEFINITIONS[boss_id].easy_health
    assert boss.x >= boss.arena[0]


@pytest.mark.parametrize("boss_id", BOSS_IDS)
def test_hard_mode_boss_health_is_exactly_double_easy(boss_id):
    system = BossSystem()
    easy = system.spawn(boss_id, "easy", (3300, 480, 1500, 210)).max_health
    hard = system.spawn(boss_id, "hard", (3300, 480, 1500, 210)).max_health

    assert hard == easy * 2


def test_boss_defeat_animation_uses_the_local_defeat_timer():
    _, boss = spawn_coral_warden()
    boss.defeated = True
    boss.defeat_timer = 0.7

    assert choose_boss_animation(boss) == ("defeat", pytest.approx(0.7))

    boss.defeat_timer = 0
    assert choose_boss_animation(boss) == ("defeat", pytest.approx(1.4))


def test_boss_attack_animation_starts_at_the_attack_window_not_global_time():
    _, boss = spawn_coral_warden()
    boss.attack_timer = boss.definition.attack_interval - 0.2

    assert choose_boss_animation(boss) == ("attack", pytest.approx(0.2))


def test_uploaded_png_atlases_are_used_for_all_available_campaign_bosses():
    root_dir = Path(__file__).parents[1] / "assets" / "bosses"
    png_bosses = {
        "coral-warden",
        "ruin-colossus",
        "abyss-emperor",
        "kelp-guardian",
        "ice-leviathan",
        "hadal-sovereign",
        "frost-jotunn",
    }
    sheets = BossSpriteSheets(root_dir)

    for boss_id in png_bosses:
        candidates = sorted((root_dir / boss_id).glob("*.png"))
        assert candidates, f"Missing uploaded PNG for {boss_id}"
        assert sheets.ready(boss_id), sheets.error_for(boss_id)
        assert len(sheets._frames[boss_id]) == 6
        assert all(len(row) == 4 for row in sheets._frames[boss_id])
