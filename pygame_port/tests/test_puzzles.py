from orca_game.models import Player
from orca_game.puzzles import LivingReefPuzzle


def player_at_device(x, y):
    return Player(x=x - 33, y=y - 21.5)


def test_living_reef_requires_six_devices_and_opens_upper_seal():
    puzzle = LivingReefPuzzle()

    assert puzzle.progress == (0, 6)
    assert not puzzle.gate_open
    assert len(puzzle.platforms()) == 1

    assert "outer coral bud" in puzzle.interact(player_at_device(620, 385)).lower()
    assert puzzle.states["outer-bud"]

    assert "bubble gate" in puzzle.interact(player_at_device(850, 430)).lower()
    assert puzzle.gate_open
    assert not puzzle.platforms()


def test_dependent_devices_cannot_be_activated_out_of_order():
    puzzle = LivingReefPuzzle()

    assert "outer coral bud" in puzzle.interact(player_at_device(850, 430)).lower()
    assert "bubble-vent" not in puzzle.states


def test_shell_nursery_requires_bubble_gate():
    puzzle = LivingReefPuzzle()
    puzzle.interact(player_at_device(620, 385))

    assert "bubble gate" in puzzle.interact(player_at_device(1510, 260)).lower()
    assert "shell-organism" not in puzzle.states

    puzzle.interact(player_at_device(850, 430))
    assert "shell nursery" in puzzle.interact(player_at_device(1510, 260)).lower()
    assert puzzle.states["shell-organism"]


def test_optional_seedshot_bud_creates_timed_one_way_growth_platform():
    puzzle = LivingReefPuzzle()
    player = player_at_device(1100, 345)

    assert puzzle.shoot(player) is None
    puzzle.interact(player_at_device(620, 385))
    assert "seedshot" in puzzle.shoot(player).lower()
    assert puzzle.growth_platform_active
    assert puzzle.platforms()[-1].id == "seedshot-reef-shelf"

    puzzle.update(14)
    assert not puzzle.growth_platform_active


def test_currents_only_activate_after_their_coral_device():
    puzzle = LivingReefPuzzle()

    assert puzzle.flow_at(700, 300) == (0.0, 0.0, 1.0)
    puzzle.interact(player_at_device(620, 385))
    assert puzzle.flow_at(700, 300) == (82, -18, 1.28)


def test_all_required_devices_complete_the_level_puzzle():
    puzzle = LivingReefPuzzle()
    for device_id in puzzle.REQUIRED:
        device = next(item for item in puzzle.DEVICES if item.id == device_id)
        puzzle.interact(player_at_device(device.x, device.y))

    assert puzzle.complete
    assert puzzle.progress == (6, 6)
