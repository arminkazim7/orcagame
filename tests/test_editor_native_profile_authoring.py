"""Native canvas and inspector coverage for authored campaign profiles.

Requirements referenced by this module: OG-EDITOR-REQ-003, OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-008, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016.
"""

import pygame

from orca_game.custom_level import load_level, save_level, validate_level
from orca_game.editor import Editor
from orca_game.editor.geometry import hit_test
from orca_game.editor.model import new_document, next_object_id
from orca_game.editor.shared import INSPECTOR, PALETTE


def _device(device_id: str, x: float = 120.0, y: float = 120.0) -> dict:
    return {
        "id": device_id, "label": device_id, "x": x, "y": y,
        "initial_state": False, "required": True,
        "interaction_radius": 112.0, "requires": [],
    }


def test_headless_editor_close_does_not_shutdown_shared_pygame_display() -> None:
    display_was_initialized = pygame.display.get_init()
    if not display_was_initialized:
        pygame.display.init()
    try:
        editor = Editor(create_window=False)
        editor.close()
        assert pygame.display.get_init()
    finally:
        if not display_was_initialized:
            pygame.display.quit()


def test_predator_prey_hunt_occluder_is_a_native_canvas_object() -> None:
    editor = Editor(create_window=False)
    try:
        editor._ensure_predator_prey_profile()
        editor.tool = "predator_prey_occluder"
        editor.place_rectangle((320, 180), (520, 300))
        occluder = editor.doc["predator_prey"]["occluders"][0]
        assert (occluder["x"], occluder["y"], occluder["w"], occluder["h"]) == (320, 180, 200, 120)
        assert editor.selected == ("predator_prey_occluders", 0)
        assert hit_test(editor.doc, (400, 220)) == ("predator_prey_occluders", 0)
        editor.nudge_selection(16, 8)
        assert (occluder["x"], occluder["y"]) == (336, 188)
        editor.copy_selection()
        editor.paste_selection()
        assert len(editor.doc["predator_prey"]["occluders"]) == 2
        assert editor.doc["predator_prey"]["occluders"][1]["id"] != occluder["id"]
        issues = validate_level(editor.doc)
        assert not [issue for issue in issues if issue.severity == "error"]
        editor.select_all()
        assert ("predator_prey_occluders", 0) in editor.selected_items
        assert ("predator_prey_occluders", 1) in editor.selected_items
    finally:
        editor.close()


def test_predator_prey_hunt_occluders_participate_in_keyboard_selection_cycle() -> None:
    editor = Editor(create_window=False)
    try:
        # Keep this focused on the two occluders, not unrelated starter objects.
        for key in (
            "platforms", "hazards", "enemies", "collectibles", "decorations",
            "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
            "gravity_fields", "current_zones", "echo_surfaces", "kelp_fields",
            "moving_platforms",
        ):
            editor.doc[key] = []
        editor.doc["start"] = None
        editor.doc["exit"] = None
        editor.doc["boss"] = None
        editor.doc.setdefault("surface_profile", {"schema_version": 1, "waterline_y": 0.0, "holes": []})["holes"] = []
        editor.doc["light_network"] = {"sources": [], "mirrors": [], "receivers": [], "prisms": [], "obstacles": []}
        editor.doc["authored_puzzle"] = {"devices": []}
        editor.doc["objective"] = {"type": "reach_exit"}
        editor._ensure_predator_prey_profile()
        editor.tool = "predator_prey_occluder"
        editor.place_rectangle((100, 100), (180, 160))
        editor.place_rectangle((260, 100), (340, 160))

        assert editor.selected == ("predator_prey_occluders", 1)
        editor.cycle_selection()
        assert editor.selected == ("predator_prey_occluders", 0)
        editor.cycle_selection(reverse=True)
        assert editor.selected == ("predator_prey_occluders", 1)
    finally:
        editor.close()


def test_keyboard_selection_cycle_follows_horizontal_world_order_across_types() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["platforms"] = [{"id": "p1", "x": 300, "y": 300, "w": 120, "h": 20, "one_way": False, "angle": 0.0}]
        editor.doc["hazards"] = [{"id": "h1", "kind": "spikes", "x": 100, "y": 300, "w": 40, "h": 20}]
        editor.doc["enemies"] = [{"id": "e1", "type": "walker", "x": 400, "y": 260, "platform": "p1"}]
        editor.doc["collectibles"] = [{"id": "c1", "kind": "badge", "x": 200, "y": 260}]
        # Isolate cross-type ordering from the fixed start/exit anchors, which
        # are intentionally included in the editor's complete Tab traversal.
        editor.doc["start"] = None
        editor.doc["exit"] = None

        editor.selected = ("platforms", 0)
        editor.cycle_selection()
        assert editor.selected == ("enemies", 0)
        editor.cycle_selection()
        assert editor.selected == ("hazards", 0)
        editor.cycle_selection(reverse=True)
        assert editor.selected == ("enemies", 0)
    finally:
        editor.close()


def test_shift_f10_opens_keyboard_context_menu_for_selection() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["platforms"] = [{"id": "platform-1", "x": 120, "y": 300, "w": 160, "h": 20, "one_way": False, "angle": 0.0}]
        editor.selected = ("platforms", 0)
        editor.selected_items = {editor.selected}

        editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F10, mod=pygame.KMOD_SHIFT, unicode=""))

        assert editor.context_open is True
        assert editor.context_index == 0
        assert editor._context_actions()
    finally:
        editor.close()


