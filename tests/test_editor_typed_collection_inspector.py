"""Regression coverage for EP-7 typed collection inspector controls.

Requirements referenced by this module: OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016.
"""
from __future__ import annotations

import copy

import pytest

from orca_game.custom_level import load_level, save_level
from orca_game.editor import Editor


def _editor():
    editor = Editor(create_window=False)
    editor.doc["puzzle_devices"] = [
        {"id": "gate-a", "label": "Gate A", "x": 180.0, "y": 180.0,
         "initial_state": False, "required": False},
        {"id": "gate-b", "label": "Gate B", "x": 260.0, "y": 180.0,
         "initial_state": True, "required": False},
    ]
    return editor


def _rows(editor):
    return {row[0]: row for row in editor._inspector_specs()}


def test_movable_objects_fields_and_current_zones_use_typed_collections():
    editor = _editor()
    try:
        editor.doc["movable_objects"] = [{
            "id": "shell", "x": 220.0, "y": 260.0, "w": 48.0, "h": 36.0,
            "bounds": [20.0, 900.0, 30.0, 700.0],
            "stops": [[220.0, 260.0]],
            "field_response_tags": ["attractible"],
            "requires": [{"id": "gate-a", "state": True}],
        }]
        editor.selected = ("movable_objects", 0)
        rows = _rows(editor)
        assert rows["ep7:value|selected|bounds.0"][3] == "number"
        assert rows["ep7:value|selected|stops.0.0"][3] == "number"
        assert rows["ep7:add|selected|stops"][3] == "sequence_add"
        assert rows["ep7:refs|selected|field_response_tags"][3] == "refs"
        assert rows["ep7:refs|selected|requires"][3] == "refs"
        assert "bounds" not in rows and "stops" not in rows and "field_response_tags" not in rows

        editor._apply_inspector_value("ep7:value|selected|bounds.0", "24")
        editor._apply_inspector_value("ep7:value|selected|stops.0.0", "300")
        editor._apply_inspector_value("ep7:add|selected|stops", None)
        editor._toggle_reference_option("ep7:refs|selected|field_response_tags", "repellible")
        editor._toggle_reference_option("ep7:refs|selected|requires", "gate-b")
        shell = editor.doc["movable_objects"][0]
        assert shell["bounds"][0] == 24.0
        assert shell["stops"] == [[300.0, 260.0], [220.0, 260.0]]
        assert shell["field_response_tags"] == ["attractible", "repellible"]
        assert shell["requires"] == [
            {"id": "gate-a", "state": True}, {"id": "gate-b", "state": True},
        ]

        editor.doc["movable_fields"] = [{
            "id": "magnet", "controller_id": "gate-a", "x": 360.0, "y": 250.0,
            "radius": 180.0, "strength": 120.0, "object_ids": ["shell"],
            "requires": [{"id": "gate-a", "state": True}],
        }]
        editor.selected = ("movable_fields", 0)
        rows = _rows(editor)
        assert rows["ep7:refs|selected|object_ids"][4] == ("shell",)
        assert rows["ep7:refs|selected|requires"][3] == "refs"
        editor._toggle_reference_option("ep7:refs|selected|object_ids", "crate")
        editor._toggle_reference_option("ep7:refs|selected|requires", "gate-b")
        assert editor.doc["movable_fields"][0]["object_ids"] == ["shell", "crate"]
        assert editor.doc["movable_fields"][0]["requires"] == [
            {"id": "gate-a", "state": True}, {"id": "gate-b", "state": True},
        ]

        editor.doc["current_zones"] = [{
            "id": "crosscurrent", "x": 120.0, "y": 120.0,
            "w": 300.0, "h": 150.0, "flow_x": 80.0, "flow_y": 0.0,
            "requires": [{"id": "gate-a", "state": True}],
            "exclusions": [[130.0, 140.0, 24.0, 20.0]],
        }]
        editor.selected = ("current_zones", 0)
        rows = _rows(editor)
        assert rows["ep7:add|selected|exclusions"][3] == "sequence_add"
        assert rows["ep7:value|selected|exclusions.0.2"][3] == "number"
        assert rows["ep7:refs|selected|requires"][3] == "refs"
        editor._apply_inspector_value("ep7:value|selected|exclusions.0.2", "40")
        editor._apply_inspector_value("ep7:add|selected|exclusions", None)
        editor._toggle_reference_option("ep7:refs|selected|requires", "gate-b")
        zone = editor.doc["current_zones"][0]
        assert zone["exclusions"] == [
            [130.0, 140.0, 40.0, 20.0], [120.0, 120.0, 32.0, 32.0],
        ]
        assert zone["requires"][-1] == {"id": "gate-b", "state": True}
    finally:
        editor.running = False


