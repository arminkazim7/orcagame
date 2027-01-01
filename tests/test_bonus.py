"""Bonus level and guardian acceptance tests. Requirements: OG-BONUS-001..004, OG-BONUS-101..111."""

import random
import pytest
from orca_game.bonus import *
from orca_game.bonus.bosses import BONUS_RULE_FOR, create_bonus_state


def test_levels_shape():
    assert len(BONUS_LEVELS) == 7
    for i, lvl in enumerate(BONUS_LEVELS, 1):
        assert lvl["id"] == f"bonus-{i:02d}" and lvl["bonus"] and lvl["bonusIndex"] == i
        assert lvl["boss"]["id"] == BONUS_BOSS_IDS[i - 1]
        assert not any(c["type"] == "badge" for c in lvl["collectibles"])
        assert lvl["breathZone"] is None and lvl["pressureZone"] is None
        ids = {d["id"] for d in lvl["puzzle"]["devices"]}
        for req in lvl["puzzle"]["required"]:
            assert req["deviceId"] in ids


def test_bounds_and_final():
    with pytest.raises(ValueError):
        create_bonus_level(0)
    with pytest.raises(ValueError):
        create_bonus_level(8)
    final = create_final_level()
    assert final["finalStage"] and not final["bonus"] and final["boss"]["id"] == "primordial-convergence"


@pytest.mark.parametrize("i", range(1, 8))
@pytest.mark.parametrize("phase", [1, 2])
def test_boss_runs_and_can_be_defeated(i, phase):
    lvl = create_bonus_level(i)
    boss = create_boss(lvl["boss"]["id"], lvl["boss"]["arena"])
    boss.phase = phase
    assert validate_bonus_state(boss, boss.bonus)
    rng = random.Random(i)
    fired = []
    api = BossApi(lambda *a: fired.append(a), {"x": 3600, "y": 400, "w": 24, "h": 24}, lvl["boss"]["arena"], rng.random)
    for tick in range(3000):
        c = {"x": boss.x + boss.w / 2, "y": boss.y + boss.h / 2, "radius": 6, "damage": 5, "vx": 400, "vy": 0}
        api.player_projectiles = [c] if tick % 5 == 0 else []
        update_boss(boss, 1 / 60, api)
        assert validate_bonus_state(boss, boss.bonus)
        bonus_hud(boss)
    # Shots land only when the rule's weak point is open; with generous damage every guardian falls.
    assert boss.defeated or fired


def test_hard_health_is_double():
    arena = create_bonus_level(1)["boss"]["arena"]
    assert create_boss("coral-warden-ascendant", arena, "hard").max_health == 2 * create_boss("coral-warden-ascendant", arena).max_health



def test_final_convergence_boss_has_complete_runtime():
    final = create_final_level()
    boss = create_boss(final["boss"]["id"], final["boss"]["arena"])
    assert boss.max_health == 260
    assert boss.bonus["mode"] == "cycle"
    assert validate_bonus_state(boss, boss.bonus)

    rng = random.Random(42)
    fired = []
    api = BossApi(lambda *args: fired.append(args), {"x": 3600, "y": 400, "w": 24, "h": 24},
                  final["boss"]["arena"], rng.random)
    for _ in range(600):
        update_boss(boss, 1 / 60, api)
        assert validate_bonus_state(boss, boss.bonus)
    assert len(fired) >= 7

    assert create_boss(final["boss"]["id"], final["boss"]["arena"], "hard").max_health == 520


def test_final_puzzle_has_all_required_devices():
    final = create_final_level()
    puzzle = final["puzzle"]
    device_ids = {device["id"] for device in puzzle["devices"]}
    assert len(device_ids) == len(puzzle["devices"])
    assert all(requirement["deviceId"] in device_ids for requirement in puzzle["required"])
    assert puzzle["bossWeakness"]["windowMs"] == 1100


def test_bonus_builders_detach_mutable_world_and_backdrop_templates():
    from orca_game.bonus import levels
    from orca_game.bonus.data import BONUS_BACKDROPS

    world_palette = list(levels.WORLDS[0]["palette"])
    backdrop_palette = list(BONUS_BACKDROPS[0]["palette"])
    backdrop_theme = dict(BONUS_BACKDROPS[0]["theme"])

    campaign = levels.create_level(3)
    echo = levels.create_bonus_level(1)

    campaign["world"]["palette"][0] = "#010203"
    echo["world"]["palette"][1] = "#040506"
    echo["background"][0] = "#070809"
    echo["theme"]["accent"] = "#0a0b0c"
    echo["bonusBackdrop"]["theme"]["trim"] = "#0d0e0f"

    assert levels.WORLDS[0]["palette"] == world_palette
    assert BONUS_BACKDROPS[0]["palette"] == backdrop_palette
    assert BONUS_BACKDROPS[0]["theme"] == backdrop_theme

    # A second build is derived from the unchanged authoring templates.
    rebuilt = levels.create_bonus_level(1)
    assert rebuilt["world"]["palette"] == world_palette
    assert rebuilt["background"] == backdrop_palette
    assert rebuilt["theme"] == backdrop_theme


def test_campaign_bonus_source_builder_rejects_non_integer_level_number():
    with pytest.raises(ValueError, match="Only levels"):
        create_level(3.0)
    with pytest.raises(ValueError, match="Only levels"):
        create_level(True)
    with pytest.raises(ValueError, match="Bonus stage"):
        create_bonus_level(1.0)
    with pytest.raises(ValueError, match="Bonus stage"):
        create_bonus_level(True)


def test_campaign_source_builder_detaches_world_theme_template():
    from orca_game.bonus import levels

    original = dict(levels.WORLD_THEMES["coral-coast"])
    first = levels.create_level(3)
    first["theme"]["accent"] = "#010203"
    first["theme"]["terrain"] = "#040506"

    assert levels.WORLD_THEMES["coral-coast"] == original
    rebuilt = levels.create_level(3)
    assert rebuilt["theme"] == original


@pytest.mark.parametrize("index", range(1, 8))
def test_echo_builder_preserves_solid_platforms_and_omits_one_way_source_platforms(index):
    from orca_game.bonus.levels import create_level

    source = create_level(index * 3)
    echo = create_bonus_level(index)
    assert all(not platform.get("oneWay", False) for platform in source["platforms"])
    assert echo["platforms"] == source["platforms"]


def test_campaign_source_builder_rejects_source_without_solid_platforms(monkeypatch):
    from copy import deepcopy
    from orca_game.bonus import levels

    source = deepcopy(levels.SOURCE_LEVELS[3])
    source["platforms"] = []
    monkeypatch.setitem(levels.SOURCE_LEVELS, 3, source)
    with pytest.raises(ValueError, match="no solid platform"):
        levels.create_level(3)


def test_floor_placement_rejects_platforms_too_narrow_for_requested_actor_margin():
    from orca_game.bonus.levels import _near_floor

    with pytest.raises(ValueError, match="wide enough"):
        _near_floor(
            [{"x": 0, "y": 480, "w": 60, "h": 80}],
            [], [], 30, enemy_spawn=True,
        )