def test_native_profile_canvas_tools_create_select_and_move_objects() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["puzzle_devices"] = [
            _device("memory-reveal"), _device("shade-plate-switch", 260, 120),
        ]
        editor.doc["echo_surfaces"] = [
            {"id": "echo-a", "x": 180, "y": 260, "w": 120, "h": 18, "material": "stone"},
            {"id": "echo-b", "x": 420, "y": 260, "w": 120, "h": 18, "material": "crystal"},
        ]

        editor.tool = "acoustic_chamber"
        editor.place_rectangle((400, 100), (800, 420))
        memory = editor.doc["objective"]["acoustic_memory"]
        assert memory["bounds"] == {"x": 400, "y": 100, "w": 400, "h": 320}
        assert memory["required_surface_ids"] == ["echo-a", "echo-b"]

        editor.tool = "acoustic_console"
        editor.place((560, 250))
        assert memory["console"]["x"] == 560
        assert memory["console"]["y"] == 250
        assert hit_test(editor.doc, (560, 250)) == ("acoustic_console", 0)

        editor.tool = "shade_plate"
        editor.place_rectangle((900, 300), (1040, 360))
        plate = editor.doc["objective"]["shade"]["plates"][0]
        assert plate["device_id"] == "memory-reveal"
        editor._apply_inspector_value("device_id", "shade-plate-switch")
        assert plate["device_id"] == "shade-plate-switch"

        editor.tool = "companion_start"
        editor.place((1280, 220))
        companion = editor.doc["objective"]["companion"]
        assert companion["start"] == {"x": 1280.0, "y": 220.0}

        editor.tool = "companion_task"
        editor.place((1480, 250))
        assert companion["task"]["x"] == 1480.0
        assert companion["task"]["y"] == 250.0
        assert companion["task"]["device_id"] == "memory-reveal"
        assert hit_test(editor.doc, (1280, 220)) == ("companion_start", 0)
        assert hit_test(editor.doc, (1480, 250)) == ("companion_task", 0)

        editor._translate_profile_canvas_object("companion_start", 0, 16, -16)
        assert companion["start"] == {"x": 1296.0, "y": 204.0}

        editor.selected = ("companion_task", 0)
        task_fields = {row[0]: row for row in editor._inspector_specs()}
        assert task_fields["device_id"][3] == "enum"
        assert "memory-reveal" in task_fields["device_id"][4]
        editor._apply_inspector_value("device_id", "none")
        assert companion["task"]["device_id"] is None
        editor._apply_inspector_value("device_id", "memory-reveal")
        assert companion["task"]["device_id"] == "memory-reveal"

        editor.tool = "breath_zone"
        editor.place_rectangle((0, 0), (1800, 700))
        editor.tool = "air_pocket"
        editor.place_rectangle((200, 400), (300, 480))
        assert editor.doc["breath_profile"]["zone"] == [0, 0, 1800, 700]
        assert editor.doc["breath_profile"]["pockets"][0]["w"] == 100

        editor.tool = "pressure_zone"
        editor.place_rectangle((0, 0), (1800, 700))
        editor.tool = "pressure_dome"
        editor.place_rectangle((400, 420), (520, 520))
        editor.tool = "pressure_field"
        editor.place_rectangle((600, 400), (900, 520))
        editor.tool = "pressure_emitter"
        editor.place((1100, 430))
        editor.tool = "pressure_relay"
        editor.place((1300, 430))
        pressure = editor.doc["pressure_profile"]
        assert len(pressure["domes"]) == 1
        assert len(pressure["fields"]) == 1
        assert len(pressure["emitters"]) == 1
        assert pressure["relays"][0]["emitter_id"] == pressure["emitters"][0]["id"]
        assert hit_test(editor.doc, (700, 450)) == ("pressure_fields", 0)
        editor.selected = ("pressure_emitters", 0)
        emitter_fields = {row[0]: row for row in editor._inspector_specs()}
        assert emitter_fields["ep7:value|selected|direction.0"][3] == "number"
        assert emitter_fields["ep7:value|selected|direction.1"][3] == "number"
        editor._apply_inspector_value("ep7:value|selected|direction.1", "-1")
        editor._apply_inspector_value("ep7:value|selected|direction.0", "0")
        assert pressure["emitters"][0]["direction"] == [0.0, -1.0]
        editor._apply_inspector_value("ep7:value|selected|direction.1", "0")
        assert pressure["emitters"][0]["direction"] == [0.0, -1.0]
        assert "non-zero" in editor.message

        editor.selected = None
        editor.selected_items.clear()
        fields = {row[0] for row in editor._inspector_specs()}
        assert {
            "objective.acoustic_memory.bounds.x",
            "objective.acoustic_memory.console.radius",
            "objective.acoustic_memory.max_pulses",
            "objective.shade.interactions",
            "objective.companion.start.x",
            "objective.companion.task.device_id",
            "breath_profile.zone.w",
            "breath_profile.drain_per_second",
            "pressure_profile.zone.h",
            "pressure_profile.exposure_per_second",
        }.issubset(fields)

        shade_row = next(row for row in editor._inspector_specs()
                         if row[0] == "objective.shade.interactions")
        surface_row = next(row for row in editor._inspector_specs()
                           if row[0] == "objective.acoustic_memory.required_surface_ids")
        assert shade_row[3] == "refs" and "memory-reveal" in shade_row[4]
        assert surface_row[3] == "refs" and set(surface_row[4]) == {"echo-a", "echo-b"}
        editor._toggle_reference_option("objective.shade.interactions", "memory-reveal")
        assert editor.doc["objective"]["shade"]["interactions"] == ["memory-reveal"]
        editor._toggle_reference_option("objective.acoustic_memory.required_surface_ids", "echo-b")
        assert editor.doc["objective"]["acoustic_memory"]["required_surface_ids"] == ["echo-a"]
        editor._toggle_reference_option("objective.acoustic_memory.required_surface_ids", "echo-b")
        assert editor.doc["objective"]["acoustic_memory"]["required_surface_ids"] == ["echo-a", "echo-b"]

        editor.selected = ("shade_plates", 0)
        plate_fields = {row[0]: row for row in editor._inspector_specs()}
        assert plate_fields["device_id"][3] == "enum"
        assert "shade-plate-switch" in plate_fields["device_id"][4]
        editor.selected = None
        editor.selected_items.clear()
        editor._apply_inspector_value("objective.shade.interactions", '["memory-reveal"]')
        editor._apply_inspector_value("breath_profile.drain_per_second", "12")
        editor._apply_inspector_value("pressure_profile.exposure_per_second", "24")
        assert editor.doc["objective"]["shade"]["interactions"] == ["memory-reveal"]
        assert editor.doc["breath_profile"]["drain_per_second"] == 12.0
        assert editor.doc["pressure_profile"]["exposure_per_second"] == 24.0
    finally:
        editor.running = False


