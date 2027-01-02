"""Versioned JSON custom-level format, conversion, validation, and atomic IO.

This module deliberately has no pygame imports so files can be checked in tools and
unit tests without opening a display.


Requirements: OG-CUSTOM-001, OG-CUSTOM-002, OG-CUSTOM-003, OG-CUSTOM-004, OG-CUSTOM-005, OG-CUSTOM-006, OG-CUSTOM-007.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
from functools import lru_cache
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path
from typing import Any, Mapping

from .models import Platform
from .config import MOVE_SPEED
from .bosses import BOSS_DEFINITIONS
from .world import CampaignLevel, Collectible, Decoration, EnemySpawnPoint, Hazard, create_campaign_level
from .surface import SurfaceProfile

FORMAT = "orca-level"
VERSION = 1
MAX_LEVEL_FILE_BYTES = 16 * 1024 * 1024
MIN_WIDTH, MAX_WIDTH = 1600, 20_000
MIN_HEIGHT, MAX_HEIGHT = 540, 2_000
ENEMY_TYPES = frozenset({
    "walker", "flyer", "shooter", "razorfin", "electricRay", "undertowEel",
    "bubbleMine", "frostWisp", "angelfish", "clownfish", "piranha",
    "swordfish", "lionfish", "lanternfish", "barracuda",
})
BOSS_IDS = frozenset({
    "coral-warden", "ruin-colossus", "abyss-emperor", "kelp-guardian",
    "ice-leviathan", "hadal-sovereign", "frost-jotunn",
})
POWER_UPS = frozenset({"sea-berry", "golden-krill", "bubble-shell", "double-shot"})
COLLECTIBLE_KINDS = frozenset({"powerup", "life", "checkpoint", "badge", "pearl"})
HAZARD_KINDS = frozenset({"spikes", "vent"})
OBJECTIVE_TYPES = frozenset({
    "reach_exit", "collect_all_badges", "collect_n", "defeat_boss",
    "defeat_all_enemies", "complete_devices", "sequence_devices", "complete_sequence",
})
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
# Pygame levels use swimming rather than a ballistic jump arc. Warn about
# same-height platform gaps that require more than ~1.68 s at baseline speed.
RECOMMENDED_PLATFORM_TRAVEL_SECONDS = 1.68
# Checkpoint markers should sit just above a walkable/swimmable support surface.
MAX_CHECKPOINT_SUPPORT_DISTANCE = 80.0


@lru_cache(maxsize=1)
def _known_decoration_kinds() -> frozenset[str]:
    """Return decoration kinds used by supported campaign content."""
    kinds: set[str] = set()
    for number in range(1, 22):
        try:
            kinds.update(item.kind for item in create_campaign_level(number).decorations)
        except (NotImplementedError, ValueError):
            continue
    return frozenset(kinds)


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    severity: str
    message: str
    object_id: str | None = None

    def __str__(self) -> str:
        return f'{"Error" if self.severity == "error" else "Warning"}: {self.message}'


class LevelFileError(ValueError):
    """Readable custom-level file error, suitable for showing in the editor."""


_OPTIONAL_LIST_KEYS = (
    "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
    "current_zones", "echo_surfaces", "gravity_fields", "moving_platforms",
    "kelp_fields", "hazards", "decorations", "enemies", "collectibles",
)


def normalize_document(document: Mapping[str, Any]) -> dict[str, Any]:
    """Copy a level document and supply absent optional collections.

    Existing values and unknown extension keys are preserved verbatim; malformed
    present values are deliberately left for validation to report.
    """
    if not isinstance(document, Mapping):
        raise LevelFileError("Level document must be an object")
    normalized = dict(document)
    for key in _OPTIONAL_LIST_KEYS:
        normalized.setdefault(key, [])
    objective = normalized.get("objective")
    if isinstance(objective, dict):
        objective = dict(objective)
        school = objective.get("school")
        if isinstance(school, dict):
            school = dict(school)
            start = school.get("start")
            if isinstance(start, (list, tuple)) and len(start) == 2:
                # The editor uses a point object for canvas selection/dragging;
                # the custom runtime accepts both this and legacy [x, y] pairs.
                school["start"] = {"x": start[0], "y": start[1]}
            route = school.get("route", [])
            if isinstance(route, list):
                route = [dict(item) if isinstance(item, Mapping) else item for item in route]
                for index, item in enumerate(route):
                    if isinstance(item, dict):
                        item.setdefault("id", f"school-waypoint-{index + 1}")
                school["route"] = route
            objective["school"] = school
        plates = objective.get("diver_plates", [])
        if isinstance(plates, list):
            plates = [dict(item) if isinstance(item, Mapping) else item for item in plates]
            for index, plate in enumerate(plates):
                if isinstance(plate, dict):
                    plate.setdefault("id", f"diver-plate-{index + 1}")
                    plate.setdefault("required_dwell_seconds", 0.0)
                    if "role" not in plate and type(plate.get("actor_index")) is int:
                        plate["role"] = "Dawn" if plate["actor_index"] == 0 else "Dusk"
            objective["diver_plates"] = plates
        normalized["objective"] = objective
    return normalized


def _number(
    value: Any, label: str, *, minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise LevelFileError(f"{label} must be a number")
    try:
        result = float(value)
    except OverflowError as exc:
        raise LevelFileError(f"{label} must be finite") from exc
    if not math.isfinite(result):
        raise LevelFileError(f"{label} must be finite")
    if minimum is not None and result < minimum:
        raise LevelFileError(f"{label} must be at least {minimum:g}")
    if maximum is not None and result > maximum:
        raise LevelFileError(f"{label} must not exceed {maximum:g}")
    return result


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise LevelFileError(f"{label} must be an object")
    return value


def _sequence(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise LevelFileError(f"{label} must be an array")
    return value


def _hex(value: Any, label: str) -> str:
    if not isinstance(value, str) or not HEX.fullmatch(value):
        raise LevelFileError(f"{label} must be a six-digit hex colour")
    return value.lower()


def _required_text(data: Mapping[str, Any], key: str, label: str | None = None) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise LevelFileError(f"{label or key} must be a non-empty string")
    return value.strip()



_CAMPAIGN_LEVEL_MODULES = (
    "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
    "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "twenty_one",
)

# Source-behaviour coverage is deliberately explicit and reviewed alongside
# the campaign importer. Each row maps the authored mechanic family to the
# typed v1 document sections that now carry it.
CAMPAIGN_MECHANIC_COVERAGE: dict[int, tuple[str, ...]] = {
    1: ("puzzle devices/completion -> puzzle_devices + objective.required_states",
        "legacy guardian station -> objective.boss_station"),
    2: ("school route -> objective.school",
        "ecosystem/current forces -> ecosystem_fields + current_zones",
        "magnetic objects -> movable_objects + movable_fields"),
    3: ("guardian weakness station -> objective.boss_station",
        "puzzle interactions -> puzzle_devices + objective.required_states"),
    4: ("optical network -> light_network",
        "magnetic objects -> movable_objects + movable_fields"),
    5: ("magnetic objects and gates -> movable_objects + movable_fields + puzzle_devices",
        "current flow -> current_zones"),
    6: ("ecosystem/current forces -> ecosystem_fields + current_zones",
        "magnetic objects -> movable_objects + movable_fields",
        "guardian weakness station -> objective.boss_station"),
    7: ("echo surfaces/sonar -> echo_surfaces",
        "acoustic recording and replay -> objective.acoustic_memory"),
    8: ("echo surfaces/sonar -> echo_surfaces",
        "current flow -> current_zones"),
    9: ("echo surfaces/sonar -> echo_surfaces",
        "guardian weakness station -> objective.boss_station"),
    10: ("kelp growth and gates -> kelp_fields",
         "companion tasks -> objective.companion"),
    11: ("school route -> objective.school",
         "companion tasks -> objective.companion",
         "campaign sequence/fan controls -> objective.campaign_runtime",
         "current flow -> current_zones"),
    12: ("deflector/root-pillar sequence and optical effects -> objective.campaign_runtime + light_network",
         "companion tasks -> objective.companion",
         "guardian weakness station -> objective.boss_station",
         "current flow -> current_zones"),
    13: ("optical network -> light_network",
         "surface openings -> surface_profile",
         "underwater air zones -> breath_profile"),
    14: ("moving ice floes -> moving_platforms",
         "current flow -> current_zones",
         "surface openings -> surface_profile"),
    15: ("aurora sequence/prism/frost -> objective.campaign_runtime + light_network",
         "surface openings -> surface_profile",
         "guardian weakness station -> objective.boss_station"),
    16: ("device-gated pressure fields -> pressure_profile + puzzle_devices"),
    17: ("phased currents/pressure pulses/thermal fields -> objective.campaign_runtime"),
    18: ("pressure emitters/relays/water volumes -> pressure_profile",
         "guardian weakness station -> objective.boss_station"),
    19: ("Shade recording/plates -> objective.shade",
         "echo surfaces/sonar -> echo_surfaces",
         "optical network -> light_network",
         "player gravity/current -> gravity_fields + current_zones"),
    20: ("root weights and gates -> objective.campaign_runtime",
         "root objects/magnetic wells -> movable_objects + movable_fields + gravity_fields"),
    21: ("Dawn/Dusk duet -> objective.duet",
         "root anchor/cradle and gravity -> objective.campaign_runtime + movable_objects + movable_fields + gravity_fields",
         "guardian weakness station -> objective.boss_station"),
}

# These authored behaviours are not yet represented by a campaign-imported
# typed section. The validator reports them instead of implying full parity.
CAMPAIGN_MECHANIC_SNAPSHOT_ONLY: dict[int, tuple[str, ...]] = {}


def _campaign_provenance(level_number: int) -> dict[str, Any]:
    """Record a compact fingerprint without copying Python source into a level."""
    if not 1 <= level_number <= len(_CAMPAIGN_LEVEL_MODULES):
        return {}
    level_module = (
        "puzzle.py" if level_number <= 4
        else f"level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}.py"
    )
    source_path = Path(__file__).resolve().parent / level_module
    if not source_path.is_file():
        raise LevelFileError(
            f"Cannot record campaign provenance: source module {level_module!r} is missing"
        )
    return {
        "schema_version": 1,
        "campaign_level": level_number,
        "level_module_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
    }


def _requirement_records(raw: Any) -> list[dict[str, Any]]:
    """Convert authored (device_id, state) pairs to the document's {"id", "state"} objects."""
    records: list[dict[str, Any]] = []
    for item in raw or ():
        if isinstance(item, Mapping):
            record = _json_snapshot_value(dict(item))
            if isinstance(record, dict) and isinstance(record.get("id"), str):
                records.append(record)
        elif isinstance(item, (tuple, list)) and len(item) == 2 and isinstance(item[0], str):
            records.append({"id": item[0], "state": _json_snapshot_value(item[1])})
    return records


def _json_snapshot_value(value: Any, depth: int = 0) -> Any:
    """Return a bounded JSON-safe copy of authored puzzle configuration values."""
    if depth > 12:
        return None
    if value is None or type(value) in (str, bool, int):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if is_dataclass(value) and not isinstance(value, type):
        return {
            item.name: _json_snapshot_value(getattr(value, item.name), depth + 1)
            for item in fields(value)
        }
    if isinstance(value, (set, frozenset)):
        return [_json_snapshot_value(item, depth + 1) for item in sorted(value)]
    if isinstance(value, (tuple, list)):
        return [_json_snapshot_value(item, depth + 1) for item in value]
    if isinstance(value, Mapping):
        return {
            str(key): _json_snapshot_value(item, depth + 1)
            for key, item in value.items()
        }
    return None


