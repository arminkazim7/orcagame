"""Typed inline controls for structured custom-level collections.

This layer keeps the public orca-level v1 data model unchanged.  It replaces
JSON text rows with ordinary inspector fields, reference pickers and bounded
list actions.  Unknown legacy properties are preserved and shown read-only.


Requirements: OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016.
"""
from __future__ import annotations

import copy
import math
from typing import Any

from ..ecosystem_fields import RESPONSE_TAGS
from ..predator_prey import (
    CREATURE_BEHAVIOR_TAGS, ECOSYSTEM_ROLES, HUNT_OUTCOMES,
    PREY_RECOVERY_POLICIES,
)


def _path_get(root: Any, path: str, default: Any = None) -> Any:
    current = root
    for part in path.split(".") if path else ():
        if isinstance(current, dict):
            if part not in current:
                return default
            current = current[part]
        elif isinstance(current, list):
            index = {"x": 0, "y": 1, "w": 2, "h": 3}.get(part, part)
            if not str(index).isdigit() or not 0 <= int(index) < len(current):
                return default
            current = current[int(index)]
        else:
            return default
    return current


def _path_set(root: Any, path: str, value: Any) -> bool:
    parts = path.split(".") if path else []
    if not parts:
        return False
    current = root
    for part in parts[:-1]:
        if isinstance(current, dict):
            if part not in current:
                return False
            current = current[part]
        elif isinstance(current, list):
            index = {"x": 0, "y": 1, "w": 2, "h": 3}.get(part, part)
            if not str(index).isdigit() or not 0 <= int(index) < len(current):
                return False
            current = current[int(index)]
        else:
            return False
    last = parts[-1]
    if isinstance(current, dict):
        current[last] = value
        return True
    if isinstance(current, list):
        index = {"x": 0, "y": 1, "w": 2, "h": 3}.get(last, last)
        if not str(index).isdigit() or not 0 <= int(index) < len(current):
            return False
        current[int(index)] = value
        return True
    return False


def _device_ids(editor: Any) -> tuple[str, ...]:
    """Return custom and imported authored puzzle-device IDs."""
    values = []
    collections = [editor.doc.get("puzzle_devices", [])]
    # Campaign imports currently use the top-level authored_puzzle container;
    # custom objectives may also carry an authored_puzzle sub-record.
    authored = editor.doc.get("authored_puzzle", {})
    if isinstance(authored, dict):
        collections.append(authored.get("devices", []))
    objective = editor.doc.get("objective", {})
    nested = objective.get("authored_puzzle", {}) if isinstance(objective, dict) else {}
    if isinstance(nested, dict):
        collections.append(nested.get("devices", []))
    for collection in collections:
        if not isinstance(collection, list):
            continue
        for item in collection:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                values.append(item["id"])
    return tuple(dict.fromkeys(values))