def test_tab_cycle_reaches_all_native_profile_canvas_objects() -> None:
    editor = Editor(create_window=False)
    try:
        objective = editor.doc.setdefault("objective", {})
        objective["acoustic_memory"] = {
            "bounds": {"x": 1000, "y": 100, "w": 180, "h": 120},
            "console": {"x": 1220, "y": 160, "radius": 18},
        }
        objective["shade"] = {
            "plates": [{
                "id": "shade-plate", "x": 1400, "y": 120, "w": 116, "h": 48,
                "device_id": "shade-switch",
            }],
        }
        objective["companion"] = {
            "start": {"x": 1600, "y": 160},
            "task": {"x": 1740, "y": 160, "device_id": "companion-switch"},
        }
        editor.doc["breath_profile"] = {
            "zone": [1900, 100, 520, 300],
            "pockets": [{"id": "air-pocket", "x": 1920, "y": 120, "w": 90, "h": 60}],
        }
        editor.doc["pressure_profile"] = {
            "zone": [2500, 100, 900, 360],
            "domes": [{"id": "pressure-dome", "x": 2520, "y": 120, "w": 110, "h": 90}],
            "fields": [{"id": "pressure-field", "x": 2700, "y": 120, "w": 170, "h": 90}],
            "emitters": [{
                "id": "pressure-emitter", "x": 2920, "y": 160, "direction": [1.0, 0.0],
            }],
            "relays": [{
                "id": "pressure-relay", "x": 3100, "y": 160, "emitter_id": "pressure-emitter",
            }],
        }
        editor.doc["light_network"] = {
            "prisms": [{"id": "light-prism", "x": 3800, "y": 160, "radius": 18}],
        }

        def cycle_all(*, reverse: bool = False) -> set[tuple[str, int]]:
            visited: set[tuple[str, int]] = set()
            editor.selected = None
            editor.selected_items.clear()
            for _ in range(100):
                editor.cycle_selection(reverse=reverse)
                if editor.selected in visited:
                    break
                visited.add(editor.selected)
            return visited

        expected = {
            ("acoustic_chamber", 0), ("acoustic_console", 0),
            ("shade_plates", 0), ("companion_start", 0), ("companion_task", 0),
            ("breath_zone", 0), ("breath_pockets", 0),
            ("pressure_zone", 0), ("pressure_domes", 0), ("pressure_fields", 0),
            ("pressure_emitters", 0), ("pressure_relays", 0), ("light_prisms", 0),
        }
        assert expected <= cycle_all()
        assert expected <= cycle_all(reverse=True)
    finally:
        editor.running = False


def test_shade_plate_supports_single_click_keyboard_placement() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["puzzle_devices"] = [_device("shade-plate-switch")]
        editor.tool = "shade_plate"
        editor.place((500, 300))

        plate = editor.doc["objective"]["shade"]["plates"][0]
        assert plate == {
            "device_id": "shade-plate-switch",
            "x": 442.0, "y": 276.0, "w": 116.0, "h": 48.0,
            "active_state": True, "inactive_state": False,
        }
        assert editor.selected == ("shade_plates", 0)
        assert editor.selected_items == {("shade_plates", 0)}
        assert hit_test(editor.doc, (500, 300)) == ("shade_plates", 0)
    finally:
        editor.running = False


def test_norns_shade_profile_validation_checks_interactions_and_plate_references() -> None:
    document = new_document()
    document["puzzle_devices"] = [_device("shade-sigil"), _device("shade-plate")]
    document["objective"]["shade"] = {
        "interactions": ["shade-sigil"],
        "plates": [{
            "device_id": "shade-plate", "x": 320, "y": 300, "w": 116, "h": 48,
            "active_state": True, "inactive_state": False,
        }],
    }
    assert not [issue for issue in validate_level(document) if issue.severity == "error"]

    document["objective"]["shade"]["plates"][0]["device_id"] = "missing-plate"
    messages = [issue.message for issue in validate_level(document) if issue.severity == "error"]
    assert any("Norn's Shade plate references missing puzzle device" in message for message in messages)

    document["objective"]["shade"]["plates"][0]["device_id"] = "shade-plate"
    document["objective"]["shade"]["interactions"] = ["missing-sigil"]
    messages = [issue.message for issue in validate_level(document) if issue.severity == "error"]
    assert any("Norn's Shade references missing interaction device" in message for message in messages)


def test_native_profile_collection_ids_are_unique() -> None:
    document = new_document()
    document["breath_profile"] = {"pockets": [{"id": "air-pocket-1"}]}
    document["pressure_profile"] = {
        "domes": [{"id": "pressure-dome-1"}],
        "fields": [{"id": "pressure-field-1"}],
        "emitters": [{"id": "pressure-emitter-1"}],
        "relays": [{"id": "pressure-relay-1"}],
    }
    assert next_object_id(document, "air-pocket") == "air-pocket-2"
    assert next_object_id(document, "pressure-dome") == "pressure-dome-2"
    assert next_object_id(document, "pressure-field") == "pressure-field-2"
    assert next_object_id(document, "pressure-emitter") == "pressure-emitter-2"
    assert next_object_id(document, "pressure-relay") == "pressure-relay-2"


def test_companion_task_requires_a_real_puzzle_device() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["puzzle_devices"] = []
        editor.tool = "companion_task"
        editor.place((480, 320))
        assert editor.doc["objective"].get("companion") is None
        assert "Add a puzzle device" in editor.message

        editor.doc["puzzle_devices"] = [_device("task-switch")]
        editor.place((480, 320))
        companion = editor.doc["objective"]["companion"]
        assert companion["task"]["device_id"] == "task-switch"
        editor.selected = ("companion_task", 0)
        task_fields = {row[0]: row for row in editor._inspector_specs()}
        assert task_fields["device_id"][3] == "enum"
        assert task_fields["device_id"][4] == ("task-switch",)
    finally:
        editor.running = False


def test_pressure_canvas_tool_initializes_full_level_zone() -> None:
    editor = Editor(create_window=False)
    try:
        editor.tool = "pressure_emitter"
        editor.place((640, 360))
        profile = editor.doc["pressure_profile"]
        assert profile["zone"] == [
            0.0, 0.0, float(editor.doc["width"]), float(editor.doc["height"]),
        ]
        assert len(profile["emitters"]) == 1
    finally:
        editor.running = False


def test_profile_overlay_ignores_invalid_numeric_values() -> None:
    editor = Editor(create_window=False)
    try:
        editor.screen = pygame.Surface((800, 600), pygame.SRCALPHA)
        editor.show_overlays = False
        editor.zoom = 1.0
        objective = editor.doc.setdefault("objective", {})
        objective["acoustic_memory"] = {
            "bounds": {"x": "bad", "y": None, "w": float("nan"), "h": float("inf")},
            "console": {"x": "bad", "y": float("inf"), "radius": float("nan")},
        }
        objective["shade"] = {
            "plates": [{"x": "bad", "y": None, "w": float("nan"), "h": float("inf")}],
        }
        objective["companion"] = {
            "start": {"x": None, "y": "bad"},
            "task": {"x": float("nan"), "y": float("inf"), "device_id": "switch"},
        }
        editor.doc["breath_profile"] = {
            "zone": [0, 0, float("inf"), None],
            "pockets": [{"x": "bad", "y": None, "w": float("nan"), "h": float("inf")}],
        }
        editor.doc["pressure_profile"] = {
            "zone": [0, 0, float("nan"), float("inf")],
            "domes": [{"x": "bad", "y": None, "w": float("nan"), "h": float("inf")}],
            "fields": [{
                "x": "bad", "y": None, "w": float("inf"), "h": float("nan"),
                "vx": "bad", "vy": None,
            }],
            "emitters": [{
                "x": "bad", "y": None, "direction": ["bad", None],
            }],
            "relays": [],
        }

        def screen_rect(x, y, width, height):
            return pygame.Rect(round(x), round(y), max(1, round(width)), max(1, round(height)))

        editor._draw_profile_authoring(screen_rect)
    finally:
        editor.running = False