def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
    """Instantiate the authored puzzle adapter and capture its declarative inventory.

    This is data extraction only: the resulting JSON never contains executable
    code and the custom runtime does not run the campaign puzzle class.
    """
    if not 1 <= level_number <= 21:
        return {}
    from importlib import import_module

    module_name = (
        ".puzzle" if level_number <= 4
        else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
    )
    class_names = {
        1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
        4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
        7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
        10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
        13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
        15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
        17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
        19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
        21: "LevelTwentyOnePuzzle",
    }
    class_name = class_names[level_number]
    module = import_module(module_name, package=__package__)
    puzzle_type = getattr(module, class_name)
    puzzle = puzzle_type()
    states = getattr(puzzle, "states", {})
    if not isinstance(states, Mapping):
        states = {}
    authored_sonar_range = getattr(puzzle, "sonar_range", None)
    if level_number == 20:
        # Level Twenty's sonar reveal checks use a 900px campaign radius.
        authored_sonar_range = 900.0

    devices = []
    for device in getattr(puzzle, "devices", ()):
        device_id = getattr(device, "id", None)
        if not isinstance(device_id, str):
            continue
        record = {
            "id": device_id,
            "label": str(getattr(device, "label", device_id)),
            "x": float(getattr(device, "x", 0.0)),
            "y": float(getattr(device, "y", 0.0)),
            "initial_state": _json_snapshot_value(states.get(device_id, False)),
            "hidden": bool(getattr(device, "hidden", False)),
            "shootable": bool(getattr(device, "shootable", False)),
            "external": bool(getattr(device, "external", False)),
            "requires": _requirement_records(getattr(device, "requires", ())),
        }
        devices.append(record)

    required_states = []
    candidates = [getattr(puzzle, "required", None)]
    candidates.extend(
        value for name, value in vars(module).items()
        if name.endswith("_REQUIRED") or name.startswith("REQUIRED_")
    )
    for candidate in candidates:
        if not isinstance(candidate, (tuple, list)) or not candidate:
            continue
        normalized = []
        valid = True
        for item in candidate:
            if isinstance(item, str):
                key, expected = item, True
            elif isinstance(item, (tuple, list)) and len(item) == 2:
                key, expected = item
            else:
                valid = False
                break
            if key not in states or type(expected) not in (bool, int):
                valid = False
                break
            normalized.append({"id": key, "state": expected})
        if valid and len(normalized) > len(required_states):
            required_states = normalized

    settings = {}
    for name, value in vars(puzzle_type).items():
        if name.startswith("_") or callable(value) or isinstance(value, (classmethod, staticmethod, property)):
            continue
        snapshot = _json_snapshot_value(value)
        if snapshot is not None:
            settings[name] = snapshot
    module_constants = {}
    for name, value in vars(module).items():
        if not name.isupper():
            continue
        snapshot = _json_snapshot_value(value)
        if snapshot is not None:
            module_constants[name] = snapshot

    # Convert authored survival/pressure constants into declarative profiles.
    authored_breath_profile = None
    authored_pressure_profile = None
    if level_number == 13:
        authored_breath_profile = {
            "zone": [0.0, 0.0, 4800.0, 540.0],
            "pockets": [
                {"id": f"ice-air-pocket-{index + 1}", "x": float(rect[0]),
                 "y": float(rect[1]), "w": float(rect[2]), "h": float(rect[3])}
                for index, rect in enumerate(module_constants.get("BREATH_HOLES", []))
            ],
            "max_air": float(getattr(puzzle_type, "max_air", 100.0)),
            "drain_per_second": float(getattr(puzzle_type, "air_drain_per_second", 4.0)),
            "refill_per_second": float(getattr(puzzle_type, "air_refill_per_second", 40.0)),
            "warning_at": float(getattr(puzzle_type, "air_warning_at", 30.0)),
            "grace_seconds": float(getattr(puzzle_type, "air_grace_seconds", 5.0)),
            "damage_interval_seconds": float(getattr(puzzle_type, "air_damage_interval_seconds", 2.5)),
        }
    if level_number == 16:
        authored_pressure_profile = {
            "fields": [{
                "id": str(field["id"]), "x": float(field["x"]), "y": float(field["y"]),
                "w": float(field["width"]), "h": float(field["height"]),
                "vx": float(field["vx"]), "vy": float(field["vy"]),
                "strength": float(field.get("strength", 1.0)),
                "device_id": field.get("device_id"),
                "device_value": field.get("device_value", True),
            } for field in module_constants.get("LEVEL_SIXTEEN_PRESSURE_FIELDS", [])],
        }
    if level_number == 18:
        authored_pressure_profile = {
            "zone": [float(value) for value in module_constants["PRESSURE_ZONE_BOUNDS"]],
            "domes": [{
                "id": str(dome["id"]), "x": float(dome["x"]), "y": float(dome["y"]),
                "w": float(dome["width"]), "h": float(dome["height"]),
                "device_id": dome.get("device_id"),
                "device_value": dome.get("device_value", True),
            } for dome in module_constants.get("PRESSURE_DOMES", [])],
            "fields": [{
                "id": str(field["id"]), "x": float(field["x"]), "y": float(field["y"]),
                "w": float(field["width"]), "h": float(field["height"]),
                "vx": float(field["vx"]), "vy": float(field["vy"]),
                "strength": float(field.get("strength", 1.0)),
                "device_id": field.get("device_id"),
                "device_value": field.get("device_value", True),
            } for field in module_constants.get("LEVEL_EIGHTEEN_PRESSURE_FIELDS", [])],
            "max_exposure": float(module_constants["PRESSURE_MAX_EXPOSURE"]),
            "exposure_per_second": float(module_constants["PRESSURE_EXPOSURE_PER_SECOND"]),
            "recovery_per_second": float(module_constants["PRESSURE_RECOVERY_PER_SECOND"]),
            "warning_at": float(module_constants["PRESSURE_WARNING_AT"]),
            "grace_seconds": float(module_constants["PRESSURE_GRACE_SECONDS"]),
            "damage_interval_seconds": float(module_constants["PRESSURE_DAMAGE_INTERVAL_SECONDS"]),
            "emitters": [{
                **dict(module_constants["PRESSURE_EMITTER"]),
                "device_id": "pressure-coil",
                "direction": list(module_constants["PRESSURE_EMITTER"]["direction"]),
            }],
            "relays": [{
                **dict(module_constants["PRESSURE_RELAY"]),
                "emitter_id": "engine-pressure-coil",
                "direction": list(module_constants["PRESSURE_RELAY"]["direction"]),
            }],
            "water_volumes": [{
                "id": "engine-intake-water",
                "x": float(puzzle_type.water_volume[0]),
                "y": float(puzzle_type.water_volume[1]),
                "w": float(puzzle_type.water_volume[2]),
                "h": float(puzzle_type.water_volume[3]),
                "surface_y": float(puzzle_type.water_surface_y),
                "target_y": float(puzzle_type.water_target_y),
                "closed_target_y": float(puzzle_type.water_surface_y),
                "device_id": "pressure-coil",
                "transition_speed": float(puzzle_type.water_transition_speed),
                "buoyancy": float(puzzle_type.water_buoyancy),
                "drag": float(puzzle_type.water_drag),
            }],
        }

    # Adapt legacy radial magnetic fields here; Level Six ecosystem fields
    # and Level Four optical networks are adapted separately below.
    from .movable_objects import MagneticFieldSpec
    movable_set = getattr(puzzle, "objects", None)
    object_specs = getattr(movable_set, "specs", {})
    authored_fields = []
    authored_objects = []
    authored_root_objects: dict[str, dict[str, Any]] = {}
    required_device_ids: set[str] = set()
    activation_requirements = {
        # The archive relic field is gated by the west-current sluice in its
        # campaign update loop, in addition to its polarity controller.
        5: {"archive-relic-field": [{"id": "west-current-gate", "state": True}]},
    }.get(level_number, {})
    for field in getattr(movable_set, "fields", ()):
        if not isinstance(field, MagneticFieldSpec):
            continue
        requirements = activation_requirements.get(field.id, [])
        required_device_ids.add(field.controller_id)
        required_device_ids.update(
            str(entry["id"]) for entry in requirements if isinstance(entry, Mapping) and "id" in entry
        )
        authored_fields.append({
            "id": field.id,
            "controller_id": field.controller_id,
            "x": float(field.x),
            "y": float(field.y),
            "radius": float(field.radius),
            "strength": float(field.strength),
            "object_ids": list(field.object_ids),
            "stop_radius": float(field.stop_radius),
            "requires": _json_snapshot_value(requirements) or [],
        })
        for object_id in field.object_ids:
            spec = object_specs.get(object_id) if isinstance(object_specs, Mapping) else None
            if spec is None or any(item["id"] == object_id for item in authored_objects):
                continue
            start_x, start_y = spec.start
            authored_objects.append({
                "id": str(spec.id),
                "x": float(start_x),
                "y": float(start_y),
                "w": float(spec.w),
                "h": float(spec.h),
                "bounds": [float(value) for value in spec.bounds],
                "stops": [[float(x), float(y)] for x, y in spec.stops],
                "snap_radius": float(spec.snap_radius),
                "field_response_tags": sorted(str(tag) for tag in spec.field_response_tags),
            })
    # Levels 20–21 use the shared collision-aware magnetic-object runtime.
    # The source puzzle's move devices are data records here; the actual objects
    # and their one-to-one cradle links are exported into the same schema used by
    # custom-authored movable objects.
    if level_number in {20, 21}:
        if level_number == 20:
            from .level_twenty import WEST_WEIGHT_STOPS, EAST_WEIGHT_STOPS
            root_specs = (
                {
                    "position_key": "west", "id": "west-root-weight",
                    "plate_id": "west-root-plate",
                    "start": WEST_WEIGHT_STOPS[0], "stops": WEST_WEIGHT_STOPS,
                    "bounds": (790.0, 1200.0, 300.0, 420.0),
                    "size": (52.0, 42.0),
                    "plate_bounds": (1148.0, 320.0, 104.0, 50.0),
                    "requires": (),
                    "field": {
                        "id": "yggdrasil-west-root-well",
                        "controller_id": "yggdrasil-gravity-anchor",
                        "x": 1200.0, "y": 345.0, "radius": 520.0,
                        "strength": 220.0, "stop_radius": 28.0,
                        "requires": [{"id": "root-current-valve", "state": True}],
                    },
                },
                {
                    "position_key": "east", "id": "east-root-weight",
                    "plate_id": "east-root-plate",
                    "start": EAST_WEIGHT_STOPS[0], "stops": EAST_WEIGHT_STOPS,
                    "bounds": (3240.0, 3600.0, 300.0, 420.0),
                    "size": (52.0, 42.0),
                    "plate_bounds": (3548.0, 320.0, 104.0, 50.0),
                    "requires": [{"id": "hidden-root-rune-b", "state": True}],
                    "field": {
                        "id": "yggdrasil-east-root-well",
                        "controller_id": "yggdrasil-repel-anchor",
                        "x": 3150.0, "y": 345.0, "radius": 520.0,
                        "strength": 220.0, "stop_radius": 28.0,
                        "requires": [{"id": "hidden-root-rune-b", "state": True}],
                    },
                },
            )
        else:
            from .level_twenty_one import ROOT_ANCHOR_START, ROOT_ANCHOR_TARGET_X, ROOT_GRAVITY_FIELD
            gx, gy, radius, strength = ROOT_GRAVITY_FIELD
            root_specs = ({
                "position_key": "anchor", "id": "root-anchor",
                "plate_id": "root-cradle",
                "start": ROOT_ANCHOR_START,
                "stops": (ROOT_ANCHOR_START, (ROOT_ANCHOR_TARGET_X, ROOT_ANCHOR_START[1])),
                "bounds": (2940.0, ROOT_ANCHOR_TARGET_X, 295.0, 425.0),
                "size": (56.0, 46.0),
                "plate_bounds": (3346.0, 319.0, 108.0, 52.0),
                "requires": [{"id": "root-valve", "state": True}],
                "field": {
                    "id": "ragnarok-root-well",
                    "controller_id": "ragnarok-gravity-anchor",
                    "x": float(gx), "y": float(gy), "radius": float(radius),
                    "strength": float(strength), "stop_radius": 28.0,
                    "requires": [{"id": "root-valve", "state": True}],
                },
            },)
        for root in root_specs:
            object_id = str(root["id"])
            plate_id = str(root["plate_id"])
            start_x, start_y = root["start"]
            stops = [[float(x), float(y)] for x, y in root["stops"]]
            width, height = root["size"]
            bounds = [float(value) for value in root["bounds"]]
            authored_objects.append({
                "id": object_id, "x": float(start_x), "y": float(start_y),
                "w": float(width), "h": float(height), "bounds": bounds,
                "stops": stops, "snap_radius": 34.0,
                "field_response_tags": [],
                "requires": _json_snapshot_value(root["requires"]) or [],
            })
            field = root["field"]
            authored_fields.append({
                "id": str(field["id"]),
                "controller_id": str(field["controller_id"]),
                "x": float(field["x"]), "y": float(field["y"]),
                "radius": float(field["radius"]), "strength": float(field["strength"]),
                "object_ids": [object_id],
                "stop_radius": float(field["stop_radius"]),
                "requires": _json_snapshot_value(field["requires"]) or [],
            })
            required_device_ids.update({
                object_id, plate_id, str(field["controller_id"]),
            })
            required_device_ids.update(
                str(item["id"]) for item in root["requires"]
            )
            required_device_ids.update(
                str(item["id"]) for item in field["requires"]
            )
            authored_root_objects[str(root["position_key"])] = {
                "id": object_id, "plate_id": plate_id,
                "start": [float(start_x), float(start_y)],
                "stops": stops, "target_stop": 1, "snap_radius": 34.0,
                "bounds": bounds, "object_size": [float(width), float(height)],
                "plate_bounds": [float(value) for value in root["plate_bounds"]],
            }
            # Weights and cradles are mechanically driven. Direct interaction
            # would bypass the magnet, physical bounds and one-to-one plate link.
            for device in devices:
                if device["id"] in {object_id, plate_id}:
                    device["interaction_enabled"] = False

    authored_ecosystem_fields = []
    authored_kelp_fields = []
    if level_number == 2:
        from .ecosystem_fields import FieldSpec
        from .movable_objects import ObjectSpec
        from .puzzle import LEVEL_TWO_ECOSYSTEM_FIELDS, PEARL_SHELL_SPEC
        for field in LEVEL_TWO_ECOSYSTEM_FIELDS:
            record = dict(field)
            if field.get("source_id"):
                required_device_ids.add(str(field["source_id"]))
            authored_ecosystem_fields.append(record)
        spec = PEARL_SHELL_SPEC
        start_x, start_y = spec.start
        authored_objects.append({
            "id": str(spec.id), "x": float(start_x), "y": float(start_y),
            "w": float(spec.w), "h": float(spec.h),
            "bounds": [float(value) for value in spec.bounds],
            "stops": [[float(x), float(y)] for x, y in spec.stops],
            "snap_radius": float(spec.snap_radius),
            "field_response_tags": sorted(str(tag) for tag in spec.field_response_tags),
        })
    elif level_number == 6:
        from .ecosystem_fields import FieldSpec
        from .movable_objects import ObjectSpec
        for field in getattr(module, "CORE_FIELDS", ()):
            if isinstance(field, FieldSpec):
                record = _json_snapshot_value(field)
                if field.source_id and field.type in {"attract", "repel"}:
                    record["source_value"] = 1 if field.type == "attract" else 2
                authored_ecosystem_fields.append(record)
                if field.source_id:
                    required_device_ids.add(field.source_id)
        core_objects = getattr(puzzle, "core_objects", None)
        core_specs = getattr(core_objects, "specs", {})
        if isinstance(core_specs, Mapping):
            for spec in core_specs.values():
                if not isinstance(spec, ObjectSpec) or any(item["id"] == spec.id for item in authored_objects):
                    continue
                start_x, start_y = spec.start
                authored_objects.append({
                    "id": str(spec.id), "x": float(start_x), "y": float(start_y),
                    "w": float(spec.w), "h": float(spec.h),
                    "bounds": [float(value) for value in spec.bounds],
                    "stops": [[float(x), float(y)] for x, y in spec.stops],
                    "snap_radius": float(spec.snap_radius),
                    "field_response_tags": sorted(str(tag) for tag in spec.field_response_tags),
                })
    authored_current_zones = []

    def add_current(
        zone_id: str, x: float, y: float, width: float, height: float,
        flow_x: float, flow_y: float, device_id: str, expected: bool | int = True,
        *, mode: str = "center", surf_multiplier: float = 1.0,
        exclusions: tuple[tuple[float, float, float, float], ...] = (),
    ) -> None:
        authored_current_zones.append({
            "id": zone_id, "x": float(x), "y": float(y),
            "w": float(width), "h": float(height),
            "flow_x": float(flow_x), "flow_y": float(flow_y),
            "mode": mode, "surf_multiplier": float(surf_multiplier),
            "requires": [{"id": str(device_id), "state": expected}],
            "exclusions": [list(map(float, rect)) for rect in exclusions],
        })
        required_device_ids.add(str(device_id))

    # Convert campaign current rectangles into the same bounded, state-gated
    # representation used by the custom runtime. Each level keeps its authored
    # centre-vs-overlap test and surf-speed multiplier.
    if level_number == 1:
        from .puzzle import LEVEL_ONE_CURRENTS
        for index, field in enumerate(LEVEL_ONE_CURRENTS):
            add_current(
                f"coral-current-{index + 1}", field.x, field.y, field.width, field.height,
                field.vx, field.vy, field.when, True, surf_multiplier=field.surf_multiplier,
            )
    elif level_number == 2:
        from .puzzle import LEVEL_TWO_CURRENT
        field = LEVEL_TWO_CURRENT
        add_current(
            "garden-shell-current", field.x, field.y, field.width, field.height,
            field.vx, field.vy, field.when, True, surf_multiplier=field.surf_multiplier,
        )
    elif level_number == 3:
        add_current(
            "heart-of-reef-restored-current", 2420.0, 300.0, 800.0, 170.0,
            105.0, -12.0, "glow-heart", True, surf_multiplier=1.3,
        )
    elif level_number == 5:
        # The Archive's four player-current lanes are gated by the reservoir
        # and east/west sluices. Export them as editable, state-gated zones so
        # custom play matches LevelFivePuzzle.update_currents.
        add_current(
            "archive-reservoir-current", 1050.0, 285.0, 760.0, 170.0,
            115.0, 0.0, "reservoir-gate",
        )
        add_current(
            "archive-west-sluice-current", 1950.0, 285.0, 760.0, 170.0,
            -130.0, 0.0, "west-current-gate",
        )
        add_current(
            "archive-east-waterwheel-current", 2850.0, 285.0, 720.0, 170.0,
            145.0, 0.0, "east-waterwheel-gate",
        )
        add_current(
            "archive-east-exit-current", 4000.0, 280.0, 280.0, 175.0,
            130.0, 0.0, "east-waterwheel-gate",
        )
    elif level_number == 6:
        authored_current_zones = [
            {
                "id": "colossus-upper-current", "x": 5600.0, "y": 280.0,
                "w": 400.0, "h": 175.0, "flow_x": 90.0, "flow_y": -12.0,
                "requires": [{"id": "engine-valve-a", "state": True}],
            },
            {
                "id": "colossus-lower-current", "x": 6000.0, "y": 280.0,
                "w": 400.0, "h": 175.0, "flow_x": 105.0, "flow_y": 12.0,
                "requires": [{"id": "engine-valve-b", "state": True}],
            },
        ]
        required_device_ids.update({"engine-valve-a", "engine-valve-b"})
    elif level_number == 10:
        from .level_ten import LEVEL_TEN_CURRENTS
        for index, field in enumerate(LEVEL_TEN_CURRENTS):
            add_current(
                f"kelp-root-current-{index + 1}", field.x, field.y,
                field.width, field.height, field.vx, field.vy,
                field.device_id, field.active_value, mode="overlap",
            )
    authored_companion = None
    if level_number == 10:
        from .level_ten import LevelTenPuzzle
        authored_companion = {
            "enabled": True,
            "name": "Kelp sprite",
            "recover_to_start": True,
            "recover_during_assist": True,
            "start": {
                "x": float(LevelTenPuzzle.companion_recovery[0]),
                "y": float(LevelTenPuzzle.companion_recovery[1]),
            },
            "bounds": [float(value) for value in LevelTenPuzzle.companion_bounds],
            "command_radius": float(LevelTenPuzzle.companion_command_radius),
            "speed": float(LevelTenPuzzle.companion_speed),
            "follow_distance": float(LevelTenPuzzle.companion_follow_distance),
            "recover_distance": float(LevelTenPuzzle.companion_recover_distance),
            "task_range": float(LevelTenPuzzle.companion_task_range),
            "task": {
                "x": 3910.0, "y": 340.0, "device_id": "heart-root-gate",
                "state": True,
                "prerequisites": [
                    {"id": "seedling-bud", "state": True},
                    {"id": "kelp-fan", "state": 1},
                    {"id": "side-root-switch", "state": True},
                ],
                "hint": "The kelp sprite opens the heart root gate.",
            },
        }
    elif level_number == 11:
        from .level_eleven import GARDEN_CURRENT, LevelElevenPuzzle
        field = GARDEN_CURRENT
        # The source player-current check uses AABB overlap without the
        # school/companion exclusion rectangles. Those exclusions only affect
        # the entity-group current simulation and must not suppress diver flow.
        add_current(
            "mooncap-crosswind-current", field.x, field.y, field.width, field.height,
            field.vx, field.vy, "crosswind-fan", 1, mode="overlap",
        )
        authored_companion = {
            "enabled": True, "name": "Spore sprite",
            "recover_to_start": True, "recover_during_assist": True,
            "start": {"x": float(LevelElevenPuzzle.companion_recovery[0]),
                      "y": float(LevelElevenPuzzle.companion_recovery[1])},
            "bounds": [float(value) for value in LevelElevenPuzzle.companion_bounds],
            "command_radius": float(LevelElevenPuzzle.companion_command_radius),
            "speed": float(LevelElevenPuzzle.companion_speed),
            "follow_distance": float(LevelElevenPuzzle.companion_follow_distance),
            "recover_distance": float(LevelElevenPuzzle.companion_recover_distance),
            "task_range": float(LevelElevenPuzzle.companion_task_range),
            "task": {
                "x": 4200.0, "y": 320.0, "device_id": "central-bloom", "state": True,
                "prerequisites": [
                    {"id": "amber-spore-bell", "state": True},
                    {"id": "teal-spore-bell", "state": True},
                    {"id": "crosswind-fan", "state": 1},
                    {"id": "violet-spore-bell", "state": True},
                    {"id": "mooncap-frond", "state": True},
                ],
                "hint": "The spore sprite wakes the Mooncap Bloom.",
            },
        }
    elif level_number == 12:
        from .level_twelve import CATHEDRAL_CURRENTS, LevelTwelvePuzzle, COMPANION_TASK
        for index, field in enumerate(CATHEDRAL_CURRENTS):
            add_current(
                f"cathedral-current-{index + 1}", field.x, field.y,
                field.width, field.height, field.vx, field.vy,
                field.device_id, True, mode="overlap",
            )
        authored_companion = {
            "enabled": True, "name": "Kelp sprite",
            "recover_to_start": True, "recover_during_assist": False,
            "start": {"x": float(LevelTwelvePuzzle.companion_recovery[0]),
                      "y": float(LevelTwelvePuzzle.companion_recovery[1])},
            "bounds": [float(value) for value in LevelTwelvePuzzle.companion_bounds],
            "command_radius": float(LevelTwelvePuzzle.companion_command_radius),
            "speed": float(LevelTwelvePuzzle.companion_speed),
            "follow_distance": float(LevelTwelvePuzzle.companion_follow_distance),
            "recover_distance": float(LevelTwelvePuzzle.companion_recover_distance),
            "task_range": float(LevelTwelvePuzzle.companion_task_range),
            "task": {
                "x": float(COMPANION_TASK[0]), "y": float(COMPANION_TASK[1]),
                "device_id": "root-current-switch", "state": True,
            },
        }
    elif level_number == 14:
        from .level_fourteen import ICE_CURRENTS
        for index, (x, y, width, height, vx, device_id) in enumerate(ICE_CURRENTS):
            add_current(
                f"ice-floe-current-{index + 1}", x, y, width, height,
                vx, 0.0, device_id, True, mode="overlap",
            )
    elif level_number == 19:
        from .level_nineteen import FJORD_CURRENT
        x, y, width, height, vx = FJORD_CURRENT
        add_current("fjord-tide-current", x, y, width, height, vx, 0.0, "tide-rune")
    elif level_number == 20:
        from .level_twenty import ROOT_CURRENT_FIELDS
        for index, (x, y, width, height, vx) in enumerate(ROOT_CURRENT_FIELDS):
            add_current(
                f"world-tree-current-{index + 1}", x, y, width, height,
                vx, 0.0, "root-current-valve",
            )
    elif level_number == 21:
        from .level_twenty_one import ROOT_CURRENT
        x, y, width, height, vx = ROOT_CURRENT
        add_current("ragnarok-root-current", x, y, width, height, vx, 0.0, "root-valve")
    authored_light_network = None
    if level_number == 13:
        # Three authored lantern routes: shore refraction, blue cavern mirror,
        # and the aurora mirror. The split is represented as a bounded prism.
        authored_light_network = {
            "maxBounces": 4,
            "maxSegments": 24,
            "sources": [
                {"id": "shore-lantern", "x": 180.0, "y": 225.0,
                 "direction": [520.0, 115.0], "maxDistance": 2300.0, "color": "#e8fbff"},
                {"id": "blue-lantern", "x": 1500.0, "y": 225.0,
                 "direction": [630.0, 110.0], "maxDistance": 1900.0, "color": "#d8f6ff"},
                {"id": "aurora-lantern", "x": 3000.0, "y": 225.0,
                 "direction": [980.0, 110.0], "maxDistance": 1900.0, "color": "#e8fbff"},
            ],
            "mirrors": [
                {"deviceId": "shore-mirror", "x": 700.0, "y": 340.0, "radius": 28.0,
                 "normals": [[1.0, 0.0], [-0.107, 0.994]]},
                {"deviceId": "blue-mirror", "x": 2130.0, "y": 335.0, "radius": 28.0,
                 "normals": [[1.0, 0.0], [1.0, 0.0], [1.0, 0.0], [-0.085, 0.996]]},
                {"deviceId": "aurora-mirror", "x": 3980.0, "y": 335.0, "radius": 28.0,
                 "normals": [[1.0, 0.0], [1.0, 0.0], [-0.056, 0.998]]},
            ],
            "prisms": [
                {"id": "shore-splitter", "x": 1450.0, "y": 340.0, "radius": 22.0,
                 "outputs": [
                     {"angle": -0.18, "color": "#62e7ff", "intensity": 0.5},
                     {"angle": 0.18, "color": "#ffb45e", "intensity": 0.5},
                 ]},
            ],
            "receivers": [
                {"id": "shore-prism", "x": 2100.0, "y": 220.0, "radius": 28.0, "color": "#62e7ff"},
                {"id": "shore-ice-prism", "x": 2100.0, "y": 460.0, "radius": 28.0, "color": "#ffb45e"},
                {"id": "frost-prism", "x": 2920.0, "y": 335.0, "radius": 28.0},
                {"id": "aurora-prism", "x": 4500.0, "y": 335.0, "radius": 28.0},
            ],
        }
        required_device_ids.update({"shore-mirror", "blue-mirror", "aurora-mirror",
                                    "shore-prism", "shore-ice-prism", "frost-prism", "aurora-prism"})
    if level_number == 19:
        from .level_nineteen import LEVEL_NINETEEN_LIGHT_NETWORK
        authored_light_network = _json_snapshot_value(LEVEL_NINETEEN_LIGHT_NETWORK)
        # Normalize the campaign's vector-shaped source and mirror data to the
        # shared JSON schema used by validation, editor handles and ray tracing.
        for source in authored_light_network.get("sources", []):
            direction = source.get("direction", {})
            if isinstance(direction, Mapping):
                source["direction"] = [float(direction.get("x", 0.0)), float(direction.get("y", 0.0))]
            source.setdefault("maxDistance", 1300.0)
            source.setdefault("color", "#9feaff")
        for mirror in authored_light_network.get("mirrors", []):
            mirror["normals"] = [
                [float(normal.get("x", 0.0)), float(normal.get("y", 0.0))]
                if isinstance(normal, Mapping) else list(normal)
                for normal in mirror.get("normals", [])
            ]
        authored_light_network.setdefault("obstacles", [])
        required_device_ids.update({"fjord-gate", "fjord-prism"})
    if authored_light_network is not None:
        authored_light_network.setdefault("obstacles", [])
        authored_light_network.setdefault("prisms", [])
    if level_number == 4:
        authored_light_network = {
            "maxBounces": int(getattr(puzzle_type, "max_bounces", 2)),
            "maxSegments": 64,
            "sources": [
                {
                    "id": str(source[0]), "x": float(source[1]), "y": float(source[2]),
                    "direction": [float(source[3]), float(source[4])],
                    "maxDistance": float(source[5]), "color": str(source[6]),
                    "harmful": bool(source[7]), "hazardWidth": float(source[8]),
                }
                for source in getattr(puzzle_type, "_SOURCES", ())
            ],
            "mirrors": [
                {
                    "deviceId": str(device_id), "x": float(definition[0]),
                    "y": float(definition[1]), "radius": 26.0,
                    "normals": [[float(vector[0]), float(vector[1])] for vector in definition[2]],
                }
                for device_id, definition in getattr(puzzle_type, "_MIRRORS", {}).items()
            ],
            "receivers": [
                {"id": str(device_id), "x": float(definition[0]),
                 "y": float(definition[1]), "radius": float(definition[2])}
                for device_id, definition in getattr(puzzle_type, "_RECEIVERS", {}).items()
            ],
            "obstacles": [{"object_id": "sentinel-shield", "blocksLight": True}],
        }
        required_device_ids.update(authored_light_network["receivers"][index]["id"] for index in range(len(authored_light_network["receivers"])))
        required_device_ids.update(mirror["deviceId"] for mirror in authored_light_network["mirrors"])
        shield_spec = object_specs.get("sentinel-shield") if isinstance(object_specs, Mapping) else None
        if shield_spec is not None and not any(item["id"] == "sentinel-shield" for item in authored_objects):
            start_x, start_y = shield_spec.start
            authored_objects.append({
                "id": str(shield_spec.id), "x": float(start_x), "y": float(start_y),
                "w": float(shield_spec.w), "h": float(shield_spec.h),
                "bounds": [float(value) for value in shield_spec.bounds],
                "stops": [[float(x), float(y)] for x, y in shield_spec.stops],
                "snap_radius": float(shield_spec.snap_radius),
                "field_response_tags": sorted(str(tag) for tag in shield_spec.field_response_tags),
            })
    if level_number == 10:
        from .level_ten import LEVEL_TEN_FIELDS
        for field in LEVEL_TEN_FIELDS:
            authored_kelp_fields.append({
                "id": str(field.id),
                "x": float(field.x), "y": float(field.y),
                "w": float(field.width), "h": float(field.height),
                "initial_growth": float(field.initial_growth),
                "growth_rate": float(field.growth_rate),
                "entangle_strength": float(field.entangle_strength),
                "flow_response": float(field.flow_response),
                "device_id": str(field.device_id),
                "active_value": field.active_value,
                "gate": [float(value) for value in field.gate] if field.gate is not None else None,
                "gate_threshold": float(field.gate_threshold),
            })
            required_device_ids.add(str(field.device_id))

    authored_echo_surfaces = []
    if level_number == 7:
        for surface_id, x, y, width, height, material in getattr(module, "ECHO_SURFACES", ()):
            authored_echo_surfaces.append({
                "id": str(surface_id), "x": float(x), "y": float(y),
                "w": float(width), "h": float(height), "material": str(material),
            })
        required_device_ids.update(
            device["id"] for device in devices
            if device.get("hidden") and device["id"] != "memory-cache"
        )
        # The optional cache is not an objective requirement, but it must exist
        # as an editable custom device so the acoustic-memory reveal can open it.
        required_device_ids.add("memory-cache")
    elif level_number == 8:
        for index, zone in enumerate(getattr(module, "LEVEL_EIGHT_CURRENTS", ())):
            zone_id = f"{zone.device_id}-current-{index + 1}"
            authored_current_zones.append({
                "id": zone_id, "x": float(zone.x), "y": float(zone.y),
                "w": float(zone.width), "h": float(zone.height),
                "flow_x": float(zone.vx), "flow_y": float(zone.vy),
                # LevelEightPuzzle tests the diver centre, not body overlap.
                "mode": "center", "surf_multiplier": 1.0, "exclusions": [],
                "requires": [{"id": str(zone.device_id), "state": zone.active_value}],
            })
            required_device_ids.add(str(zone.device_id))
        for surface in getattr(module, "LEVEL_EIGHT_ECHO_SURFACES", ()):
            authored_echo_surfaces.append({
                "id": str(surface.id), "x": float(surface.x), "y": float(surface.y),
                "w": float(surface.width), "h": float(surface.height),
                "material": str(surface.material),
            })
    elif level_number == 9:
        from .level_nine import LEVEL_NINE_ECHO_SURFACES
        for surface in LEVEL_NINE_ECHO_SURFACES:
            authored_echo_surfaces.append({
                "id": str(surface.id), "x": float(surface.x), "y": float(surface.y),
                "w": float(surface.width), "h": float(surface.height),
                "material": str(surface.material),
            })
    elif level_number == 19:
        from .level_nineteen import LEVEL_NINETEEN_ECHO_SURFACES
        for surface in LEVEL_NINETEEN_ECHO_SURFACES:
            authored_echo_surfaces.append({
                "id": str(surface.id), "x": float(surface.x), "y": float(surface.y),
                "w": float(surface.width), "h": float(surface.height),
                "material": str(surface.material),
            })

    authored_acoustic_memory = None
    if level_number == 7:
        from .level_seven import LevelSevenPuzzle
        chamber_x, chamber_y, chamber_w, chamber_h = LevelSevenPuzzle.chamber_bounds
        console_x, console_y, console_radius = LevelSevenPuzzle.console
        authored_acoustic_memory = {
            "id": "echo-cavern-memory",
            "bounds": {
                "x": float(chamber_x), "y": float(chamber_y),
                "w": float(chamber_w), "h": float(chamber_h),
            },
            "console": {
                "x": float(console_x), "y": float(console_y),
                "radius": float(console_radius),
            },
            "max_pulses": int(LevelSevenPuzzle.max_pulses),
            "max_echoes_per_pulse": int(LevelSevenPuzzle.max_echoes_per_pulse),
            "replay_interval_seconds": float(LevelSevenPuzzle.replay_interval),
            "reveal_duration_seconds": float(LevelSevenPuzzle.reveal_duration),
            "min_origin_separation": float(LevelSevenPuzzle.min_origin_separation),
            "reveal_device_id": "memory-cache",
            "required_surface_ids": ["memory-west-stone", "memory-east-hollow"],
            "min_pulses": 2,
        }

    authored_boss_station = None
    if level_number in (1, 3):
        authored_boss_station = {
            "trigger": "sonar", "requires_complete": True,
            "window_seconds": 2.2, "cooldown_seconds": 0.0,
            "hint": "CORAL WARDEN CORE EXPOSED — FIRE!",
        }
    elif level_number == 6:
        from .level_six import LevelSixPuzzle
        authored_boss_station = {
            "trigger": "sonar", "requires_complete": True,
            "window_seconds": float(LevelSixPuzzle.boss_weakness_window_seconds),
            "cooldown_seconds": 0.0,
            "hint": "COLOSSUS RUNE CORE EXPOSED — FIRE!",
        }
    elif level_number == 9:
        from .level_nine import LevelNinePuzzle
        authored_boss_station = {
            "trigger": "sonar", "requires_complete": True,
            "window_seconds": float(LevelNinePuzzle.boss_weakness_window_seconds),
            "cooldown_seconds": 0.0,
            "hint": "ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!",
        }
    elif level_number == 12:
        from .level_twelve import LevelTwelvePuzzle
        authored_boss_station = {
            "trigger": "sonar", "requires_complete": True,
            "window_seconds": float(LevelTwelvePuzzle.boss_weakness_window_seconds),
            "cooldown_seconds": 0.0,
            "hint": "KELP GUARDIAN ROOT HEART EXPOSED — FIRE!",
        }
    elif level_number == 15:
        from .level_fifteen import LevelFifteenPuzzle
        station_x, station_y = LevelFifteenPuzzle.boss_station_position
        authored_boss_station = {
            "trigger": "sonar", "x": float(station_x), "y": float(station_y),
            "radius": float(LevelFifteenPuzzle.boss_station_radius),
            "requires_complete": True,
            "window_seconds": float(LevelFifteenPuzzle.boss_weakness_window_seconds),
            "cooldown_seconds": max(
                0.0, float(LevelFifteenPuzzle.boss_station_cooldown_seconds)
                - float(LevelFifteenPuzzle.boss_weakness_window_seconds)
            ),
            "min_safe_seconds": float(LevelFifteenPuzzle.boss_station_min_safe_seconds),
            "safe_recovery_bounds": [float(value) for value in LevelFifteenPuzzle.frost_bounds],
            "hint": "ICE LEVIATHAN HEART EXPOSED — FIRE!",
        }
    elif level_number == 18:
        from .level_eighteen import LevelEighteenPuzzle
        station = LevelEighteenPuzzle.boss_station
        authored_boss_station = {
            "trigger": "device", "device_id": str(station["id"]),
            "active_state": True, "requires_complete": True,
            "window_seconds": float(station["window_ms"]) / 1000.0,
            "cooldown_seconds": max(
                0.0, float(station["cooldown_ms"] - station["window_ms"]) / 1000.0
            ),
            "min_safe_seconds": float(station["min_safe_ms"]) / 1000.0,
            "requires_boss_recovery": True,
            "min_boss_recovery_seconds": float(station["min_safe_ms"]) / 1000.0,
            "x": float(station["x"]), "y": float(station["y"]),
            "radius": float(station["radius"]),
            "hint": "PRESSURE CORE EXPOSED — Strike the Hadal Sovereign now!",
        }
        if not any(item.get("id") == str(station["id"]) for item in devices):
            devices.append({
                "id": str(station["id"]), "label": "Pressure Core Station",
                "x": float(station["x"]), "y": float(station["y"]),
                "interaction_radius": float(station["radius"]),
                "initial_state": False, "hidden": False, "shootable": False,
                "external": False, "requires": [], "required": False,
            })
    elif level_number == 21:
        from .level_twenty_one import BOSS_STATION, BOSS_WEAKNESS_WINDOW_MS, BOSS_WEAKNESS_COOLDOWN_MS
        station_x, station_y, station_radius = BOSS_STATION
        window = float(BOSS_WEAKNESS_WINDOW_MS) / 1000.0
        total_cooldown = float(BOSS_WEAKNESS_COOLDOWN_MS) / 1000.0
        authored_boss_station = {
            "trigger": "sonar", "x": float(station_x), "y": float(station_y),
            "radius": float(station_radius), "requires_complete": False,
            "window_seconds": window,
            "cooldown_seconds": max(0.0, total_cooldown - window),
            "hint": "FROST JÖTUNN HEART EXPOSED — FIRE!",
        }

    authored_shade = None
    if level_number == 19:
        from .level_nineteen import SHADE_ALLOWED_INTERACTIONS, SHADE_MEMORY_PLATE
        plate_x, plate_y, plate_w, plate_h = SHADE_MEMORY_PLATE
        authored_shade = {
            "interactions": list(SHADE_ALLOWED_INTERACTIONS),
            "plates": [{
                "device_id": "shade-memory-plate",
                "x": float(plate_x), "y": float(plate_y),
                "w": float(plate_w), "h": float(plate_h),
                "active_state": True, "inactive_state": False,
            }],
        }
        required_device_ids.update({
            "shore-rune", "shade-memory-sigil", "shade-memory-plate",
            "shade-secret-switch", "shade-memory-cache",
        })
        # Preserve Level 19's special interactions as ordinary custom-device
        # dependencies. The cache remains hidden until the switch is activated;
        # the plate is a shade-only occupancy device, never a diver interaction.
        shade_requirements = {
            "shade-memory-sigil": [{"id": "shore-rune", "state": True}],
            "shade-secret-switch": [{"id": "shade-memory-plate", "state": True}],
            "shade-memory-cache": [{"id": "shade-secret-switch", "state": True}],
        }
        for device in devices:
            if device["id"] in shade_requirements:
                device["requires"] = shade_requirements[device["id"]]
            if device["id"] == "shade-memory-plate":
                device["interaction_enabled"] = False
            if device["id"] == "shade-memory-cache":
                device["reveal_requires"] = [{"id": "shade-secret-switch", "state": True}]

    authored_gravity_fields = []
    if level_number == 19:
        from .level_nineteen import FJORD_GRAVITY_FIELD
        gx, gy, radius, strength, stop_radius = FJORD_GRAVITY_FIELD
        authored_gravity_fields.append({
            "id": "fjord-gravity-field", "x": float(gx), "y": float(gy),
            "radius": float(radius), "strength": float(strength),
            "stop_radius": float(stop_radius), "gate_device": "tide-rune",
            "gate_state": True, "polarity_device": "fjord-gravity-anchor",
            "attract_state": 1, "repel_state": 2,
            "max_vx": 300.0, "max_vy": 260.0, "max_delta_time": 1.0 / 15.0,
        })
        required_device_ids.update({"tide-rune", "fjord-gravity-anchor"})
    elif level_number == 20:
        from .level_twenty import PLAYER_GRAVITY_FIELD
        gx, gy, radius, strength = PLAYER_GRAVITY_FIELD
        authored_gravity_fields.append({
            "id": "world-tree-gravity-field", "x": float(gx), "y": float(gy),
            "radius": float(radius), "strength": float(strength),
            "stop_radius": 1.0, "gate_device": "root-current-valve",
            "gate_state": True, "polarity_device": "yggdrasil-gravity-anchor",
            "attract_state": 1, "repel_state": 2,
            "max_vx": 500.0, "max_vy": 500.0, "max_delta_time": 0.1,
        })
        required_device_ids.update({"root-current-valve", "yggdrasil-gravity-anchor"})
    elif level_number == 21:
        from .level_twenty_one import PLAYER_GRAVITY_FIELD
        gx, gy, radius, strength = PLAYER_GRAVITY_FIELD
        authored_gravity_fields.append({
            "id": "ragnarok-gravity-field", "x": float(gx), "y": float(gy),
            "radius": float(radius), "strength": float(strength),
            "stop_radius": 1.0, "gate_device": "root-valve",
            "gate_state": True, "polarity_device": "ragnarok-gravity-anchor",
            "attract_state": 1, "repel_state": 2,
            "max_vx": 500.0, "max_vy": 500.0, "max_delta_time": 0.1,
        })
        required_device_ids.update({"root-valve", "ragnarok-gravity-anchor"})

    authored_school = None
    authored_diver_plates = []
    authored_duet = None
    if level_number == 21:
        authored_diver_plates = [
            {
                "device_id": "sanctum-dawn-role",
                "x": 3695.0, "y": 303.0, "w": 110.0, "h": 54.0,
                "actor_index": 0, "center_test": True,
                "active_state": True, "inactive_state": False,
            },
            {
                "device_id": "sanctum-dusk-role",
                "x": 3945.0, "y": 303.0, "w": 110.0, "h": 54.0,
                "actor_index": 1, "center_test": True,
                "active_state": True, "inactive_state": False,
            },
        ]
        authored_duet = {
            "min_players": 2,
            "dawn_device": "sanctum-dawn-role",
            "dusk_device": "sanctum-dusk-role",
            "solo_switch_device": "sanctum-solo-switch",
            "cache_device": "sanctum-duet-cache",
        }
        required_device_ids.update({
            "sanctum-dawn-role", "sanctum-dusk-role",
            "sanctum-solo-switch", "sanctum-duet-cache",
        })
    if level_number == 2:
        from .puzzle import LevelTwoPuzzle
        authored_school = {
            "id": "level-two-glowfish-school",
            "start": [430.0, 320.0],
            "route": [
                {"x": 700.0, "y": 390.0, "device_id": "blue-anemone", "state": True},
                {"x": 2100.0, "y": 255.0, "device_id": "crosscurrent-anemone", "state": True},
                {"x": 3070.0, "y": 430.0, "device_id": "shell-plate", "state": True},
                {"x": 3300.0, "y": 390.0, "device_id": "hollow-anemone", "state": True},
                {"x": 4100.0, "y": 270.0, "device_id": "garden-lantern", "state": True},
            ],
            "bounds": [0.0, 0.0, 4500.0, 720.0],
            "speed": 145.0, "member_count": 5,
            "member_offsets": [-18.0, -9.0, 0.0, 9.0, 18.0],
            "field_tags": ["attractible", "repellible", "lureable", "flee_light"],
            "follow_seconds": 8.0, "call_radius": 900.0,
            "plate": {
                "device_id": "garden-ecosystem-plate",
                "cache_device_id": "garden-ecosystem-cache",
                "x": 3650.0, "y": 420.0, "radius": 58.0,
                "hold_seconds": 0.5,
            },
        }
    elif level_number == 11:
        from .level_eleven import (
            GARDEN_CURRENT, GARDEN_ENTITY_GROUP, GLOWFISH_ROUTE,
            GLOWFISH_ROUTE_DEVICES, LevelElevenPuzzle,
        )
        current = GARDEN_CURRENT
        school_member = next(item for item in GARDEN_ENTITY_GROUP if item.type == "school")
        companion_member = next(item for item in GARDEN_ENTITY_GROUP if item.type == "companion")
        authored_school = {
            "id": "spore-garden-living-school",
            "start": [float(LevelElevenPuzzle.school_recovery[0]),
                      float(LevelElevenPuzzle.school_recovery[1])],
            "route": [
                {"x": float(point[0]), "y": float(point[1]), "device_id": str(device_id),
                 "state": 1 if device_id == "crosswind-fan" else True}
                for point, device_id in zip(GLOWFISH_ROUTE, GLOWFISH_ROUTE_DEVICES)
            ],
            "bounds": [float(LevelElevenPuzzle.school_bounds[0]), float(LevelElevenPuzzle.school_bounds[2]), float(LevelElevenPuzzle.school_bounds[1]), float(LevelElevenPuzzle.school_bounds[3])],
            "speed": float(LevelElevenPuzzle.school_speed),
            "member_count": 5,
            "member_offsets": [-18.0, -9.0, 0.0, 9.0, 18.0],
            "field_tags": [],
            "lure": {
                "device_id": "glowfish-lure", "x": 1180.0, "y": 250.0,
                "radius": float(LevelElevenPuzzle.lure_radius),
                "arrival_radius": float(LevelElevenPuzzle.lure_arrival_radius),
            },
            "entity_current": {
                "x": float(current.x), "y": float(current.y),
                "w": float(current.width), "h": float(current.height),
                "flow_x": float(current.vx), "flow_y": float(current.vy),
                "device_id": "crosswind-fan", "device_value": 1,
                "exclusions": [list(map(float, rect)) for rect in current.exclusion_zones],
                "max_speed": float(current.entity_max_speed),
                "members": [
                    {"type": school_member.type, "mass": float(school_member.mass),
                     "drag": float(school_member.drag),
                     "obstacles": [list(map(float, rect)) for rect in school_member.obstacles]},
                    {"type": companion_member.type, "mass": float(companion_member.mass),
                     "drag": float(companion_member.drag),
                     "obstacles": [list(map(float, rect)) for rect in companion_member.obstacles]},
                ],
            },
        }
        authored_companion = {
            "enabled": True,
            "name": "Spore sprite",
            "recover_to_start": True,
            "recover_during_assist": True,
            "start": {"x": float(LevelElevenPuzzle.companion_recovery[0]),
                      "y": float(LevelElevenPuzzle.companion_recovery[1])},
            "bounds": [float(value) for value in LevelElevenPuzzle.companion_bounds],
            "command_radius": float(LevelElevenPuzzle.companion_command_radius),
            "speed": float(LevelElevenPuzzle.companion_speed),
            "follow_distance": float(LevelElevenPuzzle.companion_follow_distance),
            "recover_distance": float(LevelElevenPuzzle.companion_recover_distance),
            "task_range": float(LevelElevenPuzzle.companion_task_range),
            "task": {
                "x": 4200.0, "y": 320.0, "device_id": "central-bloom",
                "state": True,
                "prerequisites": [
                    {"id": "amber-spore-bell", "state": True},
                    {"id": "teal-spore-bell", "state": True},
                    {"id": "violet-spore-bell", "state": True},
                    {"id": "crosswind-fan", "state": 1},
                    {"id": "mooncap-frond", "state": True},
                ],
                "hint": "The spore sprite wakes the Mooncap Bloom.",
            },
        }
    elif level_number == 12:
        from .level_twelve import (
            COMPANION_TASK, LevelTwelvePuzzle,
        )
        task_x, task_y = COMPANION_TASK
        authored_companion = {
            "enabled": True,
            "recover_to_start": True,
            "recover_during_assist": False,
            "start": {
                "x": float(LevelTwelvePuzzle.companion_recovery[0]),
                "y": float(LevelTwelvePuzzle.companion_recovery[1]),
            },
            "task": {
                "x": float(task_x), "y": float(task_y),
                "device_id": "root-current-switch", "state": True,
            },
            "bounds": [float(value) for value in LevelTwelvePuzzle.companion_bounds],
            "command_radius": float(LevelTwelvePuzzle.companion_command_radius),
            "speed": float(LevelTwelvePuzzle.companion_speed),
            "follow_distance": float(LevelTwelvePuzzle.companion_follow_distance),
            "recover_distance": float(LevelTwelvePuzzle.companion_recover_distance),
            "task_range": float(LevelTwelvePuzzle.companion_task_range),
        }

    authored_moving_platforms = []
    if level_number == 14:
        from .level_fourteen import FLOES, ICE_CURRENTS, WATER_BASINS
        for floe in FLOES:
            basin = next(item for item in WATER_BASINS if item["object"] == floe.id)
            current = next((item for item in ICE_CURRENTS if item[5] == basin["valve"]), None)
            width, height = float(floe.width), float(floe.height)
            authored_moving_platforms.append({
                "id": str(floe.id),
                "x": float(floe.start_x),
                "y": float(floe.y),
                "w": width, "h": height,
                "target_x": float(floe.target_x),
                "min_x": float(floe.start_x) - 90.0,
                "max_x": float(floe.target_x) + 90.0,
                "min_y": float(basin["y"]) + height / 2,
                "max_y": float(basin["y"]) + float(basin["height"]) - height / 2,
                "mooring_device": str(floe.id).removesuffix("-floe") + "-mooring",
                "mooring_radius": 12.0, "dock_speed": 22.0,
                "max_speed": 185.0, "damping": 0.0,
                "buoyancy_stiffness": 15.0, "max_push_acceleration": 520.0,
                "water": {
                    "x": float(basin["x"]), "y": float(basin["y"]),
                    "w": float(basin["width"]), "h": float(basin["height"]),
                    "surface_y": float(basin["surface_y"]),
                    "active_surface_y": float(basin["active_surface_y"]),
                    "transition_speed": float(basin["transition_speed"]),
                    "buoyancy": float(basin["buoyancy"]), "drag": float(basin["drag"]),
                    "valve_device": str(basin["valve"]), "device_value": True,
                },
                "current": ({
                    "x": float(current[0]), "y": float(current[1]),
                    "w": float(current[2]), "h": float(current[3]),
                    "flow_x": float(current[4]), "flow_y": 0.0,
                    "device_id": str(current[5]), "device_value": True,
                } if current is not None else None),
            })
        required_device_ids.update(
            str(value)
            for floe in FLOES
            for value in (floe.id, floe.id.removesuffix("-floe") + "-mooring")
        )
    # Campaign-authored school routes and diver plates predate the editor's
    # stable-record schema. Give every imported child a deterministic identity
    # without changing the source campaign data or replacing authored IDs.
    if isinstance(authored_school, dict):
        for index, waypoint in enumerate(authored_school.get("route", ())):
            if isinstance(waypoint, dict):
                waypoint.setdefault("id", f"school-waypoint-{index + 1}")
    for index, plate in enumerate(authored_diver_plates):
        if isinstance(plate, dict):
            plate.setdefault("id", f"diver-plate-{index + 1}")
            plate.setdefault("role", ("Dawn", "Dusk")[index] if index < 2 else f"Diver {index + 1}")

    # Optional school/companion waypoints must remain editable device records
    # even when the source puzzle does not list them as completion requirements.
    if isinstance(authored_school, Mapping):
        for waypoint in authored_school.get("route", ()):
            if isinstance(waypoint, Mapping) and waypoint.get("device_id"):
                required_device_ids.add(str(waypoint["device_id"]))
        lure = authored_school.get("lure")
        if isinstance(lure, Mapping) and lure.get("device_id"):
            required_device_ids.add(str(lure["device_id"]))
        plate = authored_school.get("plate")
        if isinstance(plate, Mapping):
            for key in ("device_id", "cache_device_id"):
                if plate.get(key):
                    required_device_ids.add(str(plate[key]))
        entity_current = authored_school.get("entity_current")
        if isinstance(entity_current, Mapping) and entity_current.get("device_id"):
            required_device_ids.add(str(entity_current["device_id"]))
    if isinstance(authored_companion, Mapping):
        task = authored_companion.get("task")
        if isinstance(task, Mapping):
            if task.get("device_id"):
                required_device_ids.add(str(task["device_id"]))
            for requirement in task.get("prerequisites", ()):
                if isinstance(requirement, Mapping) and requirement.get("id"):
                    required_device_ids.add(str(requirement["id"]))
    if isinstance(authored_school, Mapping) and isinstance(authored_school.get("plate"), Mapping):
        plate = authored_school["plate"]
        for device in devices:
            if device["id"] == plate.get("device_id"):
                # The school occupies this plate; diver interaction would bypass
                # the authored five-member dwell requirement.
                device["interaction_enabled"] = False
            elif device["id"] == plate.get("cache_device_id"):
                device["hidden"] = True
                device["requires"] = [{"id": str(plate["device_id"]), "state": True}]
                device["reveal_requires"] = [{"id": str(plate["device_id"]), "state": True}]

    # Rotatable campaign mirrors use a bounded orientation state. Preserve the
    # source mirror's exact number of orientations so custom interactions wrap
    # instead of drifting beyond the valid normal-vector table.
    if authored_light_network is not None:
        mirror_cycles = {
            str(item.get("deviceId")): len(item.get("normals", ()))
            for item in authored_light_network.get("mirrors", ())
            if isinstance(item, Mapping) and isinstance(item.get("deviceId"), str)
        }
        for device in devices:
            cycle = mirror_cycles.get(str(device.get("id", "")), 0)
            if 2 <= cycle <= 16:
                device["state_cycle"] = cycle
    # The Rune Fjords gravity controller has the same three-state neutral /
    # attract / repel contract as the source campaign puzzle.
    if level_number == 19:
        for device in devices:
            if device.get("id") == "fjord-gravity-anchor":
                device["state_cycle"] = 3

    field_devices = [
        {
            **device,
            "required": False,
            "interaction_radius": float(getattr(puzzle, "interaction_radius", 112.0)),
        }
        for device in devices if device["id"] in required_device_ids
    ]
    if isinstance(authored_school, Mapping) and isinstance(authored_school.get("plate"), Mapping):
        plate = authored_school["plate"]
        for device in field_devices:
            if device["id"] == plate.get("device_id"):
                # The glowfish, not the diver, must hold this plate.
                device["interaction_enabled"] = False
            elif device["id"] == plate.get("cache_device_id"):
                device["hidden"] = True
                device["requires"] = [{
                    "id": str(plate["device_id"]), "state": True,
                }]
                device["reveal_requires"] = [{
                    "id": str(plate["device_id"]), "state": True,
                }]
    if level_number == 16:
        # Campaign sonar keeps the sponge-gallery receiver concealed until
        # the north pressure deflector is aligned to orientation 2.
        for device in devices:
            if device["id"] == "hidden-sponge-receiver":
                requirement = [{"id": "north-deflector", "state": 2}]
                device["requires"] = requirement
                device["reveal_requires"] = requirement
    elif level_number == 21:
        # The source sonar only discloses the hidden sky rune after the
        # preceding fjord rune has been restored. Keep that reveal gate on
        # the imported device so the shared custom sonar path honours it.
        for device in devices:
            if device["id"] == "fjord-rune-c":
                device["reveal_requires"] = [{"id": "fjord-rune-b", "state": True}]
            elif device["id"] == "sanctum-duet-cache":
                # This cache is disclosed by live Dawn/Dusk or solo-release
                # occupancy, never by a generic sonar pulse.
                device["sonar_reveal"] = False

    authored_campaign_runtime = None
    if level_number == 11:
        from .level_eleven import LEVEL_ELEVEN_SEQUENCE
        authored_campaign_runtime = {
            "kind": "spore_garden_sequence",
            "sequence": list(LEVEL_ELEVEN_SEQUENCE),
            "fan_device": "crosswind-fan",
            "fan_orientation": 1,
            "fan_cycle": 4,
        }
        for collection in (devices, field_devices):
            for device in collection:
                if device["id"] == "crosswind-fan":
                    device["state_cycle"] = 4
                elif device["id"] == "central-bloom":
                    # The bloom is opened by the companion task, not direct use.
                    device["interaction_enabled"] = False
    elif level_number == 12:
        from .level_twelve import LEVEL_TWELVE_SEQUENCE
        authored_campaign_runtime = {
            "kind": "kelp_cathedral_sequence",
            "sequence": list(LEVEL_TWELVE_SEQUENCE),
            "first_step_requires": {"id": "tide-receiver", "state": True},
            "deflector_device": "tide-deflector",
            "deflector_orientation": 1,
            "deflector_cycle": 4,
            "base_light_segments": [{
                "from": [470.0, 205.0], "to": [1010.0, 330.0],
                "colour": "#8de9df", "width": 9.0, "source": "tide lantern",
            }],
            "aligned_light_segments": [{
                "from": [1010.0, 330.0], "to": [1580.0, 330.0],
                "colour": "#a7f2ce", "width": 8.0, "source": "tide deflector",
            }],
        }
        for collection in (devices, field_devices):
            for device in collection:
                if device["id"] == "tide-deflector":
                    device["state_cycle"] = 4
                elif device["id"] in {"tide-receiver", "root-cradle"}:
                    device["interaction_enabled"] = False
    elif level_number == 15:
        from .level_fifteen import LEVEL_FIFTEEN_SEQUENCE, LevelFifteenPuzzle
        authored_campaign_runtime = {
            "kind": "aurora_vault",
            "beacon_sequence": list(LEVEL_FIFTEEN_SEQUENCE),
            "frost_profile": {
                "bounds": [float(value) for value in LevelFifteenPuzzle.frost_bounds],
                "max_exposure_seconds": float(LevelFifteenPuzzle.frost_max_exposure_seconds),
                "recovery_seconds": float(LevelFifteenPuzzle.frost_recovery_seconds),
                "damage_interval_seconds": float(LevelFifteenPuzzle.frost_damage_interval_seconds),
                "temperature": float(LevelFifteenPuzzle.frost_temperature),
                "control_activate_at": float(LevelFifteenPuzzle.frost_control_activate_at),
                "control_release_at": float(LevelFifteenPuzzle.frost_control_release_at),
            },
            "base_light_segments": [{
                "from": [3400.0, 205.0], "to": [4050.0, 330.0],
                "colour": "#e8fbff", "width": 7.0, "source": "vault lantern",
            }],
            "aligned_light_segments": [
                {"from": [4050.0, 330.0], "to": [4300.0, 330.0],
                 "colour": "#d8f6ff", "width": 7.0, "source": "aurora prism wheel"},
                {"from": [4300.0, 330.0], "to": [4600.0, 250.0],
                 "colour": "#62e7ff", "width": 5.0, "source": "cyan aurora refraction"},
                {"from": [4300.0, 330.0], "to": [4600.0, 410.0],
                 "colour": "#ffb45e", "width": 5.0, "source": "amber aurora refraction"},
            ],
            "aligned_orientation": 2,
        }
    elif level_number == 20:
        from .level_twenty import (
            WEST_WEIGHT_STOPS, EAST_WEIGHT_STOPS,
        )
        authored_campaign_runtime = {
            "kind": "world_tree_roots",
            "weight_speed": 220.0,
            "west_weight_start": list(WEST_WEIGHT_STOPS[0]),
            "west_weight_target": list(WEST_WEIGHT_STOPS[1]),
            "east_weight_start": list(EAST_WEIGHT_STOPS[0]),
            "east_weight_target": list(EAST_WEIGHT_STOPS[1]),
            "west_weight_gate": [
                {"id": "root-current-valve", "state": True},
                {"id": "yggdrasil-gravity-anchor", "state": 1},
            ],
            "east_weight_gate": [
                {"id": "root-current-valve", "state": True},
                {"id": "hidden-root-rune-b", "state": True},
                {"id": "yggdrasil-repel-anchor", "state": 2},
            ],
            "mirror_gate": [
                {"id": "west-root-plate", "state": True},
                {"id": "east-root-plate", "state": True},
            ],
            "root_objects": _json_snapshot_value(authored_root_objects),
        }
    elif level_number == 21:
        from .level_twenty_one import (
            ROOT_ANCHOR_START, ROOT_ANCHOR_TARGET_X, ROOT_ANCHOR_SPEED,
        )
        authored_campaign_runtime = {
            "kind": "ragnarok_sanctum",
            "anchor_start": list(ROOT_ANCHOR_START),
            "anchor_target_x": float(ROOT_ANCHOR_TARGET_X),
            "anchor_speed": float(ROOT_ANCHOR_SPEED),
            "root_objects": _json_snapshot_value(authored_root_objects),
        }
    if level_number == 17:
        from .level_seventeen import LevelSeventeenPuzzle
        authored_campaign_runtime = {
            "kind": "smoker_fields",
            "phase_period_seconds": float(LevelSeventeenPuzzle.phase_period_seconds),
            "phase_active_seconds": float(LevelSeventeenPuzzle.phase_active_seconds),
            "pressure_warning_seconds": 0.35,
            "pressure_cooldown_seconds": 1.8,
            "pulse_seconds": 0.26,
            "pressure_origin": [2180.0, 345.0],
            "pressure_range": 720.0,
            "pressure_half_angle": 0.42,
            "pressure_impulse": 320.0,
            "current_regions": [
                {"id": "west-baffle-current", "x": 1320.0, "y": 280.0, "w": 560.0, "h": 180.0, "vx": 95.0, "vy": -8.0, "device_id": "west-basalt-baffle", "device_value": 2},
                {"id": "smoker-pulse-current", "x": 2440.0, "y": 280.0, "w": 440.0, "h": 180.0, "vx": 105.0, "vy": 0.0, "phase_gated": True},
                {"id": "east-baffle-current", "x": 3340.0, "y": 280.0, "w": 560.0, "h": 180.0, "vx": 90.0, "vy": 8.0, "device_id": "east-basalt-baffle", "device_value": 3},
            ],
            "thermal_fields": [
                {"id": "smoker-hot-plume", "x": 2380.0, "y": 270.0, "w": 520.0, "h": 185.0, "phase_gated": True, "warning_seconds": 7.0, "recovery_seconds": 4.5},
                {"id": "smoker-cooling-current", "x": 2940.0, "y": 270.0, "w": 430.0, "h": 185.0, "device_id": "smoker-burst-valve", "device_value": True, "warning_seconds": 11.0, "recovery_seconds": 5.0},
            ],
        }
        # The smoker cradle is an occupancy/result prop and the thermal relay
        # is driven by the live hot/cooling field simulation. Neither is a
        # direct-use control in the authored campaign puzzle.
        for collection in (devices, field_devices):
            for device in collection:
                if device["id"] in {"smoker-cradle", "smoker-thermal-relay"}:
                    device["interaction_enabled"] = False

    # These source puzzles rotate their baffles and relief wheels through a
    # fixed four-position detent. Preserve that finite control range when the
    # authored inventory is adapted into the generic custom-device runtime.
    campaign_state_cycles = {
        16: {"north-deflector": 4, "transit-relief-wheel": 4},
        17: {"west-basalt-baffle": 4, "east-basalt-baffle": 4},
    }.get(level_number, {})
    if campaign_state_cycles:
        for collection in (devices, field_devices):
            for device in collection:
                cycle = campaign_state_cycles.get(device["id"])
                if cycle is not None:
                    device["state_cycle"] = cycle

    if authored_campaign_runtime is not None:
        authored_campaign_runtime = _campaign_runtime_editor_schema(authored_campaign_runtime, devices)
        optical_network = _campaign_optical_network(str(authored_campaign_runtime.get("kind", "")))
        if optical_network is not None:
            authored_light_network = optical_network

    return {
        "schema_version": 1,
        "campaign_level": level_number,
        "source_kind": "instantiated-authored-puzzle-inventory",
        "editable": False,
        "editor_editable": True,
        "runtime_executable": False,
        "puzzle_class": class_name,
        "interaction_radius": float(getattr(puzzle, "interaction_radius", 112.0)),
        "sonar_range": _json_snapshot_value(authored_sonar_range),
        "devices": devices,
        "initial_states": _json_snapshot_value(dict(states)),
        "required_states": required_states,
        "settings": settings,
        "module_constants": module_constants,
        "movable_objects": authored_objects,
        "movable_fields": authored_fields,
        "ecosystem_fields": authored_ecosystem_fields,
        "current_zones": authored_current_zones,
        "echo_surfaces": authored_echo_surfaces,
        "light_network": authored_light_network,
        "campaign_runtime": authored_campaign_runtime,
        "breath_profile": authored_breath_profile,
        "pressure_profile": authored_pressure_profile,
        "boss_station": authored_boss_station,
        "acoustic_memory": authored_acoustic_memory,
        "shade": authored_shade,
        "companion": authored_companion,
        "school": authored_school,
        "diver_plates": authored_diver_plates,
        "duet": authored_duet,
        "gravity_fields": authored_gravity_fields,
        "moving_platforms": authored_moving_platforms,
        "kelp_fields": authored_kelp_fields,
        "field_devices": field_devices,
        "notice": (
            "Extracted from the Pygame campaign puzzle class. This is an authored-data "
            "inventory, not a complete editable or executable mechanic graph. "
            "Supported radial magnetic fields, optical networks, campaign current and echo "
            "surfaces, school/companion routes, gravity fields, Level Fourteen floes, "
            "Level Fifteen aurora routing, Level Twenty/One root mechanics and "
            "breath/pressure profiles are exported as custom-level runtime data; only "
            "bespoke mechanics without a runtime adapter remain inert."
        ),
    }




