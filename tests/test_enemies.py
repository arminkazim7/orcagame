"""Requirements referenced by this module: OG-ENEMY-001, OG-ENEMY-002, OG-ENEMY-003, OG-ENEMY-004, OG-ENEMY-005, OG-ENEMY-006."""

from orca_game.enemies import WalkerSystem
from orca_game.models import Player, Projectile
from orca_game.world import create_campaign_level


def test_level_one_spawns_four_source_authored_reef_walkers():
    level = create_campaign_level(1)
    walkers = WalkerSystem(level)

    assert len(walkers.enemies) == 4
    assert [(round(enemy.x), round(enemy.y)) for enemy in walkers.enemies] == [
        (300, 360), (1100, 305), (2600, 380), (4500, 320)
    ]
    assert all(enemy.hp == 2 for enemy in walkers.enemies)
    assert all(enemy.speed == 55 for enemy in walkers.enemies)
    assert all(enemy.center_x == enemy.x + enemy.width / 2 for enemy in walkers.enemies)
    assert all(enemy.center_y == enemy.y + enemy.height / 2 for enemy in walkers.enemies)


def test_hard_mode_spawns_more_walkers_and_uses_source_speed():
    walkers = WalkerSystem(create_campaign_level(1), difficulty="hard")

    assert len(walkers.enemies) == 6
    assert all(enemy.speed == 80 for enemy in walkers.enemies)


def test_walkers_fall_onto_their_assigned_solid_floor_and_patrol():
    level = create_campaign_level(1)
    walkers = WalkerSystem(level)
    enemy = walkers.enemies[0]
    player = Player(x=80, y=432)

    for _ in range(120):
        walkers.update(1 / 60, player, level.platforms)

    assert enemy.y == 480 - enemy.height
    assert enemy.vy == 0
    assert 0 <= enemy.x <= 760 - enemy.width


def test_walker_contact_causes_damage_event_and_grace_period():
    level = create_campaign_level(1)
    walkers = WalkerSystem(level)
    enemy = walkers.enemies[0]
    player = Player(x=enemy.x, y=enemy.y)

    events = walkers.update(0, player, level.platforms)

    assert events == [("contact", enemy)]
    assert enemy.touch_cooldown == 0.6
    assert walkers.update(1 / 60, player, level.platforms) == []


def test_walker_can_be_defeated_by_a_stomp_from_above():
    level = create_campaign_level(1)
    walkers = WalkerSystem(level)
    enemy = walkers.enemies[0]
    player = Player(x=enemy.x, y=enemy.y - 41, vy=30)

    events = walkers.update(0, player, level.platforms)

    assert events == [("stomp", enemy)]
    assert enemy.dead
    assert enemy.hp == 0
    assert player.vy == -300


def test_walker_requires_two_seedshot_hits_and_then_dies():
    walkers = WalkerSystem(create_campaign_level(1))
    enemy = walkers.enemies[0]
    target_x = enemy.x + enemy.width / 2
    target_y = enemy.y + enemy.height / 2

    assert walkers.hit_by_projectile(target_x, target_y) == (True, False)
    assert enemy.hp == 1
    assert not enemy.dead

    assert walkers.hit_by_projectile(target_x, target_y) == (True, True)
    assert enemy.hp == 0
    assert enemy.dead


def test_projectile_that_misses_all_walkers_does_not_change_enemy_state():
    walkers = WalkerSystem(create_campaign_level(1))

    assert walkers.hit_by_projectile(4_700, 100) == (False, False)
    assert len(walkers.living()) == 4


def test_stomp_can_defeat_a_walker_during_player_invulnerability():
    level = create_campaign_level(1)
    walkers = WalkerSystem(level)
    enemy = walkers.enemies[0]
    player = Player(
        x=enemy.x,
        y=enemy.y - 41,
        vy=30,
        invulnerability_seconds=0.8,
    )

    events = walkers.update(0, player, level.platforms)

    assert events == [("stomp", enemy)]
    assert enemy.dead
