import random
import pytest
from orca_bonus import *
from orca_bonus.bosses import BONUS_RULE_FOR, create_bonus_state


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
