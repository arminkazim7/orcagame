"""Requirements referenced by this module: OG-L18-001, OG-L18-002, OG-ENV-001, OG-LIGHT-001, OG-GAME-008."""

from __future__ import annotations

import pytest
from types import SimpleNamespace

from orca_game.bosses import BOSS_DEFINITIONS
from orca_game.game import Game
from orca_game.level_eighteen import (
    PRESSURE_DOMES,
    LevelEighteenPuzzle,
    PressureDepthSystem,
)
from orca_game.models import Player
from orca_game.renderer import Renderer
import pygame
from orca_game.resume_data import restore_game, snapshot_game
from orca_game.world import create_campaign_level


def test_level_eighteen_matches_authored_pressure_throne_layout():
    level = create_campaign_level(18)

    assert level.id == "level-18"
    assert level.name == "Hadal Depths — Dive 3"
    assert level.world_id == "hadal-depths"
    assert [(p.id, p.x, p.width) for p in level.platforms] == [
        ("abyss-threshold", 0, 800),
        ("biolume-cavern", 960, 900),
        ("leviathan-rise", 2020, 900),
        ("hadal-throne", 3080, 1720),
    ]
    assert [(h.id, h.kind, h.x) for h in level.hazards] == [
        ("throne-vent-a", "vent", 720),
        ("throne-spines", "spikes", 1900),
        ("throne-vent-b", "vent", 2900),
    ]
    assert len(level.decorations) == 13
    assert [(p.x, p.y, p.platform_index) for p in level.enemy_spawn_points] == [
        (1100, 340, 1), (1810, 260, 1), (3300, 270, 3), (4550, 315, 3)
    ]
    items = {item.id: item for item in level.collectibles}
    assert (items["checkpoint-18-5"].x, items["checkpoint-18-5"].y) == (2180, 465)
    assert (items["badge-18"].x, items["badge-18"].y) == (2455, 442)
    assert level.boss_id == "hadal-sovereign"


def test_level_eighteen_engine_sequence_gates_guardian_entry():
    game = Game(level_number=18)

    assert isinstance(game.puzzle, LevelEighteenPuzzle)
    assert not game.puzzle.completed
    assert game.puzzle.progress == (0, 8)
    assert game.puzzle.states["pressure-coil"] is False
    assert {device.id for device in game.puzzle.devices} >= {
        "intake-valve", "intake-deflector", "hidden-echo-receiver",
        "pressure-coil", "light-coil", "engine-heart",
    }
    assert game.boss_arena == (3080, 480, 1720, 210.0)
    assert game.bosses.boss is None

    game.player.x = 3080
    game._start_boss_if_ready()
    assert not game.boss_started

    for device_id, value in game.puzzle.required:
        game.puzzle.states[device_id] = value
    game._start_boss_if_ready()

    assert game.boss_started
    assert game.bosses.boss is not None
    assert game.bosses.boss.id == "hadal-sovereign"
    assert game.bosses.boss.max_health == 88


def test_hadal_sovereign_preserves_authored_pressure_interruptible_dash_profile():
    definition = BOSS_DEFINITIONS["hadal-sovereign"]

    assert definition.pressure_interruptible is True
    assert (definition.width, definition.height, definition.easy_health) == (116, 62, 88)
    assert (definition.walk_speed, definition.attack_interval, definition.pattern) == (
        52, 1.9, "dash-charge"
    )
    assert definition.projectile_colour == (101, 240, 223)
    assert (definition.projectile_damage, definition.projectile_gravity, definition.projectile_speed) == (
        2, 150, 360
    )


