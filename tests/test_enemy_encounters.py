"""Requirements referenced by this module: OG-ENEMY-002, OG-ENEMY-003, OG-BOSS-002, OG-BOSS-003, OG-BOSS-004, OG-ENEMY-007."""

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



def test_extended_course_spawn_points_increase_section_density():
    source = create_campaign_level(1)
    points = source.enemy_spawn_points
    extended = replace(source, enemy_spawn_points=tuple(points[i % len(points)] for i in range(8)))
    system = WalkerSystem(extended, rng=FixedRandom(0.99))
    assert len(system.enemies) == 8


def test_shooter_uses_fixed_facing_without_consuming_direction_rng():
    class SequenceRandom:
        def __init__(self):
            self.values = iter((0.11, 0.22, 0.33))

        def random(self):
            return next(self.values)

    system = WalkerSystem(create_campaign_level(4), rng=FixedRandom())
    system.rng = SequenceRandom()
    shooter = system._create_enemy("shooter", 91, 250, 300, system.level.platforms[0])

    assert shooter.direction == 1
    assert shooter.elapsed == pytest.approx(0.11 * math.tau)
    assert shooter.fireTimer == pytest.approx(0.6 + 0.22)
    assert next(system.rng.values) == pytest.approx(0.33)


def test_coop_ai_targets_the_nearest_player_for_undertow_lunge():
    system, platform, _ = make_enemy_system()
    eel = system._create_enemy("undertowEel", 501, 180, 300, platform)
    eel.lungeCooldown = 0
    system.enemies = [eel]
    player_one = Player(x=900, y=100)
    player_two = Player(x=190, y=300)

    system.update(0, (player_one, player_two), system.level.platforms)

    assert eel.lungeState == "windup"
    assert eel.lungeTargetX == pytest.approx(player_two.center_x)
    assert eel.lungeTargetY == pytest.approx(player_two.center_y)


def test_contact_event_targets_player_two_and_applies_hard_damage_amount():
    system = WalkerSystem(create_campaign_level(1), difficulty="hard", rng=FixedRandom())
    enemy = system._create_enemy("walker", 601, 200, 300, system.level.platforms[0])
    system.enemies = [enemy]
    player_one = Player(x=900, y=100)
    player_two = Player(x=enemy.x, y=enemy.y)

    events = system.update(0, (player_one, player_two), system.level.platforms)

    assert len(events) == 1
    assert events[0].kind == "contact"
    assert events[0].player is player_two
    assert events[0].damage == 2


def test_enemy_projectile_skips_invulnerable_player_one_and_hits_player_two():
    system = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
    player_one = Player(x=100, y=100, invulnerability_seconds=0.5)
    player_two = Player(x=100, y=100)
    system.projectiles.append(EnemyProjectile(
        x=player_one.center_x, y=player_one.center_y, vx=0, vy=0, damage=2
    ))

    events = system.update(0, (player_one, player_two), system.level.platforms)

    assert len(events) == 1
    assert events[0].kind == "projectile"
    assert events[0].player is player_two
    assert events[0].damage == 2
    assert not system.projectiles


def test_enemy_call_pulse_only_nudges_reactive_small_fish():
    system, platform, _ = make_enemy_system()
    flyer = system._create_enemy("flyer", 701, 180, 300, platform)
    shooter = system._create_enemy("shooter", 702, 180, 300, platform)
    system.enemies = [flyer, shooter]

    affected = system.apply_call_pulse(flyer.center_x, flyer.center_y)

    assert affected == 1
    assert flyer.pressureStunMs == pytest.approx(200)
    assert flyer.pressureVx < 0
    assert shooter.pressureStunMs == 0


def test_pressure_burst_stuns_only_enemies_inside_the_forward_cone():
    system, platform, _ = make_enemy_system()
    inside = system._create_enemy("walker", 801, 240, 300, platform)
    outside = system._create_enemy("walker", 802, 90, 500, platform)
    system.enemies = [inside, outside]

    affected = system.apply_pressure_burst(
        100, 310, 400, (1.0, 0.0), half_angle=0.3, strength=300
    )

    assert affected == 1
    assert inside.pressureStunMs == pytest.approx(550)
    assert inside.pressureVx == pytest.approx(345)
    assert outside.pressureStunMs == 0


def test_pressure_stun_suspends_patrol_and_damps_knockback_velocity():
    system, platform, _ = make_enemy_system()
    enemy = system._create_enemy("walker", 901, 200, 300, platform)
    system.enemies = [enemy]
    enemy.pressureStunMs = 200
    enemy.pressureVx = 100
    before_x = enemy.x
    before_y = enemy.y

    system.update(0.1, Player(x=1000, y=100), system.level.platforms)

    assert enemy.x == pytest.approx(before_x + 10)
    assert enemy.y == pytest.approx(before_y)
    assert enemy.pressureStunMs == pytest.approx(100)
    assert enemy.pressureVx == pytest.approx(100 * math.exp(-0.5))



def test_undertow_eel_checks_lunge_range_after_patrol_step():
    system, platform, _ = make_enemy_system()
    eel = system._create_enemy("undertowEel", 1001, 180, 300, platform)
    eel.direction = 1
    eel.lungeCooldown = 0
    system.enemies = [eel]
    # The diver begins just outside 330 px and moves inside range after eel patrol.
    target = Player(x=498, y=300)

    system.update(0.1, target, system.level.platforms)

    assert eel.lungeState == "windup"
    assert eel.x > 180


