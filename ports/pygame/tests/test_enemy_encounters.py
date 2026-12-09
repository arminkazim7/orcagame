from dataclasses import replace
import random
import math

import pytest

from orca_game.enemies import (
    DIFFICULTY,
    ENEMY_PALETTES,
    EnemyProjectile,
    WalkerSystem,
)
from orca_game.models import Player
from orca_game.world import create_campaign_level


class FixedRandom:
    def __init__(self, value=0.1):
        self.value = value

    def random(self):
        return self.value


def level_number(number):
    return replace(create_campaign_level(1), number=number)


def test_level_one_remains_walker_only():
    system = WalkerSystem(create_campaign_level(1), rng=random.Random(7))

    assert len(system.enemies) == 4
    assert {enemy.type for enemy in system.enemies} == {"walker"}
    assert all(enemy.hp == 2 and enemy.speed == 55 for enemy in system.enemies)


def test_level_two_uses_source_flyer_distribution_and_hard_count():
    easy = WalkerSystem(level_number(2), rng=random.Random(7))
    hard = WalkerSystem(level_number(2), difficulty="hard", rng=random.Random(7))

    assert len(easy.enemies) == 4
    assert {enemy.type for enemy in easy.enemies} == {"flyer"}
    assert all(enemy.width == 24 and enemy.height == 20 for enemy in easy.enemies)
    assert all(enemy.speed == 45 and enemy.hp == 2 for enemy in easy.enemies)

    assert len(hard.enemies) == 6
    assert all(enemy.speed == 65 for enemy in hard.enemies)


@pytest.mark.parametrize(
    ("level", "roll", "expected"),
    [
        (2, 0.50, "flyer"),
        (2, 0.92, "clownfish"),
        (4, 0.50, "shooter"),
        (4, 0.80, "piranha"),
        (6, 0.30, "razorfin"),
        (6, 0.64, "angelfish"),
        (7, 0.30, "electricRay"),
        (8, 0.30, "undertowEel"),
        (9, 0.44, "swordfish"),
        (10, 0.10, "bubbleMine"),
        (12, 0.32, "lionfish"),
        (14, 0.22, "lanternfish"),
        (16, 0.11, "frostWisp"),
        (19, 0.05, "barracuda"),
    ],
)
def test_level_bands_choose_the_source_enemy_types(level, roll, expected):
    system = WalkerSystem(level_number(level), rng=FixedRandom())
    assert system._choose_type(roll) == expected


@pytest.mark.parametrize(
    "enemy_type",
    [
        "walker", "flyer", "shooter", "angelfish", "clownfish",
        "piranha", "swordfish", "barracuda", "razorfin", "lionfish",
        "lanternfish", "electricRay", "undertowEel", "bubbleMine", "frostWisp",
    ],
)
def test_all_fifteen_enemy_definitions_create_valid_runtime_entities(enemy_type):
    level = create_campaign_level(1)
    system = WalkerSystem(level, rng=FixedRandom())
    platform = level.platforms[0]

    enemy = system._create_enemy(enemy_type, 50, 180, 300, platform)

    assert enemy.type == enemy_type
    assert enemy.width > 0 and enemy.height > 0
    assert enemy.hp >= 2
    assert enemy.speed >= 0
    assert enemy.patrol_max > enemy.patrol_min
    assert enemy.palette == ENEMY_PALETTES[enemy_type]


def test_flyer_patrols_and_hovers_without_gravity():
    system = WalkerSystem(level_number(2), rng=random.Random(7))
    enemy = system.enemies[0]
    player = Player(x=4_000, y=100)
    start_x, start_y = enemy.x, enemy.y

    system.update(0.1, player, system.level.platforms)

    assert abs(enemy.x - start_x) == pytest.approx(enemy.speed * 0.1)
    assert enemy.y != pytest.approx(start_y)


