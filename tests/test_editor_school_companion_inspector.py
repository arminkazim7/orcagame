"""Structured authoring and runtime regressions for school, duet and diver actors.

Requirements referenced by this module: OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016.
"""

from types import SimpleNamespace

import pytest


def _editor():
    from orca_game.editor import Editor

    editor = Editor(create_window=False)
    editor.selected = None
    editor.selected_items.clear()
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    return editor


def test_school_and_duet_inspector_uses_typed_properties_not_raw_json():
    editor = _editor()
    editor.doc["puzzle_devices"] = [
        {"id": "dawn", "x": 100.0, "y": 120.0, "initial_state": False},
        {"id": "dusk", "x": 200.0, "y": 120.0, "initial_state": False},
        {"id": "solo", "x": 300.0, "y": 120.0, "initial_state": False},
        {"id": "cache", "x": 400.0, "y": 120.0, "initial_state": False},
        {"id": "task", "x": 500.0, "y": 120.0, "initial_state": False},
    ]
    editor.doc["objective"].update({
        "school": {
            "start": {"x": 100.0, "y": 120.0},
            "bounds": [0.0, 0.0, 1200.0, 700.0],
            "speed": 150.0,
            "scatter_speed": 95.0,
            "scatter_seconds": 2.0,
            "reform_seconds": 1.25,
            "member_count": 4,
            "member_offsets": [-18.0, -6.0, 6.0, 18.0],
            "call_radius": 750.0,
            "follow_seconds": 6.0,
            "field_tags": ["attractible"],
            "route": [],
        },
        "duet": {
            "min_players": 2, "dawn_device": "dawn", "dusk_device": "dusk",
            "solo_switch_device": "solo", "cache_device": "cache",
        },
        "companion": {
            "enabled": True,
            "task": {
                "x": 520.0, "y": 160.0, "device_id": "task",
                "prerequisites": [{"id": "dawn", "state": True}],
            },
        },
    })

    rows = {row[0]: row for row in editor._inspector_specs()}
    assert "objective.school" not in rows
    assert "objective.companion" not in rows
    assert "objective.duet" not in rows
    assert "objective.diver_plates" not in rows
    assert {
        "objective.school.speed",
        "objective.school.scatter_speed",
        "objective.school.scatter_seconds",
        "objective.school.reform_seconds",
        "objective.school.member_count",
        "objective.school.call_radius",
        "objective.school.follow_seconds",
        "objective.school.field_tags",
        "objective.school.bounds.0",
        "objective.school.member_offsets.0",
        "objective.duet.min_players",
        "objective.duet.dawn_device",
        "objective.duet.dusk_device",
        "objective.duet.solo_switch_device",
        "objective.duet.cache_device",
        "objective.companion.task.prerequisites",
        "objective.companion.task.prerequisite_state.dawn",
    }.issubset(rows)
    assert rows["objective.school.field_tags"][3] == "refs"
    assert rows["objective.school.scatter_seconds"][3] == "number"
    assert rows["objective.companion.task.prerequisites"][3] == "refs"
    assert rows["objective.companion.task.prerequisites"][2] == ["dawn"]

    editor._apply_inspector_value("objective.school.scatter_seconds", "2.5")
    editor._apply_inspector_value("objective.school.member_count", "6")
    editor._apply_inspector_value("objective.duet.min_players", "2")
    editor._toggle_reference_option("objective.school.field_tags", "repellible")
    editor._toggle_reference_option("objective.companion.task.prerequisites", "dusk")
    editor._apply_inspector_value("objective.companion.task.prerequisite_state.dawn", False)

    school = editor.doc["objective"]["school"]
    assert school["scatter_seconds"] == 2.5
    assert school["member_count"] == 6
    assert school["field_tags"] == ["attractible", "repellible"]
    assert editor.doc["objective"]["duet"]["min_players"] == 2
    prerequisites = editor.doc["objective"]["companion"]["task"]["prerequisites"]
    assert prerequisites == [{"id": "dawn", "state": False}, {"id": "dusk", "state": True}]
    assert type(prerequisites[0]["state"]) is bool


