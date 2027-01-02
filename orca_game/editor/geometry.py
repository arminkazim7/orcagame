"""Pure editor geometry helpers. Importing this module never opens a window.

Requirements: OG-EDITOR-REQ-003, OG-EDITOR-REQ-008.
"""
from __future__ import annotations

import math
from typing import Any

import pygame


def snap_value(value: float, grid: float, enabled: bool = True) -> float:
    if not enabled or grid <= 0:
        return value
    return round(value / grid) * grid


def world_position(
    pos: tuple[int, int], *, zoom: float, camera_x: float, camera_y: float,
    sidebar: int, topbar: int, grid: float, snap: bool = True,
    bypass_snap: bool = False,
) -> tuple[float, float]:
    x = (pos[0] - sidebar) / zoom + camera_x
    y = (pos[1] - topbar) / zoom + camera_y
    return snap_value(x, grid, snap and not bypass_snap), snap_value(y, grid, snap and not bypass_snap)


PROFILE_SINGLE_PATHS = {
    "acoustic_chamber": ("objective", "acoustic_memory", "bounds"),
    "acoustic_console": ("objective", "acoustic_memory", "console"),
    "companion_start": ("objective", "companion", "start"),
    "companion_task": ("objective", "companion", "task"),
    "school_start": ("objective", "school", "start"),
    "school_lure": ("objective", "school", "lure"),
    "school_plate": ("objective", "school", "plate"),
    "school_entity_current": ("objective", "school", "entity_current"),
    "duet_cache": ("objective", "duet", "cache_marker"),
}
PROFILE_ARRAY_PATHS = {
    "shade_plates": ("objective", "shade", "plates"),
    "breath_pockets": ("breath_profile", "pockets"),
    "pressure_domes": ("pressure_profile", "domes"),
    "pressure_fields": ("pressure_profile", "fields"),
    "pressure_emitters": ("pressure_profile", "emitters"),
    "pressure_relays": ("pressure_profile", "relays"),
    "water_volumes": ("pressure_profile", "water_volumes"),
    "campaign_sequences": ("objective", "campaign_runtime", "ordered_sequences"),
    "campaign_fans": ("objective", "campaign_runtime", "rotating_fans"),
    "campaign_deflectors": ("objective", "campaign_runtime", "deflectors"),
    "campaign_frost_zones": ("objective", "campaign_runtime", "frost_zones"),
    "campaign_phased_currents": ("objective", "campaign_runtime", "phased_currents"),
    "campaign_pressure_pulses": ("objective", "campaign_runtime", "pressure_pulses"),
    "campaign_thermal_fields": ("objective", "campaign_runtime", "thermal_fields"),
    "campaign_root_weights": ("objective", "campaign_runtime", "root_weights"),
    "campaign_anchors": ("objective", "campaign_runtime", "anchors"),
    "light_prisms": ("light_network", "prisms"),
    "light_obstacles": ("light_network", "obstacles"),
    "school_route": ("objective", "school", "route"),
    "diver_plates": ("objective", "diver_plates"),
    "companion_plates": ("objective", "companion", "plates"),
    "predator_prey_occluders": ("predator_prey", "occluders"),
}
PROFILE_ZONE_KEYS = {"breath_zone": "breath_profile", "pressure_zone": "pressure_profile"}


def profile_item(document: dict[str, Any], key: str, index: int) -> dict[str, Any] | None:
    """Resolve native profile canvas objects without copying their authored records."""
    if index != 0 and key in {*PROFILE_SINGLE_PATHS, *PROFILE_ZONE_KEYS}:
        return None
    if key in PROFILE_SINGLE_PATHS:
        value: Any = document
        for part in PROFILE_SINGLE_PATHS[key]:
            if not isinstance(value, dict):
                return None
            value = value.get(part)
        return value if isinstance(value, dict) else None
    if key in PROFILE_ARRAY_PATHS:
        parent_path = PROFILE_ARRAY_PATHS[key][:-1]
        section = PROFILE_ARRAY_PATHS[key][-1]
        value = document
        for part in parent_path:
            if not isinstance(value, dict):
                return None
            value = value.get(part)
        items = value.get(section, []) if isinstance(value, dict) else []
        if not isinstance(items, list) or not 0 <= index < len(items):
            return None
        item = items[index]
        return item if isinstance(item, dict) else None
    if key in PROFILE_ZONE_KEYS:
        profile = document.get(PROFILE_ZONE_KEYS[key])
        return profile if isinstance(profile, dict) and isinstance(profile.get("zone"), list) else None
    return None