def test_companion_actor_can_be_placed_edited_and_saved_visually(tmp_path) -> None:
    editor = Editor(create_window=False)
    try:
        assert ("Companion actor", "companion_start") in PALETTE
        editor.tool = "companion_start"
        editor.place((480, 320))

        companion = editor.doc["objective"]["companion"]
        assert companion["start"] == {"x": 480.0, "y": 320.0}
        assert hit_test(editor.doc, (480, 320)) == ("companion_start", 0)

        fields = {row[0]: row for row in editor._inspector_specs()}
        assert {
            "objective.companion.name",
            "objective.companion.start.x",
            "objective.companion.start.y",
            "objective.companion.speed",
            "objective.companion.bounds.0",
        }.issubset(fields)

        editor._apply_inspector_value("objective.companion.name", "Kelp sprite")
        editor._apply_inspector_value("objective.companion.start.x", 520.0)
        editor._apply_inspector_value("objective.companion.start.y", 344.0)
        editor._apply_inspector_value("objective.companion.speed", 210.0)
        assert companion["name"] == "Kelp sprite"
        assert companion["start"] == {"x": 520.0, "y": 344.0}
        assert companion["speed"] == 210.0

        assert editor._translate_profile_canvas_object("companion_start", 0, 16.0, -8.0)
        assert companion["start"] == {"x": 536.0, "y": 336.0}
        assert hit_test(editor.doc, (536, 336)) == ("companion_start", 0)

        path = tmp_path / "companion-authoring.orcalevel.json"
        save_level(path, editor.doc)
        restored = load_level(path)
        restored_companion = restored["objective"]["companion"]
        assert restored_companion["name"] == "Kelp sprite"
        assert restored_companion["start"] == {"x": 536.0, "y": 336.0}
        assert restored_companion["speed"] == 210.0
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    finally:
        editor.running = False



def test_companion_occupancy_plate_can_be_placed_edited_and_saved_visually(tmp_path) -> None:
    editor = Editor(create_window=False)
    try:
        assert ("Companion occupancy plate", "companion_plate") in PALETTE
        editor.tool = "companion_plate"
        editor.place_rectangle((640.0, 280.0), (760.0, 340.0))

        companion = editor.doc["objective"]["companion"]
        plate = companion["plates"][0]
        assert (plate["x"], plate["y"], plate["w"], plate["h"]) == (640.0, 280.0, 120.0, 60.0)
        assert hit_test(editor.doc, (700.0, 310.0)) == ("companion_plates", 0)

        fields = {row[0]: row for row in editor._inspector_specs()}
        assert {
            "device_id", "x", "y", "w", "h", "active_state", "inactive_state",
        }.issubset(fields)
        assert fields["device_id"][3] == "enum"
        assert fields["active_state"][3] == "text"
        assert plate["device_id"] in fields["device_id"][4]

        editor._apply_inspector_value("active_state", "2")
        editor._apply_inspector_value("inactive_state", "false")
        assert type(plate["active_state"]) is int and plate["active_state"] == 2
        editor._apply_inspector_value("active_state", "true")
        assert plate["active_state"] is True
        editor._apply_inspector_value("active_state", "2")
        assert type(plate["active_state"]) is int and plate["active_state"] == 2
        assert plate["inactive_state"] is False

        editor.tool = "companion_plate"
        editor.place((928.0, 432.0))
        click_plate = companion["plates"][1]
        assert (click_plate["w"], click_plate["h"]) == (110.0, 54.0)
        assert hit_test(editor.doc, (928.0, 432.0)) == ("companion_plates", 1)

        device = next(item for item in editor.doc["puzzle_devices"]
                      if item["id"] == plate["device_id"])
        assert (device["x"], device["y"]) == (700.0, 310.0)
        assert editor._translate_profile_canvas_object("companion_plates", 0, 16.0, -8.0)
        assert (device["x"], device["y"]) == (716.0, 302.0)
        assert hit_test(editor.doc, (716.0, 302.0)) == ("companion_plates", 0)

        bounds = editor.object_bounds("companion_plates", 0)
        editor.resize_state = (
            ("companion_plates", 0), "e", bounds.copy(),
            (float(bounds.right), float(bounds.centery)),
        )
        editor.resize_snapshotted = False
        editor._apply_resize((float(bounds.right + 24), float(bounds.centery)))
        assert plate["w"] == 144.0
        assert (device["x"], device["y"]) == (728.0, 302.0)

        path = tmp_path / "companion-occupancy-plate.orcalevel.json"
        save_level(path, editor.doc)
        restored = load_level(path)
        restored_plate = restored["objective"]["companion"]["plates"][0]
        assert restored_plate["device_id"] == plate["device_id"]
        assert (restored_plate["x"], restored_plate["y"], restored_plate["w"], restored_plate["h"]) == (
            656.0, 272.0, 144.0, 60.0,
        )
        assert restored_plate["active_state"] == 2
        assert restored_plate["inactive_state"] is False
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    finally:
        editor.running = False


def test_ep3_breath_and_pressure_profiles_use_only_typed_inspector_fields() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["breath_profile"] = {
            "zone": [10.0, 20.0, 900.0, 600.0],
            "pockets": [],
            "max_air": 125.0,
            "drain_per_second": 5.0,
            "refill_per_second": 42.0,
            "warning_at": 35.0,
            "grace_seconds": 4.0,
            "damage_interval_seconds": 2.0,
        }
        editor.doc["pressure_profile"] = {
            "zone": [120.0, 80.0, 1400.0, 700.0],
            "domes": [], "fields": [], "emitters": [], "relays": [],
            "max_exposure": 90.0,
            "exposure_per_second": 18.0,
            "recovery_per_second": 30.0,
            "warning_at": 55.0,
            "grace_seconds": 2.5,
            "damage_interval_seconds": 1.5,
        }

        specs = {row[0]: row for row in editor._inspector_specs()}
        assert "breath_profile" not in specs
        assert "pressure_profile" not in specs
        assert "breath_profile.max_air" in specs
        assert "breath_profile.zone.w" in specs
        assert "pressure_profile.max_exposure" in specs
        assert "pressure_profile.zone.h" in specs
        assert all(specs[field][3] == "number" for field in (
            "breath_profile.max_air", "breath_profile.zone.w",
            "pressure_profile.max_exposure", "pressure_profile.zone.h",
        ))

        editor._apply_inspector_value("breath_profile.max_air", 140.0)
        editor._apply_inspector_value("breath_profile.zone.w", 1000.0)
        editor._apply_inspector_value("pressure_profile.max_exposure", 110.0)
        editor._apply_inspector_value("pressure_profile.zone.h", 760.0)
        assert editor.doc["breath_profile"]["max_air"] == 140.0
        assert editor.doc["breath_profile"]["zone"][2] == 1000.0
        assert editor.doc["pressure_profile"]["max_exposure"] == 110.0
        assert editor.doc["pressure_profile"]["zone"][3] == 760.0
    finally:
        editor.running = False


