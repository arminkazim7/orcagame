from orca_game.models import Player
from orca_game.puzzle import NoPuzzle


def test_no_puzzle_adapter_is_complete_and_has_no_devices():
    puzzle = NoPuzzle()

    assert puzzle.completed
    assert puzzle.progress == (0, 0)
    assert puzzle.devices == ()
    assert puzzle.nearest(Player()) is None


def test_no_puzzle_adapter_resets_current_flow():
    puzzle = NoPuzzle()
    player = Player(current_flow_x=88, current_flow_y=-20, current_surf_multiplier=1.3)

    puzzle.update_currents(player)

    assert player.current_flow_x == 0
    assert player.current_flow_y == 0
    assert player.current_surf_multiplier == 1
