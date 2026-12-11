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
    enabled: bool = True
    max_acceleration: float | None = None
    occlusion: str = "none"

    def __post_init__(self) -> None:
        if not self.id or not isinstance(self.id, str):
            raise ValueError("field id must be a non-empty string")
        if self.type not in FIELD_TYPES:
            raise ValueError(f"unsupported field type: {self.type!r}")
        if len(self.center) != 2 or not all(math.isfinite(float(v)) for v in self.center):
            raise ValueError("field center must contain two finite coordinates")
        if not math.isfinite(self.radius) or self.radius <= 0:
            raise ValueError("field radius must be finite and positive")
        if not math.isfinite(self.strength) or self.strength < 0:
            raise ValueError("field strength must be finite and non-negative")
        if self.falloff not in FALLOFFS:
            raise ValueError(f"unsupported falloff: {self.falloff!r}")
        if not isinstance(self.enabled, bool):
            raise ValueError("enabled must be a boolean")
        if self.max_acceleration is not None and (
            not math.isfinite(self.max_acceleration) or self.max_acceleration < 0
        ):
            raise ValueError("max_acceleration must be finite and non-negative")
        if self.occlusion not in OCCLUSION_MODES:
            raise ValueError(f"unsupported occlusion mode: {self.occlusion!r}")
        unknown = set(self.targets) - RESPONSE_TAGS
        if unknown:
            raise ValueError(f"unknown target response tags: {sorted(unknown)}")
        if not self.targets:
            raise ValueError("targets must explicitly name at least one response tag")
        if self.type == "flee_light" and not self.source_id:
            raise ValueError("flee_light fields require a source_id")

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> "FieldSpec":
        """Build a validated spec from authored plain data; reject unknown keys."""
        allowed = {
            "id", "type", "shape", "center", "radius", "strength", "falloff",
            "targets", "source_id", "enabled", "max_acceleration", "occlusion",
        }
        unknown = set(data) - allowed
        if unknown:
            raise ValueError(f"unknown field properties: {sorted(unknown)}")
        if data.get("shape", "circle") != "circle":
            raise ValueError("only circle fields are supported")
        center = data.get("center")
        targets = data.get("targets")
        if not isinstance(center, (list, tuple)) or len(center) != 2:
            raise ValueError("center must be a two-item sequence")
        if not isinstance(targets, (list, tuple, set, frozenset)) or not all(
            isinstance(tag, str) for tag in targets
        ):
            raise ValueError("targets must be a sequence of response-tag strings")
        try:
            return cls(
                id=data["id"], type=data["type"], center=(float(center[0]), float(center[1])),
                radius=float(data["radius"]), strength=float(data["strength"]),
                falloff=data.get("falloff", "linear"), targets=frozenset(targets),
                source_id=data.get("source_id"), enabled=data.get("enabled", True),
                max_acceleration=(
                    None if data.get("max_acceleration") is None
                    else float(data["max_acceleration"])
                ),
                occlusion=data.get("occlusion", "none"),
            )
        except KeyError as exc:
            raise ValueError(f"missing required field property: {exc.args[0]}") from exc
        except (TypeError, OverflowError) as exc:
            raise ValueError(f"invalid field property: {exc}") from exc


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


def _eligible(field: FieldSpec, target: FieldTarget, sources: Mapping[str, bool],
              occluders: tuple[tuple[float, float, float, float], ...]) -> bool:
    if not field.enabled or "field_immune" in target.tags or not (field.targets & target.tags):
        return False
    if field.source_id is not None and not sources.get(field.source_id, False):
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
                    source_states: Mapping[str, bool] | None = None,
                    occluders: Iterable[tuple[float, float, float, float]] = (),
                    max_total_acceleration: float = 900.0) -> dict[str, tuple[float, float]]:
    """Return capped acceleration by target ID, independent of input order.

    Sources default inactive. Field vectors are accumulated in stable field-ID
    order, and the total vector is clamped once per target.
    """
    if not math.isfinite(max_total_acceleration) or max_total_acceleration < 0:
        raise ValueError("max_total_acceleration must be finite and non-negative")
    source_states = source_states or {}
    if any(not isinstance(value, bool) for value in source_states.values()):
        raise ValueError("source states must be booleans")
    fields = tuple(fields)
    targets = tuple(targets)
    if len({f.id for f in fields}) != len(fields):
        raise ValueError("field IDs must be unique")
    if len({t.id for t in targets}) != len(targets):
        raise ValueError("target IDs must be unique")
    walls = tuple(tuple(map(float, r)) for r in occluders)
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
