from __future__ import annotations

from orca_game.game import Game
from orca_game.custom_level import to_campaign_level, validate_level


def light_level(*, network: dict, movable_objects: list[dict] | None = None) -> dict:
    return {
        "format": "orca-level",
        "version": 1,
        "name": "Optical test",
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
        "objective": {
            "type": "complete_devices",
            "required_states": [{"id": "receiver", "state": True}],
        },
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
            {"id": "mirror", "label": "Mirror", "x": 200, "y": 100, "initial_state": 0},
            {"id": "receiver", "label": "Receiver", "x": 180, "y": 60, "initial_state": False},
        ],
        "movable_objects": movable_objects or [],
        "light_network": network,
    }


def base_network() -> dict:
    return {
        "maxBounces": 4,
        "maxSegments": 64,
        "sources": [{
            "id": "lamp", "x": 100, "y": 100, "direction": [1, 0],
            "maxDistance": 500, "color": "#ffffff", "harmful": False,
        }],
        "mirrors": [{
            "deviceId": "mirror", "x": 200, "y": 100, "radius": 20,
            "normals": [[0.70710678, 0.70710678]],
        }],
        "receivers": [{"id": "receiver", "x": 180, "y": 60, "radius": 10}],
        "obstacles": [],
    }


def test_custom_light_network_reflects_rays_and_activates_receivers() -> None:
    data = light_level(network=base_network())
    assert not [issue for issue in validate_level(data) if issue.severity == "error"]
    game = Game(custom_level=to_campaign_level(data), custom_objective=data["objective"])
    assert game.puzzle.states["receiver"] is True
    assert game.puzzle.completed is True
    assert [segment["hit_type"] for segment in game.puzzle.beam_segments] == [
        "mirror", "receiver",
    ]


def test_custom_light_network_uses_live_movable_object_occlusion() -> None:
    network = base_network()
    network["mirrors"] = []
    network["receivers"] = [{"id": "receiver", "x": 400, "y": 100, "radius": 10}]
    network["obstacles"] = [{"object_id": "blocker", "blocksLight": True}]
    movable = [{
        "id": "blocker", "x": 200, "y": 100, "w": 24, "h": 40,
        "bounds": [0, 1000, 0, 700], "stops": [], "snap_radius": 20,
        "field_response_tags": [],
    }]
    data = light_level(network=network, movable_objects=movable)
    game = Game(custom_level=to_campaign_level(data), custom_objective={"type": "reach_exit"})
    assert game.puzzle.states["receiver"] is False
    assert game.puzzle.beam_segments[0]["hit_type"] == "obstacle"

    game.movable_objects.positions["blocker"]["y"] = 300
    game._update_custom_light_network()
    assert game.puzzle.states["receiver"] is True
    assert game.puzzle.beam_segments[0]["hit_type"] == "receiver"


def test_custom_light_network_prisms_split_into_coloured_receiver_paths() -> None:
    network = {
        "maxBounces": 4,
        "maxSegments": 64,
        "sources": [{
            "id": "white-lamp", "x": 100, "y": 100, "direction": [1, 0],
            "maxDistance": 500, "color": "#ffffff",
        }],
        "mirrors": [],
        "prisms": [{
            "id": "splitter", "x": 200, "y": 100, "radius": 20,
            "outputs": [
                {"angle": 1.57079632679, "color": "#ff0000", "intensity": 0.5},
                {"angle": -1.57079632679, "color": "#0000ff", "intensity": 0.5},
            ],
        }],
        "receivers": [
            {"id": "receiver-red", "x": 180, "y": 150, "radius": 10, "color": "#ff0000"},
            {"id": "receiver-blue", "x": 180, "y": 50, "radius": 10, "color": "#0000ff"},
        ],
        "obstacles": [],
    }
    data = light_level(network=network)
    data["puzzle_devices"].extend([
        {"id": "receiver-red", "label": "Red receiver", "x": 180, "y": 150},
        {"id": "receiver-blue", "label": "Blue receiver", "x": 180, "y": 50},
    ])
    data["objective"] = {"type": "reach_exit"}
    assert not [issue for issue in validate_level(data) if issue.severity == "error"]
    game = Game(custom_level=to_campaign_level(data), custom_objective=data["objective"])
    assert game.puzzle.states["receiver-red"] is True
    assert game.puzzle.states["receiver-blue"] is True


def test_light_network_validation_accepts_prisms_and_rejects_bad_outputs() -> None:
    network = {
        "maxBounces": 4,
        "maxSegments": 64,
        "sources": [{
            "id": "lamp", "x": 100, "y": 100, "direction": [1, 0],
            "maxDistance": 500, "color": "#ffffff",
        }],
        "mirrors": [],
        "prisms": [{
            "id": "splitter", "x": 200, "y": 100, "radius": 20,
            "outputs": [
                {"angle": 1.0, "color": "#ff0000", "intensity": 0.5},
                {"angle": -1.0, "color": "#0000ff", "intensity": 0.5},
            ],
        }],
        "receivers": [],
        "obstacles": [],
    }
    data = light_level(network=network)
    assert not [issue for issue in validate_level(data) if issue.severity == "error"]
    network["prisms"][0]["outputs"] = [{"angle": 1, "color": "not-a-colour"}]
    messages = [issue.message for issue in validate_level(data) if issue.severity == "error"]
    assert any("2 to 4 light outputs" in message for message in messages)


def test_custom_harmful_light_beam_uses_the_shared_hazard_damage_path() -> None:
    network = base_network()
    network["mirrors"] = []
    network["receivers"] = []
    network["sources"][0]["harmful"] = True
    network["sources"][0]["hazardWidth"] = 20
    data = light_level(network=network)
    game = Game(custom_level=to_campaign_level(data), custom_objective={"type": "reach_exit"})
    game.player.x = 200
    game.player.y = 80
    game.player.invulnerability_seconds = 0.0
    before = game.lives
    game._apply_light_hazards()
    assert game.lives == before - 1
