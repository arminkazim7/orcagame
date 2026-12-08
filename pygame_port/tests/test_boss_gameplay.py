from orca_game.bosses import BossEncounter, BossProjectile
from orca_game.game import Game
from orca_game.models import Projectile


def test_coral_warden_starts_only_after_player_reaches_the_authored_arena():
    game = Game(level_number=3)

    assert game.world.boss_id == "coral-warden"
    assert game.boss_encounter is None
    assert game.puzzle.completed

    game.player.x = game.boss_trigger_x
    game.update(1 / 60)

    assert game.boss_encounter is not None
    assert game.boss_encounter.boss.id == "coral-warden"


def test_player_seedshot_damages_coral_warden_and_enters_second_phase():
    game = Game(level_number=3)
    game.boss_encounter = BossEncounter(game.boss_arena)
    boss = game.boss_encounter.boss
    boss.health = 2
    boss.max_health = 32
    game.projectiles.append(
        Projectile(boss.x + boss.width / 2, boss.y + boss.height / 2, 0)
    )

    game._update_projectiles(0)

    assert boss.health == 1
    assert boss.phase == 2
    assert game.projectiles == []


def test_coral_warden_fireball_uses_the_shared_player_damage_rules():
    game = Game(level_number=3)
    game.boss_encounter = BossEncounter(game.boss_arena)
    game.player.x, game.player.y = 3400, 400
    game.player.invulnerability_seconds = 0
    game.boss_encounter.projectiles.append(
        BossProjectile(
            x=game.player.center_x,
            y=game.player.center_y,
            vx=0,
            vy=0,
            gravity=0,
        )
    )

    game.update(1 / 60)

    assert game.lives == 1
    assert game.player.invulnerability_seconds > 0
    assert game.boss_encounter.projectiles == []


def test_level_three_exit_stays_locked_until_coral_warden_is_defeated():
    game = Game(level_number=3)
    exit_x, exit_y, _, _ = game.world.exit_bounds
    game.player.x, game.player.y = exit_x, exit_y

    game._check_exit()
    assert not game.level_complete

    game.boss_defeated = True
    game._check_exit()
    assert game.level_complete


def test_bubble_shell_absorbs_a_two_damage_coral_warden_fireball():
    game = Game(level_number=3)
    game.boss_encounter = BossEncounter(game.boss_arena)
    game.player.x, game.player.y = 3400, 400
    game.player.invulnerability_seconds = 0
    game.player.protection_hits = 1
    game.player.active_power_up = "bubble-shell"
    game.boss_encounter.projectiles.append(
        BossProjectile(
            x=game.player.center_x,
            y=game.player.center_y,
            vx=0,
            vy=0,
            gravity=0,
        )
    )

    game.update(1 / 60)

    assert game.lives == 3
    assert game.player.protection_hits == 0
    assert game.player.invulnerability_seconds > 0
    assert not game.boss_encounter.projectiles