def test_pressure_depth_safe_domes_and_conditional_powering_match_source():
    system = PressureDepthSystem()
    entry_player = Player(x=100, y=250)
    result = system.update(entry_player, 1.0, {})

    assert result["in_zone"] is True
    assert result["protected"] is True
    assert result["dome_id"] == "hadal-18-entry-dome"
    assert result["exposure"] == 0

    intake_player = Player(x=1330, y=250)
    result = system.update(intake_player, 1.0, {})
    assert result["protected"] is False
    assert result["exposure"] == 16

    result = system.update(intake_player, 1.0, {"intake-deflector": 2})
    assert result["protected"] is True
    assert result["dome_id"] == "hadal-18-intake-dome"
    assert result["recovering"] is True
    assert len(PRESSURE_DOMES) == 4


def test_pressure_depth_warns_then_observes_grace_before_damage():
    system = PressureDepthSystem()
    exposed_player = Player(x=500, y=250)

    warning = system.update(exposed_player, 4.0, {})
    assert warning["warning_started"] is True
    assert warning["exposure"] == 64

    full = system.update(exposed_player, 2.25, {})
    assert full["critical"] is True
    assert full["damage"] is False
    assert full["grace_remaining"] == 5.0

    grace = system.update(exposed_player, 4.99, {})
    assert grace["damage"] is False
    assert grace["grace_remaining"] == pytest.approx(0.01)

    first_damage = system.update(exposed_player, 0.01, {})
    assert first_damage["damage"] is True
    assert first_damage["grace_remaining"] == 0

    next_damage = system.update(exposed_player, 2.5, {})
    assert next_damage["damage"] is True


def test_level_eighteen_pressure_runtime_is_wired_into_game_steps():
    game = Game(level_number=18)
    game.player.x = 500
    game.player.y = 250

    game.update(1 / 15)

    assert game.pressure_depth is not None
    assert game.pressure_depth.exposure > 0
    assert game.puzzle.progress == (0, 8)



def test_custom_level_intake_basin_exposes_live_waterline_to_renderer():
    game = SimpleNamespace(
        puzzle=SimpleNamespace(),
        custom_water_volumes=[{
            "id": "engine-intake-water", "x": 2200.0, "y": 250.0,
            "w": 850.0, "h": 220.0, "surface_y": 372.5,
        }],
    )

    volumes = Renderer._water_volume_render_data(game)

    assert len(volumes) == 1
    assert volumes[0] == {
        "id": "engine-intake-water",
        "x": 2200.0, "y": 250.0, "width": 850.0, "height": 220.0,
        "surface_y": 372.5,
        "points": ((2200.0, 372.5), (3050.0, 372.5)),
    }


def test_engine_intake_water_is_gated_by_pressure_coil_and_eases_at_authored_rate():
    puzzle = LevelEighteenPuzzle()
    assert puzzle.water_surface_y == 440.0
    assert puzzle.water_render_data[0]["id"] == "engine-intake-water"

    valve = Player(x=3000 - 33, y=340 - 21.5)
    puzzle.states["hidden-echo-receiver"] = True
    assert "pressure coil opens" in puzzle.interact(valve).lower()
    puzzle.update(0.05)
    assert puzzle.water_surface_y == pytest.approx(434.5)

    for _ in range(22):
        puzzle.update(0.05)
    assert puzzle.water_surface_y == 315.0

    puzzle.interact(valve)
    puzzle.update(0.05)
    assert puzzle.water_surface_y == pytest.approx(320.5)



def test_game_step_advances_level_eighteen_water_surface_for_active_divers():
    game = Game(level_number=18, coop=True)
    game.player.x = 2300.0
    game.player.y = 400.0
    game.player.vy = -30.0
    game.partner.x = 2400.0
    game.partner.y = 400.0
    game.partner.vy = -30.0
    game.puzzle.states["pressure-coil"] = True

    game.update(1 / 60)

    assert game.puzzle.water_surface_y < 440.0
    assert game.player.vy < 0.0
    assert game.partner.vy < 0.0