def test_ep3_sequence_editor_adds_reorders_edits_and_removes_steps(tmp_path) -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [
            _device("switch-a"), _device("switch-b", 240, 120),
            _device("switch-c", 360, 120),
        ]
        editor.doc["objective"] = {
            "type": "sequence_devices",
            "steps": [
                {"id": "switch-a", "state": True},
                {"id": "switch-b", "state": 2},
            ],
            "timeout_seconds": 12.0,
        }

        specs = {row[0]: row for row in editor._inspector_specs()}
        assert "objective.steps" not in specs
        assert "objective.steps.0.id" in specs
        assert specs["objective.steps.0.id"][3] == "enum"
        assert specs["objective.steps.0.id"][4] == ("switch-a", "switch-b", "switch-c")
        assert specs["objective.steps.0.state"][3] == "bool"
        assert specs["objective.steps.1.state"][3] == "number"
        assert specs["objective.steps.actions.0"][3] == "sequence_actions"
        assert specs["objective.steps.add"][3] == "sequence_add"

        editor._apply_inspector_value("objective.steps.add", "switch-c")
        assert editor.doc["objective"]["steps"][-1] == {"id": "switch-c", "state": True}
        editor._apply_inspector_value("objective.steps.0.id", "switch-b")
        editor._apply_inspector_value("objective.steps.0.state", False)
        assert editor.doc["objective"]["steps"][0] == {"id": "switch-b", "state": False}
        editor._apply_inspector_value("objective.steps.0.id", "missing-device")
        assert editor.doc["objective"]["steps"][0]["id"] == "switch-b"

        editor.screen = pygame.Surface((1280, 720), pygame.SRCALPHA)
        editor._draw_inspector(1280, 720)
        action_row = next(
            row for row in editor.inspector_rows
            if row["field"] == "objective.steps.actions.0"
        )
        insert_button = action_row["actions"]["insert"]
        assert editor._handle_inspector_click(insert_button.center)
        assert editor.inspector_popup is not None
        assert editor.inspector_popup["field"] == "objective.steps.insert"
        assert editor.inspector_popup_rect is not None
        editor._choose_inspector_popup(editor.inspector_popup["options"].index("switch-a"))
        assert [step["id"] for step in editor.doc["objective"]["steps"]] == [
            "switch-b", "switch-a", "switch-b", "switch-c",
        ]
        assert editor._sequence_step_action(3, "up")
        assert [step["id"] for step in editor.doc["objective"]["steps"]] == [
            "switch-b", "switch-a", "switch-c", "switch-b",
        ]
        assert editor._sequence_step_action(1, "remove")
        assert [step["id"] for step in editor.doc["objective"]["steps"]] == [
            "switch-b", "switch-c", "switch-b",
        ]
        assert editor.doc["objective"]["timeout_seconds"] == 12.0

        path = tmp_path / "typed-sequence.orcalevel.json"
        save_level(path, editor.doc)
        restored = load_level(path)
        assert restored["objective"]["steps"] == editor.doc["objective"]["steps"]
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    finally:
        editor.running = False


def test_ep3_boss_station_has_typed_recovery_fields_and_radius_handle() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc = new_document()
        editor.doc["puzzle_devices"] = [_device("station-switch")]
        editor.doc["objective"] = {
            "type": "defeat_boss",
            "boss_station": {
                "trigger": "device", "device_id": "station-switch",
                "active_state": True, "requires_complete": True,
                "window_seconds": 2.5, "cooldown_seconds": 3.0,
                "x": 520.0, "y": 300.0, "radius": 72.0,
                "min_safe_seconds": 4.0,
                "requires_boss_recovery": True,
                "min_boss_recovery_seconds": 5.0,
                "safe_recovery_bounds": [100.0, 800.0, 120.0, 500.0],
            },
        }

        specs = {row[0]: row for row in editor._inspector_specs()}
        assert "objective.boss_station" not in specs
        assert {
            "objective.boss_station.trigger",
            "objective.boss_station.device_id",
            "objective.boss_station.active_state",
            "objective.boss_station.requires_complete",
            "objective.boss_station.window_seconds",
            "objective.boss_station.cooldown_seconds",
            "objective.boss_station.x", "objective.boss_station.y",
            "objective.boss_station.radius",
            "objective.boss_station.min_safe_seconds",
            "objective.boss_station.requires_boss_recovery",
            "objective.boss_station.min_boss_recovery_seconds",
            "objective.boss_station.safe_recovery_bounds.0",
            "objective.boss_station.safe_recovery_bounds.3",
        }.issubset(specs)
        assert specs["objective.boss_station.device_id"][3] == "enum"
        assert specs["objective.boss_station.requires_boss_recovery"][3] == "bool"

        editor._apply_inspector_value("objective.boss_station.min_safe_seconds", 6.0)
        editor._apply_inspector_value("objective.boss_station.min_boss_recovery_seconds", 7.0)
        editor._apply_inspector_value("objective.boss_station.safe_recovery_bounds.0", 140.0)
        station = editor.doc["objective"]["boss_station"]
        assert station["min_safe_seconds"] == 6.0
        assert station["min_boss_recovery_seconds"] == 7.0
        assert station["safe_recovery_bounds"][0] == 140.0

        editor.selected = ("boss_station", 0)
        selected_specs = {row[0]: row for row in editor._inspector_specs()}
        assert "safe_recovery_bounds.2" in selected_specs
        editor._apply_inspector_value("safe_recovery_bounds.2", 150.0)
        assert station["safe_recovery_bounds"][2] == 150.0

        editor.selected_items = {("boss_station", 0)}
        editor.zoom = 1.0
        editor.camera_x = editor.camera_y = 0.0
        from orca_game.editor.shared import SIDEBAR
        handle_position = (
            round(SIDEBAR + station["x"] + station["radius"]),
            round(42 + station["y"]),
        )
        assert editor.resize_handle_at(handle_position) == "radius"
        bounds = editor.object_bounds("boss_station", 0)
        editor.resize_state = (
            ("boss_station", 0), "radius", bounds.copy(),
            (station["x"] + station["radius"], station["y"]),
        )
        editor.resize_snapshotted = False
        editor._apply_resize((station["x"] + 110.0, station["y"]))
        assert station["radius"] == 110.0

        editor._move_boss_station_by(20.0, -10.0)
        assert station["x"] == 540.0
        assert station["y"] == 290.0
    finally:
        editor.running = False


