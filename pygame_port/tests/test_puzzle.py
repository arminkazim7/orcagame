from orca_game.models import Player
from orca_game.puzzle import LevelOnePuzzle


def test_level_one_devices_require_the_authored_activation_order():
    puzzle = LevelOnePuzzle()
    player = Player(x=850 - 33, y=430 - 21)

    message = puzzle.interact(player)

    assert not puzzle.states["bubble-vent"]
    assert "outer coral bud" in message.lower()

    player.x = 620 - 33
    player.y = 385 - 21
    puzzle.interact(player)
    assert puzzle.states["outer-bud"]

    player.x = 850 - 33
    player.y = 430 - 21
    puzzle.interact(player)
    assert puzzle.states["bubble-vent"]


def test_shell_nursery_requires_bubble_vent():
    puzzle = LevelOnePuzzle()
    player = Player(x=1510 - 33, y=260 - 21)

    message = puzzle.interact(player)

    assert not puzzle.states["shell-organism"]
    assert "bubble gate" in message.lower()

    puzzle.states["bubble-vent"] = True
    puzzle.interact(player)
    assert puzzle.states["shell-organism"]


def test_puzzle_completes_only_when_all_six_required_devices_are_active():
    puzzle = LevelOnePuzzle()
    assert puzzle.progress == (0, 6)
    assert not puzzle.completed

    for device_id in ("outer-bud", "bubble-vent", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud"):
        puzzle.states[device_id] = True

    assert puzzle.progress == (6, 6)
    assert puzzle.completed


def test_currents_activate_only_after_their_linked_device():
    puzzle = LevelOnePuzzle()
    player = Player(x=800, y=300)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    assert player.current_surf_multiplier == 1

    puzzle.states["outer-bud"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 82
    assert player.current_flow_y == -18
    assert player.current_surf_multiplier == 1.28


def test_optional_seedshot_bud_requires_outer_bud_and_expires_after_fourteen_seconds():
    puzzle = LevelOnePuzzle()

    assert not puzzle.activate_seedshot_bud()
    assert not puzzle.states["seedshot-bud"]

    puzzle.states["outer-bud"] = True
    assert puzzle.activate_seedshot_bud()
    assert puzzle.states["seedshot-bud"]

    puzzle.update(13.9)
    assert puzzle.states["seedshot-bud"]
    puzzle.update(0.2)
    assert not puzzle.states["seedshot-bud"]
