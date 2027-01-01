"""Requirements referenced by this module: OG-ENEMY-001, OG-ENEMY-003, OG-ENEMY-005, OG-GAME-008."""

from orca_game.game import Game
from orca_game.models import Projectile


def test_game_starts_with_four_walker_encounters():
    game = Game()

    assert len(game.walkers.living()) == 4


def test_game_scores_walker_defeats_from_projectiles():
    game = Game()
    enemy = game.walkers.enemies[0]
    target_x = enemy.x + enemy.width / 2
    target_y = enemy.y + enemy.height / 2

    game.projectiles.append(Projectile(target_x, target_y, 0))
    game._update_projectiles(0)
    assert enemy.hp == 1
    assert game.score == 0

    game.projectiles.append(Projectile(target_x, target_y, 0))
    game._update_projectiles(0)
    assert enemy.dead
    assert game.score == 250


def test_stomping_a_walker_awards_score_and_bounces_the_player():
    game = Game()
    enemy = game.walkers.enemies[0]
    game.player.x = enemy.x
    game.player.y = enemy.y - game.player.height + 2
    game.player.vy = 30

    game._step(0)

    assert enemy.dead
    assert game.score == 250
    assert game.player.vy == -300