def test_moving_platform_kelp_ecosystem_and_pressure_collections_are_typed():
    editor = _editor()
    try:
        editor.doc["moving_platforms"] = [{
            "id": "ice-floe", "x": 400.0, "y": 360.0, "w": 140.0, "h": 34.0,
            "water": {
                "x": 360.0, "y": 320.0, "w": 240.0, "h": 180.0,
                "surface_y": 340.0, "active_surface_y": 330.0,
                "transition_speed": 90.0, "buoyancy": 100.0, "drag": 1.5,
                "valve_device": "gate-a", "device_value": True,
            },
            "current": {
                "x": 380.0, "y": 350.0, "w": 160.0, "h": 80.0,
                "flow_x": 60.0, "flow_y": 0.0,
                "device_id": "gate-b", "device_value": True,
            },
        }]
        editor.selected = ("moving_platforms", 0)
        rows = _rows(editor)
        assert rows["ep7:flag|selected|water.enabled"][3] == "bool"
        assert rows["ep7:value|selected|water.surface_y"][3] == "number"
        assert rows["ep7:value|selected|water.valve_device"][3] == "enum"
        assert rows["ep7:value|selected|current.flow_x"][3] == "number"
        editor._apply_inspector_value("ep7:value|selected|water.surface_y", "312")
        editor._apply_inspector_value("ep7:flag|selected|current.enabled", False)
        platform = editor.doc["moving_platforms"][0]
        assert platform["water"]["surface_y"] == 312.0
        assert platform["current"] is None
        editor._apply_inspector_value("ep7:flag|selected|current.enabled", True)
        assert isinstance(platform["current"], dict)
        assert platform["current"]["device_id"] is None

        editor.doc["kelp_fields"] = [{
            "id": "kelp", "x": 500.0, "y": 200.0, "w": 120.0, "h": 220.0,
            "device_id": "gate-a", "initial_growth": 0.0, "growth_rate": 0.5,
            "entangle_strength": 1.0, "flow_response": 1.0, "gate": [510.0, 220.0, 60.0, 100.0],
        }]
        editor.selected = ("kelp_fields", 0)
        rows = _rows(editor)
        assert rows["ep7:flag|selected|gate.enabled"][3] == "bool"
        assert rows["ep7:value|selected|gate.2"][3] == "number"
        editor._apply_inspector_value("ep7:value|selected|gate.2", "72")
        assert editor.doc["kelp_fields"][0]["gate"][2] == 72.0
        editor._apply_inspector_value("ep7:flag|selected|gate.enabled", False)
        assert editor.doc["kelp_fields"][0]["gate"] is None

        editor.doc["ecosystem_fields"] = [{
            "id": "school-current", "type": "attract", "center": [600.0, 300.0],
            "radius": 300.0, "strength": 120.0, "falloff": "linear",
            "targets": ["attractible"], "when": {"deviceId": "gate-a", "value": True},
        }]
        editor.selected = ("ecosystem_fields", 0)
        rows = _rows(editor)
        assert rows["ep7:value|selected|center.0"][3] == "number"
        assert rows["ep7:refs|selected|targets"][3] == "refs"
        assert rows["ep7:flag|selected|when.enabled"][3] == "bool"
        assert rows["ep7:value|selected|when.deviceId"][3] == "enum"
        editor._apply_inspector_value("ep7:value|selected|center.0", "620")
        editor._toggle_reference_option("ep7:refs|selected|targets", "repellible")
        editor._apply_inspector_value("ep7:value|selected|when.deviceId", "gate-b")
        field = editor.doc["ecosystem_fields"][0]
        assert field["center"] == [620.0, 300.0]
        assert field["targets"] == ["attractible", "repellible"]
        assert field["when"] == {"deviceId": "gate-b", "value": True}

        editor.doc["pressure_profile"] = {
            "emitters": [{
                "id": "pressure-emitter", "x": 600.0, "y": 400.0,
                "direction": [1.0, 0.0],
            }],
            "relays": [{
                "id": "pressure-relay", "x": 800.0, "y": 400.0,
                "direction": [0.0, 1.0],
            }],
        }
        editor.selected = ("pressure_emitters", 0)
        rows = _rows(editor)
        assert rows["ep7:value|selected|direction.0"][3] == "number"
        assert rows["ep7:value|selected|direction.1"][3] == "number"
        editor._apply_inspector_value("ep7:value|selected|direction.0", "-1")
        assert editor.doc["pressure_profile"]["emitters"][0]["direction"] == [-1.0, 0.0]
        editor.selected = ("pressure_relays", 0)
        rows = _rows(editor)
        assert "ep7:value|selected|direction.1" in rows
        assert not any(row[0] == "direction" and row[3] == "text" for row in editor._inspector_specs())
    finally:
        editor.running = False


