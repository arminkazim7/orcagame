from __future__ import annotations

from orca_game.game import Game
from orca_game.level_sixteen import LEVEL_SIXTEEN_REQUIRED, LevelSixteenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def solve_pressure_stations(puzzle: LevelSixteenPuzzle) -> None:
    puzzle.interact(at(700, 340))
    puzzle.interact(at(1000, 340))
    puzzle.interact(at(1450, 335))
    puzzle.interact(at(1450, 335))
    puzzle.sonar(at(2500, 330))
    puzzle.interact(at(2500, 330))
    puzzle.interact(at(3500, 340))
    puzzle.interact(at(4250, 330))


def test_pressure_core_requires_north_valve_and_seats_in_cradle():
    puzzle = LevelSixteenPuzzle()

    puzzle.interact(at(1000, 340))
    assert puzzle.states["north-pressure-core"] == 0
    assert "open the north station valve" in puzzle.last_hint.lower()

    puzzle.interact(at(700, 340))
    puzzle.interact(at(1000, 340))
    assert puzzle.states["north-pressure-core"] == 1
    assert puzzle.states["north-pressure-cradle"] is True\n    core = next(device for device in puzzle.devices if device.id == "north-pressure-core")\n    assert core.x == 1320


def test_deflector_unlocks_sonar_receiver_and_lower_transit_sequence():
    puzzle = LevelSixteenPuzzle()

    puzzle.interact(at(3500, 340))
    assert not puzzle.states["lower-lock-valve"]
    assert "sponge gallery" in puzzle.last_hint.lower()

    puzzle.interact(at(700, 340))
    puzzle.interact(at(1000, 340))
    puzzle.interact(at(1450, 335))
    puzzle.interact(at(1450, 335))
    assert puzzle.states["north-deflector"] == 2

    puzzle.sonar(at(2500, 330))
    assert "hidden-sponge-receiver" in puzzle.revealed
    puzzle.interact(at(2500, 330))
    assert puzzle.states["hidden-sponge-receiver"]
    puzzle.interact(at(3500, 340))
    puzzle.interact(at(4250, 330))

    assert puzzle.states["lower-lock-valve"]
    assert puzzle.states["transit-relief-wheel"] == 1
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_SIXTEEN_REQUIRED), len(LEVEL_SIXTEEN_REQUIRED))


def test_pressure_currents_activate_only_after_their_dependencies():
    puzzle = LevelSixteenPuzzle()
    player = Player(x=850, y=300)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.states["north-deflector"] = 2
    puzzle.update_currents(player)
    assert player.current_flow_x == 120

    player.x = 1950
    puzzle.states["hidden-sponge-receiver"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 105
    assert player.current_flow_y == -12


def test_level_sixteen_authored_layout_and_runtime_selection():
    level = create_campaign_level(16)
    game = Game(level_number=16)

    assert level.id == "level-16"
    assert level.name == "Hadal Depths — Dive 1"
    assert level.world_id == "hadal-depths"
    assert [platform.id for platform in level.platforms] == [
        "hadal-entry", "vent-field", "abyssal-shelf", "trench-floor"
    ]
    assert [hazard.id for hazard in level.hazards] == [
        "hadal-vent-a", "hadal-spines", "hadal-vent-b"
    ]
    assert len(level.decorations) == 9
    assert level.boss_id is None
    assert game.world.number == 16
    assert isinstance(game.puzzle, LevelSixteenPuzzle)
    assert game.boss_arena is None
