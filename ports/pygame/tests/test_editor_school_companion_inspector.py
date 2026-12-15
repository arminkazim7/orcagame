"""Native editor coverage for authored school, companion and duet profiles."""
import pytest


def test_editor_exposes_and_round_trips_school_companion_and_duet_profiles():
    from orca_game.editor import Editor

    editor = Editor(create_window=False)
    try:
        fields = {row[0] for row in editor._inspector_specs()}
        assert {
            "objective.school", "objective.companion",
            "objective.duet", "objective.diver_plates",
        }.issubset(fields)

        school = {"start": [100, 120], "bounds": [0, 0, 500, 500], "route": [[200, 120]]}
        companion = {
            "enabled": True, "start": {"x": 140, "y": 120},
            "task": {"x": 420, "y": 200, "device_id": "root-switch"},
        }
        duet = {"enabled": True, "solo_release_device": "solo-cache"}
        plates = [{"id": "dawn", "player_index": 0}, {"id": "dusk", "player_index": 1}]

        editor._apply_inspector_value("objective.school", __import__("json").dumps(school))
        editor._apply_inspector_value("objective.companion", __import__("json").dumps(companion))
        editor._apply_inspector_value("objective.duet", __import__("json").dumps(duet))
        editor._apply_inspector_value("objective.diver_plates", __import__("json").dumps(plates))

        assert editor.doc["objective"]["school"] == school
        assert editor.doc["objective"]["companion"] == companion
        assert editor.doc["objective"]["duet"] == duet
        assert editor.doc["objective"]["diver_plates"] == plates
    finally:
        editor.running = False


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("objective.school", "[]", "School must be a JSON object"),
        ("objective.companion", "null", "Companion must be a JSON object"),
        ("objective.duet", "[]", "Duet must be a JSON object"),
        ("objective.diver_plates", "{}", "Diver plates must be a JSON array"),
        ("objective.diver_plates", '[1, "dusk"]', "Diver plates must be a JSON array of objects"),
    ],
)
def test_editor_rejects_malformed_school_companion_and_duet_profiles(field, value, message):
    from orca_game.editor import Editor

    editor = Editor(create_window=False)
    try:
        editor._apply_inspector_value(field, value)
        assert editor.message == message
    finally:
        editor.running = False
