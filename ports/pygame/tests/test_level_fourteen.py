from __future__ import annotations

from orca_game.game import Game
from orca_game.level_fourteen import ICE_CURRENTS, LEVEL_FOURTEEN_REQUIRED, LevelFourteenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_three_floes_must_be_moored_in_order_before_crossing_valves_open():
    puzzle = LevelFourteenPuzzle()

    puzzle.interact(at(1690, 340))
    assert puzzle.states["west-current-valve"] is False
    assert "Moor the western floe" in puzzle.last_hint

    puzzle.interact(at(900, 345))
    assert puzzle.states["west-floe"] == 1
    assert puzzle.states["west-mooring"] is True
    puzzle.interact(at(1690, 340))
    assert puzzle.states["west-current-valve"] is True

    puzzle.interact(at(2200, 345))
    assert puzzle.states["middle-floe"] == 1
    puzzle.interact(at(2860, 340))
    assert puzzle.states["middle-current-valve"] is True

    puzzle.interact(at(3500, 345))
    assert puzzle.states["east-floe"] == 1
    puzzle.interact(at(4100, 340))
    assert puzzle.states["east-current-valve"] is True
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_FOURTEEN_REQUIRED), len(LEVEL_FOURTEEN_REQUIRED))


def test_floe_positions_and_three_conditional_current_regions_match_source():
    puzzle = LevelFourteenPuzzle()
    assert puzzle.floe_position("west-floe") == (900, 345)
    puzzle.interact(at(900, 345))
    assert puzzle.floe_position("west-floe") == (1220, 345)

    player = Player(x=1300, y=320)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.states["west-current-valve"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 90
    assert len(ICE_CURRENTS) == 3


def test_optional_refraction_mirror_does_not_gate_campaign_completion():
    puzzle = LevelFourteenPuzzle()
    for x, y, valve_x in ((900, 345, 1690), (2200, 345, 2860), (3500, 345, 4100)):
        puzzle.interact(at(x, y))
        if valve_x == 2860:
            puzzle.states["west-current-valve"] = True
        if valve_x == 4100:
            puzzle.states["middle-current-valve"] = True
        puzzle.interact(at(valve_x, 340))
    assert puzzle.completed
    assert puzzle.states["refraction-mirror"] == 0


def test_optional_refraction_mirror_lights_both_authored_colour_receivers():
    puzzle = LevelFourteenPuzzle()
    puzzle.interact(at(3000, 300))
    assert puzzle.states["refraction-mirror"] == 1
    assert puzzle.states["ice-cyan-receiver"] is True
    assert puzzle.states["ice-amber-receiver"] is True
    assert len(puzzle.beam_segments) == 4


def test_level_fourteen_layout_and_runtime_selection():
    level = create_campaign_level(14)
    game = Game(level_number=14)

    assert level.id == "level-14"
    assert level.name == "Arctic Ice Shelf — Dive 2"
    assert level.world_id == "arctic-ice-shelf"
    assert [platform.id for platform in level.platforms] == [
        "frozen-cove", "ice-field", "blue-shelf", "ice-cavern"
    ]
    assert [hazard.id for hazard in level.hazards] == ["thin-ice", "steam-vent", "ice-teeth"]
    assert game.world.number == 14
    assert isinstance(game.puzzle, LevelFourteenPuzzle)
    assert len(game._ice_floe_platforms) == 3
