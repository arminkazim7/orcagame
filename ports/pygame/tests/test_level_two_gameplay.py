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

def test_level_two_whistle_resonance_crystal_requires_blue_anemone_and_range():
    game = Game(level_number=2)
    puzzle = game.puzzle
    player = game.player
    player.x, player.y = 1420 - player.width / 2, 292 - player.height / 2

    puzzle.emit_call(player, "whistle", 0)
    assert not puzzle.states["garden-resonator"]

    puzzle.states["blue-anemone"] = True
    for _ in range(6):  # update() clamps each step to 0.1 s
        puzzle.update(0.1, player)
    puzzle.emit_call(player, "whistle", 0)
    assert puzzle.states["garden-resonator"]


def test_level_two_glowfish_school_can_latch_creature_plate_and_reveal_cache():
    game = Game(level_number=2)
    puzzle = game.puzzle
    game.player.x, game.player.y = 3650 - game.player.width / 2, 420 - game.player.height / 2
    puzzle.school_x, puzzle.school_y = 3650, 420
    puzzle.school_follow_seconds = 1.0

    for _ in range(4):  # update() clamps each step to 0.1 s; the plate needs 0.5 s
        puzzle.update(0.1, game.player)
    assert not puzzle.states["garden-ecosystem-plate"]
    for _ in range(2):
        puzzle.update(0.1, game.player)
    assert puzzle.states["garden-ecosystem-plate"]
    assert not puzzle.states["garden-ecosystem-cache"]

    game.player.x, game.player.y = 4050 - game.player.width / 2, 220 - game.player.height / 2
    assert puzzle.interact(game.player) == "Glowfish garden cache opened!"
    assert puzzle.states["garden-ecosystem-cache"]


def test_level_two_whistle_calls_glowfish_school_to_follow_player_temporarily():
    game = Game(level_number=2)
    puzzle = game.puzzle
    start = (puzzle.school_x, puzzle.school_y)

    assert puzzle.emit_call(game.player, "whistle", 0)
    assert puzzle.school_follow_seconds == 8.0
    puzzle.update(0.1, game.player)

    assert (puzzle.school_x, puzzle.school_y) != start
    assert puzzle.school_follow_seconds == 7.9


def test_level_two_harmony_cache_requires_different_players_and_matching_calls():
    game = Game(level_number=2, coop=True)
    puzzle = game.puzzle
    assert puzzle.emit_call(game.player, "whistle", 0)
    assert puzzle.emit_call(game.partner, "pulse", 1)
    puzzle.update(1 / 60, game.player, game.partner)

    assert puzzle.states["garden-harmony-cache"]


def test_level_two_solo_harmony_release_opens_optional_cache():
    game = Game(level_number=2)
    puzzle = game.puzzle
    game.player.x, game.player.y = 1680 - game.player.width / 2, 330 - game.player.height / 2

    assert puzzle.interact(game.player) == "Solo harmony release opens the harmony cache!"
    assert puzzle.states["garden-harmony-fallback"]
    assert puzzle.states["garden-harmony-cache"]


def test_level_two_optional_content_never_changes_required_route_progress():
    game = Game(level_number=2)
    puzzle = game.puzzle
    before = puzzle.progress

    puzzle.states["garden-resonator"] = True
    puzzle.states["garden-ecosystem-plate"] = True
    puzzle.states["garden-ecosystem-cache"] = True
    puzzle.states["garden-harmony-cache"] = True

    assert puzzle.progress == before == (0, 6)
    assert not puzzle.completed

def test_level_two_authored_school_route_crosses_creature_plate_without_player_push():
    game = Game(level_number=2)
    puzzle = game.puzzle
    for device_id in ("blue-anemone", "crosscurrent-anemone", "shell-plate", "hollow-anemone"):
        puzzle.states[device_id] = True

    for _ in range(240):
        puzzle.update(0.1)

    assert puzzle.states["garden-ecosystem-plate"]
    assert not puzzle.states["garden-ecosystem-cache"]


def test_level_two_duet_rejects_two_calls_from_the_same_player():
    game = Game(level_number=2, coop=True)
    puzzle = game.puzzle

    assert puzzle.emit_call(game.player, "whistle", 0)
    for _ in range(6):  # update() clamps each step to 0.1 s
        puzzle.update(0.1, game.player, game.partner)
    assert puzzle.emit_call(game.player, "pulse", 0)
    puzzle.update(1 / 60, game.player, game.partner)

    assert not puzzle.states["garden-harmony-cache"]

def test_level_two_keyboard_bindings_allow_player_two_to_complete_harmony_duet():
    game = Game(level_number=2, coop=True)
    game.input.press_key("v")
    game._try_calls()
    game.partner_input.press_key("1")
    game._try_calls(game.partner, game.partner_input, actor_index=1)
    game.puzzle.update(1 / 60, game.player, game.partner)

    assert game.puzzle.states["garden-harmony-cache"]


def test_pearl_shell_moves_continuously_under_swimmer_push_and_latches_its_plate():
    game = Game(level_number=2)
    puzzle = game.puzzle
    start_x = puzzle.object_positions["garden-shell-weight"]["x"]
    player = game.player
    for _ in range(3):
        puzzle.states["crosscurrent-anemone"] = True
        player.x = puzzle.object_positions["garden-shell-weight"]["x"] - player.width + 10
        player.y = puzzle.object_positions["garden-shell-weight"]["y"] - player.height / 2
        player.vx = 180.0
        puzzle.update(1 / 60, player)
        assert puzzle.object_positions["garden-shell-weight"]["x"] > start_x
        start_x = puzzle.object_positions["garden-shell-weight"]["x"]
    for _ in range(120):
        player.x = puzzle.object_positions["garden-shell-weight"]["x"] - player.width + 10
        player.y = puzzle.object_positions["garden-shell-weight"]["y"] - player.height / 2
        player.vx = 180.0
        puzzle.update(1 / 60, player)
        if puzzle.states["shell-plate"]:
            break
    assert puzzle.states["shell-plate"] is True
    assert puzzle.shell_position == 2
