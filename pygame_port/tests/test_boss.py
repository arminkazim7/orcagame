import pytest

from orca_game.bosses import BossEncounter, BossProjectile
from orca_game.models import Player


ARENA = (3300, 480, 1500, 210)


def test_coral_warden_easy_and_hard_health_match_source_definition():
    easy = BossEncounter(ARENA)
    hard = BossEncounter(ARENA, difficulty="hard")

    assert easy.boss.id == "coral-warden"
    assert easy.boss.name == "Coral Warden"
    assert easy.boss.max_health == 32
    assert hard.boss.max_health == 64


def test_coral_warden_enters_phase_two_at_half_health():
    encounter = BossEncounter(ARENA)
    boss = encounter.boss

    assert encounter.hit_by_projectile(boss.x + boss.width / 2, boss.y + boss.height / 2, damage=16)
    assert boss.health == 16
    assert boss.phase == 2


def test_coral_warden_fires_two_lobbed_fireballs_in_phase_one():
    encounter = BossEncounter(ARENA)
    player = Player(x=3000, y=300)

    for _ in range(41):
        encounter.update(1 / 30, player)

    assert len(encounter.projectiles) == 2
    assert all(shot.damage == 2 for shot in encounter.projectiles)
    assert all(shot.gravity == 900 for shot in encounter.projectiles)
    assert all(shot.radius == 7 for shot in encounter.projectiles)


def test_coral_warden_fires_three_fireballs_in_phase_two():
    encounter = BossEncounter(ARENA)
    player = Player(x=3000, y=300)
    encounter.boss.health = 16
    encounter.boss.phase = 2

    for _ in range(41):
        encounter.update(1 / 30, player)

    assert len(encounter.projectiles) == 3


def test_coral_warden_projectile_hit_is_reported_once_and_removed():
    encounter = BossEncounter(ARENA)
    player = Player(x=3400, y=350)
    encounter.projectiles.append(
        BossProjectile(
            x=player.center_x,
            y=player.center_y,
            vx=0,
            vy=0,
            gravity=0,
        )
    )

    events = encounter.update(1 / 60, player)

    assert events == ["projectile"]
    assert encounter.projectiles == []


def test_coral_warden_defeat_finishes_after_collapse_animation_once():
    encounter = BossEncounter(ARENA)
    boss = encounter.boss

    assert encounter.hit_by_projectile(boss.x + 1, boss.y + 1, damage=32)
    assert boss.defeated
    assert boss.health == 0
    assert not encounter.completed

    events = []
    for _ in range(44):
        events.extend(encounter.update(1 / 30, Player(x=100, y=100)))

    assert events.count("defeated") == 1
    assert encounter.completed
    assert encounter.update(1 / 30, Player(x=100, y=100)) == []


def test_unknown_boss_difficulty_is_rejected():
    with pytest.raises(ValueError, match="Unknown difficulty"):
        BossEncounter(ARENA, difficulty="nightmare")


def test_fireballs_are_culled_by_full_level_bounds_not_boss_arena_bounds():
    encounter = BossEncounter(ARENA, world_bounds=(4_800, 840))
    player = Player(x=3_000, y=300)
    # This projectile is left of the guardian arena but still inside the authored level.
    shot = BossProjectile(x=3_150, y=300, vx=0, vy=0, gravity=0)
    encounter.projectiles.append(shot)

    encounter.update(1 / 60, player)

    assert shot in encounter.projectiles
    assert shot.alive
