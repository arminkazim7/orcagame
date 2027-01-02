"""Requirements referenced by this module: OG-L16-001, OG-L16-002, OG-ENV-001."""

from __future__ import annotations

import math

import pytest

from orca_game.game import Game
from orca_game.level_sixteen import LEVEL_SIXTEEN_REQUIRED, LevelSixteenPuzzle
from orca_game.models import Player
from orca_game.resume_data import restore_game, snapshot_game, validate_resume
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def advance(
    puzzle: LevelSixteenPuzzle,
    seconds: float,
    player: Player | None = None,
    partner: Player | None = None,
) -> None:
    remaining = seconds
    while remaining > 1e-9:
        step = min(0.05, remaining)
        puzzle.update(step, player, partner)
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
    # Start below the authored waterline (y=395) so this checks buoyancy,
    # rather than a diver who is still entirely above the water surface.
    basin_player = Player(x=1000, y=400)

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
    assert len(level.decorations) == 14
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



def test_pressure_burst_reaches_both_active_divers_in_warning_cone():
    puzzle = LevelSixteenPuzzle()
    player = at(700.0, 340.0)
    partner = at(730.0, 340.0)

    puzzle.interact(at(700.0, 340.0))
    advance(puzzle, 0.35, player, partner)

    assert puzzle.pressure_pulse_seconds > 0
    assert player.vx > 0
    assert partner.vx > 0


def test_shallow_water_surface_propagates_local_waves_and_keeps_fixed_ends():
    puzzle = LevelSixteenPuzzle()
    puzzle._disturb_water_surface(1120.0, -30.0)

    initial_velocity = puzzle.water_surface_velocities[:]
    assert any(abs(value) > 0 for value in initial_velocity)

    advance(puzzle, 0.35)
    offsets = puzzle.water_surface_offsets

    assert len(puzzle.water_surface_points) == puzzle.water_surface_sample_count
    assert max(abs(value) for value in offsets) > 0
    assert offsets[0] == 0.0
    assert offsets[-1] == 0.0
    assert puzzle.water_surface_velocities[0] == 0.0
    assert puzzle.water_surface_velocities[-1] == 0.0
    assert any(
        abs(offsets[index]) > 1e-5
        for index, value in enumerate(initial_velocity)
        if abs(value) <= 1e-9 and 0 < index < len(offsets) - 1
    )


def test_core_motion_displaces_local_water_and_fluid_velocity_couples_to_diver():
    puzzle = LevelSixteenPuzzle()
    puzzle.core.y = 380.0
    puzzle.core_vy = 65.0
    puzzle.water_surface_y = 380.0

    puzzle.update(0.05)
    assert any(abs(value) > 0 for value in puzzle.water_surface_velocities)

    player = Player(x=1100.0, y=350.0, vy=0.0)
    puzzle.water_surface_offsets[6] = -8.0
    puzzle.water_surface_offsets[7] = -8.0
    puzzle.water_surface_velocities[6] = 45.0
    puzzle.water_surface_velocities[7] = 45.0
    before = player.vy
    puzzle._apply_player_water(0.05, player)
    assert player.vy != before


def test_level_sixteen_core_and_wave_state_round_trip_through_resume():
    source = Game(level_number=16)
    source.puzzle.core.x = 1110.0
    source.puzzle.core.y = 348.0
    source.puzzle.core_vx = 74.0
    source.puzzle.core_vy = -18.0
    source.puzzle.core_angle = 0.42
    source.puzzle.core_angular_velocity = -0.31
    source.puzzle.water_surface_y = 377.0
    source.puzzle.water_surface_offsets[6] = -7.5
    source.puzzle.water_surface_velocities[6] = 28.0

    snapshot = snapshot_game(source)
    valid, reason = validate_resume(snapshot)
    assert valid, reason

    target = Game(level_number=16)
    restore_game(target, snapshot)

    assert target.puzzle.core.x == source.puzzle.core.x
    assert target.puzzle.core.y == source.puzzle.core.y
    assert target.puzzle.core_vx == source.puzzle.core_vx
    assert target.puzzle.core_vy == source.puzzle.core_vy
    assert target.puzzle.core_angle == source.puzzle.core_angle
    assert target.puzzle.core_angular_velocity == source.puzzle.core_angular_velocity
    assert target.puzzle.water_surface_y == source.puzzle.water_surface_y
    assert target.puzzle.water_surface_offsets == source.puzzle.water_surface_offsets
    assert target.puzzle.water_surface_velocities == source.puzzle.water_surface_velocities

    malformed = dict(snapshot)
    malformed["puzzle_resume"] = dict(snapshot["puzzle_resume"])
    malformed["puzzle_resume"]["water_surface_offsets"] = [1000.0] * source.puzzle.water_surface_sample_count
    assert not validate_resume(malformed)[0]


def test_coop_divers_each_receive_level_sixteen_water_forces_and_core_contacts():
    puzzle = LevelSixteenPuzzle()
    player = Player(x=1000.0, y=330.0)
    partner = Player(x=1005.0, y=330.0)

    puzzle.states["north-station-valve"] = True
    advance(puzzle, 0.4, player, partner)

    assert player.vy < 0
    assert partner.vy < 0

    puzzle = LevelSixteenPuzzle()
    player = Player(x=930.0, y=320.0, vx=80.0, vy=0.0)
    partner = Player(x=930.0, y=370.0, vx=80.0, vy=0.0)
    puzzle.update(0.05, player, partner)

    assert player.x < 930.0 or partner.x < 930.0
    assert puzzle.core_vx > 0.0