def test_puzzle_device_transitions_and_light_network_nodes_use_typed_controls():
    editor = _editor()
    try:
        editor.doc["movable_objects"] = [{
            "id": "shell", "x": 300.0, "y": 300.0, "w": 40.0, "h": 40.0,
            "bounds": [0.0, 900.0, 0.0, 700.0], "stops": [],
            "field_response_tags": ["attractible"],
        }]
        editor.doc["puzzle_devices"][0]["requires"] = [{"id": "gate-b", "state": True}]
        editor.doc["puzzle_devices"][0]["transitions"] = [
            {"from_state": False, "to_state": True, "after_seconds": 1.5},
        ]
        editor.selected = ("puzzle_devices", 0)
        rows = _rows(editor)
        assert rows["ep7:refs|selected|requires"][3] == "refs"
        assert rows["ep7:add|selected|transitions"][3] == "sequence_add"
        assert rows["ep7:value|selected|transitions.0.after_seconds"][3] == "number"
        editor._toggle_reference_option("ep7:refs|selected|requires", "gate-a")
        editor._apply_inspector_value("ep7:value|selected|transitions.0.after_seconds", "2.25")
        editor._apply_inspector_value("ep7:add|selected|transitions", None)
        device = editor.doc["puzzle_devices"][0]
        assert device["requires"][-1] == {"id": "gate-a", "state": True}
        assert device["transitions"][0]["after_seconds"] == 2.25
        assert len(device["transitions"]) == 2

        editor.doc["objective"]["authored_puzzle"] = {
            "schema_version": 1, "campaign_level": 1,
            "devices": [{
                "id": "legacy-device", "label": "Legacy", "x": 250.0, "y": 240.0,
                "requires": [], "transitions": [],
            }],
            "initial_states": {"legacy-device": False},
            "required_states": [], "settings": {}, "module_constants": {},
        }
        editor.selected = ("authored_puzzle_devices", 0)
        rows = _rows(editor)
        assert rows["ep7:refs|selected|requires"][3] == "refs"
        assert rows["ep7:add|selected|transitions"][3] == "sequence_add"
        editor._apply_inspector_value("ep7:add|selected|transitions", None)
        assert len(editor.doc["objective"]["authored_puzzle"]["devices"][0]["transitions"]) == 1

        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 16,
            "sources": [{
                "id": "sun", "x": 150.0, "y": 160.0, "direction": [1.0, 0.2],
                "maxDistance": 700.0, "color": "#ffffff", "requires": [],
            }],
            "mirrors": [{
                "deviceId": "gate-a", "x": 260.0, "y": 160.0, "radius": 24.0,
                "normals": [[1.0, 0.0], [0.0, 1.0]],
            }],
            "receivers": [{"id": "gate-b", "x": 460.0, "y": 160.0, "radius": 24.0}],
            "obstacles": [],
        }
        editor.selected = ("light_sources", 0)
        rows = _rows(editor)
        assert rows["ep7:value|selected|direction.0"][3] == "number"
        assert rows["ep7:refs|selected|requires"][3] == "refs"
        editor._apply_inspector_value("ep7:value|selected|direction.1", "0.5")
        editor._toggle_reference_option("ep7:refs|selected|requires", "gate-a")
        assert editor.doc["light_network"]["sources"][0]["direction"] == [1.0, 0.5]
        assert editor.doc["light_network"]["sources"][0]["requires"] == [{"id": "gate-a", "state": True}]

        editor.selected = ("light_mirrors", 0)
        rows = _rows(editor)
        assert rows["ep7:add|selected|normals"][3] == "sequence_add"
        assert rows["ep7:value|selected|normals.0.0"][3] == "number"
        editor._apply_inspector_value("ep7:value|selected|normals.0.0", "0.75")
        editor._apply_inspector_value("ep7:add|selected|normals", None)
        assert editor.doc["light_network"]["mirrors"][0]["normals"] == [
            [0.75, 0.0], [0.0, 1.0], [1.0, 0.0],
        ]

        rows = _rows(editor)
        assert rows["ep7:add|network|obstacles"][3] == "sequence_add"
        editor._apply_inspector_value("ep7:add|network|obstacles", "shell")
        rows = _rows(editor)
        assert rows["ep7:value|network|obstacles.0.object_id"][3] == "enum"
        assert rows["ep7:value|network|obstacles.0.blocksLight"][3] == "bool"
        editor._apply_inspector_value("ep7:value|network|obstacles.0.blocksLight", False)
        assert editor.doc["light_network"]["obstacles"] == [
            {"object_id": "shell", "blocksLight": False},
        ]
        # Sources, mirrors and receivers are represented by selected canvas
        # records; the level inspector no longer contains JSON text rows.
        editor.selected = None
        rows = _rows(editor)
        assert not any(
            row[0] in {
                "light_network.sources", "light_network.mirrors",
                "light_network.receivers", "light_network.obstacles",
            } or "JSON" in row[1]
            for row in rows.values()
        )
    finally:
        editor.running = False