def authored_puzzle_devices(document: dict[str, Any]) -> list[dict[str, Any]]:
    """Return read-only authored devices from top-level and objective snapshots."""
    records: list[dict[str, Any]] = []
    sections = [document.get("authored_puzzle", {})]
    objective = document.get("objective", {})
    if isinstance(objective, dict):
        sections.append(objective.get("authored_puzzle", {}))
    for section in sections:
        devices = section.get("devices", []) if isinstance(section, dict) else []
        if isinstance(devices, list):
            records.extend(item for item in devices if isinstance(item, dict))
    return records


def profile_collection(document: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """Return one profile collection for box-selection and keyboard cycling."""
    if key in PROFILE_ARRAY_PATHS:
        parent_path = PROFILE_ARRAY_PATHS[key][:-1]
        section = PROFILE_ARRAY_PATHS[key][-1]
        value: Any = document
        for part in parent_path:
            if not isinstance(value, dict):
                return []
            value = value.get(part)
        items = value.get(section, []) if isinstance(value, dict) else []
        return [item for item in items if isinstance(item, dict)] if isinstance(items, list) else []
    if key in {*PROFILE_SINGLE_PATHS, *PROFILE_ZONE_KEYS}:
        item = profile_item(document, key, 0)
        return [item] if item is not None else []
    return []


def object_bounds(document: dict[str, Any], key: str, index: int) -> pygame.Rect | None:
    if key == "school_route":
        item = profile_item(document, key, index)
        if item is None:
            return None
        radius = 12.0
        x, y = float(item.get("x", 0.0)), float(item.get("y", 0.0))
        return pygame.Rect(round(x - radius), round(y - radius),
                           round(radius * 2), round(radius * 2))
    if key in {"campaign_fans", "campaign_deflectors", "campaign_pressure_pulses"}:
        item = profile_item(document, key, index)
        if item is None:
            return None
        radius = max(8.0, float(item.get("radius", min(float(item.get("range", 42.0)), 72.0))))
        x, y = float(item.get("x", 0.0)), float(item.get("y", 0.0))
        return pygame.Rect(round(x - radius), round(y - radius),
                           max(1, round(radius * 2)), max(1, round(radius * 2)))
    if key in {"light_sources", "light_mirrors", "light_receivers", "light_prisms"}:
        network = document.get("light_network", {})
        section = {"light_sources": "sources", "light_mirrors": "mirrors",
                   "light_receivers": "receivers", "light_prisms": "prisms"}[key]
        items = network.get(section, []) if isinstance(network, dict) else []
        if not isinstance(items, list) or index < 0 or index >= len(items):
            return None
        item = items[index]
        radius = max(5.0, float(item.get("radius", 7.0 if key == "light_sources" else 22.0)))
        x, y = float(item.get("x", 0.0)), float(item.get("y", 0.0))
        extent = max(1, round(radius * 2))
        return pygame.Rect(round(x - radius), round(y - radius), extent, extent)
    if key == "boss_station":
        station = document.get("objective", {}).get("boss_station")
        if index != 0 or not isinstance(station, dict):
            return None
        radius = max(8.0, float(station.get("radius", 32.0)))
        x, y = float(station.get("x", 0.0)), float(station.get("y", 0.0))
        return pygame.Rect(round(x - radius), round(y - radius),
                           max(1, round(radius * 2)), max(1, round(radius * 2)))
    if key == "surface_openings":
        holes = document.get("surface_profile", {}).get("holes", [])
        if not isinstance(holes, list) or index < 0 or index >= len(holes):
            return None
        item = holes[index]
        return pygame.Rect(
            round(float(item["x"])), round(float(item["y"])),
            max(1, round(float(item["w"]))), max(1, round(float(item["h"]))),
        )
    if key in PROFILE_ZONE_KEYS:
        profile = document.get(PROFILE_ZONE_KEYS[key], {})
        zone = profile.get("zone") if isinstance(profile, dict) else None
        if not isinstance(zone, list) or len(zone) != 4:
            return None
        return pygame.Rect(round(float(zone[0])), round(float(zone[1])),
                           max(1, round(float(zone[2]))), max(1, round(float(zone[3]))))
    if key in PROFILE_SINGLE_PATHS or key in PROFILE_ARRAY_PATHS:
        item = profile_item(document, key, index)
        if item is None:
            return None
        if key in {"acoustic_console", "companion_start", "companion_task", "school_start", "school_lure", "school_plate", "school_route", "duet_cache", "pressure_emitters", "pressure_relays"}:
            radius = float(item.get("radius", 12.0)) if key == "acoustic_console" else 14.0
            x, y = float(item.get("x", 0.0)), float(item.get("y", 0.0))
            return pygame.Rect(round(x - radius), round(y - radius),
                               max(1, round(radius * 2)), max(1, round(radius * 2)))
        if all(name in item for name in ("x", "y", "w", "h")):
            return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                               max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
        return None
    if key == "authored_puzzle_devices":
        devices = authored_puzzle_devices(document)
        if index < 0 or index >= len(devices):
            return None
        item = devices[index]
    elif key in {"movable_fields", "ecosystem_fields", "gravity_fields"}:
        fields = document.get(key, [])
        if index < 0 or index >= len(fields):
            return None
        item = fields[index]
        radius = float(item.get("radius", 0))
        centre = item.get("center", (item.get("x", 0), item.get("y", 0)))
        cx, cy = centre
        return pygame.Rect(round(float(cx) - radius), round(float(cy) - radius),
                           max(1, round(radius * 2)), max(1, round(radius * 2)))
    elif key == "kelp_fields":
        items = document.get("kelp_fields", [])
        if index < 0 or index >= len(items):
            return None
        item = items[index]
        return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                           max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
    elif key == "moving_platforms":
        items = document.get("moving_platforms", [])
        if index < 0 or index >= len(items):
            return None
        item = items[index]
        width, height = float(item["w"]), float(item["h"])
        return pygame.Rect(round(float(item["x"]) - width / 2),
                           round(float(item["y"]) - height / 2),
                           max(1, round(width)), max(1, round(height)))
    elif key == "kelp_fields":
        fields = document.get("kelp_fields", [])
        if index < 0 or index >= len(fields):
            return None
        item = fields[index]
        return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                           max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
    elif key in {"predator_prey_roster", "predator_prey_refuges"}:
        profile = document.get("predator_prey", {})
        collection = "roster" if key == "predator_prey_roster" else "refuges"
        items = profile.get(collection, []) if isinstance(profile, dict) else []
        if index < 0 or index >= len(items):
            return None
        item = items[index]
        if key == "predator_prey_roster":
            return pygame.Rect(round(float(item["x"]) - 12), round(float(item["y"]) - 12), 24, 24)
        return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                           max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
    elif key == "echo_surfaces":
        surfaces = document.get("echo_surfaces", [])
        if index < 0 or index >= len(surfaces):
            return None
        item = surfaces[index]
        return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                           max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
    elif key == "movable_objects":
        objects = document.get("movable_objects", [])
        if index < 0 or index >= len(objects):
            return None
        item = objects[index]
        return pygame.Rect(
            round(float(item["x"]) - float(item.get("w", 32)) / 2),
            round(float(item["y"]) - float(item.get("h", 32)) / 2),
            max(1, round(float(item.get("w", 32)))),
            max(1, round(float(item.get("h", 32)))),
        )
    elif isinstance(document.get(key), list):
        items = document.get(key, [])
        if index < 0 or index >= len(items):
            return None
        item = items[index]
    elif key in ("start", "exit"):
        item = document.get(key)
        if not isinstance(item, dict):
            return None
    elif key == "boss" and document.get("boss"):
        return pygame.Rect(max(0, int(document.get("width", 0)) - 100), 400, 48, 48)
    else:
        return None
    width = item.get("w", 32 if key == "enemies" else 24)
    height = item.get("h", 24)
    if key == "decorations":
        width = height = 48 * item.get("scale", 1.0)
    return pygame.Rect(item["x"], item["y"], max(1, width), max(1, height))


def resize_handle_points(bounds: pygame.Rect, *, key: str, camera_x: float,
                         camera_y: float, zoom: float, sidebar: int, topbar: int) -> dict[str, tuple[float, float]]:
    left = sidebar + (bounds.left - camera_x) * zoom
    right = sidebar + (bounds.right - camera_x) * zoom
    top = topbar + (bounds.top - camera_y) * zoom
    bottom = topbar + (bounds.bottom - camera_y) * zoom
    points = {
        "nw": (left, top), "n": ((left + right) / 2, top), "ne": (right, top),
        "e": (right, (top + bottom) / 2), "se": (right, bottom),
        "s": ((left + right) / 2, bottom), "sw": (left, bottom),
        "w": (left, (top + bottom) / 2),
    }
    if key == "platforms":
        points["rotate"] = ((left + right) / 2, top - 20)
    return points


def handle_at(points: dict[str, tuple[float, float]], pos: tuple[int, int], tolerance: int = 7) -> str | None:
    return next((name for name, point in points.items()
                 if abs(pos[0] - point[0]) <= tolerance and abs(pos[1] - point[1]) <= tolerance), None)


def hit_test(document: dict[str, Any], point: tuple[float, float]) -> tuple[str, int] | None:
    x, y = point
    station = document.get("objective", {}).get("boss_station")
    if isinstance(station, dict):
        radius = max(8.0, float(station.get("radius", 32.0)))
        if math.hypot(x - float(station.get("x", 0.0)),
                      y - float(station.get("y", 0.0))) <= radius:
            return "boss_station", 0
    # Small profile anchors take precedence over their enclosing profile zones.
    for key in ("acoustic_console", "companion_start", "companion_task", "school_start", "school_lure", "school_plate", "school_route",
                "pressure_emitters", "pressure_relays", "campaign_fans", "campaign_deflectors",
                "campaign_pressure_pulses", "campaign_sequences", "campaign_frost_zones", "campaign_phased_currents", "campaign_thermal_fields", "campaign_root_weights", "campaign_anchors", "duet_cache", "diver_plates", "companion_plates", "school_entity_current", "shade_plates",
                "breath_pockets", "pressure_domes", "pressure_fields", "water_volumes", "light_obstacles",
                "acoustic_chamber"):
        items = profile_collection(document, key)
        for index in range(len(items) - 1, -1, -1):
            bounds = object_bounds(document, key, index)
            if bounds is not None and bounds.collidepoint(x, y):
                return key, index
    for key in ("breath_zone", "pressure_zone"):
        if profile_collection(document, key):
            bounds = object_bounds(document, key, 0)
            if bounds is not None and bounds.collidepoint(x, y):
                return key, 0
    network = document.get("light_network", {})
    if isinstance(network, dict):
        for key, section in (("light_prisms", "prisms"), ("light_receivers", "receivers"),
                             ("light_mirrors", "mirrors"), ("light_sources", "sources")):
            items = network.get(section, [])
            if not isinstance(items, list):
                continue
            for i in range(len(items) - 1, -1, -1):
                item = items[i]
                radius = max(5.0, float(item.get("radius", 7.0 if key == "light_sources" else 20.0)))
                if math.hypot(x - float(item.get("x", 0.0)),
                              y - float(item.get("y", 0.0))) <= radius:
                    return key, i
    for key in ("movable_fields", "gravity_fields"):
        items = document.get(key, [])
        for i in range(len(items) - 1, -1, -1):
            item = items[i]
            centre = item.get("center", (item.get("x", 0), item.get("y", 0)))
            if math.hypot(x - float(centre[0]), y - float(centre[1])) <= 14:
                return key, i
    profile = document.get("predator_prey", {})
    if isinstance(profile, dict):
        for i in range(len(profile.get("roster", [])) - 1, -1, -1):
            actor = profile["roster"][i]
            if math.hypot(x - float(actor["x"]), y - float(actor["y"])) <= 14:
                return "predator_prey_roster", i
        for i in range(len(profile.get("occluders", [])) - 1, -1, -1):
            occluder = profile["occluders"][i]
            if (float(occluder["x"]) <= x <= float(occluder["x"]) + float(occluder["w"])
                    and float(occluder["y"]) <= y <= float(occluder["y"]) + float(occluder["h"])):
                return "predator_prey_occluders", i
        for i in range(len(profile.get("refuges", [])) - 1, -1, -1):
            refuge = profile["refuges"][i]
            if (float(refuge["x"]) <= x <= float(refuge["x"]) + float(refuge["w"])
                    and float(refuge["y"]) <= y <= float(refuge["y"]) + float(refuge["h"])):
                return "predator_prey_refuges", i
    holes = document.get("surface_profile", {}).get("holes", [])
    if isinstance(holes, list):
        for i in range(len(holes) - 1, -1, -1):
            item = holes[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return "surface_openings", i
    authored_devices = authored_puzzle_devices(document)
    for i in range(len(authored_devices) - 1, -1, -1):
        bounds = object_bounds(document, "authored_puzzle_devices", i)
        if bounds is not None and bounds.collidepoint(x, y):
            return "authored_puzzle_devices", i
    for key in ("current_zones", "echo_surfaces", "kelp_fields"):
        items = document.get(key, [])
        for i in range(len(items) - 1, -1, -1):
            item = items[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return key, i
    for i in range(len(document.get("kelp_fields", [])) - 1, -1, -1):
        item = document["kelp_fields"][i]
        if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
            return "kelp_fields", i
    items = document.get("moving_platforms", [])
    for i in range(len(items) - 1, -1, -1):
        item = items[i]
        if (abs(x - float(item.get("x", 0))) <= float(item.get("w", 32)) / 2
                and abs(y - float(item.get("y", 0))) <= float(item.get("h", 32)) / 2):
            return "moving_platforms", i
    items = document.get("ecosystem_fields", [])
    for i in range(len(items) - 1, -1, -1):
        centre = items[i].get("center", (0, 0))
        if math.hypot(x - float(centre[0]), y - float(centre[1])) <= 14:
            return "ecosystem_fields", i
    items = document.get("movable_objects", [])
    for i in range(len(items) - 1, -1, -1):
        item = items[i]
        if (abs(x - float(item.get("x", 0))) <= max(16, float(item.get("w", 32)) / 2)
                and abs(y - float(item.get("y", 0))) <= max(16, float(item.get("h", 32)) / 2)):
            return "movable_objects", i
    devices = document.get("authored_puzzle", {}).get("devices", [])
    for i in range(len(devices) - 1, -1, -1):
        device = devices[i]
        if abs(x - float(device.get("x", 0))) <= 14 and abs(y - float(device.get("y", 0))) <= 14:
            return "authored_puzzle_devices", i
    for key in ("puzzle_devices", "collectibles", "enemies", "hazards", "platforms"):
        items = document.get(key, [])
        for i in range(len(items) - 1, -1, -1):
            obj = items[i]
            ox, oy = obj["x"], obj["y"]
            width, height = obj.get("w", 38), obj.get("h", 28)
            if ox <= x <= ox + width and oy <= y <= oy + height:
                return key, i
    start = document.get("start", {})
    if abs(x - start.get("x", 0)) < 24 and abs(y - start.get("y", 0)) < 24:
        return "start", 0
    exit_box = document.get("exit", {})
    if (exit_box.get("x", 0) <= x <= exit_box.get("x", 0) + exit_box.get("w", 0)
            and exit_box.get("y", 0) <= y <= exit_box.get("y", 0) + exit_box.get("h", 0)):
        return "exit", 0
    width = document.get("width", 0)
    if document.get("boss") and max(0, width - 100) <= x <= width - 52 and 400 <= y <= 448:
        return "boss", 0
    items = document.get("decorations", [])
    for i in range(len(items) - 1, -1, -1):
        item = items[i]
        extent = 24 * item.get("scale", 1)
        if abs(x - item["x"]) < extent and abs(y - item["y"]) < extent:
            return "decorations", i
    return None
