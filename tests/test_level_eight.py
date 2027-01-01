"""Requirements referenced by this module: OG-L08-001, OG-ENV-001."""

import pytest

from orca_game.level_eight import (
    LEVEL_EIGHT_CURRENTS,
    LEVEL_EIGHT_ECHO_SURFACES,
    LevelEightPuzzle,
)
from orca_game.models import Player


def player_at(center_x: float, center_y: float) -> Player:
    return Player(x=center_x - 33, y=center_y - 21.5)


def test_vent_labyrinth_requires_all_four_authored_device_states():
    puzzle = LevelEightPuzzle()

    assert puzzle.progress == (0, 4)
    assert not puzzle.completed

    for device_id, x, y, target in (
        ("basalt-baffle-a", 780, 340, 1),
        ("basalt-baffle-b", 2180, 340, 3),
        ("crystal-regulator", 3300, 330, True),
        ("rift-vent", 4080, 340, 2),
    ):
        player = player_at(x, y)
        if device_id == "crystal-regulator":
            puzzle.interact(player)
        else:
            for _ in range(int(target)):
                puzzle.interact(player)
        assert puzzle.states[device_id] == target

    assert puzzle.completed
    assert puzzle.progress == (4, 4)


def test_rotatable_baffles_cycle_through_four_positions_and_can_be_corrected():
    puzzle = LevelEightPuzzle()
    player = player_at(780, 340)

    assert puzzle.interact(player).endswith("position 1.")
    assert puzzle.states["basalt-baffle-a"] == 1
    assert "position 2" in puzzle.interact(player)
    assert "position 3" in puzzle.interact(player)
    assert "position 0" in puzzle.interact(player)
    assert puzzle.states["basalt-baffle-a"] == 0


def test_each_current_requires_its_exact_authored_device_state():
    puzzle = LevelEightPuzzle()
    cases = (
        (player_at(900, 350), "basalt-baffle-a", 1, 110),
        (player_at(2200, 350), "basalt-baffle-b", 3, -120),
        (player_at(3300, 350), "crystal-regulator", True, 135),
    )

    for player, device_id, active_value, expected_vx in cases:
        puzzle.update_currents(player)
        assert player.current_flow_x == 0
        puzzle.states[device_id] = active_value
        puzzle.update_currents(player)
        assert player.current_flow_x == expected_vx
        assert player.current_flow_y == 0

    outside = player_at(1450, 350)
    puzzle.update_currents(outside)
    assert outside.current_flow_x == 0
    assert outside.current_flow_y == 0


def test_level_eight_sonar_reports_only_in_range_authored_material_surfaces():
    puzzle = LevelEightPuzzle()

    assert len(LEVEL_EIGHT_ECHO_SURFACES) == 3
    assert {surface.material for surface in LEVEL_EIGHT_ECHO_SURFACES} == {
        "absorbing", "hollow", "stone"
    }
    assert puzzle.sonar(player_at(1075, 330)) == (
        "vent-maze-basalt", "vent-hollow-channel"
    )
    assert puzzle.sonar(player_at(5000, 500)) == ()
    assert "No echo surfaces" in puzzle.last_hint


def test_interaction_outside_device_radius_does_not_change_puzzle_state():
    puzzle = LevelEightPuzzle()
    before = dict(puzzle.states)

    message = puzzle.interact(player_at(100, 100))

    assert "Swim closer" in message
    assert puzzle.states == before
    assert puzzle.progress == (0, 4)



def test_sonar_retains_material_signatures_for_visible_surface_rendering():
    puzzle = LevelEightPuzzle()

    puzzle.sonar(player_at(1075, 330))

    assert {surface_id for surface_id, _material, _distance in puzzle.last_echoes} == {
        "vent-maze-basalt", "vent-hollow-channel"
    }
    assert {material for _surface_id, material, _distance in puzzle.last_echoes} == {
        "absorbing", "hollow"
    }
    assert puzzle.revealed_surfaces == {
        "vent-maze-basalt", "vent-hollow-channel"
    }


def test_game_composes_level_eight_with_vent_labyrinth_puzzle_and_runtime_controls():
    from orca_game.game import Game

    game = Game(level_number=8)

    assert game.world.number == 8
    assert isinstance(game.puzzle, LevelEightPuzzle)
    assert game.boss_arena is None
    assert game.puzzle.progress == (0, 4)


def test_required_states_and_current_gates_do_not_alias_boolean_and_integer_values():
    puzzle = LevelEightPuzzle()
    expected = {
        "basalt-baffle-a": 1,
        "basalt-baffle-b": 3,
        "crystal-regulator": True,
        "rift-vent": 2,
    }
    puzzle.states.update(expected)
    assert puzzle.completed
    assert puzzle.progress == (4, 4)

    puzzle.states["basalt-baffle-a"] = True
    assert not puzzle.completed
    assert puzzle.progress == (3, 4)
    west = player_at(900, 350)
    puzzle.update_currents(west)
    assert west.current_flow_x == 0.0
    device = next(item for item in puzzle.devices if item.id == "basalt-baffle-a")
    puzzle.interact(player_at(device.x, device.y))
    assert puzzle.states["basalt-baffle-a"] is True
    assert "invalid saved orientation" in puzzle.last_hint.lower()

    puzzle.states.update(expected)
    puzzle.states["crystal-regulator"] = 1
    assert not puzzle.completed
    assert puzzle.progress == (3, 4)
    regulator = player_at(3300, 350)
    puzzle.update_currents(regulator)
    assert regulator.current_flow_x == 0.0
