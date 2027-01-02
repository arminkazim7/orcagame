"""Requirements referenced by this module: OG-EDITOR-REQ-005, OG-EDITOR-REQ-016."""

from __future__ import annotations

import pygame

from orca_game.editor.app import new_document


def test_reference_inspector_fields_offer_valid_id_pickers(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [
            {"id": "relay-a", "label": "Relay A", "x": 200, "y": 300,
             "initial_state": False, "required": True, "interaction_radius": 100,
             "requires": []},
        ]
        editor.doc["movable_objects"] = [
            {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
             "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
             "field_response_tags": ["attractible"]},
        ]
        editor.doc["movable_fields"] = [
            {"id": "field-a", "controller_id": "relay-a", "x": 250, "y": 300,
             "radius": 120, "strength": 80, "object_ids": [], "stop_radius": 18,
             "requires": []},
        ]
        editor.selected = ("movable_fields", 0)
        specs = {field: (kind, options) for field, _, _, kind, options in editor._inspector_specs()}

        assert specs["ep7:refs|selected|object_ids"] == ("refs", ("crate-a",))
        assert specs["ep7:refs|selected|requires"] == ("refs", ("relay-a",))
        assert specs["controller_id"] == ("enum", ("relay-a",))
    finally:
        editor.running = False


def test_reference_picker_toggles_object_and_device_dependencies(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [
            {"id": "relay-a", "label": "Relay A", "x": 200, "y": 300,
             "initial_state": False, "required": True, "interaction_radius": 100,
             "requires": []},
        ]
        editor.doc["movable_objects"] = [
            {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
             "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
             "field_response_tags": ["attractible"]},
        ]
        editor.doc["movable_fields"] = [
            {"id": "field-a", "controller_id": "relay-a", "x": 250, "y": 300,
             "radius": 120, "strength": 80, "object_ids": [], "stop_radius": 18,
             "requires": []},
        ]
        editor.selected = ("movable_fields", 0)

        editor._toggle_reference_option("ep7:refs|selected|object_ids", "crate-a")
        editor._toggle_reference_option("ep7:refs|selected|requires", "relay-a")
        field = editor.doc["movable_fields"][0]
        assert field["object_ids"] == ["crate-a"]
        assert field["requires"] == [{"id": "relay-a", "state": True}]

        editor._toggle_reference_option("ep7:refs|selected|object_ids", "crate-a")
        editor._toggle_reference_option("ep7:refs|selected|requires", "relay-a")
        assert field["object_ids"] == []
        assert field["requires"] == []
    finally:
        editor.running = False


def test_deleting_referenced_platform_offers_detach_and_preserves_enemy_validity(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        editor.doc["platforms"] = [
            {"id": "floor-a", "x": 0, "y": 480, "w": 400, "h": 60,
             "one_way": False, "angle": 0.0},
            {"id": "floor-b", "x": 600, "y": 480, "w": 400, "h": 60,
             "one_way": False, "angle": 0.0},
        ]
        editor.doc["enemies"] = [
            {"id": "enemy-a", "type": "walker", "x": 200, "y": 420,
             "platform": "floor-a"},
        ]
        editor.selected = ("platforms", 0)
        editor.selected_items = {editor.selected}

        editor.delete_selection()
        assert editor.dialog == "delete_references"
        assert editor.doc["platforms"][0]["id"] == "floor-a"
        assert any("enemies[0].platform" in item for item in editor.pending_delete_dependents)

        editor.handle(pygame.event.Event(
            pygame.KEYDOWN, {"key": pygame.K_d, "mod": 0, "unicode": "d"}
        ))
        assert editor.dialog == ""
        assert [item["id"] for item in editor.doc["platforms"]] == ["floor-b"]
        assert editor.doc["enemies"][0]["platform"] == "floor-b"
    finally:
        editor.running = False


def test_deleting_referenced_movable_object_detaches_mechanic_dependencies(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [
            {"id": "device-a", "label": "Controller", "x": 300, "y": 300,
             "initial_state": True, "required": False, "interaction_radius": 100,
             "requires": []},
        ]
        editor.doc["movable_objects"] = [
            {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
             "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
             "field_response_tags": ["attractible"]},
            {"id": "crate-b", "x": 360, "y": 300, "w": 40, "h": 40,
             "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
             "field_response_tags": ["attractible"]},
        ]
        editor.doc["movable_fields"] = [
            {"id": "field-a", "controller_id": "device-a", "x": 300, "y": 300,
             "radius": 120, "strength": 80, "object_ids": ["crate-a", "crate-b"], "stop_radius": 18,
             "requires": []},
        ]
        editor.selected = ("movable_objects", 0)
        editor.selected_items = {editor.selected}

        editor.delete_selection()
        assert editor.dialog == "delete_references"
        editor._delete_selection_now(editor.pending_delete_targets, detach=True)
        assert [item["id"] for item in editor.doc["movable_objects"]] == ["crate-b"]
        assert editor.doc["movable_fields"][0]["object_ids"] == ["crate-b"]
    finally:
        editor.running = False



def test_prerequisite_pickers_expose_only_valid_non_self_references(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [
            {"id": "relay-a", "label": "Relay A", "x": 200, "y": 300,
             "initial_state": False, "required": True, "interaction_radius": 100,
             "requires": []},
            {"id": "relay-b", "label": "Relay B", "x": 400, "y": 300,
             "initial_state": False, "required": True, "interaction_radius": 100,
             "requires": []},
        ]
        editor.doc["movable_objects"] = [
            {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
             "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
             "field_response_tags": ["attractible"]},
        ]
        editor.doc["current_zones"] = [
            {"id": "current-a", "x": 100, "y": 250, "w": 200, "h": 100,
             "flow_x": 80, "flow_y": 0, "requires": []},
        ]
        editor.selected = ("current_zones", 0)
        current_specs = {field: (kind, options) for field, _, _, kind, options in editor._inspector_specs()}
        assert current_specs["ep7:refs|selected|requires"] == ("refs", ("relay-a", "relay-b"))

        editor.selected = ("puzzle_devices", 0)
        device_specs = {field: (kind, options) for field, _, _, kind, options in editor._inspector_specs()}
        assert device_specs["ep7:refs|selected|requires"] == ("refs", ("relay-b", "object:crate-a"))
    finally:
        editor.running = False




def test_deleting_device_detaches_sequence_and_predator_puzzle_tag_references(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [
            {"id": "device-a", "label": "Device A", "x": 200, "y": 300,
             "initial_state": False, "required": True, "interaction_radius": 100,
             "requires": []},
            {"id": "device-b", "label": "Device B", "x": 400, "y": 300,
             "initial_state": False, "required": True, "interaction_radius": 100,
             "requires": []},
        ]
        editor.doc["objective"] = {
            "type": "sequence_devices",
            "steps": [{"id": "device-a", "state": True}, {"id": "device-b", "state": False}],
            "required_states": [{"id": "device-a", "state": True}],
        }
        editor.doc["predator_prey"] = {"puzzle_tags": ["device-a", "device-b"]}

        dependents = editor._reference_dependents({"device-a"})
        assert "objective.steps[0].id" in dependents
        assert "objective.required_states[0].id" in dependents
        assert "predator_prey.puzzle_tags[0]" in dependents

        editor._detach_references({"device-a"})
        assert [item["id"] for item in editor.doc["puzzle_devices"]] == ["device-b"]
        assert editor.doc["objective"]["steps"] == [{"id": "device-b", "state": False}]
        assert editor.doc["objective"]["required_states"] == []
        assert editor.doc["predator_prey"]["puzzle_tags"] == ["device-b"]
    finally:
        editor.running = False


def test_deleting_controller_rebinds_magnetic_field_to_remaining_device(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [
            {"id": "controller-a", "label": "Controller A", "x": 200, "y": 300,
             "initial_state": True, "required": False, "interaction_radius": 100,
             "requires": []},
            {"id": "controller-b", "label": "Controller B", "x": 400, "y": 300,
             "initial_state": True, "required": False, "interaction_radius": 100,
             "requires": []},
        ]
        editor.doc["movable_objects"] = [
            {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
             "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
             "field_response_tags": ["attractible"]},
        ]
        editor.doc["movable_fields"] = [
            {"id": "field-a", "controller_id": "controller-a", "x": 300, "y": 300,
             "radius": 120, "strength": 80, "object_ids": ["crate-a"], "stop_radius": 18,
             "requires": []},
        ]
        editor.selected = ("puzzle_devices", 0)
        editor.selected_items = {editor.selected}

        editor.delete_selection()
        assert editor.dialog == "delete_references"
        editor._delete_selection_now(editor.pending_delete_targets, detach=True)
        assert [item["id"] for item in editor.doc["puzzle_devices"]] == ["controller-b"]
        assert editor.doc["movable_fields"][0]["controller_id"] == "controller-b"
    finally:
        editor.running = False