def test_canvas_scrollbars_are_sized_to_document_and_zoomed_viewport() -> None:
    editor = Editor(create_window=False)
    try:
        editor.screen = pygame.Surface((1280, 720))
        editor.doc["width"] = 4800
        editor.doc["height"] = 1200

        bars = editor._canvas_scrollbar_geometry()
        assert set(bars) == {"x", "y"}
        assert bars["x"]["thumb"].width < bars["x"]["track"].width
        assert bars["y"]["thumb"].height < bars["y"]["track"].height
        assert bars["x"]["max_scroll"] == 4800 - (1280 - 190 - 250)
        assert bars["y"]["max_scroll"] == 1200 - (720 - 28 - 42)

        editor.zoom = 2.0
        zoomed = editor._canvas_scrollbar_geometry()
        assert zoomed["x"]["thumb"].width < bars["x"]["thumb"].width
        assert zoomed["y"]["thumb"].height < bars["y"]["thumb"].height
    finally:
        editor.running = False


def test_canvas_scrollbars_drag_and_track_click_move_camera_to_bounds() -> None:
    editor = Editor(create_window=False)
    try:
        editor.screen = pygame.Surface((1280, 720))
        editor.doc["width"] = 4800
        editor.doc["height"] = 1200

        horizontal = editor._canvas_scrollbar_geometry()["x"]
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=horizontal["thumb"].center,
        ))
        assert editor.canvas_scrollbar_drag is not None
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEMOTION,
            pos=(horizontal["track"].right - 1, horizontal["thumb"].centery),
            rel=(0, 0), buttons=(1, 0, 0),
        ))
        assert editor.camera_x == horizontal["max_scroll"]
        editor._handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(0, 0)))
        assert editor.canvas_scrollbar_drag is None

        vertical = editor._canvas_scrollbar_geometry()["y"]
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1, pos=(vertical["track"].centerx, vertical["track"].bottom - 1),
        ))
        assert editor.camera_y == vertical["max_scroll"]
        editor._handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(0, 0)))
        assert editor.canvas_scrollbar_drag is None
    finally:
        editor.running = False


def test_canvas_scrollbars_hide_when_document_fits_inside_canvas() -> None:
    editor = Editor(create_window=False)
    try:
        editor.screen = pygame.Surface((1280, 720))
        editor.doc["width"] = 600
        editor.doc["height"] = 500
        assert editor._canvas_scrollbar_geometry() == {}

        editor.zoom = 2.0
        assert set(editor._canvas_scrollbar_geometry()) == {"x", "y"}
    finally:
        editor.running = False



def test_layer_panel_lists_native_predator_prey_occluders() -> None:
    editor = Editor(create_window=False)
    try:
        occluder = {"id": "hunt-screen", "x": 180.0, "y": 220.0, "w": 90.0, "h": 44.0}
        editor.doc["predator_prey"] = {"occluders": [occluder]}
        items = editor._layer_items()
        assert ("predator_prey_occluders", 0, occluder) in items

        editor.layer_panel_open = True
        editor.layer_focus_index = items.index(("predator_prey_occluders", 0, occluder))
        assert editor._activate_layer_focus() is True
        assert editor.selected == ("predator_prey_occluders", 0)
    finally:
        editor.running = False



def test_layer_panel_scroll_range_includes_native_objects() -> None:
    editor = Editor(create_window=False)
    try:
        editor.screen = pygame.Surface((1280, 720))
        editor.layer_panel_open = True
        editor.doc["predator_prey"] = {
            "occluders": [
                {"id": f"occluder-{index}", "x": 100.0 + index * 110.0,
                 "y": 180.0, "w": 70.0, "h": 40.0}
                for index in range(14)
            ],
        }
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEWHEEL, y=-1,
            pos=(editor.screen.get_width() - INSPECTOR - 110, 150),
        ))
        assert editor.layer_scroll == 1
        assert sum(
            key == "predator_prey_occluders"
            for key, _index, _item in editor._layer_items()
        ) == 14
    finally:
        editor.running = False



def test_select_all_includes_native_profile_objects_and_anchors() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["start"] = {"x": 120.0, "y": 180.0}
        editor.doc["authored_puzzle"] = {
            "devices": [{"id": "authored-device", "x": 420.0, "y": 180.0,
                         "w": 48.0, "h": 48.0}]
        }
        editor.doc["light_network"] = {
            "sources": [], "mirrors": [], "receivers": [],
            "prisms": [{"id": "prism-a", "x": 620.0, "y": 180.0,
                        "w": 36.0, "h": 36.0}],
        }
        editor.select_all()
        assert ("start", 0) in editor.selected_items
        assert ("authored_puzzle_devices", 0) in editor.selected_items
        assert ("light_prisms", 0) in editor.selected_items
    finally:
        editor.running = False


def test_light_prisms_support_complete_selection_copy_paste_and_delete() -> None:
    editor = Editor(create_window=False)
    try:
        # Isolate the traversal assertion to this one authored object; the
        # default document also contains a platform and level anchors.
        editor.doc["platforms"] = []
        editor.doc["start"] = None
        editor.doc["exit"] = None
        editor.doc["boss"] = None
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
            "receivers": [], "obstacles": [],
            "prisms": [{"id": "prism-a", "x": 240.0, "y": 180.0,
                        "w": 48.0, "h": 48.0, "orientation": 0}],
        }
        target = ("light_prisms", 0)
        assert target in {(key, index) for key, index, _ in editor._layer_items()}
        editor.selected = target
        editor.selected_items = {target}
        editor.cycle_selection()
        assert editor.selected == target
        editor.copy_selection()
        editor.paste_selection()
        prisms = editor.doc["light_network"]["prisms"]
        assert len(prisms) == 2
        assert prisms[1]["id"] != prisms[0]["id"]
        assert prisms[1]["x"] == prisms[0]["x"] + editor.grid
        editor.delete_selection()
        assert len(editor.doc["light_network"]["prisms"]) == 1
        assert editor.doc["light_network"]["prisms"][0]["id"] == "prism-a"
    finally:
        editor.close()


def test_light_prism_selection_resolves_inspector_item() -> None:
    editor = Editor(create_window=False)
    try:
        prism = {"id": "prism-inspector", "x": 240.0, "y": 180.0,
                 "w": 48.0, "h": 48.0, "orientation": 0}
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
            "receivers": [], "obstacles": [], "prisms": [prism],
        }
        assert editor._selection_item("light_prisms", 0) is prism
    finally:
        editor.close()