def test_selected_companion_task_prerequisites_are_device_pickers():
    editor = _editor()
    editor.doc["puzzle_devices"] = [
        {"id": "switch-a", "x": 100.0, "y": 100.0, "initial_state": False},
        {"id": "switch-b", "x": 200.0, "y": 100.0, "initial_state": True},
    ]
    editor.doc["objective"]["companion"] = {
        "enabled": True,
        "task": {
            "x": 300.0, "y": 180.0, "device_id": "switch-a",
            "prerequisites": [{"id": "switch-b", "state": 1}],
        },
    }
    editor.selected = ("companion_task", 0)
    rows = {row[0]: row for row in editor._inspector_specs()}
    assert rows["prerequisites"][2] == ["switch-b"]
    assert rows["prerequisites"][3] == "refs"
    assert set(rows["prerequisites"][4]) >= {"switch-a", "switch-b"}
    assert rows["prerequisite_state.switch-b"][2] == 1
    assert rows["prerequisite_state.switch-b"][3] == "number"
    editor._set_inspector_value("prerequisite_state.switch-b", 2)
    assert editor.doc["objective"]["companion"]["task"]["prerequisites"][0]["state"] == 2


@pytest.mark.parametrize(
    ("tool", "expected_key"),
    [
        ("school_start", "school_start"),
        ("school_waypoint", "school_route"),
        ("school_lure", "school_lure"),
        ("school_plate", "school_plate"),
        ("school_entity_current", "school_entity_current"),
        ("diver_plate", "diver_plates"),
    ],
)
def test_school_and_diver_palette_tools_create_selectable_linked_objects(tool, expected_key):
    from orca_game.editor.geometry import hit_test

    editor = _editor()
    editor.tool = tool
    editor.place((420.0, 280.0))
    assert editor.selected is not None
    assert editor.selected[0] == expected_key
    item = editor._property_item()
    assert isinstance(item, dict)
    if "device_id" in item:
        assert item["device_id"] in {
            device["id"] for device in editor.doc["puzzle_devices"]
        }
    assert hit_test(editor.doc, (420.0, 280.0)) == editor.selected
    assert editor.undo


def test_duet_palette_creates_dawn_dusk_cache_and_valid_device_links():
    from orca_game.custom_level import validate_level

    editor = _editor()
    editor.tool = "duet_role_plate"
    editor.place((600.0, 280.0))
    editor.place((800.0, 280.0))
    editor.place((1000.0, 280.0))

    objective = editor.doc["objective"]
    duet = objective["duet"]
    assert duet["min_players"] == 2
    assert duet["dawn_device"] in {item["id"] for item in editor.doc["puzzle_devices"]}
    assert duet["dusk_device"] in {item["id"] for item in editor.doc["puzzle_devices"]}
    assert duet["solo_switch_device"] in {item["id"] for item in editor.doc["puzzle_devices"]}
    assert duet["cache_device"] in {item["id"] for item in editor.doc["puzzle_devices"]}
    assert duet["cache_marker"] == {"x": 1000.0, "y": 280.0}
    cache_device = next(item for item in editor.doc["puzzle_devices"]
                        if item["id"] == duet["cache_device"])
    assert (cache_device["x"], cache_device["y"]) == (1000.0, 280.0)
    assert [plate["role"] for plate in objective["diver_plates"]] == ["Dawn", "Dusk"]
    assert not [
        issue for issue in validate_level(editor.doc)
        if issue.severity == "error"
    ]


def test_actor_canvas_movement_keeps_owned_device_positions_in_sync():
    editor = _editor()
    editor.tool = "school_waypoint"
    editor.place((420.0, 280.0))
    waypoint = editor.doc["objective"]["school"]["route"][0]
    device = next(item for item in editor.doc["puzzle_devices"]
                  if item["id"] == waypoint["device_id"])
    editor._translate_profile_canvas_object("school_route", 0, 35.0, -12.0)
    assert (waypoint["x"], waypoint["y"]) == (455.0, 268.0)
    assert (device["x"], device["y"]) == (455.0, 268.0)

    editor.tool = "diver_plate"
    editor.place((700.0, 300.0))
    plate = editor.doc["objective"]["diver_plates"][0]
    plate_device = next(item for item in editor.doc["puzzle_devices"]
                        if item["id"] == plate["device_id"])
    editor._translate_profile_canvas_object("diver_plates", 0, 20.0, 15.0)
    assert plate_device["x"] == plate["x"] + plate["w"] / 2.0
    assert plate_device["y"] == plate["y"] + plate["h"] / 2.0

    editor.tool = "school_plate"
    editor.place((900.0, 350.0))
    school_plate = editor.doc["objective"]["school"]["plate"]
    cache_device = next(item for item in editor.doc["puzzle_devices"]
                        if item["id"] == school_plate["cache_device_id"])
    editor._translate_profile_canvas_object("school_plate", 0, 25.0, 10.0)
    assert (cache_device["x"], cache_device["y"]) == (
        school_plate["x"] + 170.0, school_plate["y"]
    )


