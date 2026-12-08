from orca_game.bonus_runtime import EchoEncounter, EchoTidalChorusPuzzle, create_echo_world
from orca_game.models import Player, Projectile
from orca_game.game import Game


def test_echo_world_is_separate_from_numbered_campaign():
    world = create_echo_world(1)
    assert world.number == 22
    assert world.id == "bonus-01"
    assert world.boss_id is None
    assert world.width == 4800
    assert world.exit_bounds[0] > 4500


def test_tidal_chorus_enforces_pearl_order_and_tracks_progress():
    puzzle = EchoTidalChorusPuzzle()
    player = Player(x=1617, y=308)  # beside pearl B
    blocked = puzzle.interact(player)
    assert "first chorus pearl" in blocked.lower()
    assert puzzle.states["echo-pearl-b"] is False

    player.x, player.y = 617, 323
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-a"] is True
    player.x, player.y = 1617, 308
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-b"] is True
    assert puzzle.progress[0] >= 2


def test_echo_guardian_rule_engine_runs_with_pygame_models():
    encounter = EchoEncounter((3300, 480, 1500, 210))
    player = Player(x=3500, y=400)
    shot = Projectile(encounter.boss.x + 10, encounter.boss.y + 10, 0)
    encounter.update(1 / 60, player, [shot], 4800, 840)
    assert encounter.boss.id == "coral-warden-ascendant"
    assert encounter.boss.health <= encounter.boss.max_health


def test_game_selects_echo_one_without_replacing_campaign():
    game = Game(bonus_stage=1)
    assert game.is_bonus is True
    assert game.world.id == "bonus-01"
    assert game.puzzle.completed is False
    assert game.boss_started is False