def test_light_prism_outputs_are_editable_as_validated_json() -> None:
    editor = Editor(create_window=False)
    try:
        prism = {
            "id": "editable-prism", "x": 180, "y": 120, "radius": 22,
            "outputs": [
                {"angle": -0.5, "color": "#ffcc88", "intensity": 0.6},
                {"angle": 0.5, "color": "#88ccff", "intensity": 0.4},
            ],
        }
        editor.doc["light_network"] = {"prisms": [prism]}
        editor.selected = ("light_prisms", 0)

        outputs = {row[0]: row for row in editor._inspector_specs()}["outputs"]
        assert outputs[2] == '[{"angle":-0.5,"color":"#ffcc88","intensity":0.6},{"angle":0.5,"color":"#88ccff","intensity":0.4}]'

        editor._apply_inspector_value("outputs", '[{"angle":-1,"color":"#ffffff"},{"angle":1,"color":"#88ccff"}]')
        assert prism["outputs"] == [
            {"angle": -1, "color": "#ffffff"}, {"angle": 1, "color": "#88ccff"},
        ]
        editor._apply_inspector_value("outputs", '[{"angle":0,"color":"#ffffff"}]')
        assert len(prism["outputs"]) == 2
        assert "2–4" in editor.message
        editor._apply_inspector_value("outputs", '[{"angle":"bad","color":"#ffffff"},{"angle":1,"color":"#88ccff"}]')
        assert len(prism["outputs"]) == 2
        assert "2–4" in editor.message
    finally:
        editor.close()


def test_global_light_network_effects_reject_invalid_targets_actions_and_requirements() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["light_network"] = {
            "sources": [], "mirrors": [], "receivers": [], "prisms": [],
            "obstacles": [], "effects": [{
                "target": "source", "target_id": "beam-a", "action": "disable",
            }],
        }
        original = list(editor.doc["light_network"]["effects"])
        invalid_effects = [
            '[{"target":"prism","target_id":"p1","action":"disable"}]',
            '[{"target":"source","target_id":"s1","action":"rotate"}]',
            '[{"target":"source","target_id":"s1","action":"set_normal","normal":[1,0]}]',
            '[{"target":"mirror","target_id":"m1","action":"set_normal","normal":[1,"bad"]}]',
            '[{"target":"receiver","target_id":"r1","action":"disable","when":[{"state":true}]}]',
        ]
        for raw in invalid_effects:
            editor._apply_inspector_value("light_network.effects", raw)
            assert editor.doc["light_network"]["effects"] == original
            assert "Light effects" in editor.message
        editor._apply_inspector_value(
            "light_network.effects",
            '[{"target":"mirror","target_id":"m1","action":"set_normal","normal":[1,0],"when":[{"id":"switch-a","state":true}]}]',
        )
        assert editor.doc["light_network"]["effects"][0]["action"] == "set_normal"
    finally:
        editor.close()


def test_global_light_network_effects_json_handler_accepts_and_preserves_values() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["light_network"] = {
            "sources": [{"id": "beam-a", "x": 0, "y": 0, "dir": [1, 0]}],
            "mirrors": [], "receivers": [], "prisms": [], "obstacles": [],
            "effects": [],
        }
        editor._apply_inspector_value(
            "light_network.effects",
            '[{"target":"source","target_id":"beam-a","when":[{"id":"switch-a","state":true}],"action":"disable"}]',
        )
        assert editor.doc["light_network"]["effects"] == [{
            "target": "source", "target_id": "beam-a",
            "when": [{"id": "switch-a", "state": True}], "action": "disable",
        }]
        editor._apply_inspector_value("light_network.effects", '[{"target":')
        assert editor.doc["light_network"]["effects"][0]["action"] == "disable"
        assert "valid JSON" in editor.message
    finally:
        editor.close()


def test_global_light_network_inspector_can_edit_state_effects() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
            "receivers": [], "prisms": [], "obstacles": [], "effects": [],
        }
        specs = {row[0]: row for row in editor._inspector_specs()}
        assert "light_network.effects" in specs
        editor._apply_inspector_value(
            "light_network.effects",
            '[{"target":"source","target_id":"beam-a","when":[{"id":"switch-a","state":true}],"enabled":false}]',
        )
        assert editor.doc["light_network"]["effects"] == [{
            "target": "source", "target_id": "beam-a",
            "when": [{"id": "switch-a", "state": True}], "enabled": False,
        }]
        editor._apply_inspector_value("light_network.effects", '[{"target":')
        assert editor.doc["light_network"]["effects"][0]["target"] == "source"
        assert "valid JSON" in editor.message
    finally:
        editor.close()


def test_global_light_network_inspector_can_edit_prism_collection() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
            "receivers": [], "prisms": [{"id": "before", "x": 20, "y": 30}],
            "obstacles": [],
        }
        editor._apply_inspector_value(
            "light_network.prisms",
            '[{"id":"after","x":80,"y":90,"radius":24}]',
        )
        assert editor.doc["light_network"]["prisms"] == [
            {"id": "after", "x": 80, "y": 90, "radius": 24},
        ]
        editor._apply_inspector_value("light_network.prisms", '[{"id":')
        assert editor.doc["light_network"]["prisms"][0]["id"] == "after"
        assert "valid JSON" in editor.message
        editor._apply_inspector_value("light_network.prisms", '["not-an-object"]')
        assert editor.doc["light_network"]["prisms"][0]["id"] == "after"
        assert "array of objects" in editor.message
    finally:
        editor.close()


def test_light_network_inspector_exposes_prism_collection() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
            "receivers": [], "prisms": [{"id": "inspector-prism", "x": 20, "y": 30}],
            "obstacles": [],
        }
        specs = {row[0]: row for row in editor._inspector_specs()}
        assert "light_network.prisms" in specs
        assert '"inspector-prism"' in specs["light_network.prisms"][2]
    finally:
        editor.close()


def test_light_prism_radius_can_be_resized_from_canvas_handle() -> None:
    editor = Editor(create_window=False)
    try:
        prism = {"id": "resizable-prism", "x": 240.0, "y": 180.0, "radius": 22.0}
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
            "receivers": [], "obstacles": [], "prisms": [prism],
        }
        editor.selected = ("light_prisms", 0)
        editor.zoom = 1.0
        editor.camera_x = editor.camera_y = 0.0
        from orca_game.editor.shared import SIDEBAR
        handle_position = (round(SIDEBAR + prism["x"] + prism["radius"]),
                           round(42 + prism["y"]))
        assert editor.resize_handle_at(handle_position) == "radius"
        bounds = editor.object_bounds("light_prisms", 0)
        editor.resize_state = (("light_prisms", 0), "radius", bounds.copy(),
                               (prism["x"] + prism["radius"], prism["y"]))
        editor.resize_snapshotted = False
        editor._apply_resize((prism["x"] + 64.0, prism["y"]))
        assert prism["radius"] == 64.0
    finally:
        editor.close()