def test_shooter_uses_its_fire_timer_and_emits_projectiles():
    system = WalkerSystem(level_number(4), rng=FixedRandom())
    player = Player(x=420, y=250)

    for _ in range(30):
        system.update(1 / 30, player, system.level.platforms)

    assert any(enemy.type == "shooter" for enemy in system.enemies)
    assert system.projectiles
    assert system.projectiles[0].colour == (142, 240, 142)


def test_enemy_projectile_collision_is_reported_to_the_game_owner():
    system = WalkerSystem(create_campaign_level(1))
    player = Player(x=100, y=100)
    system.projectiles.append(
        EnemyProjectile(
            x=player.center_x,
            y=player.center_y,
            vx=0,
            vy=0,
        )
    )

    events = system.update(0, player, system.level.platforms)

    assert events
    assert events[0][0] == "projectile"
    assert not system.projectiles


def test_enemy_projectiles_respect_player_invulnerability():
    system = WalkerSystem(create_campaign_level(1))
    player = Player(x=100, y=100, invulnerability_seconds=0.5)
    system.projectiles.append(
        EnemyProjectile(
            x=player.center_x,
            y=player.center_y,
            vx=0,
            vy=0,
        )
    )

    assert system.update(0, player, system.level.platforms) == []
    # Invulnerability prevents damage; the bolt remains in flight until it expires or leaves bounds.
    assert len(system.projectiles) == 1


def test_seedshot_hits_and_defeats_non_walker_enemies():
    system = WalkerSystem(level_number(2), rng=random.Random(7))
    enemy = system.enemies[0]
    assert enemy.type == "flyer"

    assert system.hit_by_projectile(enemy.x + enemy.width / 2, enemy.y + enemy.height / 2) == (True, False)
    assert system.hit_by_projectile(enemy.x + enemy.width / 2, enemy.y + enemy.height / 2) == (True, True)
    assert enemy.dead


def test_hard_mode_enemy_count_matches_javascript_math_rounding_at_final_level():
    system = WalkerSystem(level_number(21), difficulty="hard", rng=FixedRandom())
    assert len(system.enemies) == 17


def test_bubble_mine_burst_enters_attack_animation_state():
    system = WalkerSystem(level_number(10), rng=FixedRandom())
    mine = system._create_enemy(
        "bubbleMine", 999, 300, 260, system.level.platforms[0]
    )
    player = Player(x=mine.x + 10, y=mine.y + 5)
    mine.burstCooldown = 0

    system._update_attacks(mine, 1 / 60, player)

    assert mine.burstTimer > 0
    assert len(system.projectiles) == 6

def make_enemy_system():
    system = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
    platform = system.level.platforms[0]
    player = Player(x=220, y=300)
    return system, platform, player


def test_piranha_enters_short_targeted_bite_when_player_is_nearby():
    system, platform, player = make_enemy_system()
    enemy = system._create_enemy("piranha", 100, 180, 300, platform)
    enemy.biteCooldown = 0

    system._update_attacks(enemy, 1 / 60, player)

    assert enemy.biteState == "bite"
    assert enemy.biteTimer == pytest.approx(0.24)
    assert math.hypot(enemy.biteVx, enemy.biteVy) > 0


def test_swordfish_and_barracuda_enter_telegraphed_targeted_attacks():
    system, platform, player = make_enemy_system()
    swordfish = system._create_enemy("swordfish", 101, 180, 300, platform)
    barracuda = system._create_enemy("barracuda", 102, 180, 300, platform)
    swordfish.chargeCooldown = 0
    barracuda.chaseCooldown = 0

    system._update_attacks(swordfish, 1 / 60, player)
    system._update_attacks(barracuda, 1 / 60, player)

    assert swordfish.chargeState == "windup"
    assert swordfish.chargeTimer == pytest.approx(0.42)
    assert barracuda.chaseState == "windup"
    assert barracuda.chaseTimer == pytest.approx(0.5)