def test_game_routes_level_sixteen_physics_to_both_coop_divers():
    game = Game(level_number=16, coop=True)
    assert game.partner is not None
    called: dict[str, Player | None] = {}
    original_update = game.puzzle.update

    def track_update(
        delta_time: float,
        player: Player | None = None,
        partner: Player | None = None,
    ) -> None:
        called["player"] = player
        called["partner"] = partner
        original_update(delta_time, player, partner)

    game.puzzle.update = track_update
    game.update(1.0 / 60.0)

    assert called["player"] is game.player
    assert called["partner"] is game.partner



def test_north_station_basin_tracks_authored_valve_surface_and_transition_rate():
    puzzle = LevelSixteenPuzzle()
    assert puzzle.water_surface_y == 395.0

    puzzle.states["north-station-valve"] = True
    puzzle.update(0.05)
    assert puzzle.water_surface_y == 391.25

    for _ in range(12):
        puzzle.update(0.05)
    assert puzzle.water_surface_y == 350.0

    puzzle.states["north-station-valve"] = False
    puzzle.update(0.05)
    assert puzzle.water_surface_y == 353.75


def test_level_sixteen_water_buoyancy_uses_authored_volume_strength():
    puzzle = LevelSixteenPuzzle()
    diver = Player(x=1000.0, y=390.0, vx=100.0, vy=0.0)

    puzzle._apply_player_water(0.05, diver)

    assert diver.vy < 0.0
    assert 0.0 < diver.vx < 100.0
    assert puzzle.water_buoyancy == 48.0
    assert puzzle.water_drag == 2.2


def test_sponge_gallery_pressure_is_a_sustained_device_gated_field_for_both_divers():
    puzzle = LevelSixteenPuzzle()
    player = Player(x=1950.0, y=300.0)
    partner = Player(x=2000.0, y=300.0)

    puzzle.update(0.05, player, partner)
    assert (player.vx, player.vy) == (0.0, 0.0)
    assert (partner.vx, partner.vy) == (0.0, 0.0)

    puzzle.states["hidden-sponge-receiver"] = True
    puzzle.update(0.05, player, partner)
    assert player.vx == pytest.approx(9.85)
    assert player.vy == pytest.approx(-0.6)
    assert partner.vx == pytest.approx(9.85)
    assert partner.vy == pytest.approx(-0.6)

    puzzle.update(0.05, player, partner)
    assert player.vx == pytest.approx(19.7)
    assert player.vy == pytest.approx(-1.2)



def test_level_sixteen_puzzle_states_reject_boolean_integer_and_float_aliases():
    puzzle = LevelSixteenPuzzle()
    for key, expected in LEVEL_SIXTEEN_REQUIRED:
        puzzle.states[key] = expected
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_SIXTEEN_REQUIRED), len(LEVEL_SIXTEEN_REQUIRED))

    puzzle.states["north-pressure-core"] = True
    assert puzzle.completed is False
    assert puzzle.progress == (len(LEVEL_SIXTEEN_REQUIRED) - 1, len(LEVEL_SIXTEEN_REQUIRED))
    assert puzzle.nearest(at(1000, 340)).id == "north-pressure-core"

    puzzle = LevelSixteenPuzzle()
    puzzle.states["north-station-valve"] = 1
    puzzle.pressure_warning_seconds = 0.01
    puzzle.update(0.05)
    assert puzzle.pressure_pulse_seconds == 0.0
    assert puzzle._requirements_met("north-pressure-core") is False
    puzzle._update_water_surface(0.05)
    assert puzzle.water_surface_y == 395.0
    puzzle.interact(at(700, 340))
    assert puzzle.states["north-station-valve"] is True
    assert puzzle.pressure_warning_seconds == 0.35

    puzzle = LevelSixteenPuzzle()
    puzzle.states["north-station-valve"] = True
    puzzle.states["north-pressure-cradle"] = True
    puzzle.states["north-deflector"] = 2.0
    assert puzzle._requirements_met("hidden-sponge-receiver") is False
    assert puzzle.nearest(at(1450, 335)).id == "north-deflector"
    player = Player(x=900, y=300)
    puzzle.update(0.05, player)
    assert player.vx == 0.0
    assert player.vy == 0.0
    assert puzzle.sonar(at(2500, 330)) == ()
    # The update derives cradle occupancy from the live core position.
    puzzle.states["north-pressure-cradle"] = True

    puzzle.interact(at(1450, 335))
    assert puzzle.states["north-deflector"] == 1
    assert puzzle.pressure_field_render_data[0]["active"] is False

    puzzle = LevelSixteenPuzzle()
    puzzle.states["hidden-sponge-receiver"] = 1
    assert puzzle.pressure_field_render_data[0]["active"] is False
    player = Player(x=1950, y=300)
    puzzle.update(0.05, player)
    assert player.vx == 0.0
    assert player.vy == 0.0

    puzzle.states["lower-lock-valve"] = 1
    assert puzzle._requirements_met("transit-relief-wheel") is False
    assert puzzle.nearest(at(3500, 340)).id == "lower-lock-valve"

    puzzle = LevelSixteenPuzzle()
    puzzle.states["transit-relief-wheel"] = True
    assert puzzle.nearest(at(4250, 330)).id == "transit-relief-wheel"
    assert puzzle.completed is False


def test_level_sixteen_resume_keeps_only_core_and_wave_state_transient_windows_reset():
    puzzle = LevelSixteenPuzzle()
    puzzle.pressure_warning_seconds = 0.2
    puzzle.pressure_pulse_seconds = 0.1
    puzzle.pressure_cooldown_seconds = 0.8
    snapshot = puzzle.resume_state()
    assert set(snapshot) == set(puzzle.resume_state_fields)

    restored = LevelSixteenPuzzle()
    restored.restore_resume_state(snapshot)
    assert restored.pressure_warning_seconds == 0.0
    assert restored.pressure_pulse_seconds == 0.0
    assert restored.pressure_cooldown_seconds == 0.0