def test_light_prism_inspector_drag_and_delete_paths() -> None:
    editor = Editor(create_window=False)
    try:
        prism = {"id": "prism-interactions", "x": 240.0, "y": 180.0,
                 "w": 48.0, "h": 48.0, "orientation": 0,
                 "outputs": [{"angle": 0.0, "color": "#ffffff", "intensity": 1.0}]}
        editor.doc["light_network"] = {
            "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
            "receivers": [], "obstacles": [], "prisms": [prism],
        }
        assert editor._item("light_prisms", 0) is prism
        editor.screen = pygame.Surface((1280, 720))
        editor.zoom = 1.0
        editor.camera_x = editor.camera_y = 0.0
        from orca_game.editor.shared import SIDEBAR
        editor.tool = "select"
        start = (SIDEBAR + 240, 42 + 180)
        end = (SIDEBAR + 264, 42 + 192)
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=start,
        ))
        assert editor.selected == ("light_prisms", 0)
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEMOTION, pos=end, rel=(24, 12), buttons=(1, 0, 0),
        ))
        # The editor commits canvas translation on pointer release; exercise
        # the complete down/move/up sequence rather than only down/up.
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONUP, button=1, pos=end,
        ))
        assert (prism["x"], prism["y"]) == (264.0, 192.0)
        assert not [issue for issue in validate_level(editor.doc) if issue.severity == "error"]

        editor.selected = ("light_prisms", 0)
        editor.selected_items = {editor.selected}
        editor.nudge_selection(16, 8)
        assert (prism["x"], prism["y"]) == (280.0, 200.0)
        editor.delete_selection()
        assert editor.doc["light_network"]["prisms"] == []
    finally:
        editor.close()


def test_deleting_puzzle_device_detaches_light_network_effect_requirements() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["puzzle_devices"] = [_device("switch-a")]
        editor.doc["light_network"] = {
            "sources": [{"id": "beam-a", "x": 0, "y": 0, "direction": [1, 0]}],
            "mirrors": [], "receivers": [], "prisms": [], "obstacles": [],
            "effects": [{
                "target": "source", "target_id": "beam-a", "action": "disable",
                "when": [{"id": "switch-a", "state": True},
                         {"device_id": "switch-b", "state": False}],
            }],
        }
        editor.selected = ("puzzle_devices", 0)
        editor.selected_items = {editor.selected}
        editor.delete_selection()

        assert editor.doc["puzzle_devices"] == []
        assert editor.doc["light_network"]["effects"] == [{
            "target": "source", "target_id": "beam-a", "action": "disable",
            "when": [{"device_id": "switch-b", "state": False}],
        }]
    finally:
        editor.close()


def test_light_network_obstacles_require_object_reference_or_valid_rectangle() -> None:
    editor = Editor(create_window=False)
    try:
        editor.doc["movable_objects"] = [{"id": "crate-a", "x": 10, "y": 20, "w": 30, "h": 40}]
        editor.doc["light_network"] = {
            "sources": [], "mirrors": [], "receivers": [], "prisms": [],
            "obstacles": [{"x": 10, "y": 20, "w": 30, "h": 40}],
        }
        valid = '[{"object_id":"crate-a","blocksLight":true},{"x":1,"y":2,"w":3,"h":4}]'
        editor._apply_inspector_value("light_network.obstacles", valid)
        assert editor.doc["light_network"]["obstacles"] == [
            {"object_id": "crate-a", "blocksLight": True},
            {"x": 1, "y": 2, "w": 3, "h": 4},
        ]
        previous = list(editor.doc["light_network"]["obstacles"])
        for invalid in ('[{"x":1,"y":2,"w":0,"h":4}]', '[{"object_id":""}]', '[{"object_id":"missing-crate"}]', '[{"x":1,"y":2,"w":"wide","h":4}]'):
            editor._apply_inspector_value("light_network.obstacles", invalid)
            assert editor.doc["light_network"]["obstacles"] == previous
            assert "Light obstacles must" in editor.message
    finally:
        editor.close()



def test_light_obstacles_are_native_canvas_objects() -> None:
    editor = Editor(create_window=False)
    try:
        editor.tool = "light_obstacle"
        editor.place((320.0, 240.0))
        obstacles = editor.doc["light_network"]["obstacles"]
        assert len(obstacles) == 1
        obstacle = obstacles[0]
        target = ("light_obstacles", 0)

        assert obstacle["id"].startswith("light-obstacle-")
        assert (obstacle["x"], obstacle["y"], obstacle["w"], obstacle["h"]) == (
            288.0, 216.0, 64.0, 48.0,
        )
        assert editor.object_bounds(*target) == pygame.Rect(288, 216, 64, 48)
        assert editor.hit_test((300.0, 230.0)) == target
        assert editor._item(*target) is obstacle
        assert [item[:2] for item in editor._layer_items()].count(target) == 1

        editor.select_all()
        assert target in editor.selected_items

        editor.screen = pygame.Surface((1280, 720))
        editor.zoom = 1.0
        editor.camera_x = editor.camera_y = 0.0
        from orca_game.editor.shared import SIDEBAR
        editor.tool = "select"
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=(SIDEBAR + 320, 42 + 240),
        ))
        editor._handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONUP, button=1, pos=(SIDEBAR + 344, 42 + 252),
        ))
        assert editor.selected == target
        assert (obstacle["x"], obstacle["y"]) == (312.0, 228.0)

        editor.selected = target
        editor.selected_items = {target}
        editor.nudge_selection(16.0, 8.0)
        assert (obstacle["x"], obstacle["y"]) == (328.0, 236.0)

        bounds = editor.object_bounds(*target)
        handle_pos = (SIDEBAR + bounds.right, 42 + bounds.centery)
        assert editor.resize_handle_at(handle_pos) == "e"
        editor.resize_state = (target, "e", bounds.copy(), (bounds.right, bounds.centery))
        editor.resize_snapshotted = False
        editor._apply_resize((bounds.right + 20.0, bounds.centery))
        assert obstacle["w"] == 84.0

        editor.copy_selection()
        editor.paste_selection()
        assert len(obstacles) == 2
        assert obstacles[1]["id"] != obstacle["id"]
        assert obstacles[1]["x"] == obstacle["x"] + editor.grid
        assert obstacles[1]["y"] == obstacle["y"] + editor.grid

        pasted = ("light_obstacles", 1)
        editor.selected = pasted
        editor.selected_items = {pasted}
        editor.delete_selection()
        assert obstacles == [obstacle]
    finally:
        editor.close()
