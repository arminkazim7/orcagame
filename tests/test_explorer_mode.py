from orca_game.bosses import BossSystem
from orca_game.game import Game
from orca_game.models import Player
from orca_game.presentation import Presentation
from orca_game.bonus_runtime import EchoEncounter


ARENA = (3400.0, 420.0, 900.0, 210.0)


def test_explorer_is_available_in_options_and_starts_a_peaceful_campaign():
    ui = Presentation()
    assert ui.difficulties == ("easy", "hard", "explorer")
    ui.difficulty_index = ui.difficulties.index("explorer")

    game = ui.begin(level=1)

    assert game.difficulty == "explorer"
    assert game.walkers.enemies == []


def test_explorer_prevents_environmental_and_fall_damage():
    game = Game(1, difficulty="explorer")
    lives = game.lives
    game.player.y = 2_000

    assert game._take_damage("test hazard", game.player) is False
    game._check_void_fall(game.player)

    assert game.lives == lives
    assert game.deaths == 0


def test_campaign_guardian_remains_present_but_does_not_attack_in_explorer():
    system = BossSystem()
    boss = system.spawn("coral-warden", "explorer", ARENA)
    boss.attack_timer = 0
    player = Player(x=3_600, y=340)

    system.update(1 / 30, player)

    assert system.boss is boss
    assert system.projectiles == []
    assert boss.attack_count == 0


def test_echo_guardian_can_be_created_in_explorer_without_hostile_projectiles():
    encounter = EchoEncounter(1, ARENA, "explorer")
    encounter.boss.attack_timer = 0
    player = Player(x=3_600, y=340)

    assert encounter.update(1 / 30, player, [], 4_800, 840) == []
    assert encounter.projectiles == []

def test_explorer_profile_and_run_settings_are_saveable():
    from orca_game.resume_data import snapshot_game, validate_resume
    from orca_game.save_data import default_save, validate_save

    progress = default_save()
    progress["difficulty"] = "explorer"
    assert validate_save(progress) == (True, [])

    snapshot = snapshot_game(Game(1, difficulty="explorer"))
    assert snapshot["difficulty"] == "explorer"
    assert validate_resume(snapshot) == (True, "")
