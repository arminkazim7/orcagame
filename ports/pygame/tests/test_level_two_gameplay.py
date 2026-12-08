from orca_game.game import Game
from orca_game.models import Projectile


def test_game_can_start_level_two_with_its_puzzle_and_source_encounters():
    game = Game(level_number=2)

    assert game.world.number == 2
    assert game.walkers is not None
    assert len(game.walkers.living()) == 4
    assert {enemy.type for enemy in game.walkers.living()} == {"flyer"}
    assert game.puzzle.progress == (0, 6)


def test_level_two_game_completes_only_after_anemone_and_shell_objectives():
    game = Game(level_number=2)
    for device_id in ("blue-anemone", "crosscurrent-anemone", "hollow-anemone"):
        game.puzzle.states[device_id] = True
    game.puzzle.sequence_index = 3
    game.puzzle.states["garden-shell-weight"] = 2
    game.puzzle.states["shell-plate"] = True

    assert game.puzzle.progress == (5, 6)
    assert not game.puzzle.completed

    game.puzzle.states["garden-lantern"] = True
    assert game.puzzle.completed


def test_level_two_seedshots_damage_flyers_and_award_score():
    game = Game(level_number=2)
    enemy = game.walkers.enemies[0]
    assert enemy.type == "flyer"
    x = enemy.x + enemy.width / 2
    y = enemy.y + enemy.height / 2

    game.projectiles.append(Projectile(x, y, 0))
    game._update_projectiles(0)
    assert enemy.hp == 1
    assert game.score == 0

    game.projectiles.append(Projectile(x, y, 0))
    game._update_projectiles(0)
    assert enemy.dead
    assert game.score == 250


def test_game_starts_level_three_with_the_four_heart_puzzle_and_coral_warden():
    game = Game(level_number=3)

    assert game.world.number == 3
    assert game.puzzle.progress == (0, 4)
    assert game.world.boss_id == "coral-warden"
    assert game.bosses.boss is None
    assert game.boss_arena == (3300, 480, 1500, 210)