@pytest.mark.parametrize(
    ("enemy_type", "timer_name", "cooldown_name", "expected_projectiles"),
    [
        ("electricRay", "fireTimer", "fireCooldown", 1),
        ("lionfish", "spineTimer", "spineCooldown", 3),
        ("lanternfish", "lureTimer", "lureCooldown", 1),
        ("bubbleMine", "burstCooldown", "burstCooldown", 6),
        ("shooter", "fireTimer", "fireCooldown", 1),
    ],
)
def test_ranged_enemy_attacks_spawn_their_source_projectile_patterns(
    enemy_type, timer_name, cooldown_name, expected_projectiles
):
    system, platform, player = make_enemy_system()
    enemy = system._create_enemy(enemy_type, 200, 180, 300, platform)
    setattr(enemy, timer_name, 0)
    if enemy_type == "bubbleMine":
        enemy.burstCooldown = 0

    system._update_attacks(enemy, 1 / 60, player)

    assert len(system.projectiles) == expected_projectiles


def test_frost_wisp_blink_spawns_three_aimed_ice_shards_after_teleport():
    system, platform, player = make_enemy_system()
    enemy = system._create_enemy("frostWisp", 201, 180, 300, platform)
    enemy.blinkCooldown = 0

    system._update_aerial_enemy(enemy, 1 / 60, player)
    assert enemy.blinkState == "vanish"

    enemy.blinkTimer = 0
    system._update_aerial_enemy(enemy, 1 / 60, player)
    assert enemy.shardTimer is not None

    enemy.shardTimer = 0
    system._update_attacks(enemy, 1 / 60, player)
    assert len(system.projectiles) == 3


def test_lionfish_and_lanternfish_cooldowns_only_decrement_once_per_update():
    system, platform, player = make_enemy_system()
    lionfish = system._create_enemy("lionfish", 301, 180, 300, platform)
    lanternfish = system._create_enemy("lanternfish", 302, 180, 300, platform)
    lionfish.spineTimer = 0.5
    lanternfish.lureTimer = 0.5

    system._update_attacks(lionfish, 0.1, player)
    system._update_attacks(lanternfish, 0.1, player)

    assert lionfish.spineTimer == pytest.approx(0.4)
    assert lanternfish.lureTimer == pytest.approx(0.4)

def test_shooter_projectile_uses_source_muzzle_offset_below_sprite_top():
    system, platform, player = make_enemy_system()
    shooter = system._create_enemy("shooter", 909, 200, 180, platform)
    shooter.fireTimer = 0

    system._update_attacks(shooter, 0, player)

    assert len(system.projectiles) == 1
    projectile = system.projectiles[0]
    assert projectile.x == pytest.approx(shooter.x + shooter.width / 2)
    assert projectile.y == pytest.approx(shooter.y + 8)
    assert projectile.y != pytest.approx(shooter.center_y)

def test_bubble_mine_fixed_direction_does_not_consume_source_rng_roll():
    class SequenceRandom:
        def __init__(self):
            self.values = iter((0.1, 0.2, 0.3))

        def random(self):
            return next(self.values)

    system = WalkerSystem(level_number(10), rng=FixedRandom())
    system.rng = SequenceRandom()
    mine = system._create_enemy(
        "bubbleMine", 999, 300, 260, system.level.platforms[0]
    )

    assert mine.direction == 1
    assert mine.elapsed == pytest.approx(0.1 * math.tau)
    assert mine.burstCooldown == pytest.approx(1.7)
    assert next(system.rng.values) == pytest.approx(0.3)

@pytest.mark.parametrize("enemy_type", ["undertowEel", "bubbleMine", "frostWisp"])
def test_aerial_movers_with_grounded_source_spawn_height_stay_near_platform(enemy_type):
    level = replace(create_campaign_level(1), enemy_spawn_points=[])
    system = WalkerSystem(level, rng=FixedRandom())
    system.enemies.clear()
    system._choose_type = lambda _roll: enemy_type

    system._spawn_level_walkers()

    assert system.enemies
    assert all(enemy.type == enemy_type for enemy in system.enemies)
    assert system.enemies[0].y == pytest.approx(level.platforms[0].y - 28)