def test_companion_advanced_profile_stays_typed_without_duplicate_rows():
    editor = _editor()
    try:
        editor.doc["objective"]["companion"] = {
            "enabled": True, "name": "Reef companion",
            "recover_to_start": True, "recover_during_assist": False,
            "start": {"x": 180.0, "y": 220.0},
            "bounds": [0.0, 900.0, 0.0, 700.0],
            "command_radius": 120.0, "speed": 190.0,
            "follow_distance": 90.0, "recover_distance": 1400.0,
            "task_range": 48.0,
            "task": {
                "x": 500.0, "y": 280.0, "device_id": "gate-a",
                "state": True, "hint": "Activate the reef gate.",
                "prerequisites": [{"id": "gate-b", "state": 1}],
            },
        }
        rows = _rows(editor)
        assert rows["objective.companion.task.prerequisites"][3] == "refs"
        assert rows["objective.companion.task.prerequisite_state.gate-b"][3] == "number"
        assert rows["objective.companion.task.device_id"][3] == "enum"
        assert rows["objective.companion.start.x"][3] == "number"
        assert len([row for row in rows.values() if row[0] == "objective.companion.task.prerequisites"]) == 1
        assert not any("JSON" in row[1] for row in rows.values())
    finally:
        editor.running = False


def test_typed_collection_rows_round_trip_without_changing_orca_level_v1(tmp_path):
    editor = _editor()
    try:
        editor.doc["movable_objects"] = [{
            "id": "shell", "x": 240.0, "y": 260.0, "w": 48.0, "h": 36.0,
            "bounds": [0.0, 900.0, 0.0, 700.0], "stops": [[240.0, 260.0]],
            "field_response_tags": ["attractible"],
        }]
        editor.doc["current_zones"] = [{
            "id": "current", "x": 120.0, "y": 120.0, "w": 260.0, "h": 140.0,
            "flow_x": 80.0, "flow_y": 0.0,
            "requires": [{"id": "gate-a", "state": True}],
            "exclusions": [[140.0, 150.0, 24.0, 20.0]],
        }]
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 16,
            "sources": [], "mirrors": [], "receivers": [], "obstacles": [],
        }
        editor.selected = ("movable_objects", 0)
        editor._apply_inspector_value("ep7:value|selected|stops.0.0", "310")
        editor._toggle_reference_option("ep7:refs|selected|field_response_tags", "repellible")
        path = tmp_path / "typed-collections.orcalevel.json"
        save_level(path, editor.doc)
        restored = load_level(path)
        assert restored["version"] == 1
        assert restored["movable_objects"][0]["stops"] == [[310.0, 260.0]]
        assert restored["movable_objects"][0]["field_response_tags"] == ["attractible", "repellible"]
        assert restored["current_zones"][0]["requires"] == [{"id": "gate-a", "state": True}]
        assert restored["light_network"]["sources"] == []
    finally:
        editor.running = False



