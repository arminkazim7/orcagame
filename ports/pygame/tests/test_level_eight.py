import pytest

from orca_game.level_eight import (
    LEVEL_EIGHT_CURRENTS,
    LEVEL_EIGHT_ECHO_SURFACES,
    LevelEightPuzzle,
)
from orca_game.models import Player


def player_at(center_x: float, center_y: float) -> Player:
    return Player(x=center_x - 33, y=center_y - 21.5)


def rotate_to(puzzle: LevelEightPuzzle, device_id: str, target: int, x: float, y: float):
    player = player_at(x, y)
    for _ in range(target):
        puzzle.interact(player)
    assert puzzle.states[device_id] == target


def test_level_eight_four_device_objective_uses_authored_target_positions():
    puzzle = LevelEightPuzzle()

    rotate_to(puzzle, "basalt-baffle-a", 1, 780, 340)
    assert puzzle.progress == (1, 4)
    rotate_to(puzzle, "basalt-baffle-b", 3, 2180, 340)
    assert puzzle.progress == (2, 4)

    assert "regulator" in puzzle.interact(player_at(3300, 330)).lower()
    assert puzzle.states["crystal-regulator"] is True
    assert puzzle.progress == (3, 4)

    rotate_to(puzzle, "rift-vent", 2, 4080, 340)
    assert puzzle.completed
    assert puzzle.progress == (4, 4)


def test_rotating_devices_advance_through_orientations_and_lock_at_target():
    puzzle = LevelEightPuzzle()
    player = player_at(2180, 340)

    assert "position 1" in puzzle.interact(player)
    assert "position 2" in puzzle.interact(player)
    assert "position 3" in puzzle.interact(player)
    assert puzzle.states["basalt-baffle-b"] == 3

    # A solved device is no longer an interaction candidate.
    assert "swim closer" in puzzle.interact(player).lower()
    assert puzzle.states["basalt-baffle-b"] == 3


def test_puzzle_is_not_complete_until_all_four_authored_values_match():
    puzzle = LevelEightPuzzle()
    puzzle.states["basalt-baffle-a"] = 1
    puzzle.states["basalt-baffle-b"] = 3
    puzzle.states["crystal-regulator"] = True

    assert not puzzle.completed
    assert puzzle.progress == (3, 4)

    puzzle.states["rift-vent"] = 2
    assert puzzle.completed


@pytest.mark.parametrize(
    ("device_id", "expected", "point", "velocity"),
    [
        ("basalt-baffle-a", 1, (600, 300), 110.0),
        ("basalt-baffle-b", 3, (1900, 300), -120.0),
        ("crystal-regulator", True, (3100, 300), 135.0),
    ],
)
def test_authored_current_corridors_activate_only_at_target_state(
    device_id, expected, point, velocity
):
    puzzle = LevelEightPuzzle()
    player = player_at(*point)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0.0

    puzzle.states[device_id] = expected
    puzzle.update_currents(player)
    assert player.current_flow_x == velocity
    assert player.current_flow_y == 0.0


def test_current_flow_resets_outside_active_corridors():
    puzzle = LevelEightPuzzle()
    puzzle.states["basalt-baffle-a"] = 1
    player = player_at(600, 300)

    puzzle.update_currents(player)
    assert player.current_flow_x == 110.0

    player.x = 1500
    puzzle.update_currents(player)
    assert player.current_flow_x == 0.0
    assert player.current_flow_y == 0.0
    assert player.current_surf_multiplier == 1.0


def test_sonar_reports_only_in_range_authored_echo_surfaces_and_materials():
    puzzle = LevelEightPuzzle()

    echoes = puzzle.sonar(player_at(1080, 330))

    assert [echo["surface_id"] for echo in echoes] == [
        "vent-maze-basalt", "vent-hollow-channel"
    ]
    assert [echo["material"] for echo in echoes] == ["absorbing", "hollow"]
    assert puzzle.last_echoes == echoes

    all_surface_ids = {surface[0] for surface in LEVEL_EIGHT_ECHO_SURFACES}
    assert all_surface_ids == {
        "vent-maze-basalt", "vent-hollow-channel", "regulator-stone-return"
    }
    assert {surface[5] for surface in LEVEL_EIGHT_ECHO_SURFACES} == {
        "absorbing", "hollow", "stone"
    }


def test_level_eight_puzzle_restart_restores_all_devices_and_echo_state():
    puzzle = LevelEightPuzzle()
    puzzle.states["basalt-baffle-a"] = 1
    puzzle.states["basalt-baffle-b"] = 3
    puzzle.states["crystal-regulator"] = True
    puzzle.states["rift-vent"] = 2
    puzzle.sonar(player_at(1080, 330))

    restarted = LevelEightPuzzle()

    assert restarted.progress == (0, 4)
    assert not restarted.completed
    assert all(value is False or value == 0 for value in restarted.states.values())
    assert restarted.last_echoes == ()


def test_current_definitions_match_the_three_authored_device_conditions():
    assert [(field[6], field[7], field[4]) for field in LEVEL_EIGHT_CURRENTS] == [
        ("basalt-baffle-a", 1, 110.0),
        ("basalt-baffle-b", 3, -120.0),
        ("crystal-regulator", True, 135.0),
    ]