def _campaign_runtime_editor_schema(
    runtime: Mapping[str, Any], devices: list[dict[str, Any]],
) -> dict[str, Any]:
    """Convert campaign adapter snapshots into the versioned, editable runtime schema."""
    kind = str(runtime.get("kind", ""))
    device_by_id = {
        str(item.get("id")): item for item in devices if isinstance(item, Mapping)
    }
    result: dict[str, Any] = {
        "schema_version": 1,
        "kind": kind,
        "ordered_sequences": [],
        "rotating_fans": [],
        "deflectors": [],
        "frost_zones": [],
        "phased_currents": [],
        "pressure_pulses": [],
        "thermal_fields": [],
        "base_light_segments": [],
        "aligned_light_segments": [],
        "root_weights": [],
        "anchors": [],
        "mirror_requirements": [],
    }

    def add_sequence(sequence_id: str, values: Any, *, requires: Any = None) -> None:
        steps = [str(value) for value in values] if isinstance(values, (list, tuple)) else []
        if not steps:
            return
        first_device = device_by_id.get(steps[0], {})
        record: dict[str, Any] = {
            "id": sequence_id, "steps": steps,
            "requires_device_id": None, "requires_state": True,
            "x": max(0.0, float(first_device.get("x", 120.0)) - 44.0),
            "y": max(0.0, float(first_device.get("y", 90.0)) - 18.0),
            "w": 88.0, "h": 36.0,
        }
        if isinstance(requires, Mapping) and isinstance(requires.get("id"), str):
            record["requires_device_id"] = str(requires["id"])
            record["requires_state"] = requires.get("state", True)
        result["ordered_sequences"].append(record)

    if kind == "spore_garden_sequence":
        add_sequence("spore-bells", runtime.get("sequence", ()))
        device = device_by_id.get(str(runtime.get("fan_device", "crosswind-fan")), {})
        result["rotating_fans"].append({
            "id": "crosswind-fan",
            "device_id": str(runtime.get("fan_device", "crosswind-fan")),
            "x": float(device.get("x", 2200.0)),
            "y": float(device.get("y", 330.0)),
            "orientation": int(runtime.get("fan_orientation", 1)),
            "orientation_cycle": int(runtime.get("fan_cycle", 4)),
            "range": 560.0,
            "half_angle": 0.55,
            "current_zone_id": "mooncap-crosswind-current",
        })
    elif kind == "kelp_cathedral_sequence":
        add_sequence(
            "root-pillars", runtime.get("sequence", ()),
            # Level 12's first pillar is explicitly gated by the live optical
            # receiver. Keep this authored prerequisite even if an older
            # campaign adapter omits the intermediate runtime field.
            requires=runtime.get("first_step_requires") or {
                "id": "tide-receiver", "state": True,
            },
        )
        device = device_by_id.get(str(runtime.get("deflector_device", "tide-deflector")), {})
        result["deflectors"].append({
            "id": "tide-deflector",
            "device_id": str(runtime.get("deflector_device", "tide-deflector")),
            "x": float(device.get("x", 1010.0)),
            "y": float(device.get("y", 330.0)),
            "orientation": int(runtime.get("deflector_orientation", 1)),
            "orientation_cycle": int(runtime.get("deflector_cycle", 4)),
            "requires_device_id": "tide-valve",
            "requires_state": True,
            "receiver_id": "tide-receiver",
        })
        result["base_light_segments"] = [
            dict(item) for item in runtime.get("base_light_segments", ())
            if isinstance(item, Mapping)
        ]
        result["aligned_light_segments"] = [
            dict(item) for item in runtime.get("aligned_light_segments", ())
            if isinstance(item, Mapping)
        ]
    elif kind == "aurora_vault":
        result["aligned_orientation"] = int(runtime.get("aligned_orientation", 2))
        add_sequence("aurora-beacons", runtime.get("beacon_sequence", ()))
        frost = runtime.get("frost_profile", {})
        if isinstance(frost, Mapping):
            bounds = frost.get("bounds", (2760.0, 250.0, 520.0, 205.0))
            if isinstance(bounds, (list, tuple)) and len(bounds) == 4:
                x, y, width, height = (float(value) for value in bounds)
                result["frost_zones"].append({
                    "id": "vault-frost-zone", "x": x, "y": y, "w": width, "h": height,
                    "max_exposure_seconds": float(frost.get("max_exposure_seconds", 9.0)),
                    "recovery_seconds": float(frost.get("recovery_seconds", 5.0)),
                    "damage_interval_seconds": float(frost.get("damage_interval_seconds", 2.5)),
                    "temperature": float(frost.get("temperature", -42.0)),
                    "control_activate_at": float(frost.get("control_activate_at", -30.0)),
                    "control_release_at": float(frost.get("control_release_at", -20.0)),
                })
        result["base_light_segments"] = [
            dict(item) for item in runtime.get("base_light_segments", ())
            if isinstance(item, Mapping)
        ]
        result["aligned_light_segments"] = [
            dict(item) for item in runtime.get("aligned_light_segments", ())
            if isinstance(item, Mapping)
        ]
    elif kind == "smoker_fields":
        period = float(runtime.get("phase_period_seconds", 4.2))
        active_seconds = float(runtime.get("phase_active_seconds", 1.8))
        for raw in runtime.get("current_regions", ()):
            if not isinstance(raw, Mapping):
                continue
            result["phased_currents"].append({
                **dict(raw),
                "phase_period_seconds": period,
                "phase_active_seconds": active_seconds,
            })
        result["thermal_fields"] = [
            dict(item) for item in runtime.get("thermal_fields", ())
            if isinstance(item, Mapping)
        ]
        origin = runtime.get("pressure_origin", (2180.0, 345.0))
        if isinstance(origin, (list, tuple)) and len(origin) == 2:
            result["pressure_pulses"].append({
                "id": "smoker-pressure-pulse",
                "x": float(origin[0]), "y": float(origin[1]),
                "range": float(runtime.get("pressure_range", 720.0)),
                "half_angle": float(runtime.get("pressure_half_angle", 0.42)),
                "impulse": float(runtime.get("pressure_impulse", 320.0)),
                "warning_seconds": float(runtime.get("pressure_warning_seconds", 0.35)),
                "cooldown_seconds": float(runtime.get("pressure_cooldown_seconds", 1.8)),
                "pulse_seconds": float(runtime.get("pulse_seconds", 0.26)),
                "device_id": "smoker-burst-valve",
            })
    elif kind == "world_tree_roots":
        root_objects = runtime.get("root_objects", {})
        gates = {
            "west": runtime.get("west_weight_gate", ()),
            "east": runtime.get("east_weight_gate", ()),
        }
        if isinstance(root_objects, Mapping):
            for position_key in ("west", "east"):
                root = root_objects.get(position_key)
                if not isinstance(root, Mapping):
                    continue
                start = root.get("start", (0.0, 0.0))
                stops = root.get("stops", ())
                target = stops[int(root.get("target_stop", 1))] if (
                    isinstance(stops, (list, tuple))
                    and len(stops) > int(root.get("target_stop", 1))
                ) else start
                bounds = root.get("bounds", (0.0, 0.0, 1.0, 1.0))
                size = root.get("object_size", (52.0, 42.0))
                plate = root.get("plate_bounds", (0.0, 0.0, 1.0, 1.0))
                if not all(isinstance(value, (list, tuple)) and len(value) == length
                           for value, length in ((start, 2), (target, 2), (bounds, 4), (size, 2), (plate, 4))):
                    continue
                result["root_weights"].append({
                    "id": f"{position_key}-root-weight",
                    "position_key": position_key,
                    "object_id": str(root.get("id", "")),
                    "plate_id": str(root.get("plate_id", "")),
                    "x": float(start[0]) - float(size[0]) / 2.0, "y": float(start[1]) - float(size[1]) / 2.0,
                    "w": float(size[0]), "h": float(size[1]),
                    "start_x": float(start[0]), "start_y": float(start[1]),
                    "target_x": float(target[0]), "target_y": float(target[1]),
                    "min_x": float(bounds[0]), "max_x": float(bounds[1]),
                    "min_y": float(bounds[2]), "max_y": float(bounds[3]),
                    "plate_x": float(plate[0]), "plate_y": float(plate[1]),
                    "plate_w": float(plate[2]), "plate_h": float(plate[3]),
                    "target_stop": int(root.get("target_stop", 1)),
                    "snap_radius": float(root.get("snap_radius", 34.0)),
                    "movement_speed": float(runtime.get("weight_speed", 220.0)),
                    "gate": [dict(item) for item in gates[position_key] if isinstance(item, Mapping)],
                })
        result["mirror_requirements"] = [
            dict(item) for item in runtime.get("mirror_gate", ()) if isinstance(item, Mapping)
        ]
    elif kind == "ragnarok_sanctum":
        root_objects = runtime.get("root_objects", {})
        root = root_objects.get("anchor") if isinstance(root_objects, Mapping) else None
        if isinstance(root, Mapping):
            start = root.get("start", runtime.get("anchor_start", (3000.0, 345.0)))
            stops = root.get("stops", ())
            target = stops[-1] if isinstance(stops, (list, tuple)) and stops else (
                float(runtime.get("anchor_target_x", 3400.0)), float(start[1])
            )
            bounds = root.get("bounds", (2940.0, 3400.0, 295.0, 425.0))
            size = root.get("object_size", (56.0, 46.0))
            plate = root.get("plate_bounds", (3346.0, 319.0, 108.0, 52.0))
            result["anchors"].append({
                "id": "world-root-anchor",
                "object_id": str(root.get("id", "root-anchor")),
                "plate_id": str(root.get("plate_id", "root-cradle")),
                "x": float(start[0]) - float(size[0]) / 2.0, "y": float(start[1]) - float(size[1]) / 2.0,
                "w": float(size[0]), "h": float(size[1]),
                "start_x": float(start[0]), "start_y": float(start[1]),
                "target_x": float(target[0]), "target_y": float(target[1]),
                "min_x": float(bounds[0]), "max_x": float(bounds[1]),
                "min_y": float(bounds[2]), "max_y": float(bounds[3]),
                "plate_x": float(plate[0]), "plate_y": float(plate[1]),
                "plate_w": float(plate[2]), "plate_h": float(plate[3]),
                "target_stop": int(root.get("target_stop", 1)),
                "snap_radius": float(root.get("snap_radius", 34.0)),
                "movement_speed": float(runtime.get("anchor_speed", 220.0)),
                "gate": [{"id": "root-valve", "state": True}],
            })
    return result


def _campaign_optical_network(kind: str) -> dict[str, Any] | None:
    """Return campaign optical paths as ordinary, editable light-network nodes."""
    if kind == "kelp_cathedral_sequence":
        return {
            "maxBounces": 4, "maxSegments": 16, "obstacles": [],
            "sources": [{
                "id": "tide-lantern", "x": 470.0, "y": 205.0,
                "direction": [540.0, 125.0], "maxDistance": 1800.0,
                "color": "#a7f2ce", "requires": [{"id": "tide-valve", "state": True}],
            }],
            "mirrors": [{
                "deviceId": "tide-deflector", "x": 1010.0, "y": 330.0, "radius": 28.0,
                "normals": [[0.994, 0.114], [-0.114, 0.994], [-0.994, -0.114], [0.114, -0.994]],
            }],
            "prisms": [],
            "receivers": [{"id": "tide-receiver", "x": 1580.0, "y": 330.0, "radius": 28.0}],
        }
    if kind == "aurora_vault":
        return {
            "maxBounces": 4, "maxSegments": 16, "obstacles": [],
            "sources": [{
                "id": "vault-lantern", "x": 3400.0, "y": 205.0,
                "direction": [650.0, 125.0], "maxDistance": 1800.0,
                "color": "#e8fbff",
            }],
            "mirrors": [{
                "deviceId": "prism-wheel", "x": 4050.0, "y": 330.0, "radius": 28.0,
                "normals": [[0.995, 0.095], [0.095, -0.995], [-0.095, 0.995], [-0.995, -0.095]],
            }],
            "prisms": [{
                "id": "vault-aurora-splitter", "x": 4300.0, "y": 330.0, "radius": 22.0,
                "outputs": [
                    {"angle": -0.17, "color": "#62e7ff", "intensity": 0.5},
                    {"angle": 0.17, "color": "#ffb45e", "intensity": 0.5},
                ],
            }],
            "receivers": [
                {"id": "aurora-prism", "x": 4600.0, "y": 250.0, "radius": 28.0, "color": "#62e7ff"},
                {"id": "aurora-ice-prism", "x": 4600.0, "y": 410.0, "radius": 28.0, "color": "#ffb45e"},
            ],
        }
    return None


