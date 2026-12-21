from __future__ import annotations

from orca_game.campaign_state_machines import DeviceStateMachines


def test_cycle_with_invalid_saved_value_recovers_to_first_authored_state():
    states = {"valve": True, "deflector": "stale-value", "receiver": False}
    machines = DeviceStateMachines([{
        "id": "deflector-cycle",
        "mode": "cycle",
        "device_id": "deflector",
        "states": [0, 1, 2, 3],
        "target_state": 2,
        "requires": [{"id": "valve", "state": True}],
        "effects": [{"device_id": "receiver", "state": True}],
    }])

    handled, hint = machines.interact("deflector", states)

    assert handled is True
    assert states["deflector"] == 0
    assert states["receiver"] is True
    assert hint == "deflector state 0; target 2."

    # The next interaction continues from the restored first state.
    handled, hint = machines.interact("deflector", states)
    assert handled is True
    assert states["deflector"] == 1
    assert hint == "deflector state 1; target 2."


def test_boolean_prerequisite_does_not_match_integer_state():
    states = {"valve": True, "deflector": 0}
    machines = DeviceStateMachines([{
        "mode": "cycle",
        "device_id": "deflector",
        "states": [0, 1, 2],
        "target_state": 1,
        "requires": [{"id": "valve", "state": 1}],
        "blocked_hint": "Open the correctly typed valve state.",
    }])

    handled, hint = machines.interact("deflector", states)
    assert handled is True
    assert hint == "Open the correctly typed valve state."
    assert states["deflector"] == 0

    states["valve"] = 1
    handled, hint = machines.interact("deflector", states)
    assert handled is True
    assert states["deflector"] == 1
    assert hint == "deflector aligned."


def test_boolean_saved_cycle_value_does_not_alias_integer_cycle_state():
    states = {"deflector": True}
    machines = DeviceStateMachines([{
        "mode": "cycle",
        "device_id": "deflector",
        "states": [0, 1, 2],
        "target_state": 2,
    }])

    handled, hint = machines.interact("deflector", states)
    assert handled is True
    # True is not the numeric state 1, so invalid-state recovery starts at 0.
    assert states["deflector"] == 0
    assert hint == "deflector state 0; target 2."


def test_ordered_progress_does_not_treat_boolean_as_integer_step_state():
    states = {"first": True, "second": False}
    machines = DeviceStateMachines([{
        "mode": "ordered",
        "steps": [
            {"device_id": "first", "state": 1},
            {"device_id": "second", "state": True},
        ],
        "wrong_hint": "Restore the first device before the second.",
    }])

    handled, hint = machines.interact("second", states)
    assert handled is True
    assert hint == "Restore the first device before the second."
    assert states == {"first": True, "second": False}


def test_cycle_target_comparison_preserves_boolean_integer_distinction():
    states = {"deflector": 0}
    machines = DeviceStateMachines([{
        "mode": "cycle",
        "device_id": "deflector",
        "states": [0, 1, 2],
        "target_state": True,
    }])

    handled, hint = machines.interact("deflector", states)
    assert handled is True
    assert states["deflector"] == 1
    assert hint == "deflector state 1; target True."


def test_cycle_with_missing_state_key_uses_normal_initial_transition():
    states = {"valve": True}
    machines = DeviceStateMachines([{
        "mode": "cycle",
        "device_id": "deflector",
        "states": [0, 1, 2],
        "target_state": 2,
        "requires": [{"id": "valve", "state": True}],
    }])

    handled, hint = machines.interact("deflector", states)

    assert handled is True
    assert states["deflector"] == 1
    assert hint == "deflector state 1; target 2."
