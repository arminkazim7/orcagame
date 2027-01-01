"""Requirements referenced by this module: OG-GAME-003, OG-GAME-007, OG-ECOLOGY-006, OG-L13-001, OG-L16-001, OG-L18-001, OG-GAME-008."""

from __future__ import annotations

import json

import pytest

from orca_game.custom_level import from_campaign_level, to_campaign_level, validate_level
from orca_game.game import Game
from orca_game.editor.app import Editor


def environment_level() -> dict:
    return {
        "format": "orca-level",
        "version": 1,
        "name": "Environment test",
        "realm": "custom",
        "width": 4800,
        "height": 840,
        "start": {"x": 80, "y": 432},
        "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
        "background": {"top": "#0b7189", "bottom": "#43c6ac"},
        "theme": {
            "terrain": "#a94f54", "trim": "#ffb36b", "accent": "#ff6f91",
            "detail": "#ffe0a8", "style": "coral",
        },
        "objective": {"type": "reach_exit"},
        "boss": None,
        "platforms": [
            {"id": "start-floor", "x": 0, "y": 480, "w": 760, "h": 80,
             "one_way": False, "angle": 0.0},
            {"id": "exit-floor", "x": 4500, "y": 480, "w": 300, "h": 80,
             "one_way": False, "angle": 0.0},
        ],
        "hazards": [],
        "decorations": [],
        "enemies": [],
        "collectibles": [],
        "puzzle_devices": [
            {"id": "dome-switch", "label": "Dome switch", "x": 120, "y": 120},
        ],
        "breath_profile": {
            "zone": [0, 0, 500, 500],
            "pockets": [{"id": "air-pocket", "x": 90, "y": 90, "w": 80, "h": 80}],
            "max_air": 100,
            "drain_per_second": 10,
            "refill_per_second": 40,
            "warning_at": 25,
            "grace_seconds": 3,
            "damage_interval_seconds": 2,
        },
        "pressure_profile": {
            "zone": [0, 0, 500, 500],
            "domes": [{
                "id": "safe-dome", "x": 90, "y": 90, "w": 80, "h": 80,
                "device_id": "dome-switch", "device_value": True,
            }],
            "fields": [
                {
                    "id": "cross-current", "x": 0, "y": 0, "w": 500, "h": 500,
                    "vx": 100, "vy": 0, "strength": 1,
                },
                {
                    "id": "dome-jet", "x": 0, "y": 0, "w": 500, "h": 500,
                    "vx": 0, "vy": 100, "strength": 1, "device_id": "dome-switch",
                },
            ],
            "max_exposure": 100,
            "exposure_per_second": 20,
            "recovery_per_second": 40,
            "warning_at": 60,
            "grace_seconds": 2,
            "damage_interval_seconds": 1.5,
        },
    }


def test_custom_breath_profile_round_trips_and_drains_refills() -> None:
    data = environment_level()
    assert not [issue for issue in validate_level(data) if issue.severity == "error"]
    level = to_campaign_level(data)
    assert level.breath_profile == data["breath_profile"]
    assert from_campaign_level(level)["breath_profile"] == data["breath_profile"]

    game = Game(custom_level=level, custom_objective=data["objective"])
    game.player.x, game.player.y = 250, 250
    result = game.breath_system.update(game.player, 1.0, 0)
    assert result["air"] == 90
    game.player.x, game.player.y = 100, 100
    result = game.breath_system.update(game.player, 1.0, 0)
    assert result["air"] == 100
    assert result["pocket_id"] == "air-pocket"


def test_custom_pressure_profile_reuses_depth_protection_and_gated_fields() -> None:
    data = environment_level()
    level = to_campaign_level(data)
    game = Game(custom_level=level, custom_objective=data["objective"])
    game.player.x, game.player.y = 250, 250
    game.player.vx = 0
    game._apply_custom_pressure_fields(0.05)
    assert game.player.vx > 0
    assert game.player.vy == 0
    game.puzzle.states["dome-switch"] = True
    game.player.vy = 0
    game._apply_custom_pressure_fields(0.05)
    assert game.player.vy > 0

    result = game.pressure_depth.update(game.player, 1.0, game.puzzle.states)
    assert result["exposure"] == 20
    assert result["protected"] is False
    game.puzzle.states["dome-switch"] = True
    game.player.x, game.player.y = 100, 100
    result = game.pressure_depth.update(game.player, 1.0, game.puzzle.states)
    assert result["protected"] is True
    assert result["dome_id"] == "safe-dome"
    assert result["exposure"] == 0


def test_custom_environment_profiles_validate_geometry_and_device_gates() -> None:
    data = environment_level()
    data["breath_profile"]["zone"] = [0, 0, 0, 500]
    data["pressure_profile"]["domes"][0]["device_id"] = "missing-device"
    messages = [issue.message for issue in validate_level(data) if issue.severity == "error"]
    assert any("breath_profile.zone width and height must be positive" in message for message in messages)
    assert any("missing puzzle device" in message for message in messages)


def test_editor_inspector_authors_custom_breath_and_pressure_profiles() -> None:
    editor = Editor.__new__(Editor)
    editor.doc = environment_level()
    editor.selected = None
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.message = ""
    specs = {row[0]: row for row in editor._inspector_specs()}
    assert "breath_profile" not in specs
    assert "pressure_profile" not in specs
    assert "breath_profile.drain_per_second" in specs
    assert "pressure_profile.exposure_per_second" in specs

    editor._apply_inspector_value("breath_profile.drain_per_second", 12)
    editor._apply_inspector_value("pressure_profile.exposure_per_second", 24)
    assert editor.doc["breath_profile"]["drain_per_second"] == 12
    assert editor.doc["pressure_profile"]["exposure_per_second"] == 24



