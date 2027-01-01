"""Requirements referenced by this module: OG-L03-001, OG-GAME-005."""

import pytest

from orca_game.bosses import BossProjectile
from orca_game.game import Game
from orca_game.models import Player, Projectile


def test_level_three_sonar_reveals_echo_shell_and_interaction_awakens_it():
    game = Game(level_number=3)
    game.player = Player(x=2967, y=318.5)

    game.input.press_key("q")
    game._try_sonar()
    assert "deep-echo-shell" in game.puzzle.revealed

    game.input.release_key("q")
    game.player = Player(x=3167, y=318.5)
    game.input.press_key("e")
    game._try_interact()
    assert not game.puzzle.states["deep-echo-shell"]

    game.puzzle.states["tide-heart"] = True
    game.puzzle.states["glow-heart"] = True
    game.interact_was_held = False
    game._try_interact()
    assert game.puzzle.states["deep-echo-shell"]


def test_coral_warden_spawns_only_after_all_four_hearts_and_arena_entry():
    game = Game(level_number=3)
    game.player.x = 3_300

    game._start_boss_if_ready()
    assert game.bosses.boss is None
    assert not game.boss_started

    for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
        game.puzzle.states[device_id] = True

    game.player.x = 2_500
    game._start_boss_if_ready()
    assert game.bosses.boss is None

    game.player.x = 3_300
    game._start_boss_if_ready()
    assert game.bosses.boss is not None
    assert game.bosses.boss.id == "coral-warden"
    assert game.bosses.boss.health == 32
    assert game.boss_started


def test_coral_warden_blocks_exit_until_defeat_animation_finishes():
    game = Game(level_number=3)
    for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
        game.puzzle.states[device_id] = True

    game.player.x = 3_300
    game._start_boss_if_ready()
    boss = game.bosses.boss
    assert boss is not None

    exit_x, exit_y, _, _ = game.world.exit_bounds
    game.player.x, game.player.y = exit_x, exit_y
    game._check_exit()
    assert not game.level_complete

    assert game.bosses.damage(boss.max_health)
    game._check_exit()
    assert not game.level_complete

    for _ in range(90):
        game.bosses.update(1 / 60, game.player)

    assert game.bosses.defeated
    game._check_exit()
    assert game.level_complete


def test_player_seedshot_damages_coral_warden_when_boss_is_active():
    game = Game(level_number=3)
    for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
        game.puzzle.states[device_id] = True

    game.player.x = 3_300
    game._start_boss_if_ready()
    boss = game.bosses.boss
    assert boss is not None
    game.projectiles.append(Projectile(boss.center_x, boss.center_y, 0))

    game.bosses.update(
        1 / 60,
        Player(x=100, y=100),
        game.projectiles,
        world_width=game.world.width,
        world_height=game.world.height,
    )

    assert boss.health == boss.max_health - 1
    assert not game.projectiles[0].alive


def test_coral_warden_projectile_uses_lives_and_bubble_protection():
    game = Game(level_number=3)
    for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
        game.puzzle.states[device_id] = True

    game.player.invulnerability_seconds = 0
    game.player.protection_hits = 1
    game.player.active_power_up = "bubble-shell"
    game.bosses.spawn("coral-warden", "easy", game.boss_arena)
    game.bosses.projectiles.append(
        BossProjectile(
            x=game.player.center_x,
            y=game.player.center_y,
            vx=0,
            vy=0,
            damage=2,
            gravity=0,
            colour=(255, 112, 67),
        )
    )

    game.update(1 / 60)

    assert game.lives == 3
    assert game.player.protection_hits == 0
    assert game.player.invulnerability_seconds > 0
    assert not game.bosses.projectiles



def test_game_requires_sonar_exposure_before_coral_warden_takes_seedshot_damage():
    game = Game(level_number=3)
    for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
        game.puzzle.states[device_id] = True
    game.player.x = 3_300
    game._start_boss_if_ready()
    boss = game.bosses.boss
    assert boss is not None

    blocked_shot = Projectile(boss.center_x, boss.center_y, 0)
    game.projectiles.append(blocked_shot)
    game._step(1 / 60)
    assert boss.health == boss.max_health
    assert not blocked_shot.alive
    assert not game.projectiles

    game.input.press_key("q")
    game._try_sonar()
    assert game.puzzle.is_boss_vulnerable()
    game.input.release_key("q")

    game.projectiles.append(Projectile(boss.center_x, boss.center_y, 0))
    game._step(1 / 60)
    assert boss.health == boss.max_health - 1
