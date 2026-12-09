from __future__ import annotations

from orca_game.game import Game
from orca_game.level_fourteen import (
    BUOYANCY_STIFFNESS, ICE_CURRENTS, LEVEL_FOURTEEN_REQUIRED,
    WATER_DRAG, LevelFourteenPuzzle,
)
from orca_game.models import Player
from orca_game.resume_data import restore_game, snapshot_game, validate_resume
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_floes_are_continuous_objects_and_interaction_applies_an_impulse():
    puzzle = LevelFourteenPuzzle()
    before = puzzle.floe_position("west-floe")
    puzzle.interact(at(*before))
    motion = puzzle.floe_motion["west-floe"]

    assert motion["vx"] > 0
    assert puzzle.states["west-floe"] == 0
    assert puzzle.states["west-mooring"] is False

    for _ in range(30):
        puzzle.update_floes(1 / 60)
    after = puzzle.floe_position("west-floe")
    assert after[0] > before[0]
    assert after != (1220, 345)


def test_buoyancy_returns_floe_toward_equilibrium_and_water_drag_damps_velocity():
    puzzle = LevelFourteenPuzzle()
    motion = puzzle.floe_motion["west-floe"]
    motion["y"] = 360.0
    motion["vy"] = 0.0
    motion["vx"] = 100.0

    puzzle.update_floes(1 / 60)
    assert motion["vy"] < 0
    assert 0 < motion["vx"] < 100
    assert BUOYANCY_STIFFNESS > 0 and WATER_DRAG > 0


def test_player_contact_pushes_floe_and_enabled_current_adds_drift():
    puzzle = LevelFourteenPuzzle()
    floe = puzzle.floe_motion["west-floe"]
    floe["x"] = 1275.0
    floe["vx"] = 0.0
    puzzle.states["west-current-valve"] = True

    player = Player(x=1180.0, y=333.0, vx=140.0)
    puzzle.update_floes(1 / 30, (player,))
    assert floe["vx"] > 0
    assert floe["x"] > 1275.0
    assert len(ICE_CURRENTS) == 3


def test_mooring_only_completes_when_floe_reaches_target_and_settles():
    puzzle = LevelFourteenPuzzle()
    motion = puzzle.floe_motion["west-floe"]
    motion["x"] = 1215.0
    motion["vx"] = 8.0
    puzzle.update_floes(1 / 60)

    assert puzzle.states["west-floe"] == 1
    assert puzzle.states["west-mooring"] is True
    assert puzzle.floe_position("west-floe") == (1220.0, 345.0)

    puzzle.interact(at(1690, 340))
    assert puzzle.states["west-current-valve"] is True


def test_crossing_valves_remain_sequential_and_optional_mirror_is_not_required():
    puzzle = LevelFourteenPuzzle()
    for floe in puzzle.floe_motion.values():
        floe["x"] = {"west-floe": 1220.0, "middle-floe": 2520.0, "east-floe": 3820.0}[next(
            key for key, value in puzzle.floe_motion.items() if value is floe
        )]
        floe["vx"] = 0.0
    puzzle.update(0.0)
    puzzle.interact(at(1690, 340))
    assert puzzle.states["west-current-valve"] is True
    puzzle.interact(at(2860, 340))
    assert puzzle.states["middle-current-valve"] is True
    puzzle.interact(at(4100, 340))
    assert puzzle.states["east-current-valve"] is True
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_FOURTEEN_REQUIRED), len(LEVEL_FOURTEEN_REQUIRED))
    assert puzzle.states["refraction-mirror"] == 0


def test_optional_refraction_mirror_lights_both_authored_colour_receivers():
    puzzle = LevelFourteenPuzzle()
    puzzle.interact(at(3000, 300))
    assert puzzle.states["refraction-mirror"] == 1
    assert puzzle.states["ice-cyan-receiver"] is True
    assert puzzle.states["ice-amber-receiver"] is True
    assert len(puzzle.beam_segments) == 4


def test_floe_physics_and_orientation_survive_resume_snapshot():
    game = Game(level_number=14)
    game.puzzle.floe_motion["middle-floe"].update(
        {"x": 2380.0, "y": 350.0, "vx": 42.0, "vy": -3.0, "angle": 0.08, "angular_velocity": 0.2}
    )
    snapshot = snapshot_game(game)
    valid, reason = validate_resume(snapshot)
    assert valid, reason

    restored = Game(level_number=14)
    restore_game(restored, snapshot)
    assert restored.puzzle.floe_motion["middle-floe"] == game.puzzle.floe_motion["middle-floe"]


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