def _validate_campaign_provenance(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate compact provenance and report source behaviours still snapshot-only."""
    raw = data.get("campaign_provenance")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        provenance = _mapping(raw, "campaign_provenance")
        if type(provenance.get("schema_version")) is not int or provenance.get("schema_version") != 1:
            issues.append(ValidationIssue(
                "error", "campaign_provenance.schema_version must be 1",
                "campaign_provenance",
            ))
        level_number = provenance.get("campaign_level")
        if type(level_number) is not int or not 1 <= level_number <= 21:
            issues.append(ValidationIssue(
                "error", "campaign_provenance.campaign_level must be between 1 and 21",
                "campaign_provenance",
            ))
            return issues
        digest = provenance.get("level_module_sha256")
        if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            issues.append(ValidationIssue(
                "error", "campaign_provenance.level_module_sha256 must be a lowercase SHA-256 digest",
                "campaign_provenance",
            ))
        if level_number not in CAMPAIGN_MECHANIC_COVERAGE:
            issues.append(ValidationIssue(
                "warning",
                f"Campaign level {level_number} has no source-to-typed mechanic coverage row.",
                "campaign_provenance",
            ))
        for behaviour in CAMPAIGN_MECHANIC_SNAPSHOT_ONLY.get(level_number, ()):
            issues.append(ValidationIssue(
                "warning",
                f"Campaign level {level_number} has source-authored behaviour with no typed section: {behaviour}. The legacy source snapshot is not included in new imports.",
                "campaign_provenance",
            ))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "campaign_provenance"))
    return issues


def _validate_campaign_mechanics(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate the integrity envelope without importing or executing its source."""
    raw = data.get("campaign_mechanics")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        mechanics = _mapping(raw, "campaign_mechanics")
        if type(mechanics.get("schema_version")) is not int or mechanics.get("schema_version") != 1:
            issues.append(ValidationIssue(
                "error", "campaign_mechanics.schema_version must be 1", "campaign_mechanics"
            ))
        level_number = mechanics.get("campaign_level")
        if type(level_number) is not int or not 1 <= level_number <= 21:
            issues.append(ValidationIssue(
                "error", "campaign_mechanics.campaign_level must be between 1 and 21",
                "campaign_mechanics",
            ))
        modules = _sequence(mechanics.get("source_modules"), "campaign_mechanics.source_modules")
        seen: set[str] = set()
        for index, raw_module in enumerate(modules):
            module = _mapping(raw_module, f"campaign_mechanics.source_modules[{index}]")
            module_path = _required_text(
                module, "path", f"campaign_mechanics.source_modules[{index}].path"
            )
            if module_path in seen:
                issues.append(ValidationIssue(
                    "error", f"duplicate preserved source module {module_path!r}", module_path
                ))
            seen.add(module_path)
            if Path(module_path).name != module_path or not module_path.endswith(".py"):
                issues.append(ValidationIssue(
                    "error", f"unsafe preserved source module path {module_path!r}", module_path
                ))
            source = module.get("source")
            digest = module.get("sha256")
            if not isinstance(source, str) or not isinstance(digest, str):
                issues.append(ValidationIssue(
                    "error", f"preserved source module {module_path!r} needs source and sha256",
                    module_path,
                ))
                continue
            actual = hashlib.sha256(source.encode("utf-8")).hexdigest()
            if actual != digest:
                issues.append(ValidationIssue(
                    "error", f"preserved source checksum mismatch for {module_path!r}",
                    module_path,
                ))
        if not modules:
            issues.append(ValidationIssue(
                "error", "campaign_mechanics must preserve at least one source module",
                "campaign_mechanics",
            ))
        issues.append(ValidationIssue(
            "warning",
            "Legacy campaign_mechanics source snapshot is retained for compatibility only; its Python text is never executed.",
            "campaign_mechanics",
        ))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "campaign_mechanics"))
    return issues

def _validate_authored_puzzle(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Check the data-only authored puzzle inventory and its references."""
    raw = data.get("authored_puzzle")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        snapshot = _mapping(raw, "authored_puzzle")
        if type(snapshot.get("schema_version")) is not int or snapshot.get("schema_version") != 1:
            issues.append(ValidationIssue("error", "authored_puzzle.schema_version must be 1"))
        level = snapshot.get("campaign_level")
        if type(level) is not int or not 1 <= level <= 21:
            issues.append(ValidationIssue("error", "authored_puzzle.campaign_level must be 1–21"))
        devices = _sequence(snapshot.get("devices"), "authored_puzzle.devices")
        ids: set[str] = set()
        for index, raw_device in enumerate(devices):
            device = _mapping(raw_device, f"authored_puzzle.devices[{index}]")
            device_id = _required_text(device, "id", f"authored_puzzle.devices[{index}].id")
            if device_id in ids:
                issues.append(ValidationIssue("error", f"duplicate authored device id {device_id!r}", device_id))
            ids.add(device_id)
            _required_text(device, "label", f"{device_id}.label")
            _number(device.get("x"), f"{device_id}.x")
            _number(device.get("y"), f"{device_id}.y")
            if type(device.get("hidden", False)) is not bool or type(device.get("shootable", False)) is not bool:
                issues.append(ValidationIssue("error", f"{device_id} visibility and shootable flags must be boolean", device_id))
        states = _mapping(snapshot.get("initial_states"), "authored_puzzle.initial_states")
        _mapping(snapshot.get("settings"), "authored_puzzle.settings")
        _mapping(snapshot.get("module_constants"), "authored_puzzle.module_constants")
        for device_id, state in states.items():
            if not isinstance(device_id, str) or type(state) not in (bool, int):
                issues.append(ValidationIssue("error", "authored_puzzle.initial_states must map IDs to boolean/integer states"))
        for index, requirement in enumerate(_sequence(snapshot.get("required_states", []), "authored_puzzle.required_states")):
            item = _mapping(requirement, f"authored_puzzle.required_states[{index}]")
            required_id = _required_text(item, "id", f"authored_puzzle.required_states[{index}].id")
            if required_id not in states or type(item.get("state")) not in (bool, int):
                issues.append(ValidationIssue("error", f"invalid authored required state for {required_id!r}", required_id))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "authored_puzzle"))
    return issues


def _validate_movable_fields(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate magnetic-field controllers and movable-object references."""
    raw = data.get("movable_fields")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        fields = _sequence(raw, "movable_fields")
        if len(fields) > 128:
            issues.append(ValidationIssue("error", "movable_fields supports at most 128 fields"))
        object_ids = {
            str(item.get("id")) for item in _sequence(data.get("movable_objects", []), "movable_objects")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        seen: set[str] = set()
        for index, raw_field in enumerate(fields):
            item = _mapping(raw_field, f"movable_fields[{index}]")
            field_id = _required_text(item, "id", f"movable_fields[{index}].id")
            if field_id in seen:
                issues.append(ValidationIssue("error", f"duplicate movable field id {field_id!r}", field_id))
            seen.add(field_id)
            controller = _required_text(item, "controller_id", f"{field_id}.controller_id")
            if controller not in device_ids:
                issues.append(ValidationIssue("error", f"{field_id} references missing controller {controller!r}", field_id))
            for key in ("x", "y"):
                _number(item.get(key), f"{field_id}.{key}")
            _number(item.get("radius"), f"{field_id}.radius", minimum=1)
            _number(item.get("strength"), f"{field_id}.strength", minimum=0)
            _number(item.get("stop_radius", 18), f"{field_id}.stop_radius", minimum=0)
            targets = _sequence(item.get("object_ids"), f"{field_id}.object_ids")
            if not targets:
                issues.append(ValidationIssue("error", f"{field_id}.object_ids must not be empty", field_id))
            if len(set(str(target) for target in targets)) != len(targets):
                issues.append(ValidationIssue("error", f"{field_id}.object_ids contains duplicates", field_id))
            for target in targets:
                if not isinstance(target, str) or target not in object_ids:
                    issues.append(ValidationIssue("error", f"{field_id} references missing movable object {target!r}", field_id))
            requirements = _sequence(item.get("requires", []), f"{field_id}.requires")
            if len(requirements) > 32:
                issues.append(ValidationIssue("error", f"{field_id} has more than 32 activation dependencies", field_id))
            seen_requirements: set[str] = set()
            for requirement_index, raw_requirement in enumerate(requirements):
                requirement = _mapping(raw_requirement, f"{field_id}.requires[{requirement_index}]")
                dependency_id = _required_text(
                    requirement, "id", f"{field_id}.requires[{requirement_index}].id"
                )
                expected = requirement.get("state", True)
                if dependency_id not in device_ids:
                    issues.append(ValidationIssue(
                        "error", f"{field_id} activation dependency references missing device {dependency_id!r}", field_id
                    ))
                if type(expected) not in (bool, int):
                    issues.append(ValidationIssue(
                        "error", f"{field_id} activation dependency state must be boolean or integer", field_id
                    ))
                if dependency_id in seen_requirements:
                    issues.append(ValidationIssue(
                        "error", f"{field_id} repeats activation dependency {dependency_id!r}", field_id
                    ))
                seen_requirements.add(dependency_id)
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "movable_fields"))
    return issues


def _validate_movable_objects(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate declarative movable-object geometry before runtime construction."""
    raw = data.get("movable_objects")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        objects = _sequence(raw, "movable_objects")
        if len(objects) > 128:
            issues.append(ValidationIssue("error", "movable_objects supports at most 128 objects"))
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        seen: set[str] = set()
        for index, raw_object in enumerate(objects):
            item = _mapping(raw_object, f"movable_objects[{index}]")
            object_id = _required_text(item, "id", f"movable_objects[{index}].id")
            if object_id in seen:
                issues.append(ValidationIssue("error", f"duplicate movable object id {object_id!r}", object_id))
            seen.add(object_id)
            for key in ("x", "y"):
                _number(item.get(key), f"{object_id}.{key}")
            for key in ("w", "h"):
                if _number(item.get(key), f"{object_id}.{key}", minimum=0) <= 0:
                    issues.append(ValidationIssue("error", f"{object_id}.{key} must be positive", object_id))
            bounds = _sequence(item.get("bounds"), f"{object_id}.bounds")
            if len(bounds) != 4:
                issues.append(ValidationIssue("error", f"{object_id}.bounds must be [min_x,max_x,min_y,max_y]", object_id))
                min_x = max_x = min_y = max_y = 0.0
            else:
                min_x, max_x, min_y, max_y = (_number(value, f"{object_id}.bounds[{axis}]") for axis, value in enumerate(bounds))
                if min_x > max_x or min_y > max_y:
                    issues.append(ValidationIssue("error", f"{object_id}.bounds minimums must not exceed maximums", object_id))
                if not (min_x <= float(item["x"]) <= max_x and min_y <= float(item["y"]) <= max_y):
                    issues.append(ValidationIssue("error", f"{object_id} start position must be inside its bounds", object_id))
            stops = _sequence(item.get("stops", []), f"{object_id}.stops")
            if len(stops) > 64:
                issues.append(ValidationIssue("error", f"{object_id} supports at most 64 authored stops", object_id))
            for stop_index, raw_stop in enumerate(stops):
                stop = _sequence(raw_stop, f"{object_id}.stops[{stop_index}]")
                if len(stop) != 2:
                    issues.append(ValidationIssue("error", f"{object_id}.stops[{stop_index}] must be [x,y]", object_id))
                    continue
                sx = _number(stop[0], f"{object_id}.stops[{stop_index}].x")
                sy = _number(stop[1], f"{object_id}.stops[{stop_index}].y")
                if len(bounds) == 4 and not (min_x <= sx <= max_x and min_y <= sy <= max_y):
                    issues.append(ValidationIssue("error", f"{object_id}.stops[{stop_index}] is outside object bounds", object_id))
            _number(item.get("snap_radius", 34), f"{object_id}.snap_radius", minimum=0)
            tags = _sequence(item.get("field_response_tags", []), f"{object_id}.field_response_tags")
            if any(not isinstance(tag, str) or not tag.strip() for tag in tags):
                issues.append(ValidationIssue("error", f"{object_id}.field_response_tags must contain non-empty strings", object_id))
            requirements = _sequence(item.get("requires", []), f"{object_id}.requires")
            if len(requirements) > 32:
                issues.append(ValidationIssue("error", f"{object_id} has more than 32 movement prerequisites", object_id))
            seen_requirements: set[str] = set()
            for requirement_index, raw_requirement in enumerate(requirements):
                requirement = _mapping(raw_requirement, f"{object_id}.requires[{requirement_index}]")
                dependency_id = _required_text(
                    requirement, "id", f"{object_id}.requires[{requirement_index}].id"
                )
                expected = requirement.get("state", True)
                if type(expected) not in (bool, int):
                    issues.append(ValidationIssue(
                        "error", f"{object_id} movement prerequisite state must be boolean or integer",
                        object_id,
                    ))
                if dependency_id in seen_requirements:
                    issues.append(ValidationIssue(
                        "error", f"{object_id} repeats movement prerequisite {dependency_id!r}",
                        object_id,
                    ))
                seen_requirements.add(dependency_id)
                if dependency_id not in device_ids:
                    issues.append(ValidationIssue(
                        "error", f"{object_id} references missing movement prerequisite device {dependency_id!r}",
                        object_id,
                    ))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "movable_objects"))
    return issues

def _validate_puzzle_devices(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate editable, data-only puzzle devices and their state dependencies."""
    raw_devices = data.get("puzzle_devices")
    if raw_devices is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        movable_objects = _sequence(data.get("movable_objects", []), "movable_objects")
        movable_ids = {
            str(item.get("id")) for item in movable_objects
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        movable_stop_counts = {
            str(item.get("id")): len(item.get("stops", []))
            for item in movable_objects
            if isinstance(item, Mapping)
            and isinstance(item.get("id"), str)
            and isinstance(item.get("stops", []), list)
        }
        devices = _sequence(raw_devices, "puzzle_devices")
        if len(devices) > 256:
            issues.append(ValidationIssue("error", "puzzle_devices supports at most 256 devices"))
        ids: set[str] = set()
        normalized: list[tuple[str, Any, list[Any]]] = []
        for index, raw in enumerate(devices):
            device = _mapping(raw, f"puzzle_devices[{index}]")
            device_id = _required_text(device, "id", f"puzzle_devices[{index}].id")
            if device_id in ids:
                issues.append(ValidationIssue("error", f"duplicate puzzle device id {device_id!r}", device_id))
            ids.add(device_id)
            _required_text(device, "label", f"{device_id}.label")
            _number(device.get("x"), f"{device_id}.x")
            _number(device.get("y"), f"{device_id}.y")
            radius = _number(device.get("interaction_radius", 112), f"{device_id}.interaction_radius", minimum=1)
            state = device.get("initial_state", False)
            if type(state) not in (bool, int):
                issues.append(ValidationIssue("error", f"{device_id}.initial_state must be a boolean or integer", device_id))
            required = device.get("required", True)
            if type(required) is not bool:
                issues.append(ValidationIssue("error", f"{device_id}.required must be a boolean", device_id))
            sonar_reveal = device.get("sonar_reveal", True)
            if type(sonar_reveal) is not bool:
                issues.append(ValidationIssue("error", f"{device_id}.sonar_reveal must be a boolean", device_id))
            state_cycle = device.get("state_cycle")
            if state_cycle is not None:
                if type(state_cycle) is not int or not 2 <= state_cycle <= 16:
                    issues.append(ValidationIssue("error", f"{device_id}.state_cycle must be an integer from 2 to 16", device_id))
                elif type(state) is not int or not 0 <= state < state_cycle:
                    issues.append(ValidationIssue("error", f"{device_id}.initial_state must be within its state cycle", device_id))
            transitions = _sequence(device.get("transitions", []), f"{device_id}.transitions")
            if len(transitions) > 16:
                issues.append(ValidationIssue("error", f"{device_id} supports at most 16 timed transitions", device_id))
            seen_transition_states: set[tuple[str, Any]] = set()
            for transition_index, raw_transition in enumerate(transitions):
                transition = _mapping(raw_transition, f"{device_id}.transitions[{transition_index}]")
                from_state = transition.get("from_state")
                to_state = transition.get("to_state")
                if type(from_state) not in (bool, int) or type(to_state) not in (bool, int):
                    issues.append(ValidationIssue("error", f"{device_id} transition states must be boolean or integer", device_id))
                if type(from_state) in (bool, int) and type(to_state) in (bool, int) and type(from_state) is type(to_state) and from_state == to_state:
                    issues.append(ValidationIssue("error", f"{device_id} transition must change state", device_id))
                if type(from_state) in (bool, int):
                    state_key = (type(from_state).__name__, from_state)
                    if state_key in seen_transition_states:
                        issues.append(ValidationIssue("error", f"{device_id} has multiple transitions from the same state", device_id))
                    seen_transition_states.add(state_key)
                delay = _number(transition.get("after_seconds"), f"{device_id}.transitions[{transition_index}].after_seconds", minimum=0.1)
                if delay > 600:
                    issues.append(ValidationIssue("error", f"{device_id} transition delay cannot exceed 600 seconds", device_id))
            dependencies = _sequence(device.get("requires", []), f"{device_id}.requires")
            if len(dependencies) > 32:
                issues.append(ValidationIssue("error", f"{device_id} has more than 32 dependencies", device_id))
            normalized.append((device_id, state, dependencies))
        dependency_graph: dict[str, set[str]] = {device_id: set() for device_id in ids}
        for device_id, _, dependencies in normalized:
            seen_dependencies: set[str] = set()
            for index, raw_dependency in enumerate(dependencies):
                dependency = _mapping(raw_dependency, f"{device_id}.requires[{index}]")
                dependency_id = _required_text(dependency, "id", f"{device_id}.requires[{index}].id")
                expected = dependency.get("state", True)
                if dependency_id.startswith("object:"):
                    if type(expected) is not int or expected < 0:
                        issues.append(ValidationIssue("error", f"{device_id} movable-object dependency state must be a non-negative integer stop index", device_id))
                elif type(expected) not in (bool, int):
                    issues.append(ValidationIssue("error", f"{device_id} dependency state must be a boolean or integer", device_id))
                if dependency_id == device_id:
                    issues.append(ValidationIssue("error", f"{device_id} cannot depend on itself", device_id))
                if dependency_id in seen_dependencies:
                    issues.append(ValidationIssue("error", f"{device_id} repeats dependency {dependency_id!r}", device_id))
                seen_dependencies.add(dependency_id)
                if dependency_id.startswith("object:"):
                    object_id = dependency_id.removeprefix("object:")
                    if not object_id:
                        issues.append(ValidationIssue("error", f"{device_id} has an empty movable-object dependency ID", device_id))
                    elif object_id not in movable_ids:
                        issues.append(ValidationIssue("error", f"{device_id} references missing movable object {object_id!r}", device_id))
                    elif type(expected) is int and expected >= movable_stop_counts.get(object_id, 0):
                        issues.append(ValidationIssue(
                            "error",
                            f"{device_id} references stop index {expected} outside movable object {object_id!r}",
                            device_id,
                        ))
                elif dependency_id not in ids:
                    issues.append(ValidationIssue("error", f"{device_id} references missing puzzle device {dependency_id!r}", device_id))
                else:
                    dependency_graph[device_id].add(dependency_id)

        # Dependencies are evaluated as a prerequisite graph. A cycle means
        # no device in that loop can become interactable from a valid initial state.
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(device_id: str) -> None:
            if device_id in visited:
                return
            if device_id in visiting:
                issues.append(ValidationIssue(
                    "error", f"puzzle device dependency cycle includes {device_id!r}", device_id
                ))
                return
            visiting.add(device_id)
            for dependency_id in dependency_graph.get(device_id, ()):
                visit(dependency_id)
            visiting.remove(device_id)
            visited.add(device_id)

        for device_id in dependency_graph:
            visit(device_id)
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "puzzle_devices"))
    return issues


def _validate_current_zones(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate rectangular player-current zones and their puzzle-state gates."""
    raw = data.get("current_zones")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        zones = _sequence(raw, "current_zones")
        if len(zones) > 128:
            issues.append(ValidationIssue("error", "current_zones supports at most 128 zones"))
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        seen: set[str] = set()
        for index, raw_zone in enumerate(zones):
            zone = _mapping(raw_zone, f"current_zones[{index}]")
            zone_id = _required_text(zone, "id", f"current_zones[{index}].id")
            if zone_id in seen:
                issues.append(ValidationIssue("error", f"duplicate current zone id {zone_id!r}", zone_id))
            seen.add(zone_id)
            for key in ("x", "y", "flow_x", "flow_y"):
                _number(zone.get(key), f"{zone_id}.{key}")
            for key in ("w", "h"):
                if _number(zone.get(key), f"{zone_id}.{key}", minimum=0) <= 0:
                    issues.append(ValidationIssue("error", f"{zone_id}.{key} must be positive", zone_id))
            mode = zone.get("mode", "center")
            if mode not in {"center", "overlap"}:
                issues.append(ValidationIssue("error", f"{zone_id}.mode must be center or overlap", zone_id))
            _number(zone.get("surf_multiplier", 1.0), f"{zone_id}.surf_multiplier", minimum=0.1, maximum=5.0)
            exclusions = _sequence(zone.get("exclusions", []), f"{zone_id}.exclusions")
            if len(exclusions) > 32:
                issues.append(ValidationIssue("error", f"{zone_id} supports at most 32 exclusion rectangles", zone_id))
            for exclusion_index, raw_exclusion in enumerate(exclusions):
                exclusion = _sequence(raw_exclusion, f"{zone_id}.exclusions[{exclusion_index}]")
                if len(exclusion) != 4:
                    raise LevelFileError(f"{zone_id}.exclusions[{exclusion_index}] must be [x,y,width,height]")
                _number(exclusion[0], f"{zone_id}.exclusions[{exclusion_index}].x")
                _number(exclusion[1], f"{zone_id}.exclusions[{exclusion_index}].y")
                _number(exclusion[2], f"{zone_id}.exclusions[{exclusion_index}].width", minimum=0.001)
                _number(exclusion[3], f"{zone_id}.exclusions[{exclusion_index}].height", minimum=0.001)
            seen_requirements: set[str] = set()
            requirements = _sequence(zone.get("requires", []), f"{zone_id}.requires")
            if len(requirements) > 32:
                issues.append(ValidationIssue("error", f"{zone_id} has more than 32 activation dependencies", zone_id))
            for requirement_index, raw_requirement in enumerate(requirements):
                dependency = _mapping(raw_requirement, f"{zone_id}.requires[{requirement_index}]")
                dependency_id = _required_text(
                    dependency, "id", f"{zone_id}.requires[{requirement_index}].id"
                )
                if dependency_id not in device_ids:
                    issues.append(ValidationIssue("error", f"{zone_id} references missing puzzle device {dependency_id!r}", zone_id))
                if type(dependency.get("state", True)) not in (bool, int):
                    issues.append(ValidationIssue(
                        "error", f"{zone_id} required state must be boolean or integer", zone_id
                    ))
                if dependency_id in seen_requirements:
                    issues.append(ValidationIssue(
                        "error", f"{zone_id} repeats activation dependency {dependency_id!r}", zone_id
                    ))
                seen_requirements.add(dependency_id)
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "current_zones"))
    return issues
def _validate_ecosystem_fields(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate typed ecosystem-field definitions and their source-device links."""
    raw = data.get("ecosystem_fields")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        from .ecosystem_fields import FieldSpec
        fields = _sequence(raw, "ecosystem_fields")
        if len(fields) > 128:
            issues.append(ValidationIssue("error", "ecosystem_fields supports at most 128 fields"))
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        seen: set[str] = set()
        for index, raw_field in enumerate(fields):
            item = _mapping(raw_field, f"ecosystem_fields[{index}]")
            field_id = _required_text(item, "id", f"ecosystem_fields[{index}].id")
            if field_id in seen:
                issues.append(ValidationIssue("error", f"duplicate ecosystem field id {field_id!r}", f"ecosystem_fields.{field_id}"))
            seen.add(field_id)
            try:
                field = FieldSpec.from_mapping(item)
                if field.source_id and field.source_id not in device_ids:
                    issues.append(ValidationIssue("error", f"{field_id} references missing source device {field.source_id!r}", f"ecosystem_fields.{field_id}"))
                if field.source_id and type(field.source_value) not in (bool, int):
                    issues.append(ValidationIssue(
                        "error", f"{field_id} source_value must match a boolean or integer puzzle-device state",
                        f"ecosystem_fields.{field_id}",
                    ))
                if field.when and field.when[0] not in device_ids:
                    issues.append(ValidationIssue("error", f"{field_id} references missing condition device {field.when[0]!r}", f"ecosystem_fields.{field_id}"))
                if field.when and type(field.when[1]) not in (bool, int):
                    issues.append(ValidationIssue(
                        "error", f"{field_id} condition value must match a boolean or integer puzzle-device state",
                        f"ecosystem_fields.{field_id}",
                    ))
                required_tag = {
                    "attract": "attractible", "repel": "repellible",
                    "flee_light": "flee_light", "lure": "lureable",
                }[field.type]
                # School/companion ecosystem fields target living actors rather
                # than movable_objects. Their compatibility is checked by the
                # school/companion profile validators and runtime adapters.
                has_living_targets = isinstance(data.get("objective"), Mapping) and (
                    isinstance(data["objective"].get("school"), Mapping)
                    or isinstance(data["objective"].get("companion"), Mapping)
                )
                compatible_targets = [
                    item for item in _sequence(data.get("movable_objects", []), "movable_objects")
                    if isinstance(item, Mapping)
                    and required_tag in item.get("field_response_tags", [])
                    and bool(set(item.get("field_response_tags", [])) & set(field.targets))
                ]
                if not compatible_targets and not has_living_targets:
                    issues.append(ValidationIssue("error", f"{field_id} has no movable object with compatible response tags", f"ecosystem_fields.{field_id}"))
            except (TypeError, ValueError, KeyError) as exc:
                issues.append(ValidationIssue("error", f"invalid ecosystem field: {exc}", f"ecosystem_fields.{field_id}"))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "ecosystem_fields"))
    return issues


def _validate_echo_surfaces(data: Mapping[str, Any]) -> list[ValidationIssue]:
    raw = data.get("echo_surfaces")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        surfaces = _sequence(raw, "echo_surfaces")
        if len(surfaces) > 128:
            issues.append(ValidationIssue("error", "echo_surfaces supports at most 128 surfaces"))
        seen: set[str] = set()
        for index, raw_surface in enumerate(surfaces):
            surface = _mapping(raw_surface, f"echo_surfaces[{index}]")
            surface_id = _required_text(surface, "id", f"echo_surfaces[{index}].id")
            if surface_id in seen:
                issues.append(ValidationIssue("error", f"duplicate echo surface id {surface_id!r}", surface_id))
            seen.add(surface_id)
            for key in ("x", "y"): _number(surface.get(key), f"{surface_id}.{key}")
            for key in ("w", "h"): _number(surface.get(key), f"{surface_id}.{key}", minimum=0.001)
            if surface.get("material") not in {"stone", "hollow", "absorbing", "crystal", "soft"}:
                issues.append(ValidationIssue("error", f"{surface_id} has unsupported echo material", surface_id))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "echo_surfaces"))
    return issues

