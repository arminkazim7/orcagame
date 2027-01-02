"""Requirements referenced by this module: OG-BOSS-001, OG-BOSS-002, OG-BOSS-003, OG-BOSS-004, OG-BOSS-005, OG-BOSS-006."""

import math
import random

import pytest

from orca_game.bosses import (
    BOSS_DEFINITIONS,
    BOSS_DEFEAT_DURATION,
    BossProjectile,
    BossSystem,
)
from orca_game.models import Player, Projectile


ARENA = (3300.0, 480.0, 1500.0, 210.0)


def test_coral_warden_starts_with_source_dimensions_health_and_position():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)

    assert boss.name == "Coral Warden"
    assert (boss.w, boss.h) == (96, 92)
    assert boss.max_health == 32
    assert (boss.x, boss.y) == pytest.approx((4002, 388))
    assert boss.attack_timer == pytest.approx(1.32)


def test_hard_boss_health_is_exactly_double_easy():
    for boss_id, definition in BOSS_DEFINITIONS.items():
        system = BossSystem()
        easy = system.spawn(boss_id, "easy", ARENA).max_health
        hard = system.spawn(boss_id, "hard", ARENA).max_health

        assert easy == definition.easy_health
        assert hard == easy * 2


def test_coral_warden_fire_lob_launches_two_aimed_gravity_projectiles():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)
    player = Player(x=3500, y=350)

    for _ in range(40):
        system.update(1 / 30, player)

    assert len(system.projectiles) == 2
    assert all(projectile.gravity == 900 for projectile in system.projectiles)
    assert all(projectile.damage == 2 for projectile in system.projectiles)
    assert all(projectile.colour == (255, 112, 67) for projectile in system.projectiles)
    assert all(projectile.vy < 0 for projectile in system.projectiles)


def test_coral_warden_phase_two_fires_three_fireballs_and_attacks_faster():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)
    player = Player(x=3500, y=350)
    system.damage(16)
    boss.attack_timer = 0

    system.update(1 / 60, player)

    assert boss.phase == 2
    assert len(system.projectiles) == 3
    assert boss.attack_timer == pytest.approx(2.2 * 0.65)


@pytest.mark.parametrize(
    ("boss_id", "expected_projectiles"),
    [
        ("coral-warden", 2),
        ("ruin-colossus", 5),
        ("abyss-emperor", 1),
        ("kelp-guardian", 8),
        ("ice-leviathan", 12),
        ("hadal-sovereign", 1),
        ("frost-jotunn", 5),
    ],
)
def test_all_seven_campaign_bosses_run_their_original_attack_family(
    boss_id, expected_projectiles
):
    system = BossSystem()
    boss = system.spawn(boss_id, "easy", ARENA)
    boss.attack_timer = 0
    player = Player(x=3650, y=340)

    system.update(1 / 60, player)

    assert len(system.projectiles) == expected_projectiles


def test_dash_charge_boss_uses_telegraph_then_a_bounded_dash():
    system = BossSystem()
    boss = system.spawn("abyss-emperor", "easy", ARENA)
    player = Player(x=4500, y=340)
    boss.attack_timer = 0

    system.update(1 / 60, player)
    assert boss.dash_state["phase"] == "telegraph"

    boss.attack_timer = 0
    system.update(1 / 60, player)
    assert boss.dash_state["phase"] == "dashing"

    for _ in range(120):
        system.update(1 / 60, player)

    assert ARENA[0] + 8 <= boss.x <= ARENA[0] + ARENA[2] - boss.w - 8


def test_boss_takes_seedshot_damage_and_changes_phase_at_half_health():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)
    shot = Projectile(boss.center_x, boss.center_y, 0, damage=16)

    system.update(1 / 60, Player(x=100, y=100), [shot])

    assert not shot.alive
    assert boss.health == 16
    assert boss.phase == 2