def test_enemy_projectile_remains_damaging_after_its_source_enemy_dies():
    system = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
    source_enemy = system.enemies[0]
    source_enemy.dead = True
    player = Player(x=200, y=100)
    system.projectiles.append(EnemyProjectile(
        x=player.center_x, y=player.center_y, vx=0, vy=0
    ))

    events = system.update(0, player, system.level.platforms)

    assert len(events) == 1
    assert events[0].kind == "projectile"
    assert events[0].player is player
    assert not system.projectiles



def test_hard_contact_damage_removes_two_shared_lives_in_game():
    from orca_game.game import Game

    game = Game(1, difficulty="hard", coop=True)
    game.player.invulnerability_seconds = 0
    game.partner.invulnerability_seconds = 0

    assert game._take_damage("shooter", game.partner, amount=2)
    assert game.lives == 1
    assert game.partner.invulnerability_seconds == pytest.approx(1.1)


def test_old_encounter_snapshots_restore_with_defaults_for_new_enemy_fields():
    system = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
    system.projectiles.append(EnemyProjectile(100, 100, 20, -10))
    snapshot = system.resume_state()
    for enemy in snapshot["enemies"]:
        enemy.pop("pressureStunMs")
        enemy.pop("pressureVx")
        enemy.pop("pressureVy")
    for projectile in snapshot["projectiles"]:
        projectile.pop("gravity")

    restored = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
    assert restored.validate_resume_state(snapshot)
    restored.restore_resume_state(snapshot)
    assert all(enemy.pressureStunMs == 0 for enemy in restored.enemies)
    assert restored.projectiles[0].gravity == 0


def test_shooter_aims_left_using_source_x_origin_when_player_is_left():
    system, platform, _ = make_enemy_system()
    shooter = system._create_enemy("shooter", 1002, 300, 180, platform)
    shooter.fireTimer = 0
    player = Player(x=80, y=180)

    system._update_attacks(shooter, 0, player)

    assert len(system.projectiles) == 1
    assert system.projectiles[0].vx < 0



def test_undertow_eel_lunge_cooldown_pauses_outside_cruise_state():
    system, platform, player = make_enemy_system()
    eel = system._create_enemy("undertowEel", 1101, 180, 300, platform)
    eel.lungeState = "windup"
    eel.lungeTimer = 1.0
    eel.lungeCooldown = 1.4

    system._update_aerial_enemy(eel, 0.1, player)

    assert eel.lungeState == "windup"
    assert eel.lungeTimer == pytest.approx(0.9)
    assert eel.lungeCooldown == pytest.approx(1.4)


def test_enemy_public_input_boundaries_fail_closed():
    level = create_campaign_level(1)
    system = WalkerSystem(level, rng=FixedRandom())
    player = Player(x=100, y=100)

    with pytest.raises(ValueError, match="Unknown difficulty"):
        WalkerSystem(level, difficulty=[])
    with pytest.raises(ValueError, match="delta and gravity"):
        system.update(float("nan"), player, level.platforms)

    assert system.apply_call_pulse(float("nan"), 100) == 0
    assert system.apply_pressure_burst(
        100, 100, 200, (0, 0), strength=300
    ) == 0
    assert system.apply_pressure_burst(
        100, 100, 200, (1, 0), half_angle=float("nan"), strength=300
    ) == 0
    assert system.hit_by_projectile(100, 100, damage=-1) == (False, False)
    assert system.hit_by_projectile(float("nan"), 100) == (False, False)
    assert system.hit_by_projectile(100, 100, damage=101) == (False, False)
    assert system.apply_pressure_burst(
        100, 100, 200, (1, 0), strength=300, interrupt_strength=1.5
    ) == 0

    with pytest.raises(ValueError, match="finite authored values"):
        system.spawn_minion("walker", float("nan"), 100)
    with pytest.raises(ValueError, match="patrol bounds"):
        system.spawn_minion("walker", 100, 100, (200, 100))


def test_enemy_resume_rejects_unknown_ai_states_and_invalid_geometry():
    system = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
    snapshot = system.resume_state()
    snapshot["enemies"][0]["biteState"] = "teleport"
    assert not system.validate_resume_state(snapshot)

    snapshot = system.resume_state()
    snapshot["enemies"][0]["width"] = 0
    assert not system.validate_resume_state(snapshot)

    snapshot = system.resume_state()
    snapshot["enemies"][0]["width"] = "invalid"
    assert not system.validate_resume_state(snapshot)

    snapshot = system.resume_state()
    snapshot["projectiles"] = [{
        "x": 100.0, "y": 100.0, "vx": 0.0, "vy": 0.0,
        "radius": 5.0, "damage": 1, "colour": [255, 107, 107],
        "ttl": 0.0, "alive": True, "gravity": 0.0,
    }]
    assert not system.validate_resume_state(snapshot)

    snapshot = system.resume_state()
    snapshot["projectiles"] = [{
        "x": 100.0, "y": 100.0, "vx": 0.0, "vy": 0.0,
        "radius": 5.0, "damage": 101, "colour": [255, 107, 107],
        "ttl": 1.0, "alive": True, "gravity": 0.0,
    }]
    assert not system.validate_resume_state(snapshot)


def test_boss_minion_spawn_uses_valid_solid_support_and_authored_bounds():
    system = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
    platform = system.level.platforms[0]
    minion = system.spawn_minion(
        "walker", platform.x + 20, platform.y - 30,
        (platform.x, platform.x + 100),
    )

    assert minion in system.enemies
    assert minion.id == max(enemy.id for enemy in system.enemies)
    assert minion.patrol_min == platform.x
    assert minion.patrol_max == pytest.approx(platform.x + 100)

    with pytest.raises(ValueError, match="valid finite authored values"):
        system.spawn_minion("unknown", platform.x + 20, platform.y - 30)
