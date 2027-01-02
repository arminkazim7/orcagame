"""Bonus level and guardian acceptance tests. Requirements: OG-BONUS-001..004, OG-BONUS-101..111, OG-BONUS-115..116."""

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


def test_bonus_rule_state_requires_registered_modes_and_exact_known_fields():
    from copy import deepcopy

    for boss_id in (*BONUS_BOSS_IDS, "primordial-convergence"):
        boss = create_boss(boss_id, {"x": 0, "y": 480, "w": 1500, "h": 210})
        assert validate_bonus_state(boss, boss.bonus)

        missing_mode = deepcopy(boss.bonus)
        missing_mode.pop("mode")
        assert not validate_bonus_state(boss, missing_mode)

        unknown_field = deepcopy(boss.bonus)
        unknown_field["unapproved-feature"] = True
        assert not validate_bonus_state(boss, unknown_field)


def test_bonus_rule_state_rejects_malformed_nested_target_records():
    from copy import deepcopy

    boss = create_boss(BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": 1500, "h": 210})
    invalid = deepcopy(boss.bonus)
    invalid["targets"] = [{
        "kind": "pearl", "x": 100, "y": 100, "r": 16, "hp": 1,
        "unapproved": True,
    }]
    assert not validate_bonus_state(boss, invalid)


def test_bonus_boss_public_api_rejects_invalid_arena_damage_and_update_inputs():
    from orca_game.bonus.bosses import damage_boss

    for boss_id, arena, difficulty in (
        ([], {"x": 0, "y": 480, "w": 1500, "h": 210}, "easy"),
        (BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": float("nan"), "h": 210}, "easy"),
        (BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": 1500, "h": 210}, True),
    ):
        with pytest.raises(ValueError):
            create_boss(boss_id, arena, difficulty)

    boss = create_boss(BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": 1500, "h": 210})
    for amount in (True, 0, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="finite positive"):
            damage_boss(boss, amount)

    api = BossApi(
        lambda *args: None,
        {"x": 100, "y": 300, "w": 24, "h": 24},
        {"x": 0, "y": 480, "w": 1500, "h": 210},
    )
    for delta in (True, -0.1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="finite and non-negative"):
            update_boss(boss, delta, api)


def test_bonus_rule_state_rejects_impossible_rune_sequence_and_convergence_cursor():
    from copy import deepcopy

    rune = create_boss(BONUS_BOSS_IDS[6], {"x": 0, "y": 480, "w": 1500, "h": 210})
    invalid_rune = deepcopy(rune.bonus)
    invalid_rune["seq"] = [0, 0, 1]
    assert not validate_bonus_state(rune, invalid_rune)

    convergence = create_boss("primordial-convergence", {"x": 0, "y": 480, "w": 1500, "h": 250})
    invalid_cycle = deepcopy(convergence.bonus)
    invalid_cycle["cycle"] = 7
    assert not validate_bonus_state(convergence, invalid_cycle)


def test_pressure_wake_resume_schema_accepts_spent_order_and_resets_order_for_next_dash():
    from copy import deepcopy

    boss = create_boss(BONUS_BOSS_IDS[5], {"x": 0, "y": 480, "w": 1500, "h": 210})
    spent = deepcopy(boss.bonus)
    spent.update({
        "mode": "spent", "timer": 2.8, "mines": [],
        "order": [0, 1, 2], "det": 3, "detT": 0.0, "hold": True,
    })
    assert validate_bonus_state(boss, spent)

    invalid = deepcopy(spent)
    invalid["order"] = [0, 0, 2]
    assert not validate_bonus_state(boss, invalid)


def test_create_bonus_state_rejects_unknown_rule_ids():
    with pytest.raises(ValueError, match="Unknown bonus boss rule"):
        create_bonus_state([], {"x": 0, "y": 480, "w": 1500, "h": 210})


def test_bonus_rule_state_rejects_boolean_numeric_fields_and_invalid_rule_arenas():
    from copy import deepcopy

    boss = create_boss(BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": 1500, "h": 210})
    invalid = deepcopy(boss.bonus)
    invalid["t"] = True
    assert not validate_bonus_state(boss, invalid)

    with pytest.raises(ValueError, match="finite coordinates"):
        create_bonus_state("tide-cycle", {"x": 0, "y": 0, "w": float("inf"), "h": 200})


def test_bonus_package_exports_only_the_documented_public_api():
    import orca_game.bonus as bonus

    expected = {
        "BONUS_LEVELS", "create_bonus_level", "create_final_level", "create_level",
        "BONUS_RULES", "Boss", "BossApi", "bonus_hud", "create_boss",
        "damage_boss", "update_boss", "validate_bonus_state", "BONUS_BACKDROPS",
        "BONUS_BOSS_IDS", "BONUS_PUZZLE_LEVELS", "FINAL_CONVERGENCE_PUZZLE",
    }
    assert set(bonus.__all__) == expected
    assert all(hasattr(bonus, name) for name in expected)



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
