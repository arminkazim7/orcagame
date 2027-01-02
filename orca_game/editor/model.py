"""Window-independent editor document and selection model.

Requirements: OG-EDITOR-REQ-004, OG-EDITOR-REQ-005.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..custom_level import FORMAT, VERSION, normalize_document


def new_document() -> dict[str, Any]:
    """Return a fresh version-1 level document."""
    return normalize_document({
        "format": FORMAT, "version": VERSION, "name": "Untitled Reef",
        "author": "", "description": "", "realm": "coral-coast",
        "width": 4800, "height": 840, "start": {"x": 80, "y": 432},
        "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
        "background": {"top": "#0b7189", "bottom": "#43c6ac"},
        "theme": {"terrain": "#a94f54", "trim": "#ffb36b",
                  "accent": "#ff6f91", "detail": "#ffe0a8", "style": "coral"},
        "objective": {"type": "reach_exit"}, "boss": None,
        "platforms": [{"id": "platform-1", "x": 0, "y": 480, "w": 760, "h": 80,
                       "one_way": False, "angle": 0.0},
                      {"id": "platform-2", "x": 4500, "y": 480, "w": 300, "h": 80,
                       "one_way": False, "angle": 0.0}],
        "hazards": [], "decorations": [], "enemies": [], "collectibles": [], "puzzle_devices": [],
        "movable_objects": [], "movable_fields": [], "gravity_fields": [], "moving_platforms": [], "kelp_fields": [],
    })


def next_object_id(document: dict[str, Any], prefix: str) -> str:
    """Generate the first unused stable collection id for a document."""
    used = {
        str(item.get("id"))
        for key in ("platforms", "hazards", "enemies", "collectibles",
                    "puzzle_devices", "movable_objects", "movable_fields", "gravity_fields", "moving_platforms", "kelp_fields")
        for item in document.get(key, [])
    }
    collections = (
        document.get("surface_profile", {}).get("holes", []),
        document.get("objective", {}).get("shade", {}).get("plates", []),
        document.get("breath_profile", {}).get("pockets", []),
        document.get("pressure_profile", {}).get("domes", []),
        document.get("pressure_profile", {}).get("fields", []),
        document.get("pressure_profile", {}).get("emitters", []),
        document.get("pressure_profile", {}).get("relays", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("ordered_sequences", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("rotating_fans", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("deflectors", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("frost_zones", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("phased_currents", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("pressure_pulses", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("thermal_fields", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("root_weights", []),
        document.get("objective", {}).get("campaign_runtime", {}).get("anchors", []),
        document.get("light_network", {}).get("sources", []),
        document.get("light_network", {}).get("mirrors", []),
        document.get("light_network", {}).get("receivers", []),
        document.get("light_network", {}).get("prisms", []),
        document.get("light_network", {}).get("obstacles", []),
        document.get("objective", {}).get("school", {}).get("route", []),
        document.get("objective", {}).get("diver_plates", []),
        document.get("objective", {}).get("companion", {}).get("plates", []),
        document.get("predator_prey", {}).get("relationships", []),
        document.get("predator_prey", {}).get("roster", []),
        document.get("predator_prey", {}).get("refuges", []),
        document.get("predator_prey", {}).get("occluders", []),
        document.get("authored_puzzle", {}).get("devices", []),
        document.get("objective", {}).get("authored_puzzle", {}).get("devices", []),
    )
    for items in collections:
        if isinstance(items, list):
            used.update(
                str(item.get("id"))
                for item in items if isinstance(item, dict) and item.get("id")
            )
    index = 1
    while f"{prefix}-{index}" in used:
        index += 1
    return f"{prefix}-{index}"


@dataclass
class EditorModel:
    """Document and selection state, deliberately independent of a display."""

    document: dict[str, Any]
    selected: tuple[str, int] | None = None
    selected_items: set[tuple[str, int]] = field(default_factory=set)

    def select(self, target: tuple[str, int] | None, *, additive: bool = False) -> None:
        if not additive:
            self.selected_items.clear()
        if target is not None:
            if additive and target in self.selected_items:
                self.selected_items.remove(target)
            else:
                self.selected_items.add(target)
        self.selected = target if target in self.selected_items else (
            next(iter(self.selected_items), None)
        )

    def clear_selection(self) -> None:
        self.selected = None
        self.selected_items.clear()

    def unique_id(self, prefix: str) -> str:
        return next_object_id(self.document, prefix)
