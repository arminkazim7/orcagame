"""Headless, deterministic evaluation of authored ecosystem fields.

This module computes acceleration only. It deliberately does not move actors,
perform collision, mutate puzzle state, or depend on Pygame.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable, Mapping

FIELD_TYPES = frozenset({"attract", "repel", "flee_light", "lure"})
FALLOFFS = frozenset({"linear", "smoothstep", "constant"})
OCCLUSION_MODES = frozenset({"none", "solid_geometry"})
RESPONSE_TAGS = frozenset({"attractible", "repellible", "lureable", "flee_light", "field_immune"})


@dataclass(frozen=True, slots=True)
class FieldSpec:
    id: str
    type: str
    center: tuple[float, float]
    radius: float
    strength: float
    falloff: str
    targets: frozenset[str]
    source_id: str | None = None
    source_value: bool | int | float = True
    when: tuple[str, bool | int | float] | None = None
    enabled: bool = True
    max_acceleration: float | None = None
    occlusion: str = "none"

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("field id must be a non-empty string")
        if not isinstance(self.type, str) or self.type not in FIELD_TYPES:
            raise ValueError(f"unsupported field type: {self.type!r}")
        if not isinstance(self.center, (tuple, list)) or len(self.center) != 2 or not all(
            type(value) in (int, float) and math.isfinite(value) for value in self.center
        ):
            raise ValueError("field center must contain two finite coordinates")
        object.__setattr__(self, "center", (float(self.center[0]), float(self.center[1])))
        if type(self.radius) not in (int, float) or not math.isfinite(self.radius) or self.radius <= 0:
            raise ValueError("field radius must be finite and positive")
        if type(self.strength) not in (int, float) or not math.isfinite(self.strength) or self.strength < 0:
            raise ValueError("field strength must be finite and non-negative")
        if not isinstance(self.falloff, str) or self.falloff not in FALLOFFS:
            raise ValueError(f"unsupported falloff: {self.falloff!r}")
        if not isinstance(self.targets, (set, frozenset, tuple, list)) or not self.targets or any(
            not isinstance(tag, str) or tag not in RESPONSE_TAGS for tag in self.targets
        ):
            raise ValueError("targets must explicitly name known response tags")
        if len(set(self.targets)) != len(self.targets):
            raise ValueError("target response tags must be unique")
        object.__setattr__(self, "targets", frozenset(self.targets))
        if self.source_id is not None and (not isinstance(self.source_id, str) or not self.source_id.strip()):
            raise ValueError("source_id must be a non-empty string")
        if not isinstance(self.source_value, bool) and (type(self.source_value) not in (int, float) or not math.isfinite(self.source_value)):
            raise ValueError("source_value must be a boolean or finite number")
        if self.when is not None and (
            not isinstance(self.when, (tuple, list)) or len(self.when) != 2 or
            not isinstance(self.when[0], str) or not self.when[0].strip() or
            (not isinstance(self.when[1], bool) and (type(self.when[1]) not in (int, float) or not math.isfinite(self.when[1])))
        ):
            raise ValueError("when must contain a device ID and boolean or finite numeric value")
        if self.when is not None:
            object.__setattr__(self, "when", (self.when[0], self.when[1]))
        if not isinstance(self.enabled, bool):
            raise ValueError("enabled must be a boolean")
        if self.max_acceleration is not None and (
            type(self.max_acceleration) not in (int, float) or
            not math.isfinite(self.max_acceleration) or self.max_acceleration < 0
        ):
            raise ValueError("max_acceleration must be finite and non-negative")
        if not isinstance(self.occlusion, str) or self.occlusion not in OCCLUSION_MODES:
            raise ValueError(f"unsupported occlusion mode: {self.occlusion!r}")
        if self.occlusion == "solid_geometry" and self.type != "flee_light":
            raise ValueError("solid_geometry occlusion is only supported for flee_light fields")
        if self.type == "flee_light" and self.source_id is None:
            raise ValueError("flee_light fields require a source_id")

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> "FieldSpec":
        """Build a strictly validated spec from authored plain data."""
        if not isinstance(data, Mapping):
            raise ValueError("field definition must be a mapping")
        allowed = {
            "id", "type", "shape", "center", "radius", "strength", "falloff",
            "targets", "source_id", "source_value", "when", "enabled", "max_acceleration", "occlusion",
        }
        unknown = set(data) - allowed
        if unknown:
            raise ValueError(f"unknown field properties: {sorted(unknown)}")
        if data.get("shape", "circle") != "circle":
            raise ValueError("only circle fields are supported")
        center = data.get("center")
        targets = data.get("targets")
        if not isinstance(center, (list, tuple)) or len(center) != 2 or not all(
            type(value) in (int, float) and math.isfinite(value) for value in center
        ):
            raise ValueError("center must contain two finite numeric coordinates")
        if not isinstance(targets, (list, tuple, set, frozenset)) or not all(
            isinstance(tag, str) for tag in targets
        ):
            raise ValueError("targets must be a sequence of response-tag strings")
        if isinstance(targets, (list, tuple)) and len(set(targets)) != len(targets):
            raise ValueError("target response tags must be unique")
        try:
            return cls(
                id=data["id"], type=data["type"], center=(float(center[0]), float(center[1])),
                radius=data["radius"], strength=data["strength"],
                falloff=data.get("falloff", "linear"), targets=frozenset(targets),
                source_id=data.get("source_id"), source_value=data.get("source_value", True),
                when=tuple(data["when"][key] for key in ("deviceId", "value")) if data.get("when") is not None else None,
                enabled=data.get("enabled", True),
                max_acceleration=data.get("max_acceleration"),
                occlusion=data.get("occlusion", "none"),
            )
        except KeyError as exc:
            raise ValueError(f"missing required field property: {exc.args[0]}") from exc



@dataclass(frozen=True, slots=True)
class FieldTarget:
    id: str
    x: float
    y: float
    tags: frozenset[str]
    lure_active: bool = False


@dataclass(frozen=True, slots=True)
class FieldInfluence:
    field_id: str
    target_id: str
    ax: float
    ay: float


def _segment_intersects_rect(a: tuple[float, float], b: tuple[float, float],
                             rect: tuple[float, float, float, float]) -> bool:
    """Liang-Barsky segment/AABB test; rectangle is x, y, width, height."""
    x, y, w, h = rect
    if w < 0 or h < 0:
        raise ValueError("occluder width and height must be non-negative")
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x), (dx, x + w - a[0]),
                 (-dy, a[1] - y), (dy, y + h - a[1])):
        if p == 0:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return True


def _eligible(field: FieldSpec, target: FieldTarget, sources: Mapping[str, bool | int | float],
              occluders: tuple[tuple[float, float, float, float], ...]) -> bool:
    if not field.enabled or "field_immune" in target.tags or not (field.targets & target.tags):
        return False
    if field.source_id is not None:
        value = sources.get(field.source_id, False)
        if type(value) is not type(field.source_value) or value != field.source_value:
            return False
    if field.when is not None:
        value = sources.get(field.when[0])
        if type(value) is not type(field.when[1]) or value != field.when[1]:
            return False
    required = {
        "attract": "attractible", "repel": "repellible",
        "flee_light": "flee_light", "lure": "lureable",
    }[field.type]
    if required not in target.tags:
        return False
    if field.type == "lure" and not target.lure_active:
        return False
    if field.type == "flee_light" and field.occlusion == "solid_geometry":
        if any(_segment_intersects_rect(field.center, (target.x, target.y), rect)
               for rect in occluders):
            return False
    return True


def evaluate_fields(fields: Iterable[FieldSpec], targets: Iterable[FieldTarget], *,
                    source_states: Mapping[str, bool | int | float] | None = None,
                    occluders: Iterable[tuple[float, float, float, float]] = (),
                    max_total_acceleration: float = 900.0) -> dict[str, tuple[float, float]]:
    """Return capped acceleration by target ID, independent of input order.

    Sources default inactive. Field vectors are accumulated in stable field-ID
    order, and the total vector is clamped once per target.
    """
    if type(max_total_acceleration) not in (int, float) or not math.isfinite(max_total_acceleration) or max_total_acceleration < 0:
        raise ValueError("max_total_acceleration must be finite and non-negative")
    if source_states is None:
        source_states = {}
    if not isinstance(source_states, Mapping) or any(
        not isinstance(key, str) or not key.strip() or (not isinstance(value, bool) and (type(value) not in (int, float) or not math.isfinite(value)))
        for key, value in source_states.items()
    ):
        raise ValueError("source states must map non-empty IDs to booleans or finite numbers")
    fields = tuple(fields)
    targets = tuple(targets)
    if any(not isinstance(field, FieldSpec) for field in fields):
        raise ValueError("fields must contain validated FieldSpec records")
    if len({f.id for f in fields}) != len(fields):
        raise ValueError("field IDs must be unique")
    for target in targets:
        if (not isinstance(target.id, str) or not target.id.strip() or
            type(target.x) not in (int, float) or type(target.y) not in (int, float) or
            not math.isfinite(target.x) or not math.isfinite(target.y) or
            not isinstance(target.tags, (set, frozenset)) or
            any(not isinstance(tag, str) or tag not in RESPONSE_TAGS for tag in target.tags) or
            not isinstance(target.lure_active, bool)):
            raise ValueError("targets require an ID, finite position and known response tags")
    if len({t.id for t in targets}) != len(targets):
        raise ValueError("target IDs must be unique")
    for field in fields:
        expected_sources = []
        if field.source_id is not None:
            expected_sources.append((field.source_id, field.source_value))
        if field.when is not None:
            expected_sources.append((field.when[0], field.when[1]))
        for device_id, expected in expected_sources:
            actual = source_states.get(device_id)
            if actual is not None and type(actual) is not type(expected):
                raise ValueError("source state type must match its authored expected value")
    walls_list = []
    for rect in occluders:
        if (not isinstance(rect, (tuple, list)) or len(rect) != 4 or
            any(type(value) not in (int, float) or not math.isfinite(value) for value in rect) or
            rect[2] < 0 or rect[3] < 0):
            raise ValueError("occluders must be finite x/y/width/height rectangles")
        walls_list.append(tuple(float(value) for value in rect))
    walls = tuple(walls_list)
    result: dict[str, tuple[float, float]] = {}
    for target in sorted(targets, key=lambda item: item.id):
        if not all(math.isfinite(v) for v in (target.x, target.y)):
            raise ValueError(f"target {target.id!r} has non-finite position")
        ax = ay = 0.0
        for field in sorted(fields, key=lambda item: item.id):
            if not _eligible(field, target, source_states, walls):
                continue
            dx, dy = field.center[0] - target.x, field.center[1] - target.y
            distance = math.hypot(dx, dy)
            if distance == 0 or distance >= field.radius or field.strength == 0:
                continue
            u = 1.0 - distance / field.radius
            if field.falloff == "linear":
                falloff = u
            elif field.falloff == "smoothstep":
                falloff = u * u * (3.0 - 2.0 * u)
            else:
                falloff = 1.0
            magnitude = field.strength * falloff
            if field.max_acceleration is not None:
                magnitude = min(magnitude, field.max_acceleration)
            direction = 1.0 if field.type in {"attract", "lure"} else -1.0
            ax += dx / distance * magnitude * direction
            ay += dy / distance * magnitude * direction
        total = math.hypot(ax, ay)
        if total > max_total_acceleration and total:
            scale = max_total_acceleration / total
            ax, ay = ax * scale, ay * scale
        result[target.id] = (ax, ay)
    return result