def _validate_gravity_fields(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate bounded, state-gated radial gravity fields."""
    raw = data.get("gravity_fields")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        fields = _sequence(raw, "gravity_fields")
        if len(fields) > 32:
            issues.append(ValidationIssue("error", "gravity_fields supports at most 32 fields"))
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping)
        }
        seen: set[str] = set()
        for index, raw_field in enumerate(fields):
            field = _mapping(raw_field, f"gravity_fields[{index}]")
            field_id = _required_text(field, "id", f"gravity_fields[{index}].id")
            if field_id in seen:
                issues.append(ValidationIssue("error", f"duplicate gravity field id {field_id!r}", field_id))
            seen.add(field_id)
            _number(field.get("x"), f"{field_id}.x")
            _number(field.get("y"), f"{field_id}.y")
            _number(field.get("radius"), f"{field_id}.radius", minimum=1.0, maximum=5000.0)
            _number(field.get("strength"), f"{field_id}.strength", minimum=0.0, maximum=2000.0)
            _number(field.get("stop_radius", 0.0), f"{field_id}.stop_radius", minimum=0.0, maximum=5000.0)
            if float(field.get("stop_radius", 0.0)) >= float(field.get("radius", 1.0)):
                issues.append(ValidationIssue("error", f"{field_id}.stop_radius must be smaller than radius", field_id))
            for key, default in (
                ("gate_device", None), ("polarity_device", None),
            ):
                device_id = field.get(key, default)
                if device_id is not None:
                    device_id = _required_text(field, key, f"{field_id}.{key}")
                    if device_id not in device_ids:
                        issues.append(ValidationIssue("error", f"{field_id} references missing puzzle device {device_id!r}", field_id))
            for key in ("gate_state", "attract_state", "repel_state"):
                if key in field and type(field[key]) not in (bool, int):
                    issues.append(ValidationIssue("error", f"{field_id}.{key} must be boolean or integer", field_id))
            if field.get("attract_state", 1) == field.get("repel_state", 2):
                issues.append(ValidationIssue("error", f"{field_id} attract and repel states must differ", field_id))
            for key, default, minimum, maximum in (
                ("max_vx", 500.0, 1.0, 2000.0),
                ("max_vy", 500.0, 1.0, 2000.0),
                ("max_delta_time", 0.1, 0.001, 0.2),
            ):
                _number(field.get(key, default), f"{field_id}.{key}", minimum=minimum, maximum=maximum)
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "gravity_fields"))
    return issues




def _validate_predator_prey(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate the versioned custom-level predator/prey profile and its references."""
    raw = data.get("predator_prey")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        profile = _mapping(raw, "predator_prey")
        allowed = {
            "schema_version", "bounds", "species", "relationships", "roster",
            "refuges", "occluders", "puzzle_tags", "recovery_targets", "recovery_speed",
        }
        unknown = set(profile) - allowed
        if unknown:
            issues.append(ValidationIssue(
                "error", f"predator_prey has unknown properties: {', '.join(sorted(unknown))}",
                "predator_prey",
            ))
        if type(profile.get("schema_version")) is not int or profile.get("schema_version") != 1:
            issues.append(ValidationIssue(
                "error", "predator_prey.schema_version must be 1", "predator_prey"
            ))
        bounds = _sequence(profile.get("bounds"), "predator_prey.bounds")
        bound_values: tuple[float, ...] = ()
        if len(bounds) != 4:
            issues.append(ValidationIssue(
                "error", "predator_prey.bounds must be [min_x,min_y,max_x,max_y]",
                "predator_prey",
            ))
        else:
            bound_values = tuple(
                _number(value, f"predator_prey.bounds[{index}]")
                for index, value in enumerate(bounds)
            )
            if (
                bound_values[0] < 0 or bound_values[1] < 0
                or bound_values[2] <= bound_values[0]
                or bound_values[3] <= bound_values[1]
                or bound_values[2] > float(data.get("width", 0))
                or bound_values[3] > float(data.get("height", 0))
            ):
                issues.append(ValidationIssue(
                    "error", "predator_prey.bounds must be a positive rectangle inside the level",
                    "predator_prey",
                ))
        species = _sequence(profile.get("species"), "predator_prey.species")
        relationships = _sequence(profile.get("relationships"), "predator_prey.relationships")
        roster = _sequence(profile.get("roster"), "predator_prey.roster")
        if len(species) > 24 or len(relationships) > 32 or len(roster) > 256:
            issues.append(ValidationIssue(
                "error", "predator_prey exceeds species, relationship or roster limits",
                "predator_prey",
            ))
        if not species or not relationships:
            issues.append(ValidationIssue(
                "error", "predator_prey requires at least one species and one hunt relationship",
                "predator_prey",
            ))
        try:
            from .predator_prey import create_species_registry, create_hunt_relationships
            registry = create_species_registry(species)
            parsed_relationships = create_hunt_relationships(relationships, registry)
        except (TypeError, ValueError, KeyError) as exc:
            registry, parsed_relationships = {}, ()
            issues.append(ValidationIssue(
                "error", f"predator_prey definitions: {exc}", "predator_prey"
            ))
        actor_ids: set[str] = set()
        actor_species: dict[str, str] = {}
        for index, raw_actor in enumerate(roster):
            actor = _mapping(raw_actor, f"predator_prey.roster[{index}]")
            actor_allowed = {
                "id", "species_id", "x", "y", "active", "protected", "huntable",
                "group_id", "vx", "vy", "heading",
            }
            actor_unknown = set(actor) - actor_allowed
            if actor_unknown:
                issues.append(ValidationIssue(
                    "error",
                    f"predator_prey.roster[{index}] has unknown properties: {', '.join(sorted(actor_unknown))}",
                    "predator_prey",
                ))
            actor_id = _required_text(actor, "id", f"predator_prey.roster[{index}].id")
            species_id = _required_text(actor, "species_id", f"{actor_id}.species_id")
            if actor_id in actor_ids:
                issues.append(ValidationIssue(
                    "error", f"duplicate predator/prey actor ID {actor_id!r}", actor_id
                ))
            actor_ids.add(actor_id)
            actor_species[actor_id] = species_id
            if species_id not in registry:
                issues.append(ValidationIssue(
                    "error", f"{actor_id} references unknown species {species_id!r}", actor_id
                ))
            if type(actor.get("active")) is not bool:
                issues.append(ValidationIssue("error", f"{actor_id}.active must be boolean", actor_id))
            x = _number(actor.get("x"), f"{actor_id}.x")
            y = _number(actor.get("y"), f"{actor_id}.y")
            for key in ("vx", "vy", "heading"):
                if key in actor:
                    _number(actor[key], f"{actor_id}.{key}")
            if len(bound_values) == 4 and (
                not bound_values[0] <= x <= bound_values[2]
                or not bound_values[1] <= y <= bound_values[3]
            ):
                issues.append(ValidationIssue(
                    "error", f"{actor_id} is outside predator_prey.bounds", actor_id
                ))
            for flag in ("protected", "huntable"):
                if flag in actor and type(actor[flag]) is not bool:
                    issues.append(ValidationIssue("error", f"{actor_id}.{flag} must be boolean", actor_id))
            if actor.get("group_id") is not None and (
                not isinstance(actor["group_id"], str) or not actor["group_id"].strip()
            ):
                issues.append(ValidationIssue("error", f"{actor_id}.group_id must be non-empty text", actor_id))
        devices = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping)
        }
        tags = profile.get("puzzle_tags", [])
        if (
            not isinstance(tags, list)
            or len(tags) > 64
            or any(not isinstance(tag, str) or not tag for tag in tags)
            or len(set(tags)) != len(tags)
        ):
            issues.append(ValidationIssue(
                "error", "predator_prey.puzzle_tags must be a unique array of device IDs",
                "predator_prey",
            ))
        else:
            for tag in tags:
                if tag not in devices:
                    issues.append(ValidationIssue(
                        "error", f"predator_prey references missing puzzle device {tag!r}", "predator_prey"
                    ))
        for relationship in parsed_relationships:
            for tag in relationship.puzzle_tags:
                if tag not in devices:
                    issues.append(ValidationIssue(
                        "error",
                        f"relationship {relationship.id!r} references missing puzzle device {tag!r}",
                        relationship.id,
                    ))
            prey_ids = {
                actor_id for actor_id, species_id in actor_species.items()
                if species_id == relationship.prey_species
            }
            if relationship.enabled and not any(
                species_id == relationship.predator_species for species_id in actor_species.values()
            ):
                issues.append(ValidationIssue(
                    "warning", f"relationship {relationship.id!r} has no authored predator actors",
                    relationship.id,
                ))
            if relationship.prey_recovery == "return_to_school":
                recovery = profile.get("recovery_targets", {})
                if not isinstance(recovery, Mapping) or not prey_ids.issubset(recovery):
                    issues.append(ValidationIssue(
                        "error", f"relationship {relationship.id!r} needs recovery targets for every prey actor",
                        relationship.id,
                    ))
        for label in ("refuges", "occluders"):
            rectangles = _sequence(profile.get(label, []), f"predator_prey.{label}")
            if len(rectangles) > 32:
                issues.append(ValidationIssue(
                    "error", f"predator_prey.{label} supports at most 32 rectangles", "predator_prey"
                ))
            for index, raw_rect in enumerate(rectangles):
                if isinstance(raw_rect, Mapping):
                    rect = [raw_rect.get(key) for key in ("x", "y", "w", "h")]
                    rect_id = raw_rect.get("id")
                    if rect_id is not None and (not isinstance(rect_id, str) or not rect_id.strip()):
                        issues.append(ValidationIssue("error", f"{label}[{index}].id must be non-empty text", "predator_prey"))
                else:
                    rect = _sequence(raw_rect, f"predator_prey.{label}[{index}]")
                if len(rect) != 4:
                    issues.append(ValidationIssue(
                        "error", f"predator_prey.{label}[{index}] must be an [x,y,w,h] rectangle", "predator_prey"
                    ))
                    continue
                rx, ry, rw, rh = (
                    _number(rect[0], f"{label}[{index}].x"),
                    _number(rect[1], f"{label}[{index}].y"),
                    _number(rect[2], f"{label}[{index}].w", minimum=0),
                    _number(rect[3], f"{label}[{index}].h", minimum=0),
                )
                if (
                    rx < 0 or ry < 0 or rw <= 0 or rh <= 0
                    or rx + rw > float(data.get("width", 0))
                    or ry + rh > float(data.get("height", 0))
                ):
                    issues.append(ValidationIssue(
                        "error", f"{label}[{index}] must be a positive rectangle inside the level",
                        "predator_prey",
                    ))
        recovery_targets = profile.get("recovery_targets", {})
        if not isinstance(recovery_targets, Mapping) or len(recovery_targets) > 256:
            issues.append(ValidationIssue(
                "error", "predator_prey.recovery_targets must be an object", "predator_prey"
            ))
        else:
            for actor_id, target in recovery_targets.items():
                species_id = actor_species.get(actor_id)
                if species_id not in registry:
                    issues.append(ValidationIssue(
                        "error", f"recovery target references unknown prey actor {actor_id!r}", "predator_prey"
                    ))
                    continue
                if registry[species_id].ecosystem_role != "prey":
                    issues.append(ValidationIssue(
                        "error", f"recovery target {actor_id!r} is not a prey actor", "predator_prey"
                    ))
                target = _mapping(target, f"predator_prey.recovery_targets.{actor_id}")
                tx = _number(target.get("x"), f"{actor_id}.recovery.x")
                ty = _number(target.get("y"), f"{actor_id}.recovery.y")
                if tx < 0 or ty < 0 or tx > float(data.get("width", 0)) or ty > float(data.get("height", 0)):
                    issues.append(ValidationIssue(
                        "error", f"recovery target for {actor_id!r} is outside the level", actor_id
                    ))
                if len(bound_values) == 4 and (
                    not bound_values[0] <= tx <= bound_values[2]
                    or not bound_values[1] <= ty <= bound_values[3]
                ):
                    issues.append(ValidationIssue(
                        "error", f"recovery target for {actor_id!r} is outside predator_prey.bounds",
                        actor_id,
                    ))
        _number(profile.get("recovery_speed", 90.0), "predator_prey.recovery_speed", minimum=1, maximum=260)
    except (LevelFileError, TypeError, KeyError, ValueError) as exc:
        issues.append(ValidationIssue("error", str(exc), "predator_prey"))
    return issues


def _validate_kelp_fields(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate bounded rectangular kelp growth/entanglement fields."""
    raw = data.get("kelp_fields")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        fields = _sequence(raw, "kelp_fields")
        if len(fields) > 32:
            issues.append(ValidationIssue("error", "kelp_fields supports at most 32 fields"))
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping)
        }
        seen: set[str] = set()
        for index, raw_field in enumerate(fields):
            field = _mapping(raw_field, f"kelp_fields[{index}]")
            field_id = _required_text(field, "id", f"kelp_fields[{index}].id")
            if field_id in seen:
                issues.append(ValidationIssue("error", f"duplicate kelp field id {field_id!r}", field_id))
            seen.add(field_id)
            for key in ("x", "y"):
                _number(field.get(key), f"{field_id}.{key}")
            for key in ("w", "h"):
                _number(field.get(key), f"{field_id}.{key}", minimum=1.0, maximum=2000.0)
            for key, default, minimum, maximum in (
                ("initial_growth", 0.0, 0.0, 1.0),
                ("growth_rate", 0.5, 0.0, 10.0),
                ("entangle_strength", 0.0, 0.0, 5.0),
                ("flow_response", 0.0, 0.0, 5.0),
                ("gate_threshold", 0.94, 0.0, 1.0),
            ):
                _number(field.get(key, default), f"{field_id}.{key}", minimum=minimum, maximum=maximum)
            device_id = _required_text(field, "device_id", f"{field_id}.device_id")
            if device_id not in device_ids:
                issues.append(ValidationIssue("error", f"{field_id} references missing puzzle device {device_id!r}", field_id))
            if "active_value" in field and type(field["active_value"]) not in (bool, int):
                issues.append(ValidationIssue("error", f"{field_id}.active_value must be boolean or integer", field_id))
            gate = field.get("gate")
            if gate is not None:
                values = _sequence(gate, f"{field_id}.gate")
                if len(values) != 4:
                    issues.append(ValidationIssue("error", f"{field_id}.gate must be [x,y,width,height]", field_id))
                else:
                    _number(values[0], f"{field_id}.gate.x")
                    _number(values[1], f"{field_id}.gate.y")
                    _number(values[2], f"{field_id}.gate.w", minimum=1.0)
                    _number(values[3], f"{field_id}.gate.h", minimum=1.0)
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "kelp_fields"))
    return issues


def _validate_moving_platforms(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate bounded moving-platform geometry, basin and current references."""
    raw = data.get("moving_platforms")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        platforms = _sequence(raw, "moving_platforms")
        if len(platforms) > 16:
            issues.append(ValidationIssue("error", "moving_platforms supports at most 16 platforms"))
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping)
        }
        seen: set[str] = set()
        for index, raw_item in enumerate(platforms):
            item = _mapping(raw_item, f"moving_platforms[{index}]")
            object_id = _required_text(item, "id", f"moving_platforms[{index}].id")
            if object_id in seen:
                issues.append(ValidationIssue("error", f"duplicate moving platform id {object_id!r}", object_id))
            seen.add(object_id)
            for key in ("x", "y"):
                _number(item.get(key), f"{object_id}.{key}")
            for key in ("w", "h"):
                _number(item.get(key), f"{object_id}.{key}", minimum=8.0, maximum=512.0)
            min_y = _number(item.get("min_y", item["y"]), f"{object_id}.min_y")
            max_y = _number(item.get("max_y", item["y"]), f"{object_id}.max_y")
            if min_y > max_y or not min_y <= float(item["y"]) <= max_y:
                issues.append(ValidationIssue("error", f"{object_id} vertical bounds are inconsistent", object_id))
            target_x = _number(item.get("target_x"), f"{object_id}.target_x")
            min_x = _number(item.get("min_x", item["x"]), f"{object_id}.min_x")
            max_x = _number(item.get("max_x", item["target_x"]), f"{object_id}.max_x")
            if min_x > max_x or not min_x <= float(item["x"]) <= max_x:
                issues.append(ValidationIssue("error", f"{object_id} start/bounds are inconsistent", object_id))
            if not min_x <= target_x <= max_x:
                issues.append(ValidationIssue("error", f"{object_id}.target_x must be within its movement bounds", object_id)
                )
            # Mooring is an optional control binding. A moving platform can
            # travel between its authored endpoints without a puzzle device;
            # only validate the reference when the level explicitly supplies it.
            mooring_id = item.get("mooring_device")
            if mooring_id is not None:
                mooring_id = _required_text(item, "mooring_device", f"{object_id}.mooring_device")
                if mooring_id not in device_ids:
                    issues.append(ValidationIssue("error", f"{object_id} references missing mooring device {mooring_id!r}", object_id))
            for key, default, minimum, maximum in (
                ("mooring_radius", 12.0, 1.0, 250.0),
                ("dock_speed", 22.0, 0.0, 500.0),
                ("max_speed", 185.0, 1.0, 1000.0),
                ("damping", 1.25, 0.0, 20.0),
                ("buoyancy_stiffness", 15.0, 0.0, 100.0),
                ("max_push_acceleration", 520.0, 0.0, 2000.0),
            ):
                _number(item.get(key, default), f"{object_id}.{key}", minimum=minimum, maximum=maximum)
            water = item.get("water")
            if water is not None:
                water = _mapping(water, f"{object_id}.water")
                for key in ("x", "y"):
                    _number(water.get(key), f"{object_id}.water.{key}")
                for key in ("w", "h"):
                    _number(water.get(key), f"{object_id}.water.{key}", minimum=1.0, maximum=10000.0)
                for key in ("surface_y", "active_surface_y"):
                    _number(water.get(key), f"{object_id}.water.{key}")
                for key, default, minimum, maximum in (
                    ("transition_speed", 90.0, 0.0, 1000.0),
                    ("buoyancy", 105.0, 0.0, 2000.0),
                    ("drag", 1.6, 0.0, 20.0),
                ):
                    _number(water.get(key, default), f"{object_id}.water.{key}", minimum=minimum, maximum=maximum)
                valve_id = water.get("valve_device")
                if valve_id is not None:
                    valve_id = _required_text(water, "valve_device", f"{object_id}.water.valve_device")
                    if valve_id not in device_ids:
                        issues.append(ValidationIssue("error", f"{object_id} water basin references missing valve {valve_id!r}", object_id))
                if type(water.get("device_value", True)) not in (bool, int):
                    issues.append(ValidationIssue("error", f"{object_id}.water.device_value must be boolean or integer", object_id))
            current = item.get("current")
            if current is not None:
                current = _mapping(current, f"{object_id}.current")
                for key in ("x", "y"):
                    _number(current.get(key), f"{object_id}.current.{key}")
                for key in ("w", "h"):
                    _number(current.get(key), f"{object_id}.current.{key}", minimum=1.0, maximum=10000.0)
                for key in ("flow_x", "flow_y"):
                    _number(current.get(key, 0.0), f"{object_id}.current.{key}", minimum=-2000.0, maximum=2000.0)
                valve_id = current.get("device_id")
                if valve_id is not None:
                    valve_id = _required_text(current, "device_id", f"{object_id}.current.device_id")
                    if valve_id not in device_ids:
                        issues.append(ValidationIssue("error", f"{object_id} current references missing valve {valve_id!r}", object_id))
                if type(current.get("device_value", True)) not in (bool, int):
                    issues.append(ValidationIssue("error", f"{object_id}.current.device_value must be boolean or integer", object_id))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "moving_platforms"))
    return issues