def test_enemy_boss_projectile_damages_player_and_is_removed():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)
    player = Player(x=100, y=100)
    system.projectiles.append(
        BossProjectile(
            x=player.center_x,
            y=player.center_y,
            vx=0,
            vy=0,
            damage=2,
            gravity=0,
            colour=(255, 112, 67),
        )
    )

    events = system.update(1 / 60, player)
    assert events == [("projectile", boss)]
    assert not system.projectiles


def test_boss_defeat_animation_emits_event_after_source_duration():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)

    assert system.damage(32)
    assert boss.defeated
    assert not system.defeated

    events = []
    steps = int(BOSS_DEFEAT_DURATION * 60) + 2
    for _ in range(steps):
        events.extend(system.update(1 / 60, Player()))

    assert any(event == "defeated" for event, _ in events)
    assert system.defeated



def test_boss_consumes_seedshots_while_shielded_without_taking_damage():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)
    shot = Projectile(boss.center_x, boss.center_y, 0, damage=5)

    system.update(
        1 / 60,
        Player(x=100, y=100),
        [shot],
        boss_vulnerable=False,
    )

    assert boss.health == boss.max_health
    assert not shot.alive


def test_boss_accepts_seedshots_during_sonar_exposure_window():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)
    shot = Projectile(boss.center_x, boss.center_y, 0, damage=5)

    system.update(
        1 / 60,
        Player(x=100, y=100),
        [shot],
        boss_vulnerable=True,
    )

    assert boss.health == boss.max_health - 5
    assert not shot.alive

def test_kelp_guardian_radial_volley_matches_seeded_source_angular_jitter():
    rng = random.Random(11)
    expected_rng = random.Random(11)
    system = BossSystem(rng=rng)
    boss = system.spawn("kelp-guardian", "easy", ARENA)
    boss.attack_timer = 0

    system.update(1 / 60, Player(x=3650, y=340))

    expected_angles = [
        math.tau * index / 8 + expected_rng.random() * 0.2
        for index in range(8)
    ]
    actual_angles = [math.atan2(p.vy, p.vx) % math.tau for p in system.projectiles]
    assert actual_angles == pytest.approx(expected_angles)


def test_kelp_guardian_minion_side_uses_injected_source_rng():
    system = BossSystem(rng=random.Random(1))
    boss = system.spawn("kelp-guardian", "easy", ARENA)
    boss.attack_count = 2
    boss.attack_timer = 0
    spawned = []

    system.update(
        1 / 60,
        Player(x=3650, y=340),
        spawn_minion=lambda enemy_type, x, y: spawned.append((enemy_type, x, y)),
    )

    assert boss.minions_spawned == 1
    assert len(spawned) == 1
    assert spawned[0][0] == "walker"
    assert spawned[0][1] == pytest.approx(boss.x - 60)
    assert spawned[0][2] == pytest.approx(boss.y - 24)
    assert not system.projectiles


