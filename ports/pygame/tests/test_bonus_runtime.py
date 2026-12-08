from orca_game.bonus_runtime import EchoEncounter, EchoPuzzle, create_echo_world
from orca_game.game import Game
from orca_game.models import Player, Projectile


def test_echo_worlds_are_separate_from_numbered_campaign():
    for stage in (1, 2, 3):
        world = create_echo_world(stage)
        assert world.number == 21 + stage
        assert world.id == f"bonus-{stage:02d}"
        assert world.boss_id is not None
        assert world.width == 4800
        assert world.exit_bounds[0] > 4500


def test_echo_one_ordered_pearl_sequence_remains_playable():
    puzzle = EchoPuzzle(1)
    player = Player(x=1617, y=308)
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-b"] is False
    player.x, player.y = 617, 323
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-a"] is True
    player.x, player.y = 1617, 308
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-b"] is True
    assert puzzle.progress[0] >= 2


def test_echo_two_foundry_requires_both_weights_and_prism_route():
    puzzle = EchoPuzzle(2)
    player = Player(x=700, y=320)
    puzzle.interact(player)
    assert puzzle.states["foundry-west-weight"] == 1
    assert puzzle.states["foundry-west-cradle"] is True
    player.x = 1600
    puzzle.interact(player)
    assert puzzle.states["resonance-switch"] is True
    player.x = 2700
    puzzle.interact(player)
    assert puzzle.states["foundry-east-weight"] == 1
    assert puzzle.states["foundry-east-cradle"] is True
    player.x = 3650
    puzzle.interact(player)
    assert puzzle.states["colossus-drum"] is True
    assert puzzle.activate_projectile(4620, 330)
    assert puzzle.states["foundry-seal-prism"] is False
    player.x = 4100
    puzzle.interact(player)
    puzzle.interact(player)
    assert puzzle.states["foundry-seal-mirror"] == 2
    assert puzzle.states["foundry-seal-prism"] is False
    assert puzzle.activate_projectile(4620, 330)
    assert puzzle.states["foundry-seal-prism"] is True
    player.x, player.y = 2900, 196
    puzzle.interact(player)
    puzzle.interact(player)
    assert puzzle.progress == (9, 9)
    assert puzzle.completed


def test_echo_three_hidden_signatures_require_sonar_and_sequence():
    puzzle = EchoPuzzle(3)
    player = Player(x=680, y=300)
    assert puzzle.nearest(player) is None
    puzzle.sonar(player)
    assert "void-signature-a" in puzzle.revealed
    puzzle.interact(player)
    assert puzzle.states["void-signature-a"] is True

    player.x = 2220
    assert puzzle.nearest(player) is None
    puzzle.sonar(player)
    puzzle.interact(player)
    assert puzzle.states["void-signature-b"] is True

    player.x = 3650
    puzzle.sonar(player)
    puzzle.interact(player)
    assert puzzle.states["void-signature-c"] is True
    player.x = 4310
    puzzle.interact(player)
    assert puzzle.states["void-heart-anchor"] is True
    assert puzzle.progress[0] == 4


def test_echo_guardian_rule_engines_are_selected_by_stage():
    player = Player(x=3500, y=400)
    for stage, expected in ((1, "coral-warden-ascendant"),
                            (2, "ruin-colossus-echo"),
                            (3, "abyss-emperor-void")):
        encounter = EchoEncounter(stage, (3300, 480, 1500, 210))
        shot = Projectile(encounter.boss.x + 10, encounter.boss.y + 10, 0)
        encounter.update(1 / 60, player, [shot], 4800, 840)
        assert encounter.boss.id == expected
        assert encounter.boss.health <= encounter.boss.max_health


def test_echo_three_void_emperor_uses_weakness_window():
    puzzle = EchoPuzzle(3)
    puzzle.states["void-heart-anchor"] = True
    puzzle.update(0.01)
    assert puzzle.is_boss_vulnerable()
    puzzle.elapsed = 2.0
    puzzle.update(0.01)
    assert not puzzle.is_boss_vulnerable()


def test_game_selects_echo_one_two_three_without_replacing_campaign():
    for stage in (1, 2, 3):
        game = Game(bonus_stage=stage)
        assert game.is_bonus is True
        assert game.world.id == f"bonus-{stage:02d}"
        assert game.puzzle.completed is False
        assert game.boss_started is False