def test_engine_lift_and_crossflow_pressure_fields_are_sustained_and_device_gated():
    puzzle = LevelEighteenPuzzle()
    lift_diver = Player(x=2300.0, y=300.0)
    crossflow_diver = Player(x=3300.0, y=300.0)

    puzzle.update(0.05, lift_diver, crossflow_diver)
    assert (lift_diver.vx, lift_diver.vy) == (0.0, 0.0)
    assert (crossflow_diver.vx, crossflow_diver.vy) == (0.0, 0.0)

    puzzle.states["pressure-coil"] = True
    puzzle.update(0.05, lift_diver, crossflow_diver)
    assert lift_diver.vx == pytest.approx(0.0)
    assert lift_diver.vy == pytest.approx(-12.0)  # pressure field + authored current
    assert crossflow_diver.vx == pytest.approx(0.0)

    puzzle.states["light-coil"] = 3
    puzzle.update(0.05, lift_diver, crossflow_diver)
    assert lift_diver.vy < -12.0
    assert crossflow_diver.vx == pytest.approx(10.5)  # 100 * .9 + 120


def test_level_eighteen_light_coil_requires_pressure_and_has_four_positions():
    puzzle = LevelEighteenPuzzle()
    puzzle.states["pressure-coil"] = True
    diver = Player(x=3600.0 - 33.0, y=335.0 - 21.5)

    for expected in (1, 2, 3):
        puzzle.interact(diver)
        assert puzzle.states["light-coil"] == expected

    assert "crossflow field engages" in puzzle.last_hint.lower()


def test_level_eighteen_engine_intake_waterline_round_trips_through_resume():
    source = Game(level_number=18)
    source.puzzle.states["hidden-echo-receiver"] = True
    source.puzzle.states["pressure-coil"] = True
    source.puzzle.update(0.05)
    expected_waterline = source.puzzle.water_surface_y
    assert expected_waterline < 440.0

    snapshot = snapshot_game(source)
    restored = Game(level_number=18)
    restore_game(restored, snapshot)

    assert restored.puzzle.water_surface_y == pytest.approx(expected_waterline)


def test_level_eighteen_pressure_field_controls_round_trip_through_resume():
    source = Game(level_number=18)
    source.puzzle.states["pressure-coil"] = True
    source.puzzle.states["light-coil"] = 3

    snapshot = snapshot_game(source)
    restored = Game(level_number=18)
    restore_game(restored, snapshot)

    assert restored.puzzle.states["pressure-coil"] is True
    assert restored.puzzle.states["light-coil"] == 3


def test_level_eighteen_pressure_coil_warns_then_fires_one_hop_crossflow_relay():
    puzzle = LevelEighteenPuzzle()
    puzzle.states["hidden-echo-receiver"] = True
    valve = Player(x=2967.0, y=318.5)
    # Both divers are outside the upward emitter cone but inside the east relay.
    player = Player(x=3100.0, y=250.0)
    partner = Player(x=3200.0, y=250.0)

    assert "warning" in puzzle.interact(valve).lower()
    assert puzzle.pressure_warning_seconds == pytest.approx(0.35)
    for _ in range(6):
        puzzle.update(0.05, player, partner)
    assert puzzle.pressure_bursts == []
    puzzle.update(0.05, player, partner)

    assert len(puzzle.pressure_bursts) == 2
    assert puzzle.pressure_bursts[0]["relay_id"] is None
    assert puzzle.pressure_bursts[0]["affected_players"] == 0
    assert puzzle.pressure_bursts[1]["relay_id"] == "engine-crossflow-relay"
    assert puzzle.pressure_bursts[1]["strength"] == pytest.approx(190.0 * 0.82)
    assert puzzle.pressure_bursts[1]["affected_players"] == 2
    assert player.vx == pytest.approx(190.0 * 0.82)
    assert partner.vx == pytest.approx(190.0 * 0.82)
    assert player.vy == pytest.approx(0.0)
    assert partner.vy == pytest.approx(0.0)