def test_diver_plate_inspector_exposes_actor_slot_and_dwell_duration():
    editor = _editor()
    editor.tool = "diver_plate"
    editor.place((500.0, 280.0))
    rows = {row[0]: row for row in editor._inspector_specs()}
    assert rows["actor_index"][3] == "enum"
    assert rows["actor_index"][4] == ("any", "player 1", "player 2")
    assert rows["required_dwell_seconds"][3] == "number"
    editor._apply_inspector_value("actor_index", "player 2")
    editor._apply_inspector_value("required_dwell_seconds", "1.25")
    plate = editor._property_item()
    assert plate["actor_index"] == 1
    assert plate["required_dwell_seconds"] == 1.25


def test_legacy_school_start_and_old_diver_plate_records_normalize_to_stable_editor_records():
    from orca_game.custom_level import normalize_document

    editor = _editor()
    legacy = dict(editor.doc)
    legacy["objective"] = {
        "type": "reach_exit",
        "school": {"start": [120.0, 180.0], "route": [{"x": 260.0, "y": 180.0}]},
        "diver_plates": [{
            "device_id": "legacy-dive", "x": 300.0, "y": 200.0,
            "w": 80.0, "h": 40.0, "actor_index": 0,
        }],
    }
    normalized = normalize_document(legacy)
    assert normalized["objective"]["school"]["start"] == {"x": 120.0, "y": 180.0}
    assert normalized["objective"]["school"]["route"][0]["id"] == "school-waypoint-1"
    plate = normalized["objective"]["diver_plates"][0]
    assert plate["id"] == "diver-plate-1"
    assert plate["role"] == "Dawn"
    assert plate["required_dwell_seconds"] == 0.0


def test_diver_plate_dwell_timer_gates_activation_and_resets_when_unoccupied():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    puzzle = CustomLevelPuzzle(
        {
            "type": "complete_devices",
            "required_states": [{"id": "dawn-device", "state": True}],
            "diver_plates": [{
                "id": "dawn-plate", "role": "Dawn", "device_id": "dawn-device",
                "x": 100.0, "y": 100.0, "w": 80.0, "h": 60.0,
                "actor_index": 0, "center_test": True,
                "required_dwell_seconds": 0.5,
                "active_state": True, "inactive_state": False,
            }],
        },
        devices=[{"id": "dawn-device", "x": 140.0, "y": 130.0, "initial_state": False}],
    )
    diver = SimpleNamespace(x=120.0, y=110.0, width=20.0, height=20.0,
                            center_x=130.0, center_y=120.0)
    for _ in range(4):
        puzzle.update_diver_occupancy((diver,), 0.1)
    assert puzzle.states["dawn-device"] is False
    puzzle.update_diver_occupancy((diver,), 0.1)
    assert puzzle.states["dawn-device"] is True
    assert puzzle.diver_plate_dwell_elapsed["dawn-plate"] == pytest.approx(0.5)

    puzzle.update_diver_occupancy((), 0.1)
    assert puzzle.states["dawn-device"] is False
    assert puzzle.diver_plate_dwell_elapsed["dawn-plate"] == 0.0


def test_zero_dwell_diver_plates_keep_immediate_campaign_activation():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    puzzle = CustomLevelPuzzle(
        {"type": "reach_exit", "diver_plates": [{
            "id": "instant-plate", "device_id": "instant-device",
            "x": 0.0, "y": 0.0, "w": 100.0, "h": 80.0,
            "actor_index": 0, "center_test": True,
        }]},
        devices=[{"id": "instant-device", "x": 50.0, "y": 40.0, "initial_state": False}],
    )
    diver = SimpleNamespace(x=20.0, y=20.0, width=20.0, height=20.0,
                            center_x=30.0, center_y=30.0)
    puzzle.update_diver_occupancy((diver,), 0.016)
    assert puzzle.states["instant-device"] is True


