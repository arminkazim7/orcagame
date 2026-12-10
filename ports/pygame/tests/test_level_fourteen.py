from __future__ import annotations

import math
import pytest

from orca_game.game import Game
from orca_game.level_fourteen import (
    ICE_CURRENTS, LEVEL_FOURTEEN_REQUIRED, WATER_DRAG, WATER_VOLUMES,
    LevelFourteenPuzzle,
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
    assert WATER_DRAG > 0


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
    assert puzzle.floe_position("west-floe") == pytest.approx((1220.0, 345.0), abs=0.001)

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



def test_rotated_floe_platform_tracks_surface_angle_and_rotates_its_rider():
    game = Game(level_number=14)
    puzzle = game.puzzle
    motion = puzzle.floe_motion["west-floe"]
    motion.update({"x": 930.0, "y": 350.0, "angle": 0.15})
    game._sync_puzzle_geometry()

    platform = game._ice_floe_platforms["west-floe"]
    expected_surface_x = 930.0 - math.sin(0.15) * 24.0
    expected_surface_y = 350.0 + math.cos(0.15) * 24.0
    assert platform.angle == pytest.approx(0.15)
    assert platform.x + platform.width / 2 == pytest.approx(expected_surface_x)
    assert platform.y == pytest.approx(expected_surface_y)

    rider = Player(x=867.0, y=326.0, grounded=True)
    puzzle = LevelFourteenPuzzle()
    assert puzzle.player_is_riding_floe(rider, "west-floe")
    previous = puzzle.floe_transform("west-floe")
    before = (rider.center_x, rider.center_y)

    puzzle.floe_motion["west-floe"].update({"x": 930.0, "y": 350.0, "angle": 0.15})
    puzzle.carry_player_with_floe(rider, "west-floe", previous)

    angle = 0.15
    expected_x = 930.0 + (before[0] - previous[0]) * math.cos(angle) - (before[1] - previous[1]) * math.sin(angle)
    expected_y = 350.0 + (before[0] - previous[0]) * math.sin(angle) + (before[1] - previous[1]) * math.cos(angle)
    assert rider.center_x == pytest.approx(expected_x)
    assert rider.center_y == pytest.approx(expected_y)


def test_diver_push_impulse_follows_rotated_floe_local_axis():
    puzzle = LevelFourteenPuzzle()
    floe = puzzle.floe_motion["west-floe"]
    angle = math.pi / 6
    floe["angle"] = angle
    tangent = (math.cos(angle), math.sin(angle))
    push_distance = 29.0 + 34.0 - 5.0
    player_centre = (
        floe["x"] - tangent[0] * push_distance,
        floe["y"] - tangent[1] * push_distance,
    )
    player = Player(
        x=player_centre[0] - 33.0,
        y=player_centre[1] - 21.5,
        vx=tangent[0] * 140.0,
        vy=tangent[1] * 140.0,
    )

    puzzle.update_floes(1 / 30, (player,))

    assert floe["vx"] * tangent[0] + floe["vy"] * tangent[1] > 0.0
    assert abs(floe["angular_velocity"]) > 0.0



def test_three_authored_ice_basins_raise_only_when_their_own_valves_open():
    puzzle = LevelFourteenPuzzle()
    assert [item["id"] for item in WATER_VOLUMES] == [
        "west-ice-basin", "middle-ice-basin", "east-ice-basin"
    ]
    assert [item["surface_y"] for item in WATER_VOLUMES] == [332.0, 332.0, 332.0]
    assert [item["active_surface_y"] for item in WATER_VOLUMES] == [305.0, 305.0, 305.0]
    assert all(item["transition_speed"] == 90.0 for item in WATER_VOLUMES)

    puzzle.states["middle-current-valve"] = True
    for _ in range(6):
        puzzle.update(0.05)

    levels = puzzle.water_surface_levels
    assert levels["west-ice-basin"] == pytest.approx(332.0)
    assert levels["middle-ice-basin"] == pytest.approx(305.0)
    assert levels["east-ice-basin"] == pytest.approx(332.0)


def test_moored_floe_still_responds_to_its_valve_gated_waterline():
    puzzle = LevelFourteenPuzzle()
    motion = puzzle.floe_motion["west-floe"]
    motion["x"] = 1220.0
    motion["vx"] = 0.0
    puzzle.update(0.0)
    assert puzzle.states["west-floe"] == 1

    puzzle.states["west-current-valve"] = True
    for _ in range(6):
        puzzle.update(0.05)
    for _ in range(30):
        puzzle.update_floes(1 / 30)

    assert motion["y"] < 345.0
    assert puzzle.states["west-floe"] == 1
    assert puzzle.states["west-mooring"] is True


def test_open_ice_basin_buoyancy_lifts_its_floe_and_affects_divers():
    puzzle = LevelFourteenPuzzle()
    player = Player(x=1000, y=330, vx=30.0, vy=0.0)
    puzzle.states["west-current-valve"] = True
    for _ in range(6):
        puzzle.update(0.05)
    puzzle.apply_water_volumes(0.05, (player,))
    assert player.vy < 0.0

    floe = puzzle.floe_motion["west-floe"]
    for _ in range(30):
        puzzle.update_floes(1 / 30)
    assert floe["y"] < 345.0