def test_level_eighteen_pressure_relay_is_one_hop_and_requires_primary_cone_contact():
    puzzle = LevelEighteenPuzzle()
    puzzle.states["hidden-echo-receiver"] = True
    # The relay is in the primary emitter's cone, but its own output is not
    # recursively fed back into the primary emitter or another relay.
    assert puzzle._inside_pressure_cone(
        {"x": 3000.0, "y": 340.0, "direction": (0.0, -1.0),
         "range": 760.0, "half_angle": 0.52},
        (3000.0, 280.0),
    )
    assert not puzzle._inside_pressure_cone(
        {"x": 3000.0, "y": 340.0, "direction": (0.0, -1.0),
         "range": 760.0, "half_angle": 0.52},
        (3400.0, 340.0),
    )


def test_level_eighteen_closing_pressure_coil_cancels_pending_warning():
    puzzle = LevelEighteenPuzzle()
    puzzle.states["hidden-echo-receiver"] = True
    valve = Player(x=2967.0, y=318.5)
    puzzle.interact(valve)
    assert puzzle.pressure_warning_seconds == pytest.approx(0.35)
    puzzle.interact(valve)
    puzzle.update(0.05, Player(x=3100.0, y=250.0))
    assert puzzle.pressure_bursts == []


def _interact_at(puzzle, device_id: str, x: float, y: float) -> str:
    actor = Player(x=x - 33.0, y=y - 21.5)
    assert puzzle.nearest(actor) is not None
    assert puzzle.nearby.id == device_id
    return puzzle.interact(actor)


def test_level_eighteen_authored_engine_sequence_routes_both_prisms_and_restarts_heart():
    puzzle = LevelEighteenPuzzle()

    _interact_at(puzzle, "intake-valve", 700, 340)
    _interact_at(puzzle, "intake-deflector", 1450, 335)
    _interact_at(puzzle, "intake-deflector", 1450, 335)
    puzzle.update(0.01)
    assert puzzle.states["intake-prism"] is True
    assert puzzle.states["engine-prism"] is False

    hidden_diver = Player(x=2300 - 33, y=330 - 21.5)
    assert puzzle.sonar(hidden_diver)
    assert "hidden-echo-receiver" in puzzle.revealed
    _interact_at(puzzle, "hidden-echo-receiver", 2300, 330)
    _interact_at(puzzle, "pressure-coil", 3000, 340)
    for _ in range(3):
        _interact_at(puzzle, "light-coil", 3600, 335)
    puzzle.update(0.01)

    assert puzzle.states["light-coil"] == 3
    assert puzzle.states["engine-prism"] is True
    _interact_at(puzzle, "engine-heart", 4250, 330)

    assert puzzle.states["engine-heart"] is True
    assert puzzle.completed
    assert puzzle.progress == (8, 8)


def test_level_eighteen_three_authored_currents_have_independent_device_gates():
    puzzle = LevelEighteenPuzzle()
    intake = Player(x=900, y=300)
    lift = Player(x=2300, y=300)
    crossflow = Player(x=3300, y=300)

    puzzle.update(0.05, intake, lift)
    puzzle.update(0.05, None, crossflow)
    assert (intake.vx, lift.vy, crossflow.vx) == (0.0, 0.0, 0.0)

    puzzle.states["intake-deflector"] = 2
    puzzle.states["pressure-coil"] = True
    puzzle.states["light-coil"] = 3
    puzzle.update(0.05, intake, lift)
    puzzle.update(0.05, None, crossflow)

    assert intake.vx == pytest.approx(115.0 * 0.05)
    assert lift.vy < 0
    assert crossflow.vx == pytest.approx((100.0 * 0.9 + 120.0) * 0.05)