def test_diver_plate_dwell_state_is_saved_and_restored_and_legacy_snapshot_defaults_zero():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    objective = {
        "type": "reach_exit",
        "diver_plates": [{
            "id": "persisted-plate", "device_id": "persisted-device",
            "x": 0.0, "y": 0.0, "w": 100.0, "h": 80.0,
            "actor_index": 0, "center_test": True, "required_dwell_seconds": 1.0,
        }],
    }
    devices = [{"id": "persisted-device", "x": 50.0, "y": 40.0, "initial_state": False}]
    diver = SimpleNamespace(x=20.0, y=20.0, width=20.0, height=20.0,
                            center_x=30.0, center_y=30.0)
    original = CustomLevelPuzzle(objective, devices=devices)
    for _ in range(3):
        original.update_diver_occupancy((diver,), 0.1)
    snapshot = original.snapshot_ecosystem_state()
    restored = CustomLevelPuzzle(objective, devices=devices)
    restored.restore_ecosystem_state(snapshot)
    assert restored.diver_plate_dwell_elapsed["persisted-plate"] == pytest.approx(0.3)

    legacy = dict(snapshot)
    legacy.pop("diver_plate_dwell_elapsed")
    older = CustomLevelPuzzle(objective, devices=devices)
    older.restore_ecosystem_state(legacy)
    assert older.diver_plate_dwell_elapsed["persisted-plate"] == 0.0


def test_companion_owned_plates_keep_immediate_occupancy_without_diver_delta_time():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    puzzle = CustomLevelPuzzle(
        {
            "type": "reach_exit",
            "companion": {
                "enabled": True, "start": {"x": 100.0, "y": 100.0},
                "plates": [{
                    "device_id": "companion-plate", "x": 80.0, "y": 80.0,
                    "w": 80.0, "h": 60.0, "active_state": True, "inactive_state": False,
                }],
            },
        },
        devices=[{"id": "companion-plate", "x": 120.0, "y": 110.0, "initial_state": False}],
    )
    puzzle.companion_x, puzzle.companion_y = 100.0, 100.0
    puzzle._update_companion_plates()
    assert puzzle.states["companion-plate"] is True


@pytest.mark.parametrize("level_number", [2, 11])
def test_campaign_school_imports_have_stable_editable_waypoint_ids(level_number):
    from orca_game.custom_level import dumps_level, from_campaign_level, loads_level, validate_level
    from orca_game.world import create_campaign_level

    document = from_campaign_level(create_campaign_level(level_number))
    school = document["objective"]["school"]
    assert isinstance(school["start"], dict)
    assert school["route"]
    waypoint_ids = [item["id"] for item in school["route"]]
    assert len(waypoint_ids) == len(set(waypoint_ids))
    assert all(item["device_id"] in {
        device["id"] for device in document["puzzle_devices"]
    } for item in school["route"])
    restored = loads_level(dumps_level(document))
    assert restored["objective"]["school"]["route"] == school["route"]
    assert not [
        issue for issue in validate_level(restored)
        if issue.severity == "error"
    ]


def test_campaign_level_21_duet_import_has_stable_role_and_device_records():
    from orca_game.custom_level import dumps_level, from_campaign_level, loads_level, validate_level
    from orca_game.world import create_campaign_level

    document = from_campaign_level(create_campaign_level(21))
    objective = document["objective"]
    duet = objective["duet"]
    plates = objective["diver_plates"]
    assert {plate["role"] for plate in plates} == {"Dawn", "Dusk"}
    assert {plate["actor_index"] for plate in plates} == {0, 1}
    plate_ids = [plate["id"] for plate in plates]
    assert len(plate_ids) == len(set(plate_ids))
    device_ids = {device["id"] for device in document["puzzle_devices"]}
    assert {duet["dawn_device"], duet["dusk_device"],
            duet["solo_switch_device"], duet["cache_device"]} <= device_ids
    assert {plate["device_id"] for plate in plates} <= device_ids
    restored = loads_level(dumps_level(document))
    assert restored["objective"]["duet"] == duet
    assert restored["objective"]["diver_plates"] == plates
    assert not [
        issue for issue in validate_level(restored)
        if issue.severity == "error"
    ]


