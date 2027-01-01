"""Requirements referenced by this module: OG-GAME-004, OG-CUSTOM-003, OG-CUSTOM-005, OG-CUSTOM-PUZZLE-001, OG-CUSTOM-PUZZLE-002."""

from __future__ import annotations

from types import SimpleNamespace

from orca_game.custom_puzzle import CustomLevelPuzzle


def test_complete_devices_progress_and_completion_require_same_state_type():
    puzzle = CustomLevelPuzzle(
        {"type": "complete_devices", "required_states": [{"id": "switch", "state": 1}]},
        devices=[{"id": "switch", "initial_state": True}],
    )

    assert puzzle.progress == (0, 1)
    assert puzzle.completed is False

    puzzle.states["switch"] = 1
    assert puzzle.progress == (1, 1)
    assert puzzle.completed is True


def test_device_transition_from_state_does_not_alias_boolean_and_integer():
    puzzle = CustomLevelPuzzle(
        {"type": "complete_devices", "required_states": []},
        devices=[{
            "id": "switch",
            "initial_state": True,
            "transitions": [{"from_state": 1, "to_state": False, "after_seconds": 0.1}],
        }],
    )

    puzzle._schedule_device_transitions("switch", True)
    assert puzzle.device_transition_timers == {}

    puzzle.states["switch"] = 1
    puzzle._schedule_device_transitions("switch", 1)
    assert puzzle.device_transition_timers == {("switch", 0): 0.1}

    puzzle.update(0.1)
    assert puzzle.states["switch"] is False


def test_sequence_progress_does_not_treat_boolean_as_integer_state():
    puzzle = CustomLevelPuzzle(
        {"type": "sequence_devices", "steps": [{"id": "switch", "state": 1}]},
        devices=[{"id": "switch", "initial_state": False}],
    )

    puzzle._record_sequence_state("switch", True)

    assert puzzle.sequence_index == 0
    assert puzzle.sequence_failed is True
    assert puzzle.completed is False


def test_device_interaction_prerequisite_uses_exact_state_type():
    puzzle = CustomLevelPuzzle(
        {
            "type": "complete_devices",
            "required_states": [{"id": "gate", "state": True}],
        },
        devices=[
            {"id": "lever", "x": 100.0, "y": 100.0, "initial_state": True},
            {
                "id": "gate", "x": 250.0, "y": 100.0, "initial_state": False,
                "requires": [{"id": "lever", "state": 1}],
            },
        ],
    )
    actor = SimpleNamespace(
        x=235.0, y=85.0, width=30.0, height=30.0,
        center_x=250.0, center_y=100.0,
    )

    puzzle.nearest(actor)
    hint = puzzle.interact(actor)

    assert "locked" in hint.lower()
    assert puzzle.states["gate"] is False