def test_custom_pressure_environment_tracks_both_coop_divers_independently() -> None:
    data = environment_level()
    level = to_campaign_level(data)
    game = Game(custom_level=level, custom_objective=data["objective"], coop=True)
    partner = game.partner
    assert partner is not None
    assert game.pressure_depth_partner is not None
    assert game.pressure_depth_partner is not game.pressure_depth

    game.player.x, game.player.y = 250, 250
    partner.x, partner.y = 260, 260
    game.player.vx = partner.vx = 0
    game._apply_custom_pressure_fields(0.05)
    assert game.player.vx == partner.vx == 5

    # Pressure exposure is stored per diver: only Player 1 is in the authored zone.
    partner.x, partner.y = 700, 700
    first = game.pressure_depth.update(game.player, 1.0, game.puzzle.states)
    second = game.pressure_depth_partner.update(partner, 1.0, game.puzzle.states)
    assert first["exposure"] == 20
    assert second["exposure"] == 0

    # Moving Player 2 into danger must not overwrite Player 1's accumulated exposure.
    partner.x, partner.y = 300, 300
    second = game.pressure_depth_partner.update(partner, 1.0, game.puzzle.states)
    assert second["exposure"] == 20
    assert game.pressure_depth.exposure == 20


def test_custom_breath_environment_keeps_coop_air_recovery_and_damage_independent() -> None:
    data = environment_level()
    level = to_campaign_level(data)
    game = Game(custom_level=level, custom_objective=data["objective"], coop=True)
    partner = game.partner
    assert partner is not None
    assert game.breath_system is not None

    # Player 1 drains in the hazardous zone while Player 2 refills in a pocket.
    game.player.x, game.player.y = 250, 250
    partner.x, partner.y = 100, 100
    first = game.breath_system.update(game.player, 10.0, 0)
    second = game.breath_system.update(partner, 10.0, 1)
    assert first["air"] == 0
    assert first["grace_remaining"] == 3
    assert second["air"] == 100
    assert second["pocket_id"] == "air-pocket"

    # Player 1's grace and damage timers advance without affecting Player 2.
    first = game.breath_system.update(game.player, 3.0, 0)
    assert first["grace_remaining"] == 0
    assert first["damage"] is False
    first = game.breath_system.update(game.player, 2.0, 0)
    assert first["damage"] is True
    second = game.breath_system.update(partner, 2.0, 1)
    assert second["damage"] is False
    assert second["air"] == 100

    # Leaving the zone restores only the diver who exits; the other keeps draining.
    game.player.x, game.player.y = 700, 700
    partner.x, partner.y = 250, 250
    first = game.breath_system.update(game.player, 0.1, 0)
    second = game.breath_system.update(partner, 1.0, 1)
    assert first["air"] == 100
    assert first["grace_remaining"] == 3
    assert second["air"] == 90


@pytest.mark.parametrize("falling_index", [0, 1])
def test_custom_coop_respawn_resets_only_fallen_divers_environment_state(falling_index: int) -> None:
    data = environment_level()
    level = to_campaign_level(data)
    game = Game(custom_level=level, custom_objective=data["objective"], coop=True)
    partner = game.partner
    assert partner is not None
    assert game.breath_system is not None
    assert game.pressure_depth is not None
    assert game.pressure_depth_partner is not None

    actors = (game.player, partner)
    for index, actor in enumerate(actors):
        game.breath_system.update(actor, 1.0, index)
    game.pressure_depth.update(game.player, 1.0, game.puzzle.states)
    game.pressure_depth_partner.update(partner, 1.0, game.puzzle.states)
    assert game.breath_system.states.keys() == {0, 1}
    assert game.pressure_depth.exposure > 0
    assert game.pressure_depth_partner.exposure > 0

    fallen = actors[falling_index]
    fallen.y = 700
    game._check_void_fall(fallen)

    surviving_index = 1 - falling_index
    assert falling_index not in game.breath_system.states
    assert surviving_index in game.breath_system.states
    if falling_index == 0:
        assert game.pressure_depth.exposure == 0
        assert game.pressure_depth_partner.exposure > 0
    else:
        assert game.pressure_depth_partner.exposure == 0
        assert game.pressure_depth.exposure > 0


def test_custom_coop_checkpoint_recovery_resets_both_divers_environment_state() -> None:
    data = environment_level()
    level = to_campaign_level(data)
    game = Game(custom_level=level, custom_objective=data["objective"], coop=True)
    partner = game.partner
    assert partner is not None
    assert game.breath_system is not None
    assert game.pressure_depth is not None
    assert game.pressure_depth_partner is not None

    game.breath_system.update(game.player, 1.0, 0)
    game.breath_system.update(partner, 1.0, 1)
    game.pressure_depth.update(game.player, 1.0, game.puzzle.states)
    game.pressure_depth_partner.update(partner, 1.0, game.puzzle.states)
    game.lives = 1
    game.player.y = 700

    game._check_void_fall(game.player)

    assert game.deaths == 1
    assert game.lives == 3
    assert game.breath_system.states == {}
    assert game.pressure_depth.exposure == 0
    assert game.pressure_depth_partner.exposure == 0