def test_diver_plate_validator_rejects_duplicate_ids_and_out_of_level_rectangles():
    from orca_game.custom_level import validate_level

    editor = _editor()
    editor.doc["puzzle_devices"] = [
        {"id": "plate-device-a", "x": 40.0, "y": 40.0, "initial_state": False},
        {"id": "plate-device-b", "x": 80.0, "y": 40.0, "initial_state": False},
    ]
    editor.doc["objective"]["diver_plates"] = [
        {"id": "duplicate", "device_id": "plate-device-a",
         "x": -10.0, "y": 20.0, "w": 80.0, "h": 40.0,
         "required_dwell_seconds": 1.0},
        {"id": "duplicate", "device_id": "plate-device-b",
         "x": 100.0, "y": 20.0, "w": 80.0, "h": 40.0,
         "required_dwell_seconds": 61.0},
    ]
    errors = [
        issue.message for issue in validate_level(editor.doc)
        if issue.severity == "error"
    ]
    assert any("duplicate diver plate id" in message for message in errors)
    assert any("contained in the level" in message for message in errors)
    assert any("required_dwell_seconds" in message for message in errors)


def test_deleting_school_and_companion_devices_removes_invalid_dependent_records():
    from orca_game.custom_level import validate_level

    editor = _editor()
    editor.doc["puzzle_devices"] = [
        {"id": "lure-device", "label": "School lure", "x": 400.0, "y": 200.0, "initial_state": False},
        {"id": "task-device", "label": "Companion task", "x": 500.0, "y": 200.0, "initial_state": False},
        {"id": "prerequisite-device", "label": "Prerequisite", "x": 600.0, "y": 200.0, "initial_state": False},
    ]
    editor.doc["objective"].update({
        "school": {
            "start": {"x": 100.0, "y": 100.0},
            "bounds": [0.0, 0.0, 4800.0, 840.0],
            "member_count": 5,
            "member_offsets": [-18.0, -9.0, 0.0, 9.0, 18.0],
            "lure": {
                "device_id": "lure-device", "x": 400.0, "y": 200.0,
                "radius": 500.0, "arrival_radius": 40.0,
            },
        },
        "companion": {
            "enabled": True,
            "task": {
                "x": 500.0, "y": 200.0, "device_id": "task-device",
                "prerequisites": [{"id": "prerequisite-device", "state": True}],
            },
        },
    })
    editor._detach_references({"lure-device", "task-device"})
    assert "lure" not in editor.doc["objective"]["school"]
    assert "task" not in editor.doc["objective"]["companion"]
    assert {item["id"] for item in editor.doc["puzzle_devices"]} == {"prerequisite-device"}
    assert not [
        issue for issue in validate_level(editor.doc)
        if issue.severity == "error"
    ]


def test_deleting_a_duet_role_device_removes_the_incomplete_duet_profile():
    from orca_game.custom_level import validate_level

    editor = _editor()
    editor.doc["puzzle_devices"] = [
        {"id": "dawn", "label": "Dawn role", "x": 100.0, "y": 100.0, "initial_state": False},
        {"id": "dusk", "label": "Dusk role", "x": 300.0, "y": 100.0, "initial_state": False},
        {"id": "solo", "label": "Solo release", "x": 500.0, "y": 100.0, "initial_state": False},
        {"id": "cache", "label": "Duet cache", "x": 700.0, "y": 100.0, "initial_state": False},
    ]
    editor.doc["objective"].update({
        "duet": {
            "min_players": 2, "dawn_device": "dawn", "dusk_device": "dusk",
            "solo_switch_device": "solo", "cache_device": "cache",
        },
        "diver_plates": [
            {"id": "dawn-plate", "role": "Dawn", "device_id": "dawn",
             "x": 50.0, "y": 50.0, "w": 100.0, "h": 50.0, "actor_index": 0},
            {"id": "dusk-plate", "role": "Dusk", "device_id": "dusk",
             "x": 250.0, "y": 50.0, "w": 100.0, "h": 50.0, "actor_index": 1},
        ],
    })
    editor._detach_references({"dawn"})
    assert "duet" not in editor.doc["objective"]
    assert [plate["id"] for plate in editor.doc["objective"]["diver_plates"]] == ["dusk-plate"]
    assert "dawn" not in {device["id"] for device in editor.doc["puzzle_devices"]}
    assert not [
        issue for issue in validate_level(editor.doc)
        if issue.severity == "error"
    ]