def test_level_eighteen_boss_station_opens_only_during_recovery_and_exposes_core():
    game = Game(level_number=18)
    for device_id, value in game.puzzle.required:
        game.puzzle.states[device_id] = value
    game.player.x = 3080
    game._start_boss_if_ready()
    boss = game.bosses.boss
    assert boss is not None

    game.puzzle.update_boss_station(0.0, boss)
    assert game.puzzle.boss_station_ready
    assert not game.puzzle.is_boss_vulnerable()

    station_player = Player(x=4480 - 33, y=335 - 21.5)
    assert "exposed" in game.puzzle.interact(station_player).lower()
    assert game.puzzle.is_boss_vulnerable()

    boss.dash_state = {"phase": "dashing", "timer": 0.5}
    game.puzzle.update_boss_station(1 / 60, boss)
    assert not game.puzzle.is_boss_vulnerable()


def test_pressure_core_station_renders_after_guardian_starts():
    pygame.font.init()
    game = Game(level_number=18)
    game.puzzle.boss_started = True
    game.puzzle.boss_station_ready = True
    screen = pygame.Surface((960, 540))
    renderer = Renderer(width=960, height=540)

    # The station is a transient device, not a persisted puzzle-state key.
    # Rendering must not index it directly in the persistent states mapping.
    renderer._draw_devices(screen, game)


def test_level_eighteen_encounter_and_pressure_transients_do_not_resume_as_free_windows():
    source = Game(level_number=18)
    source.puzzle.pressure_warning_seconds = 0.2
    source.puzzle.pressure_pulse_seconds = 0.1
    source.puzzle.pressure_cooldown_seconds = 0.8
    source.puzzle.pressure_bursts = [{"emitter_id": "engine-pressure-coil"}]
    source.puzzle.boss_window_seconds = 1.2
    source.puzzle.boss_station_cooldown_seconds = 2.4
    source.puzzle.boss_station_ready = True
    source.puzzle.boss_started = True
    source.puzzle.boss_station_opened = True

    snapshot = snapshot_game(source)
    transient = set(source.puzzle.resume_state_fields)
    assert transient.isdisjoint(snapshot["puzzle_state"])

    restored = Game(level_number=18)
    restore_game(restored, snapshot)

    assert restored.puzzle.pressure_warning_seconds == 0.0
    assert restored.puzzle.pressure_pulse_seconds == 0.0
    assert restored.puzzle.pressure_cooldown_seconds == 0.0
    assert restored.puzzle.pressure_bursts == []
    assert restored.puzzle.boss_window_seconds == 0.0
    assert restored.puzzle.boss_station_cooldown_seconds == 0.0
    assert restored.puzzle.boss_station_ready is False
    assert restored.puzzle.boss_started is False
    assert restored.puzzle.boss_station_opened is False


def test_custom_hadal_pressure_station_only_appears_after_boss_and_opens_during_recovery():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    station_id = "hadal-sovereign-station"
    puzzle = CustomLevelPuzzle(
        {
            "type": "reach_exit",
            "boss_station": {
                "trigger": "device", "device_id": station_id,
                "active_state": True, "requires_complete": True,
                "requires_boss_recovery": True,
                "min_boss_recovery_seconds": 0.5,
                "window_seconds": 1.7, "cooldown_seconds": 1.3,
                "hint": "PRESSURE CORE EXPOSED — Strike the Hadal Sovereign now!",
            },
        },
        devices=[{
            "id": station_id, "label": "Pressure Core Station",
            "x": 4480.0, "y": 335.0, "initial_state": False,
            "required": False,
        }],
    )
    diver = Player(x=4480 - 33, y=335 - 21.5)

    puzzle.nearest(diver)
    assert puzzle._nearest_device is None

    boss = SimpleNamespace(defeated=False, dash_state={"phase": "dashing"}, attack_timer=0.1)
    puzzle.update_boss_station(0.0, boss)
    puzzle.nearest(diver)
    assert puzzle._nearest_device is not None
    assert puzzle.interact(diver).startswith("Wait for the Hadal Sovereign")
    assert puzzle.states[station_id] is False

    boss.dash_state = None
    boss.attack_timer = 0.6
    puzzle.update_boss_station(0.0, boss)
    puzzle.nearest(diver)
    assert puzzle.interact(diver) == "PRESSURE CORE EXPOSED — Strike the Hadal Sovereign now!"
    assert puzzle.states[station_id] is False
    assert puzzle.last_interaction_id == station_id
    assert puzzle.is_boss_vulnerable()

    puzzle.nearest(diver)
    assert puzzle.interact(diver) == "The Pressure Core Station is recharging."
    assert puzzle.states[station_id] is False