@pytest.mark.parametrize(
    ("boss_id", "expected_phase_two_projectiles"),
    [
        ("coral-warden", 3),
        ("ruin-colossus", 5),
        ("abyss-emperor", 1),
        ("kelp-guardian", 10),
        ("ice-leviathan", 24),
        ("hadal-sovereign", 1),
        ("frost-jotunn", 5),
    ],
)
def test_all_campaign_guardians_use_phase_two_attack_counts_and_cadence(
    boss_id, expected_phase_two_projectiles
):
    system = BossSystem(rng=random.Random(7))
    boss = system.spawn(boss_id, "easy", ARENA)
    system.damage((boss.max_health + 1) // 2)
    boss.attack_timer = 0

    system.update(1 / 60, Player(x=3650, y=340))

    assert boss.phase == 2
    assert len(system.projectiles) == expected_phase_two_projectiles
    assert boss.attack_timer == pytest.approx(
        boss.definition.attack_interval * 0.65
    )



@pytest.mark.parametrize(
    ("boss_id", "expected"),
    [
        ("coral-warden", ("Coral Warden", 1, 96, 92, 32, 40, 2.2, "fire-lob", (255, 112, 67), 2, 900, 260, False)),
        ("ruin-colossus", ("Ruin Colossus", 2, 84, 100, 42, 30, 2.6, "ice-spread", (159, 216, 255), 1, 0, 320, False)),
        ("abyss-emperor", ("Abyss Emperor", 3, 110, 54, 52, 55, 3.0, "dash-charge", (255, 245, 157), 1, 300, 340, False)),
        ("kelp-guardian", ("Kelp Guardian", 4, 90, 104, 62, 35, 2.4, "radial-summon", (187, 143, 206), 1, 0, 240, False)),
        ("ice-leviathan", ("Ice Leviathan", 5, 100, 110, 76, 45, 2.0, "teleport-barrage", (195, 155, 211), 2, 0, 280, False)),
        ("hadal-sovereign", ("Hadal Sovereign", 6, 116, 62, 88, 52, 1.9, "dash-charge", (101, 240, 223), 2, 150, 360, True)),
        ("frost-jotunn", ("Frost Jötunn", 7, 108, 116, 96, 28, 2.1, "ice-spread", (199, 241, 255), 2, 0, 350, False)),
    ],
)
def test_each_campaign_guardian_matches_its_authored_source_definition(boss_id, expected):
    definition = BOSS_DEFINITIONS[boss_id]
    actual = (
        definition.name,
        definition.world,
        definition.width,
        definition.height,
        definition.easy_health,
        definition.walk_speed,
        definition.attack_interval,
        definition.pattern,
        definition.projectile_colour,
        definition.projectile_damage,
        definition.projectile_gravity,
        definition.projectile_speed,
        definition.pressure_interruptible,
    )
    assert actual == expected


def test_campaign_guardian_attack_aims_at_nearest_active_coop_diver():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", ARENA)
    far_diver = Player(x=3450, y=340)
    nearest_diver = Player(x=4140, y=340)
    boss.attack_timer = 0

    system.update(1 / 60, [far_diver, nearest_diver])

    assert len(system.projectiles) == 2
    # The first lob is offset 40 px left of the aim point. A positive vx
    # proves the nearby diver on the right, rather than P1 on the left, was used.
    assert system.projectiles[0].vx > 0


def test_boss_projectile_hits_vulnerable_partner_and_preserves_authored_damage():
    system = BossSystem()
    boss = system.spawn("hadal-sovereign", "easy", ARENA)
    player_one = Player(x=100, y=100)
    player_one.invulnerability_seconds = 1.0
    player_two = Player(x=500, y=100)
    player_two.invulnerability_seconds = 0.0
    system.projectiles.append(
        BossProjectile(
            x=player_two.center_x,
            y=player_two.center_y,
            vx=0,
            vy=0,
            damage=2,
            gravity=0,
            colour=(101, 240, 223),
        )
    )

    events = system.update(1 / 60, [player_one, player_two])

    assert len(events) == 1
    assert events[0].kind == "projectile"
    assert events[0].player is player_two
    assert events[0].damage == 2
    assert not system.projectiles



@pytest.mark.parametrize("boss_id", tuple(BOSS_DEFINITIONS))
def test_each_campaign_guardian_completes_attack_phase_and_defeat_lifecycle(boss_id):
    system = BossSystem(rng=random.Random(7))
    boss = system.spawn(boss_id, "easy", ARENA)
    target = Player(x=3650, y=340)

    # Reach a live attack state before moving through the health phase boundary.
    boss.attack_timer = 0
    system.update(1 / 60, target)
    assert boss.id == boss_id
    assert boss.attack_timer > 0 or boss.dash_state is not None

    # Crossing half health enters the faster authored second phase.
    system.damage((boss.max_health + 1) // 2)
    assert boss.phase == 2

    # Defeat remains a timed animation, then emits one terminal event.
    assert system.damage(boss.health)
    assert boss.defeated
    assert not system.defeated
    events = []
    for _ in range(round(BOSS_DEFEAT_DURATION * 60) + 3):
        events.extend(system.update(1 / 60, target))
    defeated = [event for event in events if event.kind == "defeated"]
    assert len(defeated) == 1
    assert defeated[0].boss.id == boss_id
    assert system.defeated
    assert not [event for event in system.update(1 / 60, target) if event.kind == "defeated"]


def test_boss_public_inputs_require_finite_arena_and_update_values():
    system = BossSystem()
    with pytest.raises(ValueError, match="Unknown difficulty"):
        system.spawn("coral-warden", [], ARENA)
    with pytest.raises(ValueError, match="finite coordinates"):
        system.spawn("coral-warden", "easy", (0, 0, float("nan"), 300))

    boss = system.spawn("coral-warden", "easy", ARENA)
    with pytest.raises(ValueError, match="finite non-negative"):
        system.update(float("nan"), Player(x=100, y=100))
    with pytest.raises(ValueError, match="finite non-negative"):
        system.update(0.01, Player(x=100, y=100), boss_vulnerable=1)
    with pytest.raises(ValueError, match="positive integer"):
        system.damage(True)
    with pytest.raises(ValueError, match="positive integer"):
        system.damage(101)


def test_boss_projectiles_expire_beyond_left_and_top_world_edges():
    system = BossSystem()
    system.spawn("coral-warden", "easy", ARENA)
    system.projectiles = [
        BossProjectile(-60, 100, 0, 0, 1, 0, (255, 0, 0)),
        BossProjectile(100, -60, 0, 0, 1, 0, (255, 0, 0)),
    ]
    system.update(0.01, Player(x=100, y=100))
    assert system.projectiles == []


def test_boss_resume_rejects_unknown_dash_phase_and_oversized_projectiles():
    system = BossSystem()
    boss = system.spawn("abyss-emperor", "easy", ARENA)
    boss.dash_state = {"phase": "teleport", "timer": 0.2}
    snapshot = system.resume_state()
    assert not system.validate_resume_state(snapshot)

    boss.dash_state = None
    boss.phase = 2
    snapshot = system.resume_state()
    assert not system.validate_resume_state(snapshot)
    boss.phase = 1
    system.projectiles = [BossProjectile(100, 100, 0, 0, 1, 0, (255, 0, 0), radius=65)]
    snapshot = system.resume_state()
    assert not system.validate_resume_state(snapshot)


def test_boss_resume_uses_deterministic_fallback_for_rng_without_state_methods():
    class NoStateRng:
        def random(self):
            return 0.5

    system = BossSystem(rng=NoStateRng())
    snapshot = system.resume_state()
    assert system.validate_resume_state(snapshot)
    system.restore_resume_state(snapshot)


def test_boss_resume_round_trip_preserves_phase_dash_projectiles_and_rng():
    system = BossSystem(rng=random.Random(23))
    boss = system.spawn("abyss-emperor", "hard", ARENA)
    boss.attack_timer = 0.8
    boss.dash_state = {"phase": "telegraph", "timer": 0.2, "auto": False}
    system.projectiles.append(
        BossProjectile(100, 120, 45, -20, 1, 0, (187, 143, 206), radius=7, ttl=3.5)
    )
    snapshot = system.resume_state()

    restored = BossSystem(rng=random.Random(99))
    assert restored.validate_resume_state(snapshot)
    restored.restore_resume_state(snapshot)
    assert restored.resume_state() == snapshot


def test_boss_resume_rejects_projectiles_without_an_active_boss():
    system = BossSystem()
    snapshot = system.resume_state()
    snapshot["projectiles"] = [{
        "x": 100.0, "y": 100.0, "vx": 0.0, "vy": 0.0,
        "damage": 1, "gravity": 0.0, "colour": [255, 0, 0],
        "radius": 7.0, "ttl": 2.0, "alive": True,
    }]
    assert not system.validate_resume_state(snapshot)
