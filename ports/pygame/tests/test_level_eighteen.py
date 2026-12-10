from __future__ import annotations

import pytest

from orca_game.bosses import BOSS_DEFINITIONS
from orca_game.game import Game
from orca_game.level_eighteen import (
    PRESSURE_DOMES,
    LevelEighteenPuzzle,
    PressureDepthSystem,
)
from orca_game.models import Player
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
    assert len(level.decorations) == 9
    assert [(p.x, p.y, p.platform_index) for p in level.enemy_spawn_points] == [
        (1100, 340, 1), (1810, 260, 1), (3300, 270, 3), (4550, 315, 3)
    ]
    items = {item.id: item for item in level.collectibles}
    assert (items["checkpoint-18-5"].x, items["checkpoint-18-5"].y) == (2180, 465)
    assert (items["badge-18"].x, items["badge-18"].y) == (2455, 442)
    assert level.boss_id == "hadal-sovereign"


def test_level_eighteen_ports_pressure_coil_water_gate_and_keeps_boss_route():
    game = Game(level_number=18)

    assert isinstance(game.puzzle, LevelEighteenPuzzle)
    assert game.puzzle.completed
    assert game.puzzle.progress == (0, 1)
    assert game.puzzle.states["pressure-coil"] is False
    assert game.puzzle.water_surface_y == 440.0
    assert game.boss_arena == (3080, 480, 1720, 210.0)
    assert game.bosses.boss is None

    game.player.x = 3080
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
    assert game.puzzle.progress == (0, 1)



def test_engine_intake_water_rises_at_authored_rate_when_pressure_coil_opens():
    puzzle = LevelEighteenPuzzle()
    valve_user = Player(x=2967, y=318.5)

    assert puzzle.water_surface_y == 440.0
    puzzle.interact(valve_user)
    assert puzzle.states["pressure-coil"] is True
    for _ in range(10):
        puzzle.update(0.05)
    assert puzzle.water_surface_y == pytest.approx(385.0)
    for _ in range(10):
        puzzle.update(0.05)
    assert puzzle.water_surface_y == pytest.approx(330.0)
    for _ in range(4):
        puzzle.update(0.05)
    assert puzzle.water_surface_y == pytest.approx(315.0)

    diver = Player(x=2300, y=330, vx=40.0)
    puzzle.apply_water_volumes(0.05, (diver,))
    assert diver.vy < 0.0
    assert diver.vx < 40.0

    puzzle.interact(valve_user)
    for _ in range(10):
        puzzle.update(0.05)
    assert puzzle.states["pressure-coil"] is False
    assert puzzle.water_surface_y == pytest.approx(370.0)
