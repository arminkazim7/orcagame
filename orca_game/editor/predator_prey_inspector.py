"""Structured predator/prey profile authoring in the level inspector.

The canvas already supports placing and moving roster actors and refuges.  This
module exposes the remaining profile-level data (species, hunt relationships,
bounds, tags and recovery targets) without forcing authors to hand-edit the
level JSON outside the editor.


Requirements: OG-EDITOR-REQ-005, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016.
"""
from __future__ import annotations

import json
import math
from typing import Any


_JSON_FIELDS = {
    "bounds": (list, "bounds must be a JSON array [min_x,min_y,max_x,max_y]"),
    "species": (list, "species must be a JSON array of objects"),
    "relationships": (list, "relationships must be a JSON array of objects"),
    "roster": (list, "roster must be a JSON array of objects"),
    "refuges": (list, "refuges must be a JSON array of objects"),
    "occluders": (list, "occluders must be a JSON array of objects"),
    "puzzle_tags": (list, "puzzle tags must be a JSON array of device IDs"),
    "recovery_targets": (dict, "recovery targets must be a JSON object"),
}


def _parse_profile_value(field: str, value: Any) -> Any:
    name = field.split(".", 1)[1]
    if name in _JSON_FIELDS:
        try:
            parsed = value if isinstance(value, _JSON_FIELDS[name][0]) else json.loads(str(value))
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Predator/prey {name}: invalid JSON") from exc
        expected, message = _JSON_FIELDS[name]
        if not isinstance(parsed, expected):
            raise ValueError(f"Predator/prey {message}")
        if name in {"species", "relationships", "roster", "refuges", "occluders"} and any(
            not isinstance(item, dict) for item in parsed
        ):
            raise ValueError(f"Predator/prey {message}")
        if name == "puzzle_tags" and any(not isinstance(item, str) or not item.strip() for item in parsed):
            raise ValueError("Predator/prey puzzle tags must contain non-empty device IDs")
        if name == "bounds":
            try:
                valid_bounds = (
                    len(parsed) == 4
                    and all(
                        type(item) in (int, float) and math.isfinite(float(item))
                        for item in parsed
                    )
                    and parsed[0] >= 0 and parsed[1] >= 0
                    and parsed[2] > parsed[0] and parsed[3] > parsed[1]
                )
            except (OverflowError, TypeError, ValueError):
                valid_bounds = False
            if not valid_bounds:
                raise ValueError("Predator/prey bounds must be [min_x,min_y,max_x,max_y]")
        return parsed
    if name == "recovery_speed":
        try:
            speed = float(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("Predator/prey recovery speed must be numeric") from exc
        if not math.isfinite(speed) or not 1 <= speed <= 260:
            raise ValueError("Predator/prey recovery speed must be from 1 to 260")
        return speed
    raise ValueError(f"Unknown predator/prey property: {name}")


def install_predator_prey_inspector(Editor: type) -> None:
    """Extend Editor's existing inspector while retaining its normal history flow."""
    original_specs = Editor._inspector_specs
    original_apply = Editor._apply_inspector_value
    original_set = Editor._set_inspector_value

    def inspector_specs(self):
        specs = original_specs(self)
        if self.selected:
            return specs
        profile = self.doc.get("predator_prey")
        if isinstance(profile, dict):
            specs.extend([
                ("predator_prey.bounds", "Predator/prey bounds (JSON)", json.dumps(profile.get("bounds", []), separators=(",", ":")), "text", ()),
                ("predator_prey.species", "Predator/prey species (JSON)", json.dumps(profile.get("species", []), separators=(",", ":")), "text", ()),
                ("predator_prey.relationships", "Hunt relationships (JSON)", json.dumps(profile.get("relationships", []), separators=(",", ":")), "text", ()),
                ("predator_prey.roster", "Creature roster (JSON)", json.dumps(profile.get("roster", []), separators=(",", ":")), "text", ()),
                ("predator_prey.refuges", "Prey refuges (JSON)", json.dumps(profile.get("refuges", []), separators=(",", ":")), "text", ()),
                ("predator_prey.occluders", "Hunt occluders (JSON)", json.dumps(profile.get("occluders", []), separators=(",", ":")), "text", ()),
                ("predator_prey.puzzle_tags", "Puzzle tags (JSON)", json.dumps(profile.get("puzzle_tags", []), separators=(",", ":")), "text", ()),
                ("predator_prey.recovery_targets", "Prey recovery targets (JSON)", json.dumps(profile.get("recovery_targets", {}), separators=(",", ":")), "text", ()),
                ("predator_prey.recovery_speed", "Prey recovery speed", profile.get("recovery_speed", 90.0), "number", ()),
            ])
        else:
            specs.append((
                "predator_prey", "Predator/prey profile (JSON)", "{}", "text", (),
            ))
        return specs

    def set_inspector_value(self, field, value):
        if field == "predator_prey":
            self.doc["predator_prey"] = value
            return
        if field.startswith("predator_prey."):
            profile = self.doc.setdefault("predator_prey", {
                "schema_version": 1,
                "bounds": [0, 0, self.doc.get("width", 4800), self.doc.get("height", 840)],
                "species": [], "relationships": [], "roster": [],
                "refuges": [], "occluders": [], "puzzle_tags": [],
                "recovery_targets": {}, "recovery_speed": 90.0,
            })
            profile[field.split(".", 1)[1]] = value
            return
        original_set(self, field, value)

    def apply_inspector_value(self, field, value):
        if field == "predator_prey":
            try:
                parsed = value if isinstance(value, dict) else json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Predator/prey profile must be valid JSON"
                return
            if not isinstance(parsed, dict):
                self.message = "Predator/prey profile must be a JSON object"
                return
            self.snapshot()
            if not parsed:
                # Reuse the editor's established starter species and explicit
                # hunt relationship, so the first placed actors are playable.
                self.doc.pop("predator_prey", None)
                self._ensure_predator_prey_profile()
            else:
                set_inspector_value(self, field, parsed)
            self.message = "Updated predator/prey profile"
            return
        if field.startswith("predator_prey."):
            try:
                parsed = _parse_profile_value(field, value)
            except ValueError as exc:
                self.message = str(exc)
                return
            self.snapshot()
            set_inspector_value(self, field, parsed)
            self.message = f"Updated {field.split('.', 1)[1].replace('_', ' ')}"
            return
        original_apply(self, field, value)

    Editor._inspector_specs = inspector_specs
    Editor._set_inspector_value = set_inspector_value
    Editor._apply_inspector_value = apply_inspector_value