def _object_ids(editor: Any) -> tuple[str, ...]:
    return tuple(
        str(item["id"]) for item in editor.doc.get("movable_objects", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    )


def _species_ids(editor: Any) -> tuple[str, ...]:
    profile = editor.doc.get("predator_prey", {})
    return tuple(
        str(item["species_id"]) for item in profile.get("species", [])
        if isinstance(item, dict) and isinstance(item.get("species_id"), str)
    ) if isinstance(profile, dict) else ()


def _tag_options() -> tuple[str, ...]:
    return tuple(sorted(RESPONSE_TAGS))


def _spec(specs: list, field: str, label: str, value: Any, kind: str = "text",
          options: tuple[str, ...] = ()) -> None:
    specs.append((field, label, value, kind, options))


def _value_spec(specs: list, field: str, label: str, value: Any,
                kind: str | None = None, options: tuple[str, ...] = ()) -> None:
    if kind is None:
        if isinstance(value, bool):
            kind = "bool"
        elif isinstance(value, (int, float)):
            kind = "number"
        elif options:
            kind = "enum"
        else:
            kind = "text"
    _spec(specs, field, label, value, kind, options)


def _add_row(specs: list, scope: str, path: str, label: str,
             options: tuple[str, ...] = ()) -> None:
    _spec(specs, f"ep7:add|{scope}|{path}", label, None, "sequence_add", options)


def _actions_row(specs: list, scope: str, path: str, index: int,
                 label: str = "Actions") -> None:
    _spec(specs, f"ep7:actions|{scope}|{path}|{index}", label, index,
          "sequence_actions", ())


def _value_row(specs: list, scope: str, path: str, label: str, value: Any,
               kind: str = "text", options: tuple[str, ...] = ()) -> None:
    _spec(specs, f"ep7:value|{scope}|{path}", label, value, kind, options)


def _refs_row(specs: list, scope: str, path: str, label: str, value: Any,
              options: tuple[str, ...]) -> None:
    _spec(specs, f"ep7:refs|{scope}|{path}", label, list(value) if isinstance(value, list) else [],
          "refs", options)


def _readonly(specs: list, field: str, label: str, value: Any) -> None:
    _spec(specs, field, label, value, "readonly", ())


def _record_field(specs: list, scope: str, path: str, label: str, value: Any,
                  *, kind: str | None = None, options: tuple[str, ...] = ()) -> None:
    kind = kind or ("bool" if isinstance(value, bool) else
                    "number" if isinstance(value, (int, float)) else
                    "enum" if options else "text")
    _value_row(specs, scope, path, label, value, kind, options)


def _add_list_records(specs: list, scope: str, path: str, label: str,
                      values: Any, fields: tuple[tuple[str, str, str, tuple[str, ...]], ...],
                      *, add_options: tuple[str, ...] = ()) -> None:
    records = values if isinstance(values, list) else []
    _add_row(specs, scope, path, f"Add {label}", add_options)
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            _readonly(specs, f"ep7:record|{scope}|{path}|{index}", f"{label} {index + 1}",
                      "Legacy entry; preserved read-only")
            continue
        _actions_row(specs, scope, path, index, f"{label} {index + 1}")
        for prop, caption, kind, options in fields:
            value = record.get(prop)
            field_path = f"{path}.{index}.{prop}"
            if kind == "refs":
                _refs_row(specs, scope, field_path, f"{caption} {index + 1}",
                          value, options)
            elif kind in {"optional_number", "optional_text"}:
                enabled = value is not None
                _value_spec(specs, f"ep7:flag|{scope}|{path}.{index}.{prop}.enabled",
                            f"{caption} {index + 1} enabled", enabled, "bool")
                if enabled:
                    _record_field(specs, scope, field_path, f"{caption} {index + 1}",
                                  value, kind="number" if kind == "optional_number" else "text")
            else:
                _record_field(specs, scope, field_path, f"{caption} {index + 1}",
                              value, kind=kind, options=options)


def _append_selected_specs(editor: Any, specs: list, key: str, item: dict) -> None:
    if key == "movable_objects":
        bounds = item.get("bounds", [])
        if isinstance(bounds, list) and len(bounds) == 4:
            for index, caption in enumerate(("Min X", "Max X", "Min Y", "Max Y")):
                _value_spec(specs, f"ep7:value|selected|bounds.{index}",
                            f"Bounds {caption}", bounds[index], "number")
        stops = item.get("stops", [])
        _add_row(specs, "selected", "stops", "Add movement stop")
        for index, stop in enumerate(stops if isinstance(stops, list) else []):
            _actions_row(specs, "selected", "stops", index, f"Stop {index + 1}")
            if isinstance(stop, list) and len(stop) == 2:
                _value_spec(specs, f"ep7:value|selected|stops.{index}.0",
                            f"Stop {index + 1} X", stop[0], "number")
                _value_spec(specs, f"ep7:value|selected|stops.{index}.1",
                            f"Stop {index + 1} Y", stop[1], "number")
            else:
                _readonly(specs, f"ep7:record|selected|stops|{index}",
                          f"Stop {index + 1}", "Malformed legacy stop; preserved")
        _refs_row(specs, "selected", "field_response_tags", "Field response tags",
                  item.get("field_response_tags", []), _tag_options())
        _refs_row(specs, "selected", "requires", "Movement prerequisites",
                  item.get("requires", []), _device_ids(editor))
    elif key == "movable_fields":
        _refs_row(specs, "selected", "object_ids", "Affected movable objects",
                  item.get("object_ids", []), _object_ids(editor))
        _refs_row(specs, "selected", "requires", "Activation prerequisites",
                  item.get("requires", []), _device_ids(editor))
    elif key == "current_zones":
        _refs_row(specs, "selected", "requires", "Activation prerequisites",
                  item.get("requires", []), _device_ids(editor))
        exclusions = item.get("exclusions", [])
        _add_row(specs, "selected", "exclusions", "Add excluded rectangle")
        for index, rect in enumerate(exclusions if isinstance(exclusions, list) else []):
            _actions_row(specs, "selected", "exclusions", index, f"Exclusion {index + 1}")
            if isinstance(rect, list) and len(rect) == 4:
                for component, caption in enumerate(("X", "Y", "Width", "Height")):
                    _value_spec(specs, f"ep7:value|selected|exclusions.{index}.{component}",
                                f"Exclusion {index + 1} {caption}", rect[component], "number")
            else:
                _readonly(specs, f"ep7:record|selected|exclusions|{index}",
                          f"Exclusion {index + 1}", "Malformed rectangle; preserved")
    elif key == "moving_platforms":
        for section, label, defaults, fields in (
            ("water", "Water basin", {
                "x": item.get("x", 0.0), "y": item.get("y", 0.0),
                "w": item.get("w", 100.0), "h": item.get("h", 100.0),
                "surface_y": item.get("y", 0.0), "active_surface_y": item.get("y", 0.0),
                "transition_speed": 90.0, "buoyancy": 105.0, "drag": 1.6,
                "valve_device": None, "device_value": True,
            }, (
                ("x", "X", "number", ()), ("y", "Y", "number", ()),
                ("w", "Width", "number", ()), ("h", "Height", "number", ()),
                ("surface_y", "Rest surface Y", "number", ()),
                ("active_surface_y", "Active surface Y", "number", ()),
                ("transition_speed", "Transition speed", "number", ()),
                ("buoyancy", "Buoyancy", "number", ()), ("drag", "Drag", "number", ()),
                ("valve_device", "Valve device", "enum", ("none", *_device_ids(editor))),
                ("device_value", "Valve state", "bool", ()),
            )),
            ("current", "Current lane", {
                "x": item.get("x", 0.0), "y": item.get("y", 0.0),
                "w": item.get("w", 100.0), "h": item.get("h", 100.0),
                "flow_x": 0.0, "flow_y": 0.0, "device_id": None, "device_value": True,
            }, (
                ("x", "X", "number", ()), ("y", "Y", "number", ()),
                ("w", "Width", "number", ()), ("h", "Height", "number", ()),
                ("flow_x", "Flow X", "number", ()), ("flow_y", "Flow Y", "number", ()),
                ("device_id", "Gate device", "enum", ("none", *_device_ids(editor))),
                ("device_value", "Gate state", "bool", ()),
            )),
        ):
            existing = item.get(section)
            _value_spec(specs, f"ep7:flag|selected|{section}.enabled",
                        f"{label} enabled", isinstance(existing, dict), "bool")
            if isinstance(existing, dict):
                for prop, caption, kind, options in fields:
                    val = existing.get(prop, defaults[prop])
                    _record_field(specs, "selected", f"{section}.{prop}",
                                  f"{label} {caption}", val, kind=kind,
                                  options=options)
    elif key == "kelp_fields":
        gate = item.get("gate")
        _value_spec(specs, "ep7:flag|selected|gate.enabled", "Gate enabled",
                    isinstance(gate, (list, tuple)) and len(gate) == 4, "bool")
        if isinstance(gate, (list, tuple)) and len(gate) == 4:
            for index, caption in enumerate(("X", "Y", "Width", "Height")):
                _value_spec(specs, f"ep7:value|selected|gate.{index}",
                            f"Gate {caption}", gate[index], "number")
    elif key == "ecosystem_fields":
        center = item.get("center", (0.0, 0.0))
        if isinstance(center, (list, tuple)) and len(center) == 2:
            _value_spec(specs, "ep7:value|selected|center.0", "Center X", center[0], "number")
            _value_spec(specs, "ep7:value|selected|center.1", "Center Y", center[1], "number")
        _refs_row(specs, "selected", "targets", "Target response tags",
                  item.get("targets", []), _tag_options())
        condition = item.get("when")
        _value_spec(specs, "ep7:flag|selected|when.enabled", "Device condition enabled",
                    isinstance(condition, dict), "bool")
        if isinstance(condition, dict):
            _value_spec(specs, "ep7:value|selected|when.deviceId", "Condition device",
                        condition.get("deviceId", ""), "enum", _device_ids(editor))
            state = condition.get("value", True)
            _record_field(specs, "selected", "when.value", "Condition state", state,
                          kind="bool" if isinstance(state, bool) else "number")
    elif key in {"pressure_emitters", "pressure_relays"}:
        direction = item.get("direction", (1.0, 0.0))
        if isinstance(direction, (list, tuple)) and len(direction) == 2:
            _value_spec(specs, "ep7:value|selected|direction.0", "Direction X", direction[0], "number")
            _value_spec(specs, "ep7:value|selected|direction.1", "Direction Y", direction[1], "number")
    elif key in {"puzzle_devices", "authored_puzzle_devices"}:
        device_id = item.get("id")
        device_options = tuple(value for value in _device_ids(editor) if value != device_id)
        _refs_row(specs, "selected", "requires", "Device prerequisites",
                  item.get("requires", []),
                  (*device_options, *(f"object:{value}" for value in _object_ids(editor))))
        transitions = item.get("transitions", [])
        _add_row(specs, "selected", "transitions", "Add timed transition")
        for index, transition in enumerate(transitions if isinstance(transitions, list) else []):
            _actions_row(specs, "selected", "transitions", index,
                         f"Transition {index + 1}")
            if not isinstance(transition, dict):
                continue
            for prop, caption in (("from_state", "From state"), ("to_state", "To state")):
                value = transition.get(prop, False)
                _record_field(specs, "selected", f"transitions.{index}.{prop}",
                              f"Transition {index + 1} {caption}", value,
                              kind="bool" if isinstance(value, bool) else "number")
            _value_spec(specs, f"ep7:value|selected|transitions.{index}.after_seconds",
                        f"Transition {index + 1} delay (s)",
                        transition.get("after_seconds", 1.0), "number")
    elif key == "light_sources":
        direction = item.get("direction", (1.0, 0.0))
        if isinstance(direction, (list, tuple)) and len(direction) == 2:
            _value_spec(specs, "ep7:value|selected|direction.0", "Ray direction X", direction[0], "number")
            _value_spec(specs, "ep7:value|selected|direction.1", "Ray direction Y", direction[1], "number")
        _refs_row(specs, "selected", "requires", "Source prerequisites",
                  item.get("requires", []), _device_ids(editor))
    elif key == "light_mirrors":
        normals = item.get("normals", [])
        _add_row(specs, "selected", "normals", "Add mirror orientation")
        for index, normal in enumerate(normals if isinstance(normals, list) else []):
            _actions_row(specs, "selected", "normals", index, f"Normal {index + 1}")
            if isinstance(normal, (list, tuple)) and len(normal) == 2:
                _value_spec(specs, f"ep7:value|selected|normals.{index}.0",
                            f"Normal {index + 1} X", normal[0], "number")
                _value_spec(specs, f"ep7:value|selected|normals.{index}.1",
                            f"Normal {index + 1} Y", normal[1], "number")


def _append_rect_list(specs: list, scope: str, path: str, label: str,
                      values: Any, *, default: tuple[float, float, float, float]) -> None:
    _add_row(specs, scope, path, f"Add {label.lower()}")
    for index, raw in enumerate(values if isinstance(values, list) else []):
        _actions_row(specs, scope, path, index, f"{label} {index + 1}")
        if isinstance(raw, dict):
            for prop, caption in (("x", "X"), ("y", "Y"), ("w", "Width"), ("h", "Height")):
                _value_row(specs, scope, f"{path}.{index}.{prop}",
                           f"{label} {index + 1} {caption}", raw.get(prop, 0.0), "number")
        elif isinstance(raw, list) and len(raw) == 4:
            for component, caption in enumerate(("X", "Y", "Width", "Height")):
                _value_row(specs, scope, f"{path}.{index}.{component}",
                           f"{label} {index + 1} {caption}", raw[component], "number")
        else:
            _readonly(specs, f"ep7:record|{scope}|{path}|{index}",
                      f"{label} {index + 1}", "Malformed legacy rectangle; preserved")


def _append_predator_profile(editor: Any, specs: list) -> None:
    profile = editor.doc.get("predator_prey")
    if not isinstance(profile, dict):
        _value_spec(specs, "ep7:flag|profile|enabled", "Predator/prey profile enabled", False, "bool")
        return
    _readonly(specs, "ep7:readonly:predator_prey.schema_version",
              "Predator/prey schema", profile.get("schema_version", 1))
    bounds = profile.get("bounds", [])
    if isinstance(bounds, list) and len(bounds) == 4:
        for index, caption in enumerate(("Min X", "Min Y", "Max X", "Max Y")):
            _value_spec(specs, f"ep7:value|profile|bounds.{index}",
                        f"Predator/prey bounds {caption}", bounds[index], "number")
    _value_spec(specs, "ep7:value|profile|recovery_speed", "Prey recovery speed",
                profile.get("recovery_speed", 90.0), "number")

    species_fields = (
        ("species_id", "Species ID", "text", ()),
        ("ecosystem_role", "Role", "enum", tuple(sorted(ECOSYSTEM_ROLES))),
        ("behavior_tags", "Behaviour tags", "refs", tuple(sorted(CREATURE_BEHAVIOR_TAGS))),
        ("perception_radius", "Perception radius", "number", ()),
        ("preferred_distance", "Preferred distance", "optional_number", ()),
        ("cruise_speed", "Cruise speed", "number", ()),
        ("pursuit_speed", "Pursuit speed", "number", ()),
        ("escape_speed", "Escape speed", "number", ()),
        ("turn_rate", "Turn rate", "number", ()),
        ("capture_radius", "Capture radius", "number", ()),
        ("cooldown_seconds", "Cooldown", "number", ()),
        ("group_id", "Group ID", "optional_text", ()),
        ("field_response_tags", "Field response tags", "refs", _tag_options()),
    )
    _add_list_records(specs, "profile", "species", "Species",
                      profile.get("species", []), species_fields)

    rel_fields = (
        ("id", "Relationship ID", "text", ()),
        ("predator_species", "Predator species", "enum", _species_ids(editor)),
        ("prey_species", "Prey species", "enum", _species_ids(editor)),
        ("enabled", "Enabled", "bool", ()),
        ("min_predator_count", "Minimum predators", "number", ()),
        ("max_active_hunts", "Maximum active hunts", "optional_number", ()),
        ("outcome", "Outcome", "enum", tuple(sorted(HUNT_OUTCOMES))),
        ("prey_recovery", "Prey recovery", "enum", tuple(sorted(PREY_RECOVERY_POLICIES))),
        ("cooldown_seconds", "Cooldown", "optional_number", ()),
        ("puzzle_tags", "Puzzle tags", "refs", _device_ids(editor)),
    )
    _add_list_records(specs, "profile", "relationships", "Hunt relationship",
                      profile.get("relationships", []), rel_fields)

    roster_fields = (
        ("id", "Actor ID", "text", ()),
        ("species_id", "Species", "enum", _species_ids(editor)),
        ("x", "X", "number", ()), ("y", "Y", "number", ()),
        ("active", "Active", "bool", ()), ("protected", "Protected", "bool", ()),
        ("huntable", "Huntable", "bool", ()),
        ("group_id", "Group ID", "text", ()),
        ("vx", "Velocity X", "number", ()), ("vy", "Velocity Y", "number", ()),
        ("heading", "Heading", "number", ()),
    )
    _add_list_records(specs, "profile", "roster", "Creature",
                      profile.get("roster", []), roster_fields)
    _append_rect_list(specs, "profile", "refuges", "Prey refuge",
                      profile.get("refuges", []), default=(100.0, 100.0, 80.0, 80.0))
    _append_rect_list(specs, "profile", "occluders", "Hunt occluder",
                      profile.get("occluders", []), default=(100.0, 100.0, 80.0, 80.0))
    _refs_row(specs, "profile", "puzzle_tags", "Profile puzzle tags",
              profile.get("puzzle_tags", []), _device_ids(editor))

    targets = profile.get("recovery_targets", {})
    prey_ids = tuple(
        str(actor.get("id")) for actor in profile.get("roster", [])
        if isinstance(actor, dict) and actor.get("id") and
        any(species.get("species_id") == actor.get("species_id")
            and species.get("ecosystem_role") == "prey"
            for species in profile.get("species", []) if isinstance(species, dict))
    )
    _add_row(specs, "profile", "recovery_targets", "Add prey recovery target", prey_ids)
    if isinstance(targets, dict):
        for actor_id, target in targets.items():
            _actions_row(specs, "profile", f"recovery_targets/{actor_id}", 0,
                         f"Recovery target {actor_id}")
            if isinstance(target, dict):
                for prop in ("x", "y"):
                    _value_row(specs, "profile", f"recovery_targets.{actor_id}.{prop}",
                               f"{actor_id} recovery {prop.upper()}",
                               target.get(prop, 0.0), "number")


def _append_companion_profile(editor: Any, specs: list) -> None:
    objective = editor.doc.get("objective", {})
    companion = objective.get("companion") if isinstance(objective, dict) else None
    if not isinstance(companion, dict):
        return
    for prop, label in (
        ("enabled", "Companion enabled"),
        ("recover_to_start", "Recover companion to start"),
        ("recover_during_assist", "Recover during assist"),
    ):
        _value_spec(specs, f"ep7:value|companion|{prop}", label,
                    companion.get(prop, True), "bool")
    _value_spec(specs, "ep7:value|companion|name", "Companion name",
                companion.get("name", "Companion"), "text")
    for prop, label in (
        ("command_radius", "Command radius"), ("speed", "Movement speed"),
        ("follow_distance", "Follow distance"), ("recover_distance", "Recovery distance"),
        ("task_range", "Task interaction range"),
    ):
        _value_spec(specs, f"ep7:value|companion|{prop}", label,
                    companion.get(prop, 0.0), "number")
    start = companion.get("start", {})
    if isinstance(start, dict):
        for prop in ("x", "y"):
            _value_spec(specs, f"ep7:value|companion|start.{prop}",
                        f"Companion start {prop.upper()}", start.get(prop, 0.0), "number")
    bounds = companion.get("bounds", [])
    if isinstance(bounds, list) and len(bounds) == 4:
        for index, caption in enumerate(("Min X", "Max X", "Min Y", "Max Y")):
            _value_spec(specs, f"ep7:value|companion|bounds.{index}",
                        f"Companion bounds {caption}", bounds[index], "number")
    task = companion.get("task")
    _value_spec(specs, "ep7:flag|companion|task.enabled", "Companion task enabled",
                isinstance(task, dict), "bool")
    if isinstance(task, dict):
        for prop in ("x", "y"):
            _value_spec(specs, f"ep7:value|companion|task.{prop}",
                        f"Companion task {prop.upper()}", task.get(prop, 0.0), "number")
        _value_spec(specs, "ep7:value|companion|task.device_id", "Task device",
                    task.get("device_id", "none"), "enum", ("none", *_device_ids(editor)))
        state = task.get("state", True)
        _record_field(specs, "companion", "task.state", "Task device state",
                      state, kind="bool" if isinstance(state, bool) else "number")
        _value_spec(specs, "ep7:value|companion|task.hint", "Task hint",
                    task.get("hint", ""), "text")
        _refs_row(specs, "companion", "task.prerequisites", "Task prerequisites",
                  task.get("prerequisites", []), _device_ids(editor))


def _append_light_network(editor: Any, specs: list) -> None:
    network = editor.doc.get("light_network")
    if not isinstance(network, dict):
        return
    for section, label in (
        ("sources", "Light sources"), ("mirrors", "Light mirrors"),
        ("receivers", "Light receivers"),
    ):
        values = network.get(section, [])
        _readonly(specs, f"ep7:readonly:light_network.{section}",
                  f"{label} (select individual nodes on the canvas)",
                  len(values) if isinstance(values, list) else 0)
    obstacles = network.get("obstacles", [])
    _add_row(specs, "network", "obstacles", "Add light-blocking object",
             _object_ids(editor))
    for index, obstacle in enumerate(obstacles if isinstance(obstacles, list) else []):
        if not isinstance(obstacle, dict):
            continue
        _actions_row(specs, "network", "obstacles", index, f"Light obstacle {index + 1}")
        _value_spec(specs, f"ep7:value|network|obstacles.{index}.object_id",
                    f"Obstacle {index + 1} movable object",
                    obstacle.get("object_id", ""), "enum", _object_ids(editor))
        _value_spec(specs, f"ep7:value|network|obstacles.{index}.blocksLight",
                    f"Obstacle {index + 1} blocks light",
                    obstacle.get("blocksLight", True), "bool")


def _install_specs(Editor: type) -> None:
    original = Editor._inspector_specs

    def inspector_specs(self):
        specs = original(self)
        selected_key = self.selected[0] if self.selected else None
        drop = set()
        if selected_key == "movable_objects":
            drop |= {"bounds", "stops", "field_response_tags"}
        elif selected_key == "movable_fields":
            drop |= {"object_ids", "requires"}
        elif selected_key == "current_zones":
            drop |= {"requires", "exclusions"}
        elif selected_key == "moving_platforms":
            drop |= {"water", "current"}
        elif selected_key == "kelp_fields":
            drop |= {"gate"}
        elif selected_key == "ecosystem_fields":
            drop |= {"center", "targets", "when"}
        elif selected_key in {"pressure_emitters", "pressure_relays"}:
            drop |= {"direction"}
        elif selected_key in {"puzzle_devices", "authored_puzzle_devices"}:
            drop |= {"requires", "transitions"}
        elif selected_key == "light_sources":
            drop |= {"direction", "requires"}
        elif selected_key == "light_mirrors":
            drop |= {"normals"}
        if drop:
            specs = [row for row in specs if row[0] not in drop]
        if selected_key in {
            "movable_objects", "movable_fields", "current_zones", "moving_platforms",
            "kelp_fields", "ecosystem_fields", "pressure_emitters", "pressure_relays",
            "puzzle_devices", "authored_puzzle_devices", "light_sources", "light_mirrors",
        }:
            item = _selected_item(self)
            if isinstance(item, dict):
                _append_selected_specs(self, specs, selected_key, item)
        # The old profile plugin adds JSON text rows at the level-properties
        # level.  Hide those rows and rebuild them as typed fields below.
        if not self.selected:
            specs = [
                row for row in specs
                if row[0] != "predator_prey" and not row[0].startswith("predator_prey.")
                and row[0] not in {
                    "light_network.sources", "light_network.mirrors",
                    "light_network.receivers", "light_network.obstacles",
                }
            ]
            _append_predator_profile(self, specs)
        # Network obstacles are level-wide controls, so keep them visible even
        # while a source or mirror is selected for its own typed properties.
        _append_light_network(self, specs)
        # Unknown nested legacy values remain round-trippable but are not
        # exposed as editable JSON text.
        converted = []
        for field, label, value, kind, options in specs:
            is_snapshot_json = (
                field.startswith(("authored_puzzle.settings.", "authored_puzzle.module_constants."))
                and isinstance(value, str) and value.lstrip().startswith(("{", "["))
            )
            if (kind == "text" and isinstance(value, (dict, list, tuple))) or is_snapshot_json:
                converted.append((
                    field, label, "Structured snapshot preserved; not an editable JSON field",
                    "readonly", (),
                ))
            else:
                converted.append((field, label, value, kind, options))
        return converted

    Editor._inspector_specs = inspector_specs


def _selected_item(editor: Any) -> dict[str, Any] | None:
    """Resolve selected records even when a legacy document uses an alternate container."""
    selected = getattr(editor, "selected", None)
    if not selected:
        return None
    key, index = selected
    item = editor._property_item()
    if isinstance(item, dict):
        return item
    if key == "authored_puzzle_devices":
        authored = editor.doc.get("authored_puzzle", {})
        collection = authored.get("devices", []) if isinstance(authored, dict) else []
        if not isinstance(collection, list) or not (0 <= index < len(collection)):
            objective = editor.doc.get("objective", {})
            nested = objective.get("authored_puzzle", {}) if isinstance(objective, dict) else {}
            collection = nested.get("devices", []) if isinstance(nested, dict) else []
    elif key in {"light_sources", "light_mirrors", "light_receivers"}:
        section = {"light_sources": "sources", "light_mirrors": "mirrors",
                   "light_receivers": "receivers"}[key]
        collection = editor.doc.get("light_network", {}).get(section, [])
    elif key in {"pressure_emitters", "pressure_relays", "pressure_domes", "pressure_fields"}:
        section = {"pressure_emitters": "emitters", "pressure_relays": "relays",
                   "pressure_domes": "domes", "pressure_fields": "fields"}[key]
        collection = editor.doc.get("pressure_profile", {}).get(section, [])
    else:
        collection = editor.doc.get(key, [])
    if isinstance(collection, list) and 0 <= index < len(collection):
        value = collection[index]
        return value if isinstance(value, dict) else None
    return None


def _root_for(self: Any, scope: str) -> Any:
    if scope == "selected":
        return _selected_item(self)
    if scope == "profile":
        return self.doc.get("predator_prey")
    if scope == "network":
        return self.doc.get("light_network")
    if scope == "companion":
        return self.doc.get("objective", {}).get("companion")
    return None


def _collection_for(self: Any, scope: str, path: str) -> Any:
    root = _root_for(self, scope)
    return _path_get(root, path)


def _set_collection_value(self: Any, scope: str, path: str, value: Any) -> bool:
    root = _root_for(self, scope)
    return _path_set(root, path, value)


def _default_species() -> dict[str, Any]:
    return {
        "species_id": "new-prey", "ecosystem_role": "prey",
        "behavior_tags": ["evades"], "perception_radius": 360.0,
        "preferred_distance": None, "cruise_speed": 95.0,
        "pursuit_speed": 130.0, "escape_speed": 180.0,
        "turn_rate": 3.0, "capture_radius": 30.0,
        "cooldown_seconds": 1.0, "group_id": None,
        "field_response_tags": [],
    }


def _collection_limit(scope: str, path: str) -> int:
    limits = {
        ("selected", "stops"): 64,
        ("selected", "exclusions"): 32,
        ("selected", "transitions"): 16,
        ("selected", "normals"): 8,
        ("profile", "species"): 24,
        ("profile", "relationships"): 32,
        ("profile", "roster"): 256,
        ("profile", "refuges"): 32,
        ("profile", "occluders"): 32,
        ("profile", "recovery_targets"): 256,
        ("network", "obstacles"): 64,
    }
    return limits.get((scope, path), 128)


def _new_collection_item(self: Any, scope: str, path: str, option: str | None = None) -> Any:
    existing = _collection_for(self, scope, path)
    if isinstance(existing, list) and len(existing) >= _collection_limit(scope, path):
        self.message = f"{path.replace('_', ' ')} is at its supported limit"
        return None
    if scope == "selected":
        item = _selected_item(self)
        key = self.selected[0] if self.selected else ""
        if not isinstance(item, dict):
            return None
        collection = _path_get(item, path)
        if not isinstance(collection, list):
            if path in {"water", "current"}:
                return None
            collection = []
            _path_set(item, path, collection)
        if key == "movable_objects" and path == "stops":
            collection.append([float(item.get("x", 0.0)), float(item.get("y", 0.0))])
        elif key == "current_zones" and path == "exclusions":
            collection.append([
                float(item.get("x", 0.0)), float(item.get("y", 0.0)), 32.0, 32.0,
            ])
        elif key in {"puzzle_devices", "authored_puzzle_devices"} and path == "transitions":
            from_state = item.get("initial_state", False)
            to_state = (not from_state) if isinstance(from_state, bool) else int(from_state) + 1
            collection.append({
                "from_state": from_state, "to_state": to_state, "after_seconds": 1.0,
            })
        elif key == "light_mirrors" and path == "normals":
            collection.append([1.0, 0.0])
        else:
            collection.append({})
        return len(collection) - 1
    if scope == "network" and path == "obstacles":
        network = self.doc.setdefault("light_network", {})
        values = network.setdefault("obstacles", [])
        object_id = option or ( _object_ids(self)[0] if _object_ids(self) else None )
        if not object_id:
            return None
        values.append({"object_id": object_id, "blocksLight": True})
        return len(values) - 1
    if scope == "profile":
        profile = self.doc.get("predator_prey")
        if not isinstance(profile, dict):
            return None
        if path == "recovery_targets":
            actor_id = option
            if not actor_id:
                return None
            actor = next((entry for entry in profile.get("roster", [])
                          if isinstance(entry, dict) and entry.get("id") == actor_id), None)
            if actor is None:
                return None
            profile.setdefault("recovery_targets", {})[actor_id] = {
                "x": float(actor.get("x", 0.0)), "y": float(actor.get("y", 0.0)),
            }
            return actor_id
        values = profile.setdefault(path, [])
        if not isinstance(values, list):
            return None
        if path == "species":
            record = _default_species()
            used = set(_species_ids(self))
            base, suffix = "new-prey", 2
            while record["species_id"] in used:
                record["species_id"] = f"{base}-{suffix}"
                suffix += 1
        elif path == "relationships":
            predators = [
                entry for entry in profile.get("species", [])
                if isinstance(entry, dict) and entry.get("ecosystem_role") == "predator"
            ]
            prey = [
                entry for entry in profile.get("species", [])
                if isinstance(entry, dict) and entry.get("ecosystem_role") == "prey"
            ]
            if not predators or not prey:
                return None
            record = {
                "id": self._unique_id("hunt"),
                "predator_species": predators[0]["species_id"],
                "prey_species": prey[0]["species_id"], "enabled": True,
                "min_predator_count": 1, "max_active_hunts": None,
                "outcome": "consume", "prey_recovery": "respawn_at_origin",
                "cooldown_seconds": None, "puzzle_tags": [],
            }
        elif path == "roster":
            species = profile.get("species", [])
            species_id = next((entry.get("species_id") for entry in species
                               if isinstance(entry, dict) and entry.get("ecosystem_role") == "prey"),
                              next((entry.get("species_id") for entry in species
                                    if isinstance(entry, dict)), None))
            if not species_id:
                return None
            record = {
                "id": self._unique_id("creature"), "species_id": species_id,
                "x": float(profile.get("bounds", [0, 0])[0]) + 120.0,
                "y": float(profile.get("bounds", [0, 0])[1]) + 120.0,
                "active": True, "protected": False, "huntable": True,
            }
        elif path in {"refuges", "occluders"}:
            bounds = profile.get("bounds", [0.0, 0.0, 4800.0, 840.0])
            record = {"x": float(bounds[0]) + 40.0, "y": float(bounds[1]) + 40.0,
                      "w": 80.0, "h": 80.0}
        else:
            return None
        values.append(record)
        return len(values) - 1
    return None


def _record_before(editor: Any, document: dict[str, Any]) -> None:
    """Commit a pre-edit document snapshot after a typed edit is known to succeed."""
    editor.history.push(document)
    editor.undo = editor.history.undo
    editor.redo = editor.history.redo
    editor.dirty = True


def _apply_ep7_action(self: Any, scope: str, path: str, index: int, action: str) -> None:
    if scope == "profile" and path == "recovery_targets":
        root = self.doc.get("predator_prey", {})
        if action == "remove" and isinstance(root, dict):
            targets = root.get("recovery_targets", {})
            if isinstance(targets, dict) and isinstance(index, str):
                targets.pop(index, None)
        return
    values = _collection_for(self, scope, path)
    if not isinstance(values, list) or not 0 <= index < len(values):
        return
    if action == "insert" and len(values) >= _collection_limit(scope, path):
        self.message = f"{path.replace('_', ' ')} is at its supported limit"
        return
    if action == "remove":
        values.pop(index)
    elif action == "up" and index > 0:
        values[index - 1], values[index] = values[index], values[index - 1]
    elif action == "down" and index + 1 < len(values):
        values[index + 1], values[index] = values[index], values[index + 1]
    elif action == "insert":
        inserted = copy.deepcopy(values[index])
        if scope == "profile" and isinstance(inserted, dict):
            if path == "species":
                base = str(inserted.get("species_id", "species")) or "species"
                used = set(_species_ids(self))
                candidate = f"{base}-copy"
                suffix = 2
                while candidate in used:
                    candidate = f"{base}-copy-{suffix}"
                    suffix += 1
                inserted["species_id"] = candidate
            elif path == "relationships":
                inserted["id"] = self._unique_id("hunt")
            elif path == "roster":
                inserted["id"] = self._unique_id("creature")
        values.insert(index + 1, inserted)
    self.dirty = True
    self.message = f"Updated {path.replace('_', ' ')}"


def _parse_ep7_field(field: str) -> tuple[str, ...] | None:
    if not field.startswith("ep7:"):
        return None
    return tuple(field.split("|"))


def install_typed_collection_inspector(Editor: type) -> None:
    """Replace JSON-entry controls with typed and reference-aware inspector rows."""
    _install_specs(Editor)
    original_apply = Editor._apply_inspector_value
    original_set = Editor._set_inspector_value
    original_toggle = Editor._toggle_reference_option
    original_actions = Editor._sequence_step_action
    original_click = Editor._handle_inspector_click
    original_activate = Editor._activate_inspector_focus

    def apply_inspector_value(self, field: str, value: object) -> None:
        if field.startswith("ep7:"):
            parts = field.split("|")
            before = copy.deepcopy(self.doc)
            if field.startswith("ep7:add|"):
                _, scope, path = parts
                created = _new_collection_item(self, scope, path, str(value) if value is not None else None)
                if created is None:
                    # Preserve a specific reason from the collection factory,
                    # such as the supported collection-size limit.
                    if not self.message:
                        self.message = "Add the required species, device or object before adding this item"
                    return
            elif field.startswith("ep7:value|"):
                _, scope, path = parts
                current = _path_get(_root_for(self, scope), path)
                if isinstance(current, bool):
                    value = bool(value)
                elif isinstance(current, int) and not isinstance(current, bool):
                    try:
                        numeric = float(value)
                    except (TypeError, ValueError):
                        self.message = "This field must be an integer"
                        return
                    if not math.isfinite(numeric) or not numeric.is_integer():
                        self.message = "This field must be a finite integer"
                        return
                    value = int(numeric)
                elif isinstance(current, float):
                    try:
                        value = float(value)
                    except (TypeError, ValueError):
                        self.message = "This field must be numeric"
                        return
                    if not math.isfinite(value):
                        self.message = "This field must be finite"
                        return
                elif current is None and path.endswith(("preferred_distance", "max_active_hunts", "cooldown_seconds")):
                    if value in ("", "none", None):
                        value = None
                    else:
                        try:
                            numeric = float(value)
                        except (TypeError, ValueError):
                            self.message = "Optional numeric field must be empty or numeric"
                            return
                        if not math.isfinite(numeric):
                            self.message = "Optional numeric field must be finite"
                            return
                        if path.endswith("max_active_hunts"):
                            if not numeric.is_integer() or numeric < 1:
                                self.message = "Maximum active hunts must be a positive integer"
                                return
                            value = int(numeric)
                        else:
                            value = numeric
                elif (path.endswith("device_id") or path.endswith("valve_device")) and value == "none":
                    value = None
                if scope == "selected":
                    item = _selected_item(self)
                    key = self.selected[0] if self.selected else ""
                    if key == "pressure_emitters" or key == "pressure_relays":
                        if path.startswith("direction."):
                            vector = list(item.get("direction", [1.0, 0.0]))
                            if len(vector) != 2:
                                vector = [1.0, 0.0]
                            component = int(path.rsplit(".", 1)[1])
                            vector[component] = float(value)
                            if math.hypot(*vector) <= 1e-6:
                                self.message = "Pressure direction must be a non-zero vector"
                                return
                            item["direction"] = vector
                        else:
                            _path_set(item, path, value)
                    elif key == "ecosystem_fields" and path.startswith("center."):
                        center = item.get("center", [item.get("x", 0.0), item.get("y", 0.0)])
                        component = int(path.rsplit(".", 1)[1])
                        center = list(center)
                        center[component] = float(value)
                        item["center"] = center
                    elif key == "light_sources" and path.startswith("direction."):
                        vector = list(item.get("direction", [1.0, 0.0]))
                        vector[int(path.rsplit(".", 1)[1])] = float(value)
                        if math.hypot(*vector) <= 1e-6:
                            self.message = "Light source direction must be a non-zero vector"
                            return
                        item["direction"] = vector
                    elif key == "light_mirrors" and path.startswith("normals."):
                        bits = path.split(".")
                        normal_index, component = int(bits[1]), int(bits[2])
                        normals = [list(normal) for normal in item.get("normals", [])]
                        normals[normal_index][component] = float(value)
                        if math.hypot(*normals[normal_index]) <= 1e-6:
                            self.message = "Mirror normals must be non-zero vectors"
                            return
                        item["normals"] = normals
                    elif key == "kelp_fields" and path.startswith("gate."):
                        gate = item.get("gate")
                        if isinstance(gate, (list, tuple)) and len(gate) == 4:
                            # Never mutate the document's existing list until all
                            # validation has succeeded; rejected edits must be atomic.
                            gate = list(gate)
                        else:
                            gate = [
                                float(item.get("x", 0.0)), float(item.get("y", 0.0)),
                                28.0, float(item.get("h", 120.0)),
                            ]
                        component = int(path.rsplit(".", 1)[1])
                        if component not in range(4):
                            self.message = "Kelp gate component is invalid"
                            return
                        try:
                            numeric = float(value)
                        except (TypeError, ValueError):
                            self.message = "Kelp gate geometry must be numeric"
                            return
                        if not math.isfinite(numeric):
                            self.message = "Kelp gate geometry must be finite"
                            return
                        if component >= 2 and numeric <= 0:
                            self.message = "Kelp gate width and height must be positive"
                            return
                        gate[component] = numeric
                        item["gate"] = gate
                    else:
                        _path_set(item, path, value)
                else:
                    root = _root_for(self, scope)
                    if scope == "profile" and path.startswith("recovery_targets."):
                        _path_set(root, path, value)
                    elif scope == "network" and path.startswith("obstacles."):
                        _path_set(root, path, value)
                    else:
                        _path_set(root, path, value)
            elif field.startswith("ep7:flag|"):
                _, scope, path = parts
                enabled = bool(value)
                if scope == "selected":
                    item = _selected_item(self)
                    key = self.selected[0] if self.selected else ""
                    if key == "moving_platforms" and path in {"water.enabled", "current.enabled"}:
                        section = path.split(".", 1)[0]
                        if enabled:
                            defaults = _new_collection_item_defaults(item, section)
                            item[section] = defaults
                        else:
                            item[section] = None
                    elif key == "kelp_fields" and path == "gate.enabled":
                        item["gate"] = (
                            [float(item.get("x", 0.0)), float(item.get("y", 0.0)), 28.0,
                             float(item.get("h", 120.0))] if enabled else None
                        )
                    elif key == "ecosystem_fields" and path == "when.enabled":
                        item["when"] = (
                            {"deviceId": _device_ids(self)[0] if _device_ids(self) else "",
                             "value": True} if enabled else None
                        )
                    else:
                        _path_set(item, path, enabled)
                elif scope == "companion" and path == "task.enabled":
                    root = _root_for(self, scope)
                    if enabled:
                        root["task"] = {"x": root.get("start", {}).get("x", 0.0),
                                        "y": root.get("start", {}).get("y", 0.0),
                                        "device_id": _device_ids(self)[0] if _device_ids(self) else "",
                                        "state": True, "prerequisites": []}
                    else:
                        root.pop("task", None)
                elif path.endswith(".enabled") and scope in {"profile", "selected"}:
                    root = _root_for(self, scope)
                    optional_path = path[:-len(".enabled")]
                    current_optional = _path_get(root, optional_path)
                    if current_optional is None:
                        default_value = (
                            1 if optional_path.endswith("max_active_hunts")
                            else "" if optional_path.endswith(".group_id")
                            else 0.0
                        )
                        _path_set(root, optional_path, default_value if enabled else None)
                    elif not enabled:
                        _path_set(root, optional_path, None)
                elif scope == "profile" and path == "enabled":
                    if enabled:
                        ensure = getattr(self, "_ensure_predator_prey_profile", None)
                        if callable(ensure):
                            ensure()
                        else:
                            self.doc["predator_prey"] = {
                                "schema_version": 1, "bounds": [0, 0, self.doc.get("width", 4800), self.doc.get("height", 840)],
                                "species": [], "relationships": [], "roster": [], "refuges": [],
                                "occluders": [], "puzzle_tags": [], "recovery_targets": {},
                                "recovery_speed": 90.0,
                            }
                    else:
                        self.doc.pop("predator_prey", None)
            elif field.startswith("ep7:refs|"):
                # Reference rows are toggled by _toggle_reference_option.
                original_apply(self, field, value)
                return
            elif field.startswith("ep7:readonly:") or field.startswith("ep7:record|"):
                self.message = "This legacy structured value is preserved; edit its typed child fields instead"
                return
            if self.doc != before:
                _record_before(self, before)
            if not self.message:
                self.message = "Updated structured property"
            return
        if field.startswith("predator_prey."):
            # Legacy plugin text fields are no longer writable; the typed rows
            # emitted above are the sole editing path.
            if field in {"predator_prey", "predator_prey.species", "predator_prey.relationships",
                         "predator_prey.roster", "predator_prey.refuges", "predator_prey.occluders",
                         "predator_prey.puzzle_tags", "predator_prey.recovery_targets", "predator_prey.bounds"}:
                self.message = "Use the typed profile controls"
                return
        original_apply(self, field, value)

    def toggle_reference_option(self, field: str, option: str) -> None:
        if field.startswith("ep7:refs|"):
            _, scope, path = field.split("|")
            root = _root_for(self, scope)
            current = _path_get(root, path, [])
            dictionary_refs = (
                path == "requires" or path.endswith(".requires")
                or path == "task.prerequisites"
            )
            if dictionary_refs:
                values = [dict(entry) for entry in current
                          if isinstance(entry, dict) and isinstance(entry.get("id"), str)] if isinstance(current, list) else []
                existing = next((entry for entry in values if entry.get("id") == option), None)
                if existing is not None:
                    values.remove(existing)
                else:
                    values.append({"id": option, "state": 1 if option.startswith("object:") else True})
            else:
                values = [entry for entry in current if isinstance(entry, str)] if isinstance(current, list) else []
                if option in values:
                    values.remove(option)
                else:
                    if option == "field_immune":
                        values = []
                    else:
                        values = [tag for tag in values if tag != "field_immune"]
                    values.append(option)
            self.snapshot()
            _path_set(root, path, values)
            self.dirty = True
            self.message = f"Updated {path.split('.')[-1].replace('_', ' ')}"
            return
        if field == "field_response_tags" or field == "targets":
            key = self.selected[0] if self.selected else ""
            if key in {"movable_objects", "ecosystem_fields"}:
                item = _selected_item(self)
                if isinstance(item, dict):
                    values = list(item.get(field, []))
                    if option in values:
                        values.remove(option)
                    else:
                        if option == "field_immune":
                            values = []
                        else:
                            values = [tag for tag in values if tag != "field_immune"]
                        values.append(option)
                    self.snapshot()
                    item[field] = values
                    self.dirty = True
                    return
        original_toggle(self, field, option)

    def sequence_step_action(self, index: int, action: str) -> None:
        row = next((item for item in self.inspector_rows
                    if item.get("index") == self.inspector_focus_index
                    and str(item.get("field", "")).startswith("ep7:actions|")), None)
        if row is not None:
            _, scope, path, raw_index = row["field"].split("|")
            if scope == "profile" and path.startswith("recovery_targets/"):
                actor_id = path.split("/", 1)[1]
                self.snapshot()
                _apply_ep7_action(self, scope, "recovery_targets", actor_id, action)
            else:
                target_index = int(raw_index)
                self.snapshot()
                _apply_ep7_action(self, scope, path, target_index, action)
            self.dirty = True
            return True
        return original_actions(self, index, action)

    def handle_inspector_click(self, pos):
        for index, row in enumerate(self.inspector_rows):
            if row["rect"].collidepoint(pos):
                field, kind = row["field"], row["kind"]
                if kind == "readonly":
                    self.inspector_focus_index = index
                    self.message = str(row.get("value", "Read-only structured data"))
                    return True
                if field.startswith("ep7:add|") and kind == "sequence_add":
                    self.inspector_focus_index = index
                    if row.get("options"):
                        self._open_inspector_popup(field, row["options"], "enum")
                    else:
                        self._apply_inspector_value(field, None)
                    return True
                if field.startswith("ep7:actions|") and kind == "sequence_actions":
                    return original_click(self, pos)
        return original_click(self, pos)

    def activate_inspector_focus(self):
        row = next((item for item in self.inspector_rows
                    if item.get("index") == self.inspector_focus_index), None)
        if row and row.get("kind") == "readonly":
            self.message = str(row.get("value", "Read-only structured data"))
            return
        if row and str(row.get("field", "")).startswith("ep7:add|"):
            if row.get("options"):
                self._open_inspector_popup(row["field"], row["options"], "enum")
            else:
                self._apply_inspector_value(row["field"], None)
            return
        original_activate(self)

    Editor._apply_inspector_value = apply_inspector_value
    Editor._toggle_reference_option = toggle_reference_option
    Editor._sequence_step_action = sequence_step_action
    Editor._handle_inspector_click = handle_inspector_click
    Editor._activate_inspector_focus = activate_inspector_focus


def _new_collection_item_defaults(item: dict[str, Any], section: str) -> dict[str, Any]:
    if section == "water":
        return {
            "x": float(item.get("x", 0.0)), "y": float(item.get("y", 0.0)),
            "w": float(item.get("w", 100.0)), "h": float(item.get("h", 100.0)),
            "surface_y": float(item.get("y", 0.0)), "active_surface_y": float(item.get("y", 0.0)),
            "transition_speed": 90.0, "buoyancy": 105.0, "drag": 1.6,
            "valve_device": None, "device_value": True,
        }
    return {
        "x": float(item.get("x", 0.0)), "y": float(item.get("y", 0.0)),
        "w": float(item.get("w", 100.0)), "h": float(item.get("h", 100.0)),
        "flow_x": 0.0, "flow_y": 0.0, "device_id": None, "device_value": True,
    }