def test_imported_authored_devices_are_available_to_typed_prerequisite_pickers():
    editor = _editor()
    try:
        editor.doc["objective"]["authored_puzzle"] = {
            "schema_version": 1,
            "devices": [
                {"id": "imported-switch", "label": "Imported switch",
                 "x": 240.0, "y": 220.0, "requires": [], "transitions": []},
            ],
            "initial_states": {"imported-switch": False},
            "required_states": [], "settings": {}, "module_constants": {},
        }
        editor.doc["puzzle_devices"][0]["requires"] = []
        editor.selected = ("puzzle_devices", 0)
        rows = _rows(editor)
        assert "imported-switch" in rows["ep7:refs|selected|requires"][4]

        editor.selected = ("authored_puzzle_devices", 0)
        rows = _rows(editor)
        assert "gate-a" in rows["ep7:refs|selected|requires"][4]
    finally:
        editor.running = False


def test_added_predator_relationships_and_roster_records_keep_unique_ids():
    editor = _editor()
    try:
        editor.doc["predator_prey"] = {
            "schema_version": 1,
            "bounds": [0, 0, 4800, 840],
            "species": [
                {"species_id": "hunter", "ecosystem_role": "predator"},
                {"species_id": "minnow", "ecosystem_role": "prey"},
            ],
            "relationships": [
                {"id": "hunt-1", "predator_species": "hunter", "prey_species": "minnow"},
                {"id": "hunt-3", "predator_species": "hunter", "prey_species": "minnow"},
            ],
            "roster": [
                {"id": "creature-1", "species_id": "minnow", "x": 200, "y": 200},
                {"id": "creature-3", "species_id": "minnow", "x": 240, "y": 200},
            ],
            "refuges": [], "occluders": [], "puzzle_tags": [],
            "recovery_targets": {}, "recovery_speed": 90.0,
        }

        editor._apply_inspector_value("ep7:add|profile|relationships", None)
        editor._apply_inspector_value("ep7:add|profile|roster", None)

        from orca_game.editor.typed_collections import _apply_ep7_action
        _apply_ep7_action(editor, "profile", "relationships", 0, "insert")
        _apply_ep7_action(editor, "profile", "roster", 0, "insert")

        profile = editor.doc["predator_prey"]
        relationship_ids = [item["id"] for item in profile["relationships"]]
        actor_ids = [item["id"] for item in profile["roster"]]
        assert len(relationship_ids) == len(set(relationship_ids))
        assert len(actor_ids) == len(set(actor_ids))
    finally:
        editor.running = False


def test_timed_transition_limit_keeps_specific_inline_validation_message():
    editor = _editor()
    try:
        editor.doc["puzzle_devices"][0]["transitions"] = [
            {"from_state": False, "to_state": True, "after_seconds": 1.0}
            for _ in range(16)
        ]
        editor.selected = ("puzzle_devices", 0)
        undo_count = len(editor.history.undo)
        editor._apply_inspector_value("ep7:add|selected|transitions", None)
        assert len(editor.doc["puzzle_devices"][0]["transitions"]) == 16
        assert "supported limit" in editor.message
        assert len(editor.history.undo) == undo_count
        assert not editor.dirty
    finally:
        editor.running = False

def test_kelp_gate_rejects_non_positive_dimensions_atomically():
    editor = _editor()
    try:
        editor.doc["kelp_fields"] = [{
            "id": "kelp", "x": 500.0, "y": 200.0, "w": 120.0, "h": 220.0,
            "device_id": "gate-a", "initial_growth": 0.0, "growth_rate": 0.5,
            "entangle_strength": 1.0, "flow_response": 1.0,
            "gate": [510.0, 220.0, 60.0, 100.0],
        }]
        editor.selected = ("kelp_fields", 0)
        before = copy.deepcopy(editor.doc["kelp_fields"][0]["gate"])
        undo_count = len(editor.history.undo)

        for field, invalid_value in (
            ("ep7:value|selected|gate.2", "-1"),
            ("ep7:value|selected|gate.3", "0"),
        ):
            editor._apply_inspector_value(field, invalid_value)
            assert editor.doc["kelp_fields"][0]["gate"] == before
            assert "must be positive" in editor.message
            assert len(editor.history.undo) == undo_count
            assert not editor.dirty
    finally:
        editor.running = False