def _validate_environment_profiles(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate reusable breath and crush-depth zones for custom levels."""
    issues: list[ValidationIssue] = []
    device_ids = {
        str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
        if isinstance(item, Mapping) and isinstance(item.get("id"), str)
    }
    light_network = data.get("light_network")
    if isinstance(light_network, Mapping):
        device_ids.update(
            str(item.get("id"))
            for item in _sequence(light_network.get("receivers", []), "light_network.receivers")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        )

    def validate_zone(profile: Mapping[str, Any], label: str) -> None:
        zone = _sequence(profile.get("zone"), f"{label}.zone")
        if len(zone) != 4:
            raise LevelFileError(f"{label}.zone must be [x,y,width,height]")
        _number(zone[0], f"{label}.zone.x")
        _number(zone[1], f"{label}.zone.y")
        if _number(zone[2], f"{label}.zone.width") <= 0 or _number(zone[3], f"{label}.zone.height") <= 0:
            raise LevelFileError(f"{label}.zone width and height must be positive")

    def validate_rectangles(
        raw_items: Any, label: str, *, device_gate: bool = False,
    ) -> None:
        items = _sequence(raw_items, label)
        if len(items) > 64:
            issues.append(ValidationIssue("error", f"{label} supports at most 64 rectangles", label))
        seen: set[str] = set()
        for index, raw_item in enumerate(items):
            item = _mapping(raw_item, f"{label}[{index}]")
            item_id = _required_text(item, "id", f"{label}[{index}].id")
            if item_id in seen:
                issues.append(ValidationIssue("error", f"duplicate {label} id {item_id!r}", item_id))
            seen.add(item_id)
            for key in ("x", "y"):
                _number(item.get(key), f"{item_id}.{key}")
            for key in ("w", "h"):
                _number(item.get(key), f"{item_id}.{key}", minimum=0.001)
            if device_gate and item.get("device_id") is not None:
                device_id = _required_text(item, "device_id", f"{item_id}.device_id")
                if device_id not in device_ids:
                    issues.append(ValidationIssue(
                        "error", f"{item_id} references missing puzzle device {device_id!r}", item_id
                    ))
                expected = item.get("device_value", True)
                if type(expected) not in (bool, int):
                    issues.append(ValidationIssue(
                        "error", f"{item_id}.device_value must be boolean or integer", item_id
                    ))
            if device_gate and item.get("hold_device_id") is not None:
                hold_id = _required_text(item, "hold_device_id", f"{item_id}.hold_device_id")
                if hold_id not in device_ids:
                    issues.append(ValidationIssue(
                        "error", f"{item_id} references missing tide-bell device {hold_id!r}", item_id
                    ))
                hold_expected = item.get("hold_device_value", True)
                if type(hold_expected) not in (bool, int):
                    issues.append(ValidationIssue(
                        "error", f"{item_id}.hold_device_value must be boolean or integer", item_id
                    ))

    for key in ("breath_profile", "pressure_profile"):
        raw = data.get(key)
        if raw is None:
            continue
        try:
            profile = _mapping(raw, key)
            if key == "breath_profile" or "zone" in profile:
                validate_zone(profile, key)
            elif not any(profile.get(name) for name in ("fields", "emitters", "water_volumes")):
                raise LevelFileError(f"{key} needs a zone, pressure field, emitter or water volume")
            if key == "breath_profile":
                pockets = _sequence(profile.get("pockets", []), "breath_profile.pockets")
                if not 1 <= len(pockets) <= 32:
                    issues.append(ValidationIssue("error", "breath_profile.pockets must contain 1 to 32 entries", key))
                validate_rectangles(pockets, "breath_profile.pockets")
                numeric = (
                    ("max_air", 100.0, 0.001),
                    ("drain_per_second", 4.0, 0.0),
                    ("refill_per_second", 40.0, 0.001),
                    ("warning_at", 30.0, 0.0),
                    ("grace_seconds", 5.0, 1.0),
                    ("damage_interval_seconds", 2.5, 1.0),
                )
                values = {}
                for name, default, minimum in numeric:
                    values[name] = _number(profile.get(name, default), f"{key}.{name}", minimum=minimum)
                if values["warning_at"] >= values["max_air"]:
                    issues.append(ValidationIssue("error", "breath_profile.warning_at must be below max_air", key))
            else:
                domes = _sequence(profile.get("domes", []), "pressure_profile.domes")
                # A pressure profile without a survival zone can describe
                # directional fields and emitters only (for example Level 16).
                # Safe domes are required only when the profile enables exposure.
                if "zone" in profile and not 1 <= len(domes) <= 12:
                    issues.append(ValidationIssue("error", "pressure_profile.domes must contain 1 to 12 entries when a zone is defined", key))
                if len(domes) > 12:
                    issues.append(ValidationIssue("error", "pressure_profile.domes supports at most 12 entries", key))
                validate_rectangles(domes, "pressure_profile.domes", device_gate=True)
                fields = _sequence(profile.get("fields", []), "pressure_profile.fields")
                emitters = _sequence(profile.get("emitters", []), "pressure_profile.emitters")
                relays = _sequence(profile.get("relays", []), "pressure_profile.relays")
                water_volumes = _sequence(profile.get("water_volumes", []), "pressure_profile.water_volumes")
                if len(water_volumes) > 64:
                    issues.append(ValidationIssue("error", "pressure_profile.water_volumes supports at most 64 pools", key))
                validate_rectangles(water_volumes, "pressure_profile.water_volumes", device_gate=True)
                for index, raw_volume in enumerate(water_volumes):
                    volume = _mapping(raw_volume, f"pressure_profile.water_volumes[{index}]")
                    volume_id = _required_text(volume, "id", f"pressure_profile.water_volumes[{index}].id")
                    top = _number(volume.get("y"), f"{volume_id}.y")
                    bottom = top + _number(volume.get("h"), f"{volume_id}.h", minimum=0.001)
                    for name in ("surface_y", "target_y", "closed_target_y"):
                        value = _number(volume.get(name), f"{volume_id}.{name}")
                        if not top <= value <= bottom:
                            issues.append(ValidationIssue(
                                "error", f"{volume_id}.{name} must remain inside the pool bounds", volume_id
                            ))
                    _number(volume.get("transition_speed", 72.0), f"{volume_id}.transition_speed", minimum=0.001)
                    _number(volume.get("buoyancy", 0.0), f"{volume_id}.buoyancy", minimum=0.0, maximum=2000.0)
                    _number(volume.get("drag", 0.0), f"{volume_id}.drag", minimum=0.0, maximum=2.0)
                if len(emitters) > 16 or len(relays) > 32:
                    issues.append(ValidationIssue("error", "pressure_profile supports at most 16 emitters and 32 relays", key))
                emitter_ids: set[str] = set()
                for index, raw_emitter in enumerate(emitters):
                    emitter = _mapping(raw_emitter, f"pressure_profile.emitters[{index}]")
                    emitter_id = _required_text(emitter, "id", f"pressure_profile.emitters[{index}].id")
                    if emitter_id in emitter_ids:
                        issues.append(ValidationIssue("error", f"duplicate pressure emitter id {emitter_id!r}", emitter_id))
                    emitter_ids.add(emitter_id)
                    for name in ("x", "y", "range", "half_angle", "strength"):
                        _number(emitter.get(name), f"{emitter_id}.{name}", minimum=0.0)
                    _number(emitter.get("cooldown", 0.0), f"{emitter_id}.cooldown", minimum=0.0)
                    direction = _sequence(emitter.get("direction"), f"{emitter_id}.direction")
                    if len(direction) != 2 or math.hypot(*(_number(value, f"{emitter_id}.direction") for value in direction)) <= 1e-6:
                        issues.append(ValidationIssue("error", f"{emitter_id} direction must be a non-zero [x,y] vector", emitter_id))
                    if emitter.get("device_id") is not None and _required_text(emitter, "device_id", f"{emitter_id}.device_id") not in device_ids:
                        issues.append(ValidationIssue("error", f"{emitter_id} references a missing device", emitter_id))
                    if emitter.get("device_id") is not None and type(emitter.get("device_value", True)) not in (bool, int):
                        issues.append(ValidationIssue(
                            "error", f"{emitter_id}.device_value must be boolean or integer", emitter_id
                        ))
                relay_ids: set[str] = set()
                for index, raw_relay in enumerate(relays):
                    relay = _mapping(raw_relay, f"pressure_profile.relays[{index}]")
                    relay_id = _required_text(relay, "id", f"pressure_profile.relays[{index}].id")
                    if relay_id in relay_ids:
                        issues.append(ValidationIssue("error", f"duplicate pressure relay id {relay_id!r}", relay_id))
                    relay_ids.add(relay_id)
                    if relay.get("emitter_id") not in emitter_ids:
                        issues.append(ValidationIssue("error", f"{relay_id} references a missing pressure emitter", relay_id))
                    for name in ("x", "y", "range", "half_angle", "strength_multiplier"):
                        _number(relay.get(name), f"{relay_id}.{name}", minimum=0.0)
                    direction = _sequence(relay.get("direction"), f"{relay_id}.direction")
                    if len(direction) != 2 or math.hypot(*(_number(value, f"{relay_id}.direction") for value in direction)) <= 1e-6:
                        issues.append(ValidationIssue("error", f"{relay_id} direction must be a non-zero [x,y] vector", relay_id))
                if len(fields) > 64:
                    issues.append(ValidationIssue("error", "pressure_profile.fields supports at most 64 fields", key))
                field_ids: set[str] = set()
                for index, raw_field in enumerate(fields):
                    field = _mapping(raw_field, f"pressure_profile.fields[{index}]")
                    field_id = _required_text(field, "id", f"pressure_profile.fields[{index}].id")
                    if field_id in field_ids:
                        issues.append(ValidationIssue("error", f"duplicate pressure field id {field_id!r}", field_id))
                    field_ids.add(field_id)
                    for name in ("x", "y", "vx", "vy"):
                        _number(field.get(name), f"{field_id}.{name}")
                    for name in ("w", "h"):
                        _number(field.get(name), f"{field_id}.{name}", minimum=0.001)
                    strength = _number(field.get("strength", 1.0), f"{field_id}.strength", minimum=0.0)
                    if strength > 5.0:
                        issues.append(ValidationIssue("error", f"{field_id}.strength must not exceed 5", field_id))
                    if field.get("device_id") is not None:
                        device_id = _required_text(field, "device_id", f"{field_id}.device_id")
                        if device_id not in device_ids:
                            issues.append(ValidationIssue("error", f"{field_id} references missing puzzle device {device_id!r}", field_id))
                        if type(field.get("device_value", True)) not in (bool, int):
                            issues.append(ValidationIssue("error", f"{field_id}.device_value must be boolean or integer", field_id))
                numeric = (
                    ("max_exposure", 100.0, 0.001),
                    ("exposure_per_second", 16.0, 0.001),
                    ("recovery_per_second", 32.0, 0.001),
                    ("warning_at", 60.0, 0.0),
                    ("grace_seconds", 5.0, 1.0),
                    ("damage_interval_seconds", 2.5, 1.0),
                )
                values = {}
                for name, default, minimum in numeric:
                    values[name] = _number(profile.get(name, default), f"{key}.{name}", minimum=minimum)
                if values["warning_at"] >= values["max_exposure"]:
                    issues.append(ValidationIssue("error", "pressure_profile.warning_at must be below max_exposure", key))
        except (LevelFileError, TypeError, KeyError) as exc:
            issues.append(ValidationIssue("error", str(exc), key))
    return issues


def _validate_light_network(data: Mapping[str, Any]) -> list[ValidationIssue]:
    raw = data.get("light_network")
    if raw is None:
        return []
    issues: list[ValidationIssue] = []
    try:
        network = _mapping(raw, "light_network")
        devices = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        objects = {
            str(item.get("id")) for item in _sequence(data.get("movable_objects", []), "movable_objects")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        # Optical receivers are first-class runtime states in CustomLevelPuzzle,
        # even when the author did not add a separate interactive puzzle device.
        devices.update(
            str(item.get("id"))
            for item in _sequence(network.get("receivers", []), "light_network.receivers")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        )
        if type(network.get("maxBounces", 0)) is not int or not 0 <= network.get("maxBounces", 0) <= 32:
            issues.append(ValidationIssue("error", "light_network.maxBounces must be an integer from 0 to 32"))
        if type(network.get("maxSegments", 64)) is not int or not 1 <= network.get("maxSegments", 64) <= 128:
            issues.append(ValidationIssue("error", "light_network.maxSegments must be an integer from 1 to 128"))
        for key in ("sources", "mirrors", "receivers", "obstacles"):
            if key not in network:
                issues.append(ValidationIssue("error", f"light_network.{key} must be an array"))
        sources = _sequence(network.get("sources", []), "light_network.sources")
        mirrors = _sequence(network.get("mirrors", []), "light_network.mirrors")
        receivers = _sequence(network.get("receivers", []), "light_network.receivers")
        obstacles = _sequence(network.get("obstacles", []), "light_network.obstacles")
        prisms = _sequence(network.get("prisms", []), "light_network.prisms")
        if (len(sources) > 32 or len(mirrors) > 64 or len(receivers) > 64
                or len(obstacles) > 64 or len(prisms) > 32):
            issues.append(ValidationIssue("error", "light_network exceeds supported source, mirror, prism, receiver or obstacle limits"))
        prism_ids: set[str] = set()
        for index, raw_prism in enumerate(prisms):
            prism = _mapping(raw_prism, f"light_network.prisms[{index}]")
            prism_id = _required_text(prism, "id", f"light_network.prisms[{index}].id")
            if prism_id in prism_ids:
                issues.append(ValidationIssue("error", f"duplicate light prism id {prism_id!r}", prism_id))
            prism_ids.add(prism_id)
            for key in ("x", "y"):
                _number(prism.get(key), f"{prism_id}.{key}")
            _number(prism.get("radius", 24.0), f"{prism_id}.radius", minimum=1)
            outputs = _sequence(prism.get("outputs", []), f"{prism_id}.outputs")
            if not 1 <= len(outputs) <= 8:
                issues.append(ValidationIssue("error", f"{prism_id} must have 1 to 8 outputs", prism_id))
            for output_index, raw_output in enumerate(outputs):
                output = _mapping(raw_output, f"{prism_id}.outputs[{output_index}]")
                _number(output.get("angle"), f"{prism_id}.outputs[{output_index}].angle")
                _hex(output.get("color"), f"{prism_id}.outputs[{output_index}].color")
                _number(output.get("intensity", 1.0), f"{prism_id}.outputs[{output_index}].intensity", minimum=0, maximum=1)
        source_ids: set[str] = set()
        for index, raw_source in enumerate(sources):
            source = _mapping(raw_source, f"light_network.sources[{index}]")
            source_id = _required_text(source, "id", f"light_network.sources[{index}].id")
            if source_id in source_ids:
                issues.append(ValidationIssue("error", f"duplicate light source id {source_id!r}", source_id))
            source_ids.add(source_id)
            for key in ("x", "y"):
                _number(source.get(key), f"{source_id}.{key}")
            direction = _sequence(source.get("direction"), f"{source_id}.direction")
            if len(direction) != 2 or math.hypot(*(_number(value, f"{source_id}.direction") for value in direction)) <= 1e-6:
                issues.append(ValidationIssue("error", f"{source_id} direction must be a non-zero [x,y] vector", source_id))
            _number(source.get("maxDistance"), f"{source_id}.maxDistance", minimum=1)
            _hex(source.get("color"), f"{source_id}.color")
            if type(source.get("harmful", False)) is not bool:
                issues.append(ValidationIssue("error", f"{source_id}.harmful must be boolean", source_id))
            _number(source.get("hazardWidth", 18.0), f"{source_id}.hazardWidth", minimum=1)
            requirements = _sequence(source.get("requires", []), f"{source_id}.requires")
            for requirement in requirements:
                dependency = _mapping(requirement, f"{source_id}.requires[]")
                dependency_id = _required_text(dependency, "id", f"{source_id}.requires[].id")
                if dependency_id not in devices:
                    issues.append(ValidationIssue("error", f"{source_id} source gate references missing puzzle device {dependency_id!r}", source_id))
                if type(dependency.get("state", True)) not in (bool, int):
                    issues.append(ValidationIssue("error", f"{source_id} source gate state must be boolean or integer", source_id))
        for index, raw_mirror in enumerate(mirrors):
            mirror = _mapping(raw_mirror, f"light_network.mirrors[{index}]")
            mirror_id = _required_text(mirror, "deviceId", f"light_network.mirrors[{index}].deviceId")
            if mirror_id not in devices:
                issues.append(ValidationIssue("error", f"light mirror references missing puzzle device {mirror_id!r}", mirror_id))
            for key in ("x", "y"):
                _number(mirror.get(key), f"{mirror_id}.{key}")
            _number(mirror.get("radius"), f"{mirror_id}.radius", minimum=1)
            normals = _sequence(mirror.get("normals"), f"{mirror_id}.normals")
            if not normals or len(normals) > 8:
                issues.append(ValidationIssue("error", f"{mirror_id} must have 1 to 8 mirror normals", mirror_id))
            for normal in normals:
                vector = _sequence(normal, f"{mirror_id}.normal")
                if len(vector) != 2 or math.hypot(*(_number(value, f"{mirror_id}.normal") for value in vector)) <= 1e-6:
                    issues.append(ValidationIssue("error", f"{mirror_id} normals must be non-zero [x,y] vectors", mirror_id))
        for index, raw_receiver in enumerate(receivers):
            receiver = _mapping(raw_receiver, f"light_network.receivers[{index}]")
            receiver_id = _required_text(receiver, "id", f"light_network.receivers[{index}].id")
            if receiver_id not in devices:
                issues.append(ValidationIssue("error", f"light receiver references missing puzzle device {receiver_id!r}", receiver_id))
            for key in ("x", "y"):
                _number(receiver.get(key), f"{receiver_id}.{key}")
            _number(receiver.get("radius"), f"{receiver_id}.radius", minimum=1)
        for index, raw_obstacle in enumerate(obstacles):
            obstacle = _mapping(raw_obstacle, f"light_network.obstacles[{index}]")
            object_id = _required_text(obstacle, "object_id", f"light_network.obstacles[{index}].object_id")
            if object_id not in objects:
                issues.append(ValidationIssue("error", f"light obstacle references missing movable object {object_id!r}", object_id))
            if type(obstacle.get("blocksLight", True)) is not bool:
                issues.append(ValidationIssue("error", f"{object_id}.blocksLight must be boolean", object_id))
    except (LevelFileError, TypeError, KeyError) as exc:
        issues.append(ValidationIssue("error", str(exc), "light_network"))
    return issues




def _validate_device_state_machines(
    runtime: Mapping[str, Any], data: Mapping[str, Any],
) -> list[ValidationIssue]:
    """Reject dangling references in legacy custom device-state machines."""
    if "device_state_machines" not in runtime:
        return []

    issues: list[ValidationIssue] = []
    device_ids = {
        str(item.get("id"))
        for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
        if isinstance(item, Mapping) and isinstance(item.get("id"), str)
    }
    # CustomPuzzle adds optical receiver IDs to its runtime state map even
    # when a receiver is not also an interactive puzzle device.
    network = data.get("light_network")
    if isinstance(network, Mapping):
        for receiver in _sequence(network.get("receivers", []), "light_network.receivers"):
            if isinstance(receiver, Mapping) and isinstance(receiver.get("id"), str):
                device_ids.add(receiver["id"])

    def validate_references(values: Any, label: str, kind: str) -> None:
        records = _sequence(values, label)
        for index, value in enumerate(records):
            record = _mapping(value, f"{label}[{index}]")
            target = record.get("id", record.get("device_id"))
            if not isinstance(target, str) or not target:
                issues.append(ValidationIssue(
                    "error", f"{label}[{index}] needs a non-empty device_id", label,
                ))
            elif target not in device_ids:
                issues.append(ValidationIssue(
                    "error",
                    f"device state machine {kind} references missing device {target!r}",
                    target,
                ))
            if kind == "effect" and "state" not in record:
                issues.append(ValidationIssue(
                    "error", f"{label}[{index}] effect needs a state value", label,
                ))

    try:
        machines = _sequence(
            runtime.get("device_state_machines", []),
            "campaign_runtime.device_state_machines",
        )
        seen_machine_ids: set[str] = set()
        for index, value in enumerate(machines):
            label = f"campaign_runtime.device_state_machines[{index}]"
            machine = _mapping(value, label)
            machine_id = _required_text(machine, "id", f"{label}.id")
            if machine_id in seen_machine_ids:
                issues.append(ValidationIssue(
                    "error", f"duplicate device state machine id {machine_id!r}", machine_id,
                ))
            seen_machine_ids.add(machine_id)

            mode = machine.get("mode")
            if mode not in {"ordered", "cycle"}:
                issues.append(ValidationIssue(
                    "error", f"{machine_id}.mode must be ordered or cycle", machine_id,
                ))
                continue

            validate_references(
                machine.get("requires", []), f"{label}.requires", "prerequisite",
            )
            validate_references(
                machine.get("effects", []), f"{label}.effects", "effect",
            )
            validate_references(
                machine.get("recovery_effects", []),
                f"{label}.recovery_effects", "effect",
            )

            if mode == "ordered":
                steps = _sequence(machine.get("steps", []), f"{label}.steps")
                if not steps:
                    issues.append(ValidationIssue(
                        "error", f"{machine_id} needs at least one ordered step", machine_id,
                    ))
                seen_steps: set[str] = set()
                for step_index, raw_step in enumerate(steps):
                    step_label = f"{label}.steps[{step_index}]"
                    step = _mapping(raw_step, step_label)
                    step_device = step.get("device_id", step.get("id"))
                    if not isinstance(step_device, str) or not step_device:
                        issues.append(ValidationIssue(
                            "error", f"{step_label} needs a non-empty device_id", machine_id,
                        ))
                    elif step_device not in device_ids:
                        issues.append(ValidationIssue(
                            "error",
                            f"{machine_id} step references missing device {step_device!r}",
                            step_device,
                        ))
                    elif step_device in seen_steps:
                        issues.append(ValidationIssue(
                            "error",
                            f"{machine_id} contains duplicate step device {step_device!r}",
                            step_device,
                        ))
                    if isinstance(step_device, str):
                        seen_steps.add(step_device)
                    validate_references(
                        step.get("requires", []), f"{step_label}.requires", "prerequisite",
                    )
                    validate_references(
                        step.get("effects", []), f"{step_label}.effects", "effect",
                    )
            else:
                device_id = machine.get("device_id")
                if not isinstance(device_id, str) or not device_id:
                    issues.append(ValidationIssue(
                        "error", f"{machine_id}.device_id must be non-empty text", machine_id,
                    ))
                elif device_id not in device_ids:
                    issues.append(ValidationIssue(
                        "error",
                        f"{machine_id} cycle references missing device {device_id!r}",
                        device_id,
                    ))
                values = _sequence(machine.get("states", []), f"{label}.states")
                if not values:
                    issues.append(ValidationIssue(
                        "error", f"{machine_id} needs at least one cycle state", machine_id,
                    ))
                elif "target_state" in machine and not any(
                    type(machine["target_state"]) is type(value)
                    and machine["target_state"] == value
                    for value in values
                ):
                    issues.append(ValidationIssue(
                        "error", f"{machine_id}.target_state must be one of its cycle states",
                        machine_id,
                    ))
    except (LevelFileError, TypeError, KeyError, ValueError, OverflowError) as exc:
        issues.append(ValidationIssue(
            "error", f"Invalid device state machine: {str(exc)}", "device_state_machines",
        ))
    return issues


def _validate_campaign_runtime(data: Mapping[str, Any]) -> list[ValidationIssue]:
    """Validate the typed campaign mechanic graph without interpreting legacy payloads."""
    objective = data.get("objective", {})
    if not isinstance(objective, Mapping):
        return []
    raw = objective.get("campaign_runtime")
    if raw is None:
        return []
    if not isinstance(raw, Mapping):
        return [ValidationIssue("error", "objective.campaign_runtime must be an object", "campaign_runtime")]
    # Legacy runtime payloads are still executable, so validate their
    # state-machine references before the versioned schema adapter returns.
    issues = _validate_device_state_machines(raw, data)
    if "schema_version" not in raw:
        # Legacy v1 campaign snapshots are accepted and adapted at runtime.
        return issues
    try:
        version = raw.get("schema_version")
        if type(version) is not int or version != 1:
            issues.append(ValidationIssue(
                "error", f"unsupported campaign_runtime schema_version {version!r}; expected 1",
                "campaign_runtime",
            ))
            return issues
        kind = _required_text(raw, "kind", "campaign_runtime.kind")
        allowed_kinds = {
            "spore_garden_sequence", "kelp_cathedral_sequence", "aurora_vault",
            "smoker_fields", "world_tree_roots", "ragnarok_sanctum", "custom_campaign",
        }
        if kind not in allowed_kinds:
            issues.append(ValidationIssue("error", f"unknown campaign runtime kind {kind!r}", "campaign_runtime"))
        sections = (
            "ordered_sequences", "rotating_fans", "deflectors", "frost_zones",
            "phased_currents", "pressure_pulses", "thermal_fields",
            "root_weights", "anchors", "mirror_requirements",
        )
        records: dict[str, list[Mapping[str, Any]]] = {}
        for section in sections:
            values = _sequence(raw.get(section, []), f"campaign_runtime.{section}")
            records[section] = [
                _mapping(value, f"campaign_runtime.{section}[{index}]")
                for index, value in enumerate(values)
            ]
        segment_records: dict[str, list[Mapping[str, Any]]] = {}
        for section in ("base_light_segments", "aligned_light_segments"):
            values = _sequence(raw.get(section, []), f"campaign_runtime.{section}")
            segment_records[section] = [
                _mapping(value, f"campaign_runtime.{section}[{index}]")
                for index, value in enumerate(values)
            ]
        device_ids = {
            str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        object_ids = {
            str(item.get("id")) for item in _sequence(data.get("movable_objects", []), "movable_objects")
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
        device_ids.update(object_ids)
        object_ids_only = set(object_ids)

        for section, items in records.items():
            seen: set[str] = set()
            for index, item in enumerate(items):
                label = f"campaign_runtime.{section}[{index}]"
                item_id = _required_text(item, "id", f"{label}.id")
                if item_id in seen:
                    issues.append(ValidationIssue("error", f"duplicate {section} id {item_id!r}", item_id))
                seen.add(item_id)

        if kind == "aurora_vault":
            orientation = _number(raw.get("aligned_orientation", 2), "campaign_runtime.aligned_orientation", minimum=0, maximum=3)
            if type(raw.get("aligned_orientation", 2)) is not int or orientation > 3:
                issues.append(ValidationIssue("error", "aligned_orientation must be an integer from 0 to 3", "campaign_runtime"))
        for index, sequence in enumerate(records["ordered_sequences"]):
            sequence_id = str(sequence.get("id", f"sequence-{index + 1}"))
            steps = _sequence(sequence.get("steps"), f"{sequence_id}.steps")
            if not steps:
                issues.append(ValidationIssue("error", f"{sequence_id} needs at least one ordered step", sequence_id))
            for step in steps:
                if not isinstance(step, str) or step not in device_ids:
                    issues.append(ValidationIssue("error", f"{sequence_id} references missing device {step!r}", sequence_id))
            prerequisite = sequence.get("requires_device_id")
            if prerequisite is not None and prerequisite not in device_ids:
                issues.append(ValidationIssue("error", f"{sequence_id} has a missing prerequisite device", sequence_id))
            if type(sequence.get("requires_state", True)) not in (bool, int):
                issues.append(ValidationIssue("error", f"{sequence_id} prerequisite state must be boolean or integer", sequence_id))

        for section in ("rotating_fans", "deflectors"):
            for index, item in enumerate(records[section]):
                item_id = str(item.get("id", f"{section}-{index + 1}"))
                device_id = _required_text(item, "device_id", f"{item_id}.device_id")
                if device_id not in device_ids:
                    issues.append(ValidationIssue("error", f"{item_id} references missing device {device_id!r}", item_id))
                for key in ("x", "y"):
                    _number(item.get(key), f"{item_id}.{key}")
                cycle = _number(item.get("orientation_cycle"), f"{item_id}.orientation_cycle", minimum=2, maximum=8)
                if type(item.get("orientation_cycle")) is not int:
                    issues.append(ValidationIssue("error", f"{item_id}.orientation_cycle must be an integer", item_id))
                orientation = _number(item.get("orientation"), f"{item_id}.orientation", minimum=0, maximum=cycle - 1)
                if type(item.get("orientation")) is not int or orientation >= cycle:
                    issues.append(ValidationIssue("error", f"{item_id}.orientation must be a valid cycle index", item_id))
                if section == "rotating_fans":
                    _number(item.get("range"), f"{item_id}.range", minimum=1, maximum=4000)
                    _number(item.get("half_angle"), f"{item_id}.half_angle", minimum=0.01, maximum=math.pi)
                    if item.get("current_zone_id") and not isinstance(item.get("current_zone_id"), str):
                        issues.append(ValidationIssue("error", f"{item_id}.current_zone_id must be text", item_id))
                else:
                    _number(item.get("radius", 28.0), f"{item_id}.radius", minimum=1, maximum=256)
                    for key in ("requires_device_id", "receiver_id"):
                        reference = item.get(key)
                        if reference is not None and reference not in device_ids:
                            issues.append(ValidationIssue("error", f"{item_id} references missing {key} {reference!r}", item_id))
        for section in ("frost_zones", "phased_currents", "thermal_fields"):
            for index, item in enumerate(records[section]):
                item_id = str(item.get("id", f"{section}-{index + 1}"))
                for key in ("x", "y", "w", "h"):
                    _number(item.get(key), f"{item_id}.{key}")
                if _number(item.get("w"), f"{item_id}.w") <= 0 or _number(item.get("h"), f"{item_id}.h") <= 0:
                    issues.append(ValidationIssue("error", f"{item_id} needs positive width and height", item_id))
                if section == "frost_zones":
                    for key in ("max_exposure_seconds", "recovery_seconds", "damage_interval_seconds"):
                        _number(item.get(key), f"{item_id}.{key}", minimum=0.01, maximum=3600)
                    for key in ("temperature", "control_activate_at", "control_release_at"):
                        _number(item.get(key), f"{item_id}.{key}")
                    if _number(item.get("control_release_at"), f"{item_id}.control_release_at") <= _number(item.get("control_activate_at"), f"{item_id}.control_activate_at"):
                        issues.append(ValidationIssue("error", f"{item_id} release threshold must exceed its activation threshold", item_id))
                elif section == "phased_currents":
                    _number(item.get("vx"), f"{item_id}.vx")
                    _number(item.get("vy"), f"{item_id}.vy")
                    _number(item.get("phase_period_seconds"), f"{item_id}.phase_period_seconds", minimum=0.01, maximum=3600)
                    _number(item.get("phase_active_seconds"), f"{item_id}.phase_active_seconds", minimum=0, maximum=3600)
                    if item.get("device_id") is not None and item.get("device_id") not in device_ids:
                        issues.append(ValidationIssue("error", f"{item_id} references missing device {item.get('device_id')!r}", item_id))
                    if item.get("device_value", True) is not True and type(item.get("device_value")) not in (bool, int):
                        issues.append(ValidationIssue("error", f"{item_id}.device_value must be boolean or integer", item_id))
                else:
                    for key in ("warning_seconds", "recovery_seconds"):
                        _number(item.get(key), f"{item_id}.{key}", minimum=0, maximum=3600)
                    if item.get("device_id") is not None and item.get("device_id") not in device_ids:
                        issues.append(ValidationIssue("error", f"{item_id} references missing device {item.get('device_id')!r}", item_id))

        for index, pulse in enumerate(records["pressure_pulses"]):
            pulse_id = str(pulse.get("id", f"pressure-pulse-{index + 1}"))
            for key in ("x", "y"):
                _number(pulse.get(key), f"{pulse_id}.{key}")
            _number(pulse.get("range"), f"{pulse_id}.range", minimum=1, maximum=4000)
            _number(pulse.get("half_angle"), f"{pulse_id}.half_angle", minimum=0.01, maximum=math.pi)
            for key in ("impulse", "warning_seconds", "cooldown_seconds", "pulse_seconds"):
                _number(pulse.get(key), f"{pulse_id}.{key}", minimum=0, maximum=3600)
            if pulse.get("device_id") is not None and pulse.get("device_id") not in device_ids:
                issues.append(ValidationIssue("error", f"{pulse_id} references missing device {pulse.get('device_id')!r}", pulse_id))

        for section in ("root_weights", "anchors"):
            for index, item in enumerate(records[section]):
                item_id = str(item.get("id", f"{section}-{index + 1}"))
                object_id = _required_text(item, "object_id", f"{item_id}.object_id")
                plate_id = _required_text(item, "plate_id", f"{item_id}.plate_id")
                if object_id not in object_ids_only:
                    issues.append(ValidationIssue("error", f"{item_id} references missing movable object {object_id!r}", item_id))
                if plate_id not in device_ids:
                    issues.append(ValidationIssue("error", f"{item_id} references missing plate device {plate_id!r}", item_id))
                for key in ("x", "y", "w", "h", "start_x", "start_y", "target_x", "target_y",
                            "min_x", "max_x", "min_y", "max_y", "plate_x", "plate_y", "plate_w", "plate_h"):
                    _number(item.get(key), f"{item_id}.{key}")
                if _number(item.get("w"), f"{item_id}.w") <= 0 or _number(item.get("h"), f"{item_id}.h") <= 0:
                    issues.append(ValidationIssue("error", f"{item_id} needs positive object dimensions", item_id))
                if _number(item.get("max_x"), f"{item_id}.max_x") < _number(item.get("min_x"), f"{item_id}.min_x") or _number(item.get("max_y"), f"{item_id}.max_y") < _number(item.get("min_y"), f"{item_id}.min_y"):
                    issues.append(ValidationIssue("error", f"{item_id} has inverted travel bounds", item_id))
                _number(item.get("movement_speed"), f"{item_id}.movement_speed", minimum=1, maximum=2000)
                gates = _sequence(item.get("gate", []), f"{item_id}.gate")
                for gate in gates:
                    dependency = _mapping(gate, f"{item_id}.gate[]")
                    if dependency.get("id") not in device_ids:
                        issues.append(ValidationIssue("error", f"{item_id} gate references missing device {dependency.get('id')!r}", item_id))
                    if type(dependency.get("state", True)) not in (bool, int):
                        issues.append(ValidationIssue("error", f"{item_id} gate state must be boolean or integer", item_id))
                if section == "root_weights":
                    if item.get("position_key") not in {"west", "east"}:
                        issues.append(ValidationIssue("error", f"{item_id}.position_key must be west or east", item_id))
                    _number(item.get("snap_radius", 34.0), f"{item_id}.snap_radius", minimum=0, maximum=500)
        for section in ("base_light_segments", "aligned_light_segments"):
            for index, segment in enumerate(segment_records[section]):
                segment_id = str(segment.get("source", f"{section}-{index + 1}"))
                for endpoint in ("from", "to"):
                    point = _sequence(segment.get(endpoint), f"{segment_id}.{endpoint}")
                    if len(point) != 2:
                        issues.append(ValidationIssue(
                            "error", f"{segment_id}.{endpoint} must contain exactly two coordinates",
                            segment_id,
                        ))
                    else:
                        for axis, value in enumerate(point):
                            _number(value, f"{segment_id}.{endpoint}[{axis}]")
                _hex(segment.get("colour"), f"{segment_id}.colour")
                _number(segment.get("width"), f"{segment_id}.width", minimum=1, maximum=64)
                _required_text(segment, "source", f"{segment_id}.source")

        for requirement in records["mirror_requirements"]:
            dependency = _mapping(requirement, "campaign_runtime.mirror_requirements[]")
            if dependency.get("id") not in device_ids:
                issues.append(ValidationIssue("error", f"mirror requirement references missing device {dependency.get('id')!r}"))
            if type(dependency.get("state", True)) not in (bool, int):
                issues.append(ValidationIssue("error", "mirror requirement state must be boolean or integer"))
    except (LevelFileError, TypeError, KeyError, ValueError, OverflowError) as exc:
        issues.append(ValidationIssue("error", f"Invalid campaign runtime: {str(exc)}", "campaign_runtime"))
    return issues


def validate_level(
    data: Mapping[str, Any], *,
    platform_gap_seconds: float = RECOMMENDED_PLATFORM_TRAVEL_SECONDS,
) -> list[ValidationIssue]:
    """Return structural errors and gameplay warnings without raising.

    ``platform_gap_seconds`` configures the optional same-height traversal
    warning. It is an authoring heuristic, not a physics limit; callers can
    tune it for a different movement profile without changing level data.
    """
    issues: list[ValidationIssue] = []
    try:
        _mapping(data, "Level")
        # Work with the normalized view so legacy optional records receive
        # deterministic editor identities/defaults without mutating callers.
        data = normalize_document(data)
        if (isinstance(platform_gap_seconds, bool)
                or not isinstance(platform_gap_seconds, (int, float))
                or not math.isfinite(float(platform_gap_seconds))
                or not 0.1 <= float(platform_gap_seconds) <= 60.0):
            issues.append(ValidationIssue(
                "error", "platform_gap_seconds must be between 0.1 and 60"
            ))
            platform_gap_seconds = RECOMMENDED_PLATFORM_TRAVEL_SECONDS
        if data.get("format") != FORMAT:
            issues.append(ValidationIssue("error", f'format must be "{FORMAT}"'))
        if type(data.get("version")) is not int or data.get("version") != VERSION:
            issues.append(ValidationIssue("error", f"unsupported level version: {data.get('version')!r}"))
        width = _number(data.get("width"), "width")
        height = _number(data.get("height"), "height")
        _number(data.get("sonar_range", 800.0), "sonar_range", minimum=1.0)
        if not MIN_WIDTH <= width <= MAX_WIDTH:
            issues.append(ValidationIssue("error", f"width must be between {MIN_WIDTH} and {MAX_WIDTH}"))
        if not MIN_HEIGHT <= height <= MAX_HEIGHT:
            issues.append(ValidationIssue("error", f"height must be between {MIN_HEIGHT} and {MAX_HEIGHT}"))
        start = _mapping(data.get("start"), "start")
        sx, sy = _number(start.get("x"), "start.x"), _number(start.get("y"), "start.y")
        exit_data = _mapping(data.get("exit"), "exit")
        ex, ey = _number(exit_data.get("x"), "exit.x"), _number(exit_data.get("y"), "exit.y")
        ew, eh = _number(exit_data.get("w"), "exit.w"), _number(exit_data.get("h"), "exit.h")
        if ew <= 0 or eh <= 0:
            issues.append(ValidationIssue("error", "exit width and height must be positive", "exit"))
        if not (0 <= sx <= width and 0 <= sy <= height):
            issues.append(ValidationIssue("error", "start is outside the world bounds", "start"))
        if not (0 <= ex <= width and 0 <= ey <= height and ex + ew <= width and ey + eh <= height):
            issues.append(ValidationIssue("error", "exit is outside the world bounds", "exit"))

        platforms = _sequence(data.get("platforms", []), "platforms")
        platform_ids: set[str] = set()
        solid_platforms = []
        all_platform_rects = []
        for i, raw in enumerate(platforms):
            p = _mapping(raw, f"platforms[{i}]")
            pid = _required_text(p, "id", f"platforms[{i}].id")
            if pid in platform_ids:
                issues.append(ValidationIssue("error", f"duplicate platform id {pid!r}", pid))
            platform_ids.add(pid)
            px, py = _number(p.get("x"), f"{pid}.x"), _number(p.get("y"), f"{pid}.y")
            pw, ph = _number(p.get("w"), f"{pid}.w"), _number(p.get("h"), f"{pid}.h")
            _number(p.get("angle", 0), f"{pid}.angle")
            if pw <= 0 or ph <= 0:
                issues.append(ValidationIssue("error", f"platform {pid!r} width and height must be positive", pid))
            all_platform_rects.append((px, py, pw, ph))
            if not p.get("one_way", False):
                solid_platforms.append((px, py, pw, ph))
            if px < 0 or py < 0 or px + pw > width or py + ph > height:
                issues.append(ValidationIssue("warning", f"platform {pid!r} extends outside the world", pid))
        if not any(px - 10 <= sx <= px + pw + 10 and abs(py - sy) <= 200 for px, py, pw, ph in solid_platforms):
            issues.append(ValidationIssue("error", "no solid platform supports the start position within 200 px", "start"))
        if platforms and not any(px <= ex + ew + 300 and px + pw >= ex - 300 for px, _py, pw, _ph in all_platform_rects):
            issues.append(ValidationIssue("error", "no platform is within 300 px horizontally of the exit", "exit"))
        elif not platforms:
            issues.append(ValidationIssue("error", "at least one platform is required", "platforms"))

        enemies = _sequence(data.get("enemies", []), "enemies")
        for i, raw in enumerate(enemies):
            enemy = _mapping(raw, f"enemies[{i}]")
            eid = str(enemy.get("id", f"enemy-{i + 1}"))
            if enemy.get("platform") not in platform_ids:
                issues.append(ValidationIssue("error", f"enemy {eid!r} references missing platform {enemy.get('platform')!r}", eid))
            if enemy.get("type") not in ENEMY_TYPES:
                issues.append(ValidationIssue("warning", f"unknown enemy type {enemy.get('type')!r}; it will use a placeholder", eid))
            _number(enemy.get("x"), f"{eid}.x")
            _number(enemy.get("y"), f"{eid}.y")
        if len(enemies) > 60:
            issues.append(ValidationIssue("warning", f"{len(enemies)} enemies may be performance-heavy"))

        hazard_ids: set[str] = set()
        for i, raw in enumerate(_sequence(data.get("hazards", []), "hazards")):
            h = _mapping(raw, f"hazards[{i}]")
            hid = _required_text(h, "id", f"hazards[{i}].id")
            if hid in hazard_ids:
                issues.append(ValidationIssue("error", f"duplicate hazard id {hid!r}", hid))
            hazard_ids.add(hid)
            if h.get("kind") not in HAZARD_KINDS:
                issues.append(ValidationIssue("warning", f"unknown hazard kind {h.get('kind')!r}", hid))
            for key in ("x", "y", "w", "h"):
                _number(h.get(key), f"{hid}.{key}")
        collectibles = _sequence(data.get("collectibles", []), "collectibles")
        collectible_ids: set[str] = set()
        for i, raw in enumerate(collectibles):
            c = _mapping(raw, f"collectibles[{i}]")
            cid = _required_text(c, "id", f"collectibles[{i}].id")
            if cid in collectible_ids:
                issues.append(ValidationIssue("error", f"duplicate collectible id {cid!r}", cid))
            collectible_ids.add(cid)
            if c.get("kind") not in COLLECTIBLE_KINDS:
                issues.append(ValidationIssue("warning", f"unknown collectible kind {c.get('kind')!r}", cid))
            if c.get("kind") == "powerup" and c.get("power_up") not in POWER_UPS:
                issues.append(ValidationIssue("warning", f"unknown power-up {c.get('power_up')!r}", cid))
            _number(c.get("x"), f"{cid}.x")
            _number(c.get("y"), f"{cid}.y")
        for i, raw in enumerate(_sequence(data.get("decorations", []), "decorations")):
            d = _mapping(raw, f"decorations[{i}]")
            decoration_kind = _required_text(d, "kind", f"decorations[{i}].kind")
            if decoration_kind not in _known_decoration_kinds():
                decoration_id = str(d.get("id", f"decoration-{i + 1}"))
                issues.append(ValidationIssue(
                    "warning",
                    f"unknown decoration kind {decoration_kind!r}; renderer fallback may be used",
                    decoration_id,
                ))
            _number(d.get("x"), f"decorations[{i}].x")
            _number(d.get("y"), f"decorations[{i}].y")
            _number(d.get("scale", 1), f"decorations[{i}].scale", minimum=0.01)

        # Gameplay warnings are advisory: retain valid authored geometry while
        # pointing out likely playability and placement problems.
        def warn_point_bounds(object_id: str, x_value: Any, y_value: Any, label: str) -> None:
            x_pos = _number(x_value, f"{label}.x")
            y_pos = _number(y_value, f"{label}.y")
            if not (0 <= x_pos <= width and 0 <= y_pos <= height):
                issues.append(ValidationIssue("warning", f"{label} is outside the world", object_id))

        def warn_rect_bounds(object_id: str, item: Mapping[str, Any], label: str) -> tuple[float, float, float, float]:
            x_pos = _number(item.get("x"), f"{label}.x")
            y_pos = _number(item.get("y"), f"{label}.y")
            w_pos = _number(item.get("w", 0), f"{label}.w")
            h_pos = _number(item.get("h", 0), f"{label}.h")
            if x_pos < 0 or y_pos < 0 or x_pos + w_pos > width or y_pos + h_pos > height:
                issues.append(ValidationIssue("warning", f"{label} extends outside the world", object_id))
            return x_pos, y_pos, w_pos, h_pos

        # A long horizontal swim between nearby-height platforms is a useful
        # authoring warning, not a hard error. At the configured 250 px/s move
        # speed, 420 px is about 1.7 seconds of uninterrupted horizontal travel.
        recommended_platform_gap = MOVE_SPEED * float(platform_gap_seconds)
        solid_rects = [
            (
                str(item.get("id", f"platform-{index}")),
                _number(item.get("x"), f"platforms[{index}].x"),
                _number(item.get("y"), f"platforms[{index}].y"),
                _number(item.get("w"), f"platforms[{index}].w"),
                _number(item.get("h"), f"platforms[{index}].h"),
            )
            for index, item in enumerate(platforms)
            if isinstance(item, Mapping) and not item.get("one_way", False)
        ]
        for index, (left_id, lx, ly, lw, lh) in enumerate(solid_rects):
            for right_id, rx, ry, rw, rh in solid_rects[index + 1:]:
                vertical_gap = max(0.0, max(ly, ry) - min(ly + lh, ry + rh))
                horizontal_gap = max(0.0, max(lx, rx) - min(lx + lw, rx + rw))
                if vertical_gap <= 180 and recommended_platform_gap < horizontal_gap <= width:
                    issues.append(ValidationIssue(
                        "warning",
                        f"platform gap between {left_id!r} and {right_id!r} is {horizontal_gap:g} px; review traversal",
                        right_id,
                    ))

        for collection_key in ("enemies", "puzzle_devices", "decorations", "collectibles"):
            for index, item in enumerate(_sequence(data.get(collection_key, []), collection_key)):
                if not isinstance(item, Mapping):
                    continue
                object_id = str(item.get("id", f"{collection_key}-{index}"))
                warn_point_bounds(object_id, item.get("x"), item.get("y"), object_id)

        for collection_key in ("hazards", "current_zones", "echo_surfaces"):
            for index, item in enumerate(_sequence(data.get(collection_key, []), collection_key)):
                if isinstance(item, Mapping):
                    object_id = str(item.get("id", f"{collection_key}-{index}"))
                    warn_rect_bounds(object_id, item, object_id)

        for index, item in enumerate(_sequence(data.get("movable_objects", []), "movable_objects")):
            if isinstance(item, Mapping):
                object_id = str(item.get("id", f"movable-{index}"))
                cx, cy = _number(item.get("x"), f"{object_id}.x"), _number(item.get("y"), f"{object_id}.y")
                object_width = _number(item.get("w"), f"{object_id}.w")
                object_height = _number(item.get("h"), f"{object_id}.h")
                if (cx-object_width/2 < 0 or cy-object_height/2 < 0
                        or cx+object_width/2 > width or cy+object_height/2 > height):
                    issues.append(ValidationIssue("warning", f"{object_id} extends outside the world", object_id))

        for index, item in enumerate(_sequence(data.get("movable_fields", []), "movable_fields")):
            if isinstance(item, Mapping):
                object_id = str(item.get("id", f"field-{index}"))
                cx, cy = _number(item.get("x"), f"{object_id}.x"), _number(item.get("y"), f"{object_id}.y")
                radius = _number(item.get("radius"), f"{object_id}.radius", minimum=0)
                if cx-radius < 0 or cy-radius < 0 or cx+radius > width or cy+radius > height:
                    issues.append(ValidationIssue("warning", f"{object_id} influence radius extends outside the world", object_id))

        for index, item in enumerate(_sequence(data.get("ecosystem_fields", []), "ecosystem_fields")):
            if isinstance(item, Mapping):
                object_id = str(item.get("id", f"ecosystem-field-{index}"))
                center = item.get("center", (0, 0))
                if isinstance(center, (list, tuple)) and len(center) == 2:
                    cx, cy = _number(center[0], f"{object_id}.center.x"), _number(center[1], f"{object_id}.center.y")
                    radius = _number(item.get("radius"), f"{object_id}.radius", minimum=0)
                    if cx-radius < 0 or cy-radius < 0 or cx+radius > width or cy+radius > height:
                        issues.append(ValidationIssue("warning", f"{object_id} influence radius extends outside the world", object_id))

        surface_profile = data.get("surface_profile")
        if isinstance(surface_profile, Mapping):
            waterline_y = _number(surface_profile.get("waterline_y"), "surface_profile.waterline_y")
            if not 0 <= waterline_y <= height:
                issues.append(ValidationIssue("warning", "surface waterline is outside the world", "surface_profile"))
            for index, opening in enumerate(_sequence(surface_profile.get("holes", []), "surface_profile.holes")):
                if isinstance(opening, Mapping):
                    opening_id = str(opening.get("id", f"surface-opening-{index}"))
                    warn_rect_bounds(opening_id, opening, opening_id)

        # Keep dangerous spawn placements visible to authors without rejecting them.
        for collection_key in ("enemies", "hazards"):
            for index, item in enumerate(_sequence(data.get(collection_key, []), collection_key)):
                if not isinstance(item, Mapping):
                    continue
                object_id = str(item.get("id", f"{collection_key}-{index}"))
                ox, oy = _number(item.get("x"), f"{object_id}.x"), _number(item.get("y"), f"{object_id}.y")
                if math.hypot(ox-sx, oy-sy) < 120:
                    issues.append(ValidationIssue("warning", f"{object_id} is very close to the player start", object_id))
                if ex-120 <= ox <= ex+ew+120 and ey-120 <= oy <= ey+eh+120:
                    issues.append(ValidationIssue("warning", f"{object_id} is very close to the exit", object_id))

        for collectible in collectibles:
            if not isinstance(collectible, Mapping):
                continue
            cid = str(collectible.get("id", "collectible"))
            cx, cy = _number(collectible.get("x"), f"{cid}.x"), _number(collectible.get("y"), f"{cid}.y")
            if collectible.get("kind") == "checkpoint":
                supported = any(
                    isinstance(platform, Mapping)
                    and _number(platform.get("x"), "platform.x") <= cx
                    <= _number(platform.get("x"), "platform.x") + _number(platform.get("w"), "platform.w")
                    and 0.0 <= _number(platform.get("y"), "platform.y") - cy
                    <= MAX_CHECKPOINT_SUPPORT_DISTANCE
                    for platform in platforms
                )
                if not supported:
                    issues.append(ValidationIssue(
                        "warning",
                        f"{cid} checkpoint has no supporting platform within {MAX_CHECKPOINT_SUPPORT_DISTANCE:g} px below it",
                        cid,
                    ))
            if any(
                not platform.get("one_way", False)
                and _number(platform.get("x"), "platform.x") < cx < _number(platform.get("x"), "platform.x") + _number(platform.get("w"), "platform.w")
                and _number(platform.get("y"), "platform.y") < cy < _number(platform.get("y"), "platform.y") + _number(platform.get("h"), "platform.h")
                for platform in platforms if isinstance(platform, Mapping)
            ):
                issues.append(ValidationIssue("warning", f"{cid} is embedded inside solid platform geometry", cid))

        objective = _mapping(data.get("objective", {"type": "reach_exit"}), "objective")
        objective_type = objective.get("type", "reach_exit")
        if objective_type not in OBJECTIVE_TYPES:
            issues.append(ValidationIssue("error", f"unknown objective type {objective_type!r}"))
        badge_count = sum(
            isinstance(item, Mapping) and item.get("kind") == "badge"
            for item in collectibles
        )
        powerup_count = sum(
            isinstance(item, Mapping) and item.get("kind") == "powerup"
            for item in collectibles
        )
        if objective_type == "sequence_devices":
            steps = objective.get("steps")
            device_ids = {
                str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                if isinstance(item, Mapping)
            }
            if not isinstance(steps, list) or not steps:
                issues.append(ValidationIssue("error", "sequence_devices requires a non-empty steps list", "objective"))
            else:
                if len(steps) > 64:
                    issues.append(ValidationIssue("error", "sequence_devices supports at most 64 steps", "objective"))
                for index, raw_step in enumerate(steps):
                    try:
                        step = _mapping(raw_step, f"objective.steps[{index}]")
                        device_id = _required_text(step, "id", f"objective.steps[{index}].id")
                        expected = step.get("state", True)
                        if device_id not in device_ids:
                            issues.append(ValidationIssue("error", f"sequence references missing puzzle device {device_id!r}", device_id))
                        if type(expected) not in (bool, int):
                            issues.append(ValidationIssue("error", f"sequence state for {device_id!r} must be bool or int", device_id))
                    except LevelFileError as exc:
                        issues.append(ValidationIssue("error", str(exc), "objective"))
            timeout = objective.get("timeout_seconds", 0)
            if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 <= timeout <= 600:
                issues.append(ValidationIssue("error", "sequence timeout_seconds must be between 0 and 600", "objective"))
        if objective_type == "complete_devices":
            required_states = objective.get("required_states")
            device_ids = {
                str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                if isinstance(item, Mapping)
            }
            if not isinstance(required_states, list) or not required_states:
                issues.append(ValidationIssue(
                    "error", "complete_devices requires a non-empty required_states list", "objective"
                ))
            else:
                seen_required: set[str] = set()
                for index, raw_required in enumerate(required_states):
                    try:
                        requirement = _mapping(raw_required, f"objective.required_states[{index}]")
                        device_id = _required_text(
                            requirement, "id", f"objective.required_states[{index}].id"
                        )
                        expected = requirement.get("state", True)
                        if device_id not in device_ids:
                            issues.append(ValidationIssue(
                                "error", f"objective references missing puzzle device {device_id!r}", device_id
                            ))
                        if device_id in seen_required:
                            issues.append(ValidationIssue(
                                "error", f"duplicate required puzzle device {device_id!r}", device_id
                            ))
                        if type(expected) not in (bool, int):
                            issues.append(ValidationIssue(
                                "error", f"required state for {device_id!r} must be bool or int", device_id
                            ))
                        seen_required.add(device_id)
                    except LevelFileError as exc:
                        issues.append(ValidationIssue("error", str(exc), "objective"))
        if objective_type == "complete_sequence":
            steps = objective.get("steps")
            device_ids = {
                str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                if isinstance(item, Mapping)
            }
            if not isinstance(steps, list) or not steps:
                issues.append(ValidationIssue(
                    "error", "complete_sequence requires a non-empty steps list", "objective"
                ))
            elif len(steps) > 64:
                issues.append(ValidationIssue("error", "complete_sequence supports at most 64 steps", "objective"))
            else:
                for index, raw_step in enumerate(steps):
                    try:
                        step = _mapping(raw_step, f"objective.steps[{index}]")
                        device_id = _required_text(step, "id", f"objective.steps[{index}].id")
                        if device_id not in device_ids:
                            issues.append(ValidationIssue(
                                "error", f"sequence references missing puzzle device {device_id!r}", device_id
                            ))
                        if type(step.get("state", True)) not in (bool, int):
                            issues.append(ValidationIssue(
                                "error", f"sequence state for {device_id!r} must be bool or int", device_id
                            ))
                    except LevelFileError as exc:
                        issues.append(ValidationIssue("error", str(exc), "objective"))
            timeout = objective.get("timeout_seconds", 0)
            if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout < 0:
                issues.append(ValidationIssue(
                    "error", "complete_sequence timeout_seconds must be a non-negative number", "objective"
                ))
            elif timeout > 0 and timeout < 0.1:
                issues.append(ValidationIssue(
                    "error", "complete_sequence timeout_seconds must be at least 0.1 seconds", "objective"
                ))
        school = objective.get("school")
        if school is not None:
            try:
                school_data = _mapping(school, "objective.school")
                device_ids = {
                    str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                    if isinstance(item, Mapping)
                }
                start = school_data.get("start", {"x": 430.0, "y": 320.0})
                start_x = start_y = None
                if isinstance(start, Mapping):
                    start_x = _number(start.get("x"), "objective.school.start.x")
                    start_y = _number(start.get("y"), "objective.school.start.y")
                elif isinstance(start, (list, tuple)) and len(start) == 2:
                    start_x = _number(start[0], "objective.school.start.x")
                    start_y = _number(start[1], "objective.school.start.y")
                else:
                    issues.append(ValidationIssue("error", "school start must be a point with x and y", "objective.school.start"))
                school_bounds = _sequence(school_data.get("bounds", [
                    0.0, 0.0, width, height,
                ]), "objective.school.bounds")
                min_x, min_y, max_x, max_y = 0.0, 0.0, width, height
                if len(school_bounds) != 4:
                    issues.append(ValidationIssue("error", "school bounds must be [min_x,min_y,max_x,max_y]", "objective.school.bounds"))
                else:
                    min_x, min_y, max_x, max_y = (
                        _number(value, f"objective.school.bounds[{index}]")
                        for index, value in enumerate(school_bounds)
                    )
                if min_x >= max_x or min_y >= max_y:
                    issues.append(ValidationIssue("error", "school bounds must have positive width and height", "objective.school.bounds"))
                if min_x < 0 or min_y < 0 or max_x > width or max_y > height:
                    issues.append(ValidationIssue("error", "school bounds must be contained in the level", "objective.school.bounds"))
                if start_x is not None and start_y is not None and not (
                    min_x <= start_x <= max_x and min_y <= start_y <= max_y
                ):
                    issues.append(ValidationIssue("error", "school start must be inside school bounds", "objective.school.start"))
                speed = _number(school_data.get("speed", 145.0), "objective.school.speed", minimum=0.0, maximum=260.0)
                _number(school_data.get("scatter_speed", 92.0), "objective.school.scatter_speed", minimum=0.0, maximum=260.0)
                _number(school_data.get("scatter_seconds", 1.5), "objective.school.scatter_seconds", minimum=0.0, maximum=10.0)
                _number(school_data.get("reform_seconds", 1.0), "objective.school.reform_seconds", minimum=0.0, maximum=10.0)
                call_radius = _number(school_data.get("call_radius", 900.0), "objective.school.call_radius", minimum=1.0, maximum=5000.0)
                follow_seconds = _number(school_data.get("follow_seconds", 8.0), "objective.school.follow_seconds", minimum=0.0, maximum=600.0)
                member_count = school_data.get("member_count", 5)
                if type(member_count) is not int or not 1 <= member_count <= 12:
                    issues.append(ValidationIssue("error", "school member_count must be an integer from 1 to 12", "objective.school.member_count"))
                offsets = school_data.get("member_offsets", [])
                if not isinstance(offsets, (list, tuple)) or not offsets:
                    issues.append(ValidationIssue("error", "school member_offsets must contain at least one number", "objective.school.member_offsets"))
                else:
                    for index, offset in enumerate(offsets):
                        _number(offset, f"objective.school.member_offsets[{index}]", minimum=-500.0, maximum=500.0)
                tags = school_data.get("field_tags", [])
                allowed_tags = {"attractible", "repellible", "lureable", "flee_light"}
                if not isinstance(tags, list) or any(tag not in allowed_tags for tag in tags):
                    issues.append(ValidationIssue("error", "school field_tags must use supported field-response tags", "objective.school.field_tags"))
                route = _sequence(school_data.get("route", []), "objective.school.route")
                if len(route) > 64:
                    issues.append(ValidationIssue("error", "school route supports at most 64 waypoints", "objective.school.route"))
                route_ids: set[str] = set()
                for index, raw_waypoint in enumerate(route):
                    waypoint = _mapping(raw_waypoint, f"objective.school.route[{index}]")
                    waypoint_id = _required_text(waypoint, "id", f"objective.school.route[{index}].id")
                    if waypoint_id in route_ids:
                        issues.append(ValidationIssue("error", f"duplicate school waypoint id {waypoint_id!r}", waypoint_id))
                    route_ids.add(waypoint_id)
                    wx = _number(waypoint.get("x"), f"{waypoint_id}.x")
                    wy = _number(waypoint.get("y"), f"{waypoint_id}.y")
                    if not (min_x <= wx <= max_x and min_y <= wy <= max_y):
                        issues.append(ValidationIssue("error", f"school waypoint {waypoint_id!r} is outside school bounds", waypoint_id))
                    waypoint_device = waypoint.get("device_id")
                    if waypoint_device is not None and waypoint_device not in device_ids:
                        issues.append(ValidationIssue("error", f"school waypoint references missing device {waypoint_device!r}", waypoint_id))
                    if type(waypoint.get("state", True)) not in (bool, int):
                        issues.append(ValidationIssue("error", f"school waypoint {waypoint_id!r} state must be boolean or integer", waypoint_id))
                lure = school_data.get("lure")
                if lure is not None:
                    lure_data = _mapping(lure, "objective.school.lure")
                    lure_device = _required_text(lure_data, "device_id", "objective.school.lure.device_id")
                    if lure_device not in device_ids:
                        issues.append(ValidationIssue("error", f"school lure references missing device {lure_device!r}", lure_device))
                    _number(lure_data.get("x"), "objective.school.lure.x")
                    _number(lure_data.get("y"), "objective.school.lure.y")
                    _number(lure_data.get("radius", 1050.0), "objective.school.lure.radius", minimum=1.0, maximum=5000.0)
                    _number(lure_data.get("arrival_radius", 42.0), "objective.school.lure.arrival_radius", minimum=1.0, maximum=500.0)
                plate = school_data.get("plate")
                if plate is not None:
                    plate_data = _mapping(plate, "objective.school.plate")
                    for key in ("device_id", "cache_device_id"):
                        plate_device = _required_text(plate_data, key, f"objective.school.plate.{key}")
                        if plate_device not in device_ids:
                            issues.append(ValidationIssue("error", f"school plate references missing device {plate_device!r}", plate_device))
                    _number(plate_data.get("x"), "objective.school.plate.x")
                    _number(plate_data.get("y"), "objective.school.plate.y")
                    _number(plate_data.get("radius", 58.0), "objective.school.plate.radius", minimum=1.0, maximum=500.0)
                    _number(plate_data.get("hold_seconds", 0.5), "objective.school.plate.hold_seconds", minimum=0.0, maximum=60.0)
                entity_current = school_data.get("entity_current")
                if entity_current is not None:
                    current = _mapping(entity_current, "objective.school.entity_current")
                    for key in ("x", "y", "w", "h", "flow_x", "flow_y"):
                        _number(current.get(key), f"objective.school.entity_current.{key}")
                    if _number(current.get("w"), "objective.school.entity_current.w") <= 0 or _number(current.get("h"), "objective.school.entity_current.h") <= 0:
                        issues.append(ValidationIssue("error", "school entity-current width and height must be positive", "objective.school.entity_current"))
                    current_device = current.get("device_id")
                    if current_device is not None and current_device not in device_ids:
                        issues.append(ValidationIssue("error", f"school entity current references missing device {current_device!r}", str(current_device)))
                    if type(current.get("device_value", True)) not in (bool, int):
                        issues.append(ValidationIssue("error", "school entity-current device_value must be boolean or integer", "objective.school.entity_current"))
                    _number(current.get("max_speed", 260.0), "objective.school.entity_current.max_speed", minimum=0.0, maximum=1000.0)
            except LevelFileError as exc:
                issues.append(ValidationIssue("error", str(exc), "objective.school"))

        companion = objective.get("companion")
        if companion is not None:
            try:
                config = _mapping(companion, "objective.companion")
                device_ids = {
                    str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                    if isinstance(item, Mapping)
                }
                if "enabled" in config and type(config["enabled"]) is not bool:
                    issues.append(ValidationIssue("error", "companion enabled must be boolean", "objective.companion.enabled"))
                for key in ("recover_to_start", "recover_during_assist"):
                    if key in config and type(config[key]) is not bool:
                        issues.append(ValidationIssue(
                            "error", f"companion {key} must be boolean",
                            f"objective.companion.{key}",
                        ))
                start = config.get("start", {})
                if not isinstance(start, Mapping):
                    issues.append(ValidationIssue("error", "companion start must be an object", "objective.companion.start"))
                else:
                    for axis in ("x", "y"):
                        if axis in start and (
                            isinstance(start[axis], bool) or not isinstance(start[axis], (int, float))
                            or not math.isfinite(float(start[axis]))
                        ):
                            issues.append(ValidationIssue("error", f"companion start {axis} must be a finite number", "objective.companion.start"))
                bounds = config.get("bounds")
                if bounds is not None:
                    if (not isinstance(bounds, (list, tuple)) or len(bounds) != 4
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) for value in bounds)
                            or (len(bounds) == 4 and (bounds[0] >= bounds[1] or bounds[2] >= bounds[3]))):
                        issues.append(ValidationIssue("error", "companion bounds must be four finite values with min less than max", "objective.companion.bounds"))
                for key, default, minimum, maximum in (
                    ("command_radius", 118.0, 1.0, 1000.0),
                    ("follow_distance", 98.0, 1.0, 2000.0),
                    ("speed", 195.0, 0.0, 2000.0),
                    ("recover_distance", 1500.0, 1.0, 10000.0),
                    ("task_range", 48.0, 1.0, 1000.0),
                ):
                    value = config.get(key, default)
                    if (isinstance(value, bool) or not isinstance(value, (int, float))
                            or not math.isfinite(float(value)) or not minimum <= float(value) <= maximum):
                        issues.append(ValidationIssue("error", f"companion {key} must be between {minimum:g} and {maximum:g}", f"objective.companion.{key}"))
                task = config.get("task", {})
                if not isinstance(task, Mapping):
                    issues.append(ValidationIssue("error", "companion task must be an object", "objective.companion.task"))
                else:
                    if task:
                        task_device = _required_text(task, "device_id", "objective.companion.task.device_id")
                        if task_device not in device_ids:
                            issues.append(ValidationIssue("error", f"companion task references missing puzzle device {task_device!r}", task_device))
                        for axis in ("x", "y"):
                            value = task.get(axis)
                            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                                issues.append(ValidationIssue("error", f"companion task {axis} must be a finite number", "objective.companion.task"))
                        if type(task.get("state", True)) not in (bool, int):
                            issues.append(ValidationIssue("error", "companion task state must be boolean or integer", "objective.companion.task.state"))
                        prerequisites = _sequence(task.get("prerequisites", []), "objective.companion.task.prerequisites")
                        if len(prerequisites) > 32:
                            issues.append(ValidationIssue("error", "companion task supports at most 32 prerequisites", "objective.companion.task.prerequisites"))
                        seen_prerequisites: set[str] = set()
                        for prerequisite_index, raw_requirement in enumerate(prerequisites):
                            requirement = _mapping(raw_requirement, f"objective.companion.task.prerequisites[{prerequisite_index}]")
                            prerequisite_id = _required_text(requirement, "id", f"objective.companion.task.prerequisites[{prerequisite_index}].id")
                            if prerequisite_id in seen_prerequisites:
                                issues.append(ValidationIssue("error", f"duplicate companion prerequisite {prerequisite_id!r}", prerequisite_id))
                            seen_prerequisites.add(prerequisite_id)
                            if prerequisite_id not in device_ids:
                                issues.append(ValidationIssue("error", f"companion prerequisite references missing puzzle device {prerequisite_id!r}", prerequisite_id))
                            if type(requirement.get("state", True)) not in (bool, int):
                                issues.append(ValidationIssue("error", f"companion prerequisite {prerequisite_id!r} state must be boolean or integer", prerequisite_id))
                plates = config.get("plates", [])
                if not isinstance(plates, list) or len(plates) > 32:
                    issues.append(ValidationIssue("error", "companion plates must be a list of at most 32 entries", "objective.companion.plates"))
                else:
                    for index, raw_plate in enumerate(plates):
                        plate = _mapping(raw_plate, f"objective.companion.plates[{index}]")
                        plate_device = _required_text(plate, "device_id", f"objective.companion.plates[{index}].device_id")
                        if plate_device not in device_ids:
                            issues.append(ValidationIssue("error", f"companion plate references missing puzzle device {plate_device!r}", plate_device))
                        for key in ("x", "y", "w", "h"):
                            value = plate.get(key)
                            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                                issues.append(ValidationIssue("error", f"companion plate {key} must be a finite number", f"objective.companion.plates[{index}]"))
                        if all(isinstance(plate.get(key), (int, float)) and not isinstance(plate.get(key), bool)
                               and math.isfinite(float(plate[key])) for key in ("w", "h")) and (plate["w"] <= 0 or plate["h"] <= 0):
                            issues.append(ValidationIssue("error", "companion plate width and height must be positive", f"objective.companion.plates[{index}]"))
                        for state_key in ("active_state", "inactive_state"):
                            if state_key in plate and type(plate[state_key]) not in (bool, int):
                                issues.append(ValidationIssue("error", f"companion plate {state_key} must be boolean or integer", f"objective.companion.plates[{index}]"))
            except LevelFileError as exc:
                issues.append(ValidationIssue("error", str(exc), "objective.companion"))
        shade = objective.get("shade")
        if shade is not None:
            try:
                shade_data = _mapping(shade, "objective.shade")
                device_ids = {
                    str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                    if isinstance(item, Mapping)
                }
                interactions = _sequence(
                    shade_data.get("interactions", []), "objective.shade.interactions"
                )
                seen_interactions: set[str] = set()
                for interaction in interactions:
                    if not isinstance(interaction, str) or not interaction.strip():
                        issues.append(ValidationIssue(
                            "error", "Norn's Shade interactions must be non-empty device IDs",
                            "objective.shade.interactions",
                        ))
                        continue
                    if interaction in seen_interactions:
                        issues.append(ValidationIssue(
                            "error", f"duplicate Norn's Shade interaction {interaction!r}",
                            "objective.shade.interactions",
                        ))
                    seen_interactions.add(interaction)
                    if interaction not in device_ids:
                        issues.append(ValidationIssue(
                            "error", f"Norn's Shade references missing interaction device {interaction!r}",
                            interaction,
                        ))
                plates = _sequence(shade_data.get("plates", []), "objective.shade.plates")
                if len(plates) > 32:
                    issues.append(ValidationIssue(
                        "error", "Norn's Shade supports at most 32 plates", "objective.shade.plates"
                    ))
                for index, raw_plate in enumerate(plates):
                    plate_path = f"objective.shade.plates[{index}]"
                    plate = _mapping(raw_plate, plate_path)
                    plate_device = _required_text(plate, "device_id", f"{plate_path}.device_id")
                    if plate_device not in device_ids:
                        issues.append(ValidationIssue(
                            "error", f"Norn's Shade plate references missing puzzle device {plate_device!r}",
                            plate_device,
                        ))
                    for axis in ("x", "y", "w", "h"):
                        value = plate.get(axis)
                        if (isinstance(value, bool) or not isinstance(value, (int, float))
                                or not math.isfinite(float(value))):
                            issues.append(ValidationIssue(
                                "error", f"Norn's Shade plate {axis} must be a finite number", plate_path
                            ))
                    if all(isinstance(plate.get(axis), (int, float))
                           and not isinstance(plate.get(axis), bool)
                           and math.isfinite(float(plate[axis])) for axis in ("w", "h")) and (
                               plate["w"] <= 0 or plate["h"] <= 0
                           ):
                        issues.append(ValidationIssue(
                            "error", "Norn's Shade plate width and height must be positive", plate_path
                        ))
                    for state_key in ("active_state", "inactive_state"):
                        if state_key in plate and type(plate[state_key]) not in (bool, int):
                            issues.append(ValidationIssue(
                                "error", f"Norn's Shade plate {state_key} must be boolean or integer",
                                plate_path,
                            ))
            except LevelFileError as exc:
                issues.append(ValidationIssue("error", str(exc), "objective.shade"))
        diver_plates = objective.get("diver_plates", [])
        if not isinstance(diver_plates, list) or len(diver_plates) > 32:
            issues.append(ValidationIssue(
                "error", "diver_plates must be a list of at most 32 entries", "objective.diver_plates"
            ))
        else:
            device_ids = {
                str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                if isinstance(item, Mapping)
            }
            plate_ids: set[str] = set()
            plate_device_ids: set[str] = set()
            plate_roles: set[str] = set()
            for index, raw_plate in enumerate(diver_plates):
                try:
                    plate = _mapping(raw_plate, f"objective.diver_plates[{index}]")
                    plate_id = _required_text(plate, "id", f"objective.diver_plates[{index}].id")
                    if plate_id in plate_ids:
                        issues.append(ValidationIssue("error", f"duplicate diver plate id {plate_id!r}", plate_id))
                    plate_ids.add(plate_id)
                    role = plate.get("role")
                    if role is not None:
                        if role not in {"Dawn", "Dusk", "Diver plate"}:
                            issues.append(ValidationIssue("error", f"invalid diver plate role {role!r}", plate_id))
                        elif role in {"Dawn", "Dusk"}:
                            if role in plate_roles:
                                issues.append(ValidationIssue("error", f"duplicate duet role {role!r}", plate_id))
                            plate_roles.add(role)
                    plate_device = _required_text(
                        plate, "device_id", f"objective.diver_plates[{index}].device_id"
                    )
                    if plate_device in plate_device_ids:
                        issues.append(ValidationIssue("error", f"multiple diver plates use device {plate_device!r}", plate_device))
                    plate_device_ids.add(plate_device)
                    if plate_device not in device_ids:
                        issues.append(ValidationIssue(
                            "error", f"diver plate references missing puzzle device {plate_device!r}", plate_device
                        ))
                    for key in ("x", "y", "w", "h"):
                        value = plate.get(key)
                        if (isinstance(value, bool) or not isinstance(value, (int, float))
                                or not math.isfinite(float(value))):
                            issues.append(ValidationIssue(
                                "error", f"diver plate {key} must be a finite number",
                                f"objective.diver_plates[{index}]"
                            ))
                    if all(isinstance(plate.get(key), (int, float)) and not isinstance(plate.get(key), bool)
                           and math.isfinite(float(plate[key])) for key in ("w", "h")) and (
                               plate["w"] <= 0 or plate["h"] <= 0
                           ):
                        issues.append(ValidationIssue(
                            "error", "diver plate width and height must be positive",
                            f"objective.diver_plates[{index}]"
                        ))
                    if all(
                        isinstance(plate.get(key), (int, float))
                        and not isinstance(plate.get(key), bool)
                        and math.isfinite(float(plate[key]))
                        for key in ("x", "y", "w", "h")
                    ):
                        px, py = float(plate["x"]), float(plate["y"])
                        pw, ph = float(plate["w"]), float(plate["h"])
                        if px < 0 or py < 0 or px + pw > width or py + ph > height:
                            issues.append(ValidationIssue(
                                "error", "diver plate must be fully contained in the level",
                                f"objective.diver_plates[{index}]"
                            ))
                    for state_key in ("active_state", "inactive_state"):
                        if state_key in plate and type(plate[state_key]) not in (bool, int):
                            issues.append(ValidationIssue(
                                "error", f"diver plate {state_key} must be boolean or integer",
                                f"objective.diver_plates[{index}]"
                            ))
                    if "actor_index" in plate and plate["actor_index"] is not None and (
                        type(plate["actor_index"]) is not int or not 0 <= plate["actor_index"] <= 1
                    ):
                        issues.append(ValidationIssue(
                            "error", "diver plate actor_index must be null, 0 or 1",
                            f"objective.diver_plates[{index}]"
                        ))
                    if "center_test" in plate and type(plate["center_test"]) is not bool:
                        issues.append(ValidationIssue(
                            "error", "diver plate center_test must be boolean",
                            f"objective.diver_plates[{index}]"
                        ))
                    _number(
                        plate.get("required_dwell_seconds", 0.0),
                        "diver plate required_dwell_seconds",
                        minimum=0.0, maximum=60.0,
                    )
                except LevelFileError as exc:
                    issues.append(ValidationIssue("error", str(exc), f"objective.diver_plates[{index}]"))
        duet = objective.get("duet")
        if duet is not None:
            try:
                duet_data = _mapping(duet, "objective.duet")
                min_players = duet_data.get("min_players", 2)
                if type(min_players) is not int or not 2 <= min_players <= 2:
                    issues.append(ValidationIssue(
                        "error", "objective.duet min_players must be 2", "objective.duet"
                    ))
                device_ids = {
                    str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                    if isinstance(item, Mapping)
                }
                for key in ("dawn_device", "dusk_device", "solo_switch_device", "cache_device"):
                    device_id = _required_text(duet_data, key, f"objective.duet.{key}")
                    if device_id not in device_ids:
                        issues.append(ValidationIssue(
                            "error", f"objective.duet references missing puzzle device {device_id!r}",
                            device_id,
                        ))
            except LevelFileError as exc:
                issues.append(ValidationIssue("error", str(exc), "objective.duet"))
        acoustic_memory = objective.get("acoustic_memory")
        if acoustic_memory is not None:
            try:
                memory = _mapping(acoustic_memory, "objective.acoustic_memory")
                bounds = _mapping(memory.get("bounds"), "objective.acoustic_memory.bounds")
                for key in ("x", "y"):
                    _number(bounds.get(key), f"objective.acoustic_memory.bounds.{key}")
                for key in ("w", "h"):
                    _number(bounds.get(key), f"objective.acoustic_memory.bounds.{key}", minimum=1.0, maximum=5000.0)
                console = _mapping(memory.get("console"), "objective.acoustic_memory.console")
                _number(console.get("x"), "objective.acoustic_memory.console.x")
                _number(console.get("y"), "objective.acoustic_memory.console.y")
                _number(console.get("radius"), "objective.acoustic_memory.console.radius", minimum=1.0, maximum=1000.0)
                max_pulses = memory.get("max_pulses", 4)
                min_pulses = memory.get("min_pulses", 2)
                max_echoes = memory.get("max_echoes_per_pulse", 12)
                if type(max_echoes) is not int or not 1 <= max_echoes <= 32:
                    issues.append(ValidationIssue(
                        "error", "objective.acoustic_memory.max_echoes_per_pulse must be 1–32",
                        "objective.acoustic_memory",
                    ))
                if type(max_pulses) is not int or not 2 <= max_pulses <= 16:
                    issues.append(ValidationIssue(
                        "error", "objective.acoustic_memory.max_pulses must be 2–16",
                        "objective.acoustic_memory",
                    ))
                if type(min_pulses) is not int or not 2 <= min_pulses <= max_pulses:
                    issues.append(ValidationIssue(
                        "error", "objective.acoustic_memory.min_pulses must be 2–max_pulses",
                        "objective.acoustic_memory",
                    ))
                _number(memory.get("replay_interval_seconds", 0.65),
                        "objective.acoustic_memory.replay_interval_seconds", minimum=0.1, maximum=10.0)
                _number(memory.get("reveal_duration_seconds", 9.0),
                        "objective.acoustic_memory.reveal_duration_seconds", minimum=0.1, maximum=60.0)
                _number(memory.get("min_origin_separation", 220.0),
                        "objective.acoustic_memory.min_origin_separation", minimum=0.0, maximum=5000.0)
                device_ids = {
                    str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                    if isinstance(item, Mapping)
                }
                reveal_id = _required_text(
                    memory, "reveal_device_id", "objective.acoustic_memory.reveal_device_id"
                )
                if reveal_id not in device_ids:
                    issues.append(ValidationIssue(
                        "error", f"acoustic memory references missing reveal device {reveal_id!r}", reveal_id
                    ))
                surface_ids = {
                    str(item.get("id")) for item in _sequence(data.get("echo_surfaces", []), "echo_surfaces")
                    if isinstance(item, Mapping)
                }
                required_surfaces = _sequence(
                    memory.get("required_surface_ids", []),
                    "objective.acoustic_memory.required_surface_ids",
                )
                if not required_surfaces or len(required_surfaces) > 16:
                    issues.append(ValidationIssue(
                        "error", "objective.acoustic_memory.required_surface_ids must contain 1–16 ids",
                        "objective.acoustic_memory",
                    ))
                for surface_id in required_surfaces:
                    if not isinstance(surface_id, str) or surface_id not in surface_ids:
                        issues.append(ValidationIssue(
                            "error", f"acoustic memory references missing echo surface {surface_id!r}",
                            "objective.acoustic_memory",
                        ))
            except LevelFileError as exc:
                issues.append(ValidationIssue("error", str(exc), "objective.acoustic_memory"))
        boss_station = objective.get("boss_station")
        if boss_station is not None:
            try:
                station = _mapping(boss_station, "objective.boss_station")
                trigger = station.get("trigger", "device")
                if trigger not in {"device", "sonar"}:
                    raise LevelFileError("objective.boss_station.trigger must be device or sonar")
                device_ids = {
                    str(item.get("id")) for item in _sequence(data.get("puzzle_devices", []), "puzzle_devices")
                    if isinstance(item, Mapping)
                }
                station_device_id = station.get("device_id")
                if trigger == "device":
                    station_device_id = _required_text(
                        station, "device_id", "objective.boss_station.device_id"
                    )
                    if station_device_id not in device_ids:
                        issues.append(ValidationIssue(
                            "error", f"boss station references missing puzzle device {station_device_id!r}",
                            station_device_id,
                        ))
                    if type(station.get("active_state", True)) not in (bool, int):
                        issues.append(ValidationIssue(
                            "error", "boss station active_state must be boolean or integer", station_device_id
                        ))
                elif "requires_complete" in station and type(station["requires_complete"]) is not bool:
                    issues.append(ValidationIssue(
                        "error", "sonar boss station requires_complete must be boolean", "objective.boss_station"
                    ))
                if "x" in station or "y" in station or "radius" in station:
                    _number(station.get("x"), "objective.boss_station.x")
                    _number(station.get("y"), "objective.boss_station.y")
                    _number(station.get("radius"), "objective.boss_station.radius", minimum=0.001, maximum=5000)
                window = station.get("window_seconds", 3.0)
                if isinstance(window, bool) or not isinstance(window, (int, float)) or not math.isfinite(float(window)) or not 0.1 <= float(window) <= 60:
                    issues.append(ValidationIssue("error", "boss station window_seconds must be between 0.1 and 60", station_device_id))
                cooldown = station.get("cooldown_seconds", 2.0)
                if isinstance(cooldown, bool) or not isinstance(cooldown, (int, float)) or not math.isfinite(float(cooldown)) or not 0 <= float(cooldown) <= 600:
                    issues.append(ValidationIssue("error", "boss station cooldown_seconds must be between 0 and 600", station_device_id))
            except LevelFileError as exc:
                issues.append(ValidationIssue("error", str(exc), "objective.boss_station"))
        if objective_type == "collect_all_badges" and badge_count == 0:
            issues.append(ValidationIssue("error", "collect_all_badges requires at least one badge", "collectibles"))
        if objective_type == "collect_n":
            count = objective.get("count", 1)
            if isinstance(count, bool) or not isinstance(count, int) or count < 1:
                issues.append(ValidationIssue("error", "collect_n count must be a positive integer"))
            else:
                target_kind = objective.get("target", "powerup")
                available = (
                    badge_count + powerup_count if target_kind == "either"
                    else badge_count if target_kind == "badge"
                    else powerup_count if target_kind == "powerup"
                    else 0
                )
                if target_kind not in {"badge", "powerup", "either"}:
                    issues.append(ValidationIssue("error", "collect_n target must be badge, powerup or either"))
                elif available < count:
                    issues.append(ValidationIssue("error", f"collect_n requires {count} {target_kind} item(s), but only {available} are placed", "collectibles"))
        boss = data.get("boss")
        if boss is not None:
            boss_data = _mapping(boss, "boss")
            boss_id = boss_data.get("id")
            definition = BOSS_DEFINITIONS.get(boss_id)
            if boss_id not in BOSS_IDS:
                issues.append(ValidationIssue("warning", f"unknown boss id {boss_id!r}", "boss"))
                if objective_type == "defeat_boss":
                    issues.append(ValidationIssue("error", "defeat_boss requires a supported boss definition", "boss"))
            last_solid = next((p for p in reversed(platforms) if not p.get("one_way", False)), None)
            if last_solid is None:
                issues.append(ValidationIssue("error", "a boss requires a last non-one-way arena platform", "boss"))
            elif definition is not None and _number(last_solid.get("w"), "boss arena width") <= definition.width:
                issues.append(ValidationIssue(
                    "error",
                    f"boss arena rule: the last non-one-way platform must be wider than {definition.name} ({definition.width:g} px)",
                    str(last_solid.get("id", "boss-arena")),
                ))
        elif objective_type == "defeat_boss":
            issues.append(ValidationIssue("error", "objective defeat_boss requires a boss", "boss"))

        background = _mapping(data.get("background"), "background")
        _hex(background.get("top"), "background.top")
        _hex(background.get("bottom"), "background.bottom")
        theme = _mapping(data.get("theme"), "theme")
        for key in ("terrain", "trim", "accent", "detail"):
            _hex(theme.get(key), f"theme.{key}")
        if theme.get("style") not in {"coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"}:
            issues.append(ValidationIssue("warning", f"unknown theme style {theme.get('style')!r}"))
        surface_data = data.get("surface_profile")
        if surface_data is not None:
            surface = _mapping(surface_data, "surface_profile")
            # Missing schema_version is the original v1 surface profile.
            # Preserve those documents while rejecting unknown future schemas.
            surface_version = surface.get("schema_version", 1)
            if type(surface_version) is not int or surface_version != 1:
                issues.append(ValidationIssue(
                    "error", f"unsupported surface_profile schema_version {surface_version!r}; expected 1",
                    "surface_profile",
                ))
            _number(surface.get("waterline_y"), "surface_profile.waterline_y", minimum=0.01)
            holes = _sequence(surface.get("holes"), "surface_profile.holes")
            if len(holes) > 16:
                issues.append(ValidationIssue(
                    "error", "surface_profile supports at most 16 openings", "surface_profile"
                ))
            hole_ids: set[str] = set()
            for index, raw_hole in enumerate(holes):
                hole = _mapping(raw_hole, f"surface_profile.holes[{index}]")
                hole_id = _required_text(
                    hole, "id", f"surface_profile.holes[{index}].id"
                )
                if hole_id in hole_ids:
                    issues.append(ValidationIssue(
                        "error", f"duplicate surface opening id {hole_id!r}", hole_id
                    ))
                hole_ids.add(hole_id)
                for key in ("x", "y", "w", "h"):
                    _number(hole.get(key), f"{hole_id}.{key}")
                if _number(hole.get("w"), f"{hole_id}.w") <= 0 or _number(
                    hole.get("h"), f"{hole_id}.h"
                ) <= 0:
                    issues.append(ValidationIssue(
                        "error", f"surface opening {hole_id!r} must have positive dimensions",
                        hole_id,
                    ))
            for key, default in (
                ("breach_min_speed", 155.0), ("air_gravity", 620.0),
                ("max_airtime", 1.15), ("spyhop_hold_seconds", 0.18),
                ("spyhop_offset", 10.0), ("surface_drag", 0.985),
            ):
                value = _number(surface.get(key, default), f"surface_profile.{key}")
                if key != "spyhop_offset" and value <= 0:
                    issues.append(ValidationIssue(
                        "error", f"surface_profile.{key} must be positive", "surface_profile"
                    ))
                if key == "surface_drag" and value > 1:
                    issues.append(ValidationIssue(
                        "error", "surface_profile.surface_drag must be at most 1",
                        "surface_profile",
                    ))
        issues.extend(_validate_campaign_runtime(data))
        issues.extend(_validate_campaign_provenance(data))
        issues.extend(_validate_campaign_mechanics(data))
        issues.extend(_validate_authored_puzzle(data))
        issues.extend(_validate_puzzle_devices(data))
        issues.extend(_validate_movable_objects(data))
        issues.extend(_validate_movable_fields(data))
        issues.extend(_validate_ecosystem_fields(data))
        issues.extend(_validate_current_zones(data))
        issues.extend(_validate_echo_surfaces(data))
        issues.extend(_validate_gravity_fields(data))
        issues.extend(_validate_moving_platforms(data))
        issues.extend(_validate_kelp_fields(data))
        issues.extend(_validate_predator_prey(data))
        issues.extend(_validate_light_network(data))
        issues.extend(_validate_environment_profiles(data))
    except Exception as exc:
        # Validation is a trust boundary: malformed or truncated JSON must be
        # reported as a readable issue, never escape into editor rendering.
        message = str(exc).strip() or exc.__class__.__name__
        issues.append(ValidationIssue("error", f"Invalid level document: {message}"))
    return issues


def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
    """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
    data = normalize_document(data)
    errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
    if errors:
        raise LevelFileError("; ".join(errors))
    platforms = tuple(Platform(
        float(p["x"]), float(p["y"]), float(p["w"]), float(p["h"]),
        bool(p.get("one_way", False)), str(p["id"]), float(p.get("angle", 0.0)),
    ) for p in data.get("platforms", []))
    platform_index = {p.id: i for i, p in enumerate(platforms)}
    enemies = tuple(EnemySpawnPoint(
        float(e["x"]), float(e["y"]), platform_index[str(e["platform"])],
        str(e.get("type", "walker")),
    ) for e in data.get("enemies", []) if e.get("type", "walker") in ENEMY_TYPES)
    hazards = tuple(Hazard(
        str(h["id"]), str(h["kind"]), float(h["x"]), float(h["y"]),
        float(h["w"]), float(h["h"]),
    ) for h in data.get("hazards", []) if h.get("kind") in HAZARD_KINDS)
    decorations = tuple(Decoration(
        str(d["kind"]), float(d["x"]), float(d["y"]), float(d.get("scale", 1.0)),
    ) for d in data.get("decorations", []))
    collectibles = tuple(Collectible(
        str(c["id"]), str(c["kind"]), float(c["x"]), float(c["y"]), c.get("power_up"),
    ) for c in data.get("collectibles", []) if c.get("kind") in COLLECTIBLE_KINDS)
    background, theme = data["background"], data["theme"]
    surface_data = data.get("surface_profile")
    surface_profile = None
    if surface_data is not None:
        surface_profile = SurfaceProfile(
            waterline_y=float(surface_data["waterline_y"]),
            holes=tuple(
                (str(hole["id"]), float(hole["x"]), float(hole["y"]),
                 float(hole["w"]), float(hole["h"]))
                for hole in surface_data["holes"]
            ),
            breach_min_speed=float(surface_data.get("breach_min_speed", 155.0)),
            air_gravity=float(surface_data.get("air_gravity", 620.0)),
            max_airtime=float(surface_data.get("max_airtime", 1.15)),
            spyhop_hold_seconds=float(surface_data.get("spyhop_hold_seconds", 0.18)),
            spyhop_offset=float(surface_data.get("spyhop_offset", 10.0)),
            surface_drag=float(surface_data.get("surface_drag", 0.985)),
        )
    movable_objects = [dict(item) for item in data.get("movable_objects", [])]
    movable_fields = [dict(item) for item in data.get("movable_fields", [])]
    campaign_runtime = data.get("objective", {}).get("campaign_runtime", {})
    if isinstance(campaign_runtime, Mapping) and campaign_runtime.get("schema_version") == 1:
        authored_roots = [
            item for section in ("root_weights", "anchors")
            for item in campaign_runtime.get(section, [])
            if isinstance(item, Mapping)
        ]
        for root in authored_roots:
            object_id = str(root.get("object_id", ""))
            speed = float(root.get("movement_speed", 220.0))
            gates = [dict(value) for value in root.get("gate", []) if isinstance(value, Mapping)]
            for movable in movable_objects:
                if movable.get("id") == object_id:
                    existing = [dict(value) for value in movable.get("requires", [])
                                if isinstance(value, Mapping)]
                    movable["requires"] = existing + [
                        gate for gate in gates
                        if not any(value.get("id") == gate.get("id") for value in existing)
                    ]
            for field in movable_fields:
                if object_id in field.get("object_ids", []):
                    field["strength"] = speed
                    existing = [dict(value) for value in field.get("requires", [])
                                if isinstance(value, Mapping)]
                    field["requires"] = existing + [
                        gate for gate in gates
                        if not any(value.get("id") == gate.get("id") for value in existing)
                    ]
    return CampaignLevel(
        number=0, id=str(data.get("id", "custom-level")), name=str(data.get("name", "Custom Level")),
        world_id=str(data.get("realm", "custom")), world_name=str(data.get("realm", "Custom")),
        width=int(data["width"]), height=int(data["height"]),
        start=(float(data["start"]["x"]), float(data["start"]["y"])),
        exit_bounds=(float(data["exit"]["x"]), float(data["exit"]["y"]),
                     float(data["exit"]["w"]), float(data["exit"]["h"])),
        background=(str(background["top"]), str(background["bottom"])),
        theme=tuple((key, str(theme[key])) for key in ("terrain", "trim", "accent", "detail", "style")),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=enemies, collectibles=collectibles,
        boss_id=(str(data["boss"]["id"]) if data.get("boss") and data["boss"].get("id") in BOSS_IDS else None),
        surface_profile=surface_profile,
        puzzle_devices=tuple(dict(device) for device in data.get("puzzle_devices", [])),
        movable_objects=tuple(movable_objects),
        movable_fields=tuple(movable_fields),
        ecosystem_fields=tuple(dict(item) for item in data.get("ecosystem_fields", [])),
        current_zones=tuple(dict(item) for item in data.get("current_zones", [])),
        echo_surfaces=tuple(dict(item) for item in data.get("echo_surfaces", [])),
        sonar_range=float(data.get("sonar_range", 800.0)),
        light_network=(dict(data["light_network"]) if isinstance(data.get("light_network"), Mapping) else None),
        breath_profile=(dict(data["breath_profile"]) if isinstance(data.get("breath_profile"), Mapping) else None),
        pressure_profile=(dict(data["pressure_profile"]) if isinstance(data.get("pressure_profile"), Mapping) else None),
        gravity_fields=tuple(dict(item) for item in data.get("gravity_fields", [])),
        moving_platforms=tuple(dict(item) for item in data.get("moving_platforms", [])),
        kelp_fields=tuple(dict(item) for item in data.get("kelp_fields", [])),
        predator_prey=(dict(data["predator_prey"]) if isinstance(data.get("predator_prey"), Mapping) else None),
    )


_FIELD_REQUIRED_TAG = {"attract": "attractible", "repel": "repellible", "flee_light": "flee_light", "lure": "lureable"}


def _fields_with_a_target(fields: Any, movable_objects: Any) -> list[Any]:
    """Activate only ecosystem fields that have a compatible movable target.

    Fields that act on actors the importer cannot yet bring over (for example the Level 2 glowfish school) would be
    inert and are rejected by the validator, which made the whole level unplayable. They stay preserved verbatim in
    ``authored_puzzle["ecosystem_fields"]`` and become active once the matching actor import exists.
    """
    objects = [item for item in (movable_objects or []) if isinstance(item, Mapping)]
    active: list[Any] = []
    for field in fields or []:
        required = _FIELD_REQUIRED_TAG.get(field.get("type")) if isinstance(field, Mapping) else None
        if required is None:  # unknown shape: keep it so the validator reports it
            active.append(field)
            continue
        targets = set(field.get("targets", []))
        if any(required in item.get("field_response_tags", []) and targets & set(item.get("field_response_tags", []))
               for item in objects):
            active.append(field)
    return active


def from_campaign_level(level: CampaignLevel) -> dict[str, Any]:
    """Export base fields and preserve authored mechanics as inert source snapshots.

    The source snapshot prevents campaign mechanics from silently disappearing
    during import/edit/save while typed editor/runtime adapters are being built.
    """
    platforms = [{
        "id": p.id or f"platform-{i + 1}", "x": p.x, "y": p.y,
        "w": p.width, "h": p.height, "one_way": p.one_way, "angle": p.angle,
    } for i, p in enumerate(level.platforms)]
    platform_ids = [p["id"] for p in platforms]
    enemies = []
    for i, spawn in enumerate(level.enemy_spawn_points):
        index = spawn.platform_index
        if 0 <= index < len(platform_ids):
            enemies.append({
                "id": f"enemy-{i + 1}", "type": getattr(spawn, "enemy_type", None) or "walker",
                "x": spawn.x, "y": spawn.y, "platform": platform_ids[index],
            })
    theme = dict(level.theme)
    document = {
        "format": FORMAT, "version": VERSION, "name": level.name, "author": "",
        "description": "", "realm": level.world_id, "width": level.width, "height": level.height,
        "start": {"x": level.start[0], "y": level.start[1]},
        "exit": {"x": level.exit_bounds[0], "y": level.exit_bounds[1],
                 "w": level.exit_bounds[2], "h": level.exit_bounds[3]},
        "background": {"top": level.background[0], "bottom": level.background[1]},
        "theme": {**{k: theme[k] for k in ("terrain", "trim", "accent", "detail")},
                  "style": theme.get("style", "coral")},
        "objective": {"type": "reach_exit"},
        "boss": {"id": level.boss_id} if level.boss_id else None,
        "platforms": platforms,
        "hazards": [{"id": h.id, "kind": h.kind, "x": h.x, "y": h.y,
                     "w": h.width, "h": h.height} for h in level.hazards],
        "decorations": [{"kind": d.kind, "x": d.x, "y": d.y, "scale": d.scale}
                        for d in level.decorations],
        "enemies": enemies,
        "collectibles": [{"id": c.id, "kind": c.kind, "x": c.x, "y": c.y,
                          **({"power_up": c.power_up} if c.power_up else {})}
                         for c in level.collectibles],
        "puzzle_devices": [dict(device) for device in level.puzzle_devices],
        "movable_objects": [dict(item) for item in level.movable_objects],
        "movable_fields": [dict(item) for item in level.movable_fields],
        "ecosystem_fields": [dict(item) for item in level.ecosystem_fields],
        "current_zones": [dict(item) for item in level.current_zones],
        "echo_surfaces": [dict(item) for item in level.echo_surfaces],
        "sonar_range": float(level.sonar_range),
        **({"light_network": dict(level.light_network)} if level.light_network is not None else {}),
        **({"breath_profile": dict(level.breath_profile)} if level.breath_profile is not None else {}),
        **({"pressure_profile": dict(level.pressure_profile)} if level.pressure_profile is not None else {}),
        **({"predator_prey": dict(level.predator_prey)} if level.predator_prey is not None else {}),
    }
    if level.surface_profile is not None:
        profile = level.surface_profile
        document["surface_profile"] = {
            "schema_version": 1,
            "waterline_y": profile.waterline_y,
            "holes": [
                {"id": hole_id, "x": x, "y": y, "w": width, "h": height}
                for hole_id, x, y, width, height in profile.holes
            ],
            "breach_min_speed": profile.breach_min_speed,
            "air_gravity": profile.air_gravity,
            "max_airtime": profile.max_airtime,
            "spyhop_hold_seconds": profile.spyhop_hold_seconds,
            "spyhop_offset": profile.spyhop_offset,
            "surface_drag": profile.surface_drag,
        }
    if 1 <= level.number <= 21:
        document["campaign_provenance"] = _campaign_provenance(level.number)
        authored_puzzle = _campaign_puzzle_snapshot(level.number)
        document["authored_puzzle"] = authored_puzzle
        if isinstance(authored_puzzle.get("breath_profile"), Mapping):
            # The authored puzzle snapshot contains the underwater air-zone
            # bounds. Keep them independent of the surface waterline and its
            # openings; the two systems may overlap without sharing geometry.
            document["breath_profile"] = dict(authored_puzzle["breath_profile"])
        if isinstance(authored_puzzle.get("pressure_profile"), Mapping):
            document["pressure_profile"] = dict(authored_puzzle["pressure_profile"])
        existing_device_ids = {item["id"] for item in document["puzzle_devices"]}
        document["puzzle_devices"].extend(
            dict(device) for device in authored_puzzle.get("devices", [])
            if device["id"] not in existing_device_ids
        )
        required_states = authored_puzzle.get("required_states", [])
        if required_states:
            document["objective"] = {
                "type": "complete_devices",
                "required_states": [dict(item) for item in required_states],
            }
        if authored_puzzle.get("campaign_runtime"):
            document["objective"]["campaign_runtime"] = dict(authored_puzzle["campaign_runtime"])
        if authored_puzzle.get("boss_station"):
            document["objective"]["boss_station"] = dict(authored_puzzle["boss_station"])
        if authored_puzzle.get("acoustic_memory"):
            document["objective"]["acoustic_memory"] = dict(authored_puzzle["acoustic_memory"])
        if authored_puzzle.get("shade"):
            document["objective"]["shade"] = dict(authored_puzzle["shade"])
        if authored_puzzle.get("companion"):
            document["objective"]["companion"] = dict(authored_puzzle["companion"])
        if authored_puzzle.get("school"):
            school = dict(authored_puzzle["school"])
            start = school.get("start")
            if isinstance(start, (list, tuple)) and len(start) == 2:
                school["start"] = {"x": float(start[0]), "y": float(start[1])}
            document["objective"]["school"] = school
        if authored_puzzle.get("diver_plates"):
            document["objective"]["diver_plates"] = [
                dict(item) for item in authored_puzzle["diver_plates"]
            ]
        if authored_puzzle.get("duet"):
            document["objective"]["duet"] = dict(authored_puzzle["duet"])
        if authored_puzzle.get("gravity_fields"):
            document["gravity_fields"] = [dict(item) for item in authored_puzzle["gravity_fields"]]
        if authored_puzzle.get("moving_platforms"):
            document["moving_platforms"] = [dict(item) for item in authored_puzzle["moving_platforms"]]
        if authored_puzzle.get("kelp_fields"):
            document["kelp_fields"] = [dict(item) for item in authored_puzzle["kelp_fields"]]
        if authored_puzzle.get("light_network"):
            document["light_network"] = dict(authored_puzzle["light_network"])
        if authored_puzzle.get("movable_fields") or authored_puzzle.get("ecosystem_fields") or authored_puzzle.get("current_zones") or authored_puzzle.get("echo_surfaces"):
            document["movable_objects"] = list(authored_puzzle["movable_objects"])
            document["movable_fields"] = list(authored_puzzle["movable_fields"])
            imported_ecosystem_fields = authored_puzzle.get("ecosystem_fields", [])
            document["ecosystem_fields"] = (
                list(imported_ecosystem_fields)
                if authored_puzzle.get("campaign_level") == 2
                else _fields_with_a_target(imported_ecosystem_fields, document["movable_objects"])
            )
            document["current_zones"] = list(authored_puzzle.get("current_zones", []))
            document["echo_surfaces"] = list(authored_puzzle.get("echo_surfaces", []))
            document["sonar_range"] = float(authored_puzzle.get("sonar_range") or 800.0)
            existing_devices = {item["id"] for item in document["puzzle_devices"]}
            document["puzzle_devices"].extend(
                dict(device) for device in authored_puzzle["field_devices"]
                if device["id"] not in existing_devices
            )
    return document


MAX_JSON_NESTING = 100
_JSON_STRING = re.compile(r'"(?:[^"\\]|\\.)*"')
_JSON_BRACKET = re.compile(r"[\[\]{}]")


def _json_nesting_exceeds(text: str, limit: int = MAX_JSON_NESTING) -> bool:
    """True when brackets nest deeper than `limit` (independent of the Python version's recursion limit)."""
    depth = 0
    for match in _JSON_BRACKET.finditer(_JSON_STRING.sub('""', text)):
        if match.group() in "[{":
            depth += 1
            if depth > limit:
                return True
        else:
            depth -= 1
    return False


def loads_level(text: str) -> dict[str, Any]:
    """Parse bounded UTF-8 JSON and return the full mapping.

    Unknown keys are intentionally retained for forward-compatible extensions.
    """
    if not isinstance(text, str):
        raise LevelFileError("Level JSON content must be text")
    try:
        encoded_size = len(text.encode("utf-8"))
    except UnicodeEncodeError as exc:
        raise LevelFileError(f"Level JSON is not valid UTF-8 text: {exc}") from exc
    if encoded_size > MAX_LEVEL_FILE_BYTES:
        raise LevelFileError(
            f"Level file is too large ({encoded_size} bytes; maximum is {MAX_LEVEL_FILE_BYTES})"
        )
    if _json_nesting_exceeds(text):
        raise LevelFileError("Invalid level JSON: nesting is too deep")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LevelFileError(f"Invalid level JSON: {exc}") from exc
    except RecursionError as exc:
        raise LevelFileError("Invalid level JSON: nesting is too deep") from exc
    if not isinstance(data, dict):
        raise LevelFileError("Level JSON root must be an object")
    return data


def load_level_with_source(path: str | Path) -> tuple[dict[str, Any], bytes]:
    """Read a level once and return its normalized document with the exact source bytes."""
    source = Path(path)
    try:
        with source.open("rb") as stream:
            raw = stream.read(MAX_LEVEL_FILE_BYTES + 1)
    except OSError as exc:
        raise LevelFileError(f"Could not read level file: {exc}") from exc
    if len(raw) > MAX_LEVEL_FILE_BYTES:
        raise LevelFileError(
            f"Level file is too large (maximum is {MAX_LEVEL_FILE_BYTES} bytes)"
        )
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LevelFileError(f"Level file is not valid UTF-8: {exc}") from exc
    return normalize_document(loads_level(text)), raw


def load_level(path: str | Path) -> dict[str, Any]:
    """Read a bounded UTF-8 level file and normalize optional collections."""
    document, _ = load_level_with_source(path)
    return document


def dumps_level(data: Mapping[str, Any]) -> str:
    """Serialize a document, retaining extensions and rejecting invalid JSON values."""
    if not isinstance(data, Mapping):
        raise LevelFileError("Level document must be an object")
    try:
        return json.dumps(dict(data), ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    except (TypeError, ValueError, RecursionError) as exc:
        detail = str(exc).strip() or exc.__class__.__name__
        raise LevelFileError(f"Could not serialize level document: {detail}") from exc


def save_level(path: str | Path, data: Mapping[str, Any]) -> None:
    """Atomically save a level, retaining the previous file as a .bak copy.

    Both temporary files are created beside their destination so replacement stays
    on the same filesystem. A failed write never replaces the current level.
    """
    destination = Path(path)
    payload = dumps_level(data).encode("utf-8")
    destination.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=destination.name + ".", suffix=".tmp", dir=str(destination.parent)
    )
    backup_temp_name: str | None = None
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())

        if destination.exists():
            backup = destination.with_suffix(destination.suffix + ".bak")
            backup_fd, backup_temp_name = tempfile.mkstemp(
                prefix=backup.name + ".", suffix=".tmp", dir=str(backup.parent)
            )
            with os.fdopen(backup_fd, "wb") as backup_stream:
                with destination.open("rb") as current:
                    while True:
                        chunk = current.read(1024 * 1024)
                        if not chunk:
                            break
                        backup_stream.write(chunk)
                backup_stream.flush()
                os.fsync(backup_stream.fileno())
            os.replace(backup_temp_name, backup)
            backup_temp_name = None

        os.replace(temp_name, destination)
        temp_name = ""
    finally:
        for temporary in (temp_name, backup_temp_name):
            if temporary:
                try:
                    os.unlink(temporary)
                except FileNotFoundError:
                    pass
