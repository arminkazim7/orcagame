from __future__ import annotations

from orca_game.moving_platforms import MovingPlatformSet


def _floe_definition() -> dict:
    return {
        "id": "test-floe",
        "x": 100.0,
        "y": 100.0,
        "w": 80.0,
        "h": 24.0,
        "target_x": 200.0,
        "water": {
            "x": 0.0, "y": 0.0, "w": 500.0, "h": 500.0,
            "surface_y": 140.0, "active_surface_y": 80.0,
            "valve_device": "valve", "device_value": 1,
            "transition_speed": 90.0,
        },
        "current": {
            "x": 0.0, "y": 0.0, "w": 500.0, "h": 500.0,
            "flow_x": 100.0, "flow_y": 0.0,
            "device_id": "valve", "device_value": 1,
        },
    }


def test_moving_platform_water_and_current_gates_require_exact_state_type():
    moving = MovingPlatformSet([_floe_definition()])

    # True is not the numeric state 1: the basin stays at its resting surface
    # and the current must not accelerate the floe.
    moving.update(1.0 / 30.0, [], {"valve": True})
    assert moving.water_surfaces["test-floe"] == 140.0
    assert moving.motion["test-floe"]["x"] == 100.0

    # The authored integer state activates both water movement and current.
    moving.update(1.0 / 30.0, [], {"valve": 1})
    assert moving.water_surfaces["test-floe"] < 140.0
    assert moving.motion["test-floe"]["x"] > 100.0


def test_moving_platform_boolean_water_and_current_gates_match_boolean_state():
    definition = _floe_definition()
    definition["water"]["device_value"] = True
    definition["current"]["device_value"] = True
    moving = MovingPlatformSet([definition])

    moving.update(1.0 / 30.0, [], {"valve": 1})
    assert moving.water_surfaces["test-floe"] == 140.0
    assert moving.motion["test-floe"]["x"] == 100.0

    moving.update(1.0 / 30.0, [], {"valve": True})
    assert moving.water_surfaces["test-floe"] < 140.0
    assert moving.motion["test-floe"]["x"] > 100.0
