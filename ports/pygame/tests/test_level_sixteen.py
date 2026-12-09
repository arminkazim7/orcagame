from __future__ import annotations

import math

from orca_game.game import Game
from orca_game.level_sixteen import LEVEL_SIXTEEN_REQUIRED, LevelSixteenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def advance(puzzle: LevelSixteenPuzzle, seconds: float, player: Player | None = None) -> None:
    remaining = seconds
    while remaining > 1e-9:
        step = min(0.05, remaining)
        puzzle.update(step, player)
        remaining -= step


def test_pressure_core_is_moved_by_authored_warning_and_pressure_impulse():
    puzzle = LevelSixteenPuzzle()
    player = at(700, 340)

    assert "open the north station valve" in puzzle.interact(at(1000, 340)).lower()
    assert puzzle.core.x == 1000

    puzzle.interact(at(700, 340))
    assert puzzle.pressure_warning_seconds > 0
    advance(puzzle, 0.35, player)
    assert puzzle.pressure_pulse_seconds > 0
    assert player.vx > 0
    assert puzzle.core_vx > 0

    advance(puzzle, 4.0, player)
    assert puzzle.states["north-pressure-core"] == 1
    assert puzzle.states["north-pressure-cradle"] is True
    assert puzzle.core.x == 1320


def test_pressure_emitter_is_one_shot_and_rearms_after_toggle_and_cooldown():
    puzzle = LevelSixteenPuzzle()
    puzzle.interact(at(700, 340))
    advance(puzzle, 0.35)
    assert puzzle.pressure_pulse_seconds > 0

    puzzle.interact(at(700, 340))
    advance(puzzle, 1.2)
    puzzle.interact(at(700, 340))
    assert puzzle.pressure_warning_seconds > 0
    advance(puzzle, 0.35)
    assert puzzle.pressure_pulse_seconds > 0


def test_deflector_unlocks_sonar_receiver_and_lower_transit_sequence():
    puzzle = LevelSixteenPuzzle()

    puzzle.interact(at(3500, 340))
    assert not puzzle.states["lower-lock-valve"]
    assert "sponge gallery" in puzzle.last_hint.lower()

    puzzle.interact(at(700, 340))
    advance(puzzle, 4.0)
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


def test_basin_buoyancy_and_sponge_pressure_field_apply_to_player():
    puzzle = LevelSixteenPuzzle()
    basin_player = Player(x=1000, y=330)

    puzzle.interact(at(700, 340))
    advance(puzzle, 0.5, basin_player)
    assert puzzle.water_surface_y < 395
    assert basin_player.vy < 0

    field_player = Player(x=1950, y=300)
    puzzle.states["hidden-sponge-receiver"] = True
    advance(puzzle, 0.5, field_player)
    assert field_player.vx > 0
    assert field_player.vy < 0


def test_pressure_currents_apply_only_after_their_dependencies():
    puzzle = LevelSixteenPuzzle()
    player = Player(x=850, y=300)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    advance(puzzle, 0.5, player)
    assert player.vx == 0

    puzzle.states["north-deflector"] = 2
    before = player.vx
    advance(puzzle, 0.5, player)
    assert player.vx > before

    player.x = 1950
    puzzle.states["hidden-sponge-receiver"] = True
    before = player.vx
    advance(puzzle, 0.5, player)
    assert player.vx > before

    player.x = 3050
    puzzle.states["lower-lock-valve"] = True
    before = player.vx
    advance(puzzle, 0.5, player)
    assert player.vx > before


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



def test_pressure_core_wall_contact_bounces_and_preserves_vertical_motion():
    puzzle = LevelSixteenPuzzle()
    puzzle.core.x = 1001.0
    puzzle.core.y = 330.0
    puzzle.core_vx = -160.0
    puzzle.core_vy = -40.0

    puzzle.update(0.05)

    assert puzzle.core.x == 1000.0
    assert puzzle.core_vx > 0
    assert puzzle.core.y < 330.0


def test_pressure_core_resolves_player_contact_with_mass_weighted_impulse():
    puzzle = LevelSixteenPuzzle()
    player = Player(x=930.0, y=320.0, vx=80.0, vy=0.0)
    puzzle.core_vx = 30.0

    puzzle.update(0.05, player)

    assert player.x < 930.0
    assert player.vx < 80.0  # contact impulse opposes the diver's approach
    assert puzzle.core_vx > 30.0
    assert puzzle.core_angular_velocity != 0.0



def test_rotated_core_uses_polygon_submersion_and_generates_buoyancy_torque():
    puzzle = LevelSixteenPuzzle()
    puzzle.core_angle = 0.55
    puzzle.core.y = 370.0
    puzzle.water_surface_y = 375.0

    polygon = puzzle._core_polygon()
    submerged = puzzle._clip_below_surface(polygon, puzzle.water_surface_y)
    area, centre = puzzle._polygon_area_centroid(submerged)

    assert 0 < area < 4 * puzzle.core_half_width * puzzle.core_half_height
    assert abs(centre[0] - puzzle.core.x) > 0.1
    puzzle._apply_water(0.05)
    assert puzzle.core_vy < 0
    assert puzzle.core_angular_velocity != 0.0


def test_rotated_core_stays_inside_basin_and_wall_contact_damps_spin():
    puzzle = LevelSixteenPuzzle()
    puzzle.core.x = 1001.0
    puzzle.core.y = 340.0
    puzzle.core_angle = 0.7
    puzzle.core_vx = -90.0
    puzzle.core_angular_velocity = 1.2

    puzzle.update(0.05)

    extent_x = puzzle.core_half_width * abs(math.cos(puzzle.core_angle)) + puzzle.core_half_height * abs(math.sin(puzzle.core_angle))
    assert puzzle.core.x - extent_x >= puzzle.core_bounds[0] - puzzle.core_half_width - 1e-6
    assert puzzle.core_vx > 0
    assert abs(puzzle.core_angular_velocity) < 1.2


def test_player_contact_with_rotated_core_uses_oriented_collision_bounds():
    puzzle = LevelSixteenPuzzle()
    puzzle.core_angle = 0.6
    player = Player(x=930.0, y=315.0, vx=90.0, vy=0.0)
    puzzle.core_vx = 20.0

    puzzle.update(0.05, player)

    assert player.x < 930.0
    assert puzzle.core_vx > 20.0



def test_swimmer_can_push_a_stationary_pressure_core():
    puzzle = LevelSixteenPuzzle()
    player = Player(x=930.0, y=320.0, vx=100.0, vy=0.0)

    puzzle.update(0.05, player)

    assert player.x < 930.0
    assert puzzle.core_vx > 0.0
