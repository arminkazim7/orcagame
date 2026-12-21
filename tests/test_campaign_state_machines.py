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