def test_custom_hadal_station_window_is_interrupted_when_recovery_ends():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    station_id = "hadal-sovereign-station"
    puzzle = CustomLevelPuzzle(
        {
            "type": "reach_exit",
            "boss_station": {
                "trigger": "device", "device_id": station_id,
                "active_state": True, "requires_complete": True,
                "requires_boss_recovery": True,
                "min_boss_recovery_seconds": 0.5,
                "window_seconds": 1.7, "cooldown_seconds": 1.3,
            },
        },
        devices=[{
            "id": station_id, "label": "Pressure Core Station",
            "x": 4480.0, "y": 335.0, "initial_state": False,
            "required": False,
        }],
    )
    diver = Player(x=4480 - 33, y=335 - 21.5)
    boss = SimpleNamespace(defeated=False, dash_state=None, attack_timer=0.6)

    puzzle.update_boss_station(0.0, boss)
    assert "exposed" in puzzle.interact(diver).lower()
    assert puzzle.is_boss_vulnerable()

    boss.dash_state = {"phase": "dashing"}
    puzzle.update_boss_station(0.05, boss)
    assert not puzzle.is_boss_vulnerable()
    assert not puzzle.boss_station_ready

    boss.dash_state = None
    boss.attack_timer = 0.6
    puzzle.update_boss_station(0.0, boss)
    assert not puzzle.is_boss_vulnerable()
    # The interrupted window does not erase the authored total station lockout.
    assert not puzzle.boss_station_ready
    puzzle.update_boss_station(3.0, boss)
    assert puzzle.boss_station_ready

    boss.defeated = True
    puzzle.update_boss_station(0.0, boss)
    puzzle.nearest(diver)
    assert puzzle._nearest_device is None
    assert not puzzle.boss_station_started


def test_level_eighteen_rejects_bool_integer_aliases_and_recovers_invalid_controls():
    puzzle = LevelEighteenPuzzle()
    puzzle.states.update({
        "intake-valve": 1,
        "intake-deflector": True,
        "hidden-echo-receiver": 1,
        "pressure-coil": 1,
        "light-coil": True,
        "intake-prism": 1,
        "engine-prism": 1,
        "engine-heart": 1,
    })

    assert puzzle.progress == (0, len(puzzle.required))
    assert puzzle.completed is False
    fields = {item["id"]: item for item in puzzle.pressure_field_render_data}
    assert fields["engine-lift-pressure"]["active"] is False
    assert fields["engine-crossflow-pressure"]["active"] is False

    valve = Player(x=700 - 33, y=340 - 21.5)
    puzzle.interact(valve)
    assert puzzle.states["intake-valve"] is True

    deflector = Player(x=1450 - 33, y=335 - 21.5)
    puzzle.interact(deflector)
    assert puzzle.states["intake-deflector"] == 1

    puzzle.revealed.add("hidden-echo-receiver")
    puzzle.states["intake-prism"] = 1
    hidden = Player(x=2300 - 33, y=330 - 21.5)
    assert puzzle.interact(hidden).startswith("Align the intake deflector")
    assert puzzle.states["hidden-echo-receiver"] == 1

    puzzle.states["hidden-echo-receiver"] = True
    puzzle.states["pressure-coil"] = 1
    coil = Player(x=3000 - 33, y=340 - 21.5)
    puzzle.interact(coil)
    assert puzzle.states["pressure-coil"] is True

    puzzle.states["light-coil"] = True
    light_coil = Player(x=3600 - 33, y=335 - 21.5)
    puzzle.interact(light_coil)
    assert puzzle.states["light-coil"] == 1
