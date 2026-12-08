from orca_game.flyers import FlyerSystem
from orca_game.models import Player
from orca_game.world import create_campaign_level


def test_level_two_spawns_four_source_sized_flyers_at_authored_points():
    level = create_campaign_level(2)
    flyers = FlyerSystem(level)

    assert len(flyers.enemies) == 4
    assert [(round(enemy.x), round(enemy.y)) for enemy in flyers.enemies] == [
        (300, 280), (1100, 270), (2450, 285), (4500, 325)
    ]
    assert all(enemy.width == 24 and enemy.height == 20 for enemy in flyers.enemies)
    assert all(enemy.speed == 45 for enemy in flyers.enemies)


def test_hard_mode_spawns_six_flyers_and_uses_source_speed():
    flyers = FlyerSystem(create_campaign_level(2), difficulty="hard")

    assert len(flyers.enemies) == 6
    assert all(enemy.speed == 65 for enemy in flyers.enemies)


def test_flyers_hover_and_patrol_inside_their_platform_bounds():
    level = create_campaign_level(2)
    flyers = FlyerSystem(level)
    enemy = flyers.enemies[0]
    initial_y = enemy.y

    for _ in range(60):
        flyers.update(1 / 60, Player(x=80, y=432))

    assert enemy.x != 300
    assert enemy.y != initial_y
    assert enemy.patrol_min <= enemy.x <= enemy.patrol_max - enemy.width


def test_flyer_contact_causes_damage_event_and_grace_period():
    flyers = FlyerSystem(create_campaign_level(2))
    enemy = flyers.enemies[0]
    player = Player(x=enemy.x, y=enemy.y)

    events = flyers.update(0, player)

    assert events == [("contact", enemy)]
    assert enemy.touch_cooldown == 0.6
    assert flyers.update(1 / 60, player) == []


def test_flyer_can_be_stomped_and_defeated_by_two_seedshot_hits():
    flyers = FlyerSystem(create_campaign_level(2))
    enemy = flyers.enemies[0]
    player = Player(x=enemy.x, y=enemy.y - 41, vy=30)

    events = flyers.update(0, player)

    assert events == [("stomp", enemy)]
    assert enemy.dead
    assert player.vy == -300

    another = FlyerSystem(create_campaign_level(2)).enemies[0]
    target_x = another.x + another.width / 2
    target_y = another.y + another.height / 2
    system = FlyerSystem(create_campaign_level(2))
    target = system.enemies[0]
    target_x = target.x + target.width / 2
    target_y = target.y + target.height / 2

    assert system.hit_by_projectile(target_x, target_y) == (True, False)
    assert system.hit_by_projectile(target_x, target_y) == (True, True)
    assert target.dead
