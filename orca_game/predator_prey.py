"""Pure, deterministic authored predator/prey validation and target selection.

This module does not move creatures, capture prey, mutate lifecycle state, or
own puzzle progression. Hunting is possible only through an explicit directed
relationship between registered species.


Requirements: OG-ECOLOGY-001, OG-ECOLOGY-002, OG-ECOLOGY-003, OG-ECOLOGY-004.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import re
from typing import Iterable, Mapping

from .ecosystem_fields import FieldTarget, evaluate_fields, RESPONSE_TAGS

ECOSYSTEM_ROLES = frozenset({"predator", "prey", "neutral", "scavenger"})
CREATURE_BEHAVIOR_TAGS = frozenset({
    "hunts", "evades", "schooling", "refuge_seeking", "field_immune",
})
HUNT_OUTCOMES = frozenset({"consume", "scatter", "drive_off"})
PREY_RECOVERY_POLICIES = frozenset({
    "respawn_at_origin", "return_to_school", "remain_absent",
})
MAX_PROCESSED_EVENT_IDS = 512
MAX_CAPTURE_RADIUS = 128.0

_SPECIES_KEYS = frozenset({
    "species_id", "ecosystem_role", "behavior_tags", "perception_radius",
    "preferred_distance", "cruise_speed", "pursuit_speed", "escape_speed",
    "turn_rate", "capture_radius", "cooldown_seconds", "group_id", "field_response_tags",
})
_RELATIONSHIP_KEYS = frozenset({
    "id", "predator_species", "prey_species", "enabled", "min_predator_count",
    "max_active_hunts", "outcome", "prey_recovery", "cooldown_seconds", "puzzle_tags",
})


def _non_empty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _finite_non_negative(value: object, label: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{label} must be finite and non-negative")
    return float(value)


@dataclass(frozen=True, slots=True)
class SpeciesSpec:
    species_id: str
    ecosystem_role: str
    behavior_tags: frozenset[str]
    perception_radius: float
    preferred_distance: float | None
    cruise_speed: float
    pursuit_speed: float
    escape_speed: float
    turn_rate: float
    capture_radius: float
    cooldown_seconds: float
    group_id: str | None
    field_response_tags: frozenset[str]


@dataclass(frozen=True, slots=True)
class HuntRelationship:
    id: str
    predator_species: str
    prey_species: str
    enabled: bool
    min_predator_count: int
    max_active_hunts: int | None
    outcome: str
    prey_recovery: str
    cooldown_seconds: float | None
    puzzle_tags: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PreyTargetSelection:
    relationship_id: str
    target_id: str
    distance_squared: float


def create_species_registry(records: Iterable[Mapping]) -> dict[str, SpeciesSpec]:
    """Validate species records and return a registry keyed by stable species ID."""
    registry: dict[str, SpeciesSpec] = {}
    for data in records:
        if not isinstance(data, Mapping):
            raise ValueError("species record must be a mapping")
        unknown = set(data) - _SPECIES_KEYS
        if unknown:
            raise ValueError(f"unknown species properties: {', '.join(sorted(unknown))}")
        species_id = data.get("species_id")
        role = data.get("ecosystem_role")
        if not _non_empty(species_id):
            raise ValueError("species_id must be a non-empty string")
        if not isinstance(role, str) or role not in ECOSYSTEM_ROLES:
            raise ValueError("unsupported ecosystem_role")
        tags = data.get("behavior_tags")
        if not isinstance(tags, (list, tuple, set, frozenset)) or any(
            not _non_empty(tag) or tag not in CREATURE_BEHAVIOR_TAGS for tag in tags
        ):
            raise ValueError("behavior_tags must contain known behavior tags")
        if len(set(tags)) != len(tags):
            raise ValueError("behavior_tags must be unique")
        values = {
            key: _finite_non_negative(data.get(key), key)
            for key in (
                "perception_radius", "cruise_speed", "pursuit_speed",
                "escape_speed", "turn_rate", "capture_radius", "cooldown_seconds",
            )
        }
        if values["capture_radius"] > MAX_CAPTURE_RADIUS:
            raise ValueError("capture_radius exceeds the configured maximum")
        preferred = data.get("preferred_distance")
        if preferred is not None:
            preferred = _finite_non_negative(preferred, "preferred_distance")
        field_tags = data.get("field_response_tags", ())
        if (not isinstance(field_tags, (list, tuple, set, frozenset)) or
                any(not _non_empty(tag) or tag not in RESPONSE_TAGS for tag in field_tags) or
                len(set(field_tags)) != len(field_tags) or
                ("field_immune" in field_tags and len(field_tags) > 1)):
            raise ValueError("field_response_tags must contain unique compatible ecosystem field tags")
        group_id = data.get("group_id")
        if group_id is not None and not _non_empty(group_id):
            raise ValueError("group_id must be a non-empty string")
        if species_id in registry:
            raise ValueError(f"duplicate species_id: {species_id}")
        registry[species_id] = SpeciesSpec(
            species_id=species_id, ecosystem_role=role,
            behavior_tags=frozenset(tags), perception_radius=values["perception_radius"],
            preferred_distance=preferred, cruise_speed=values["cruise_speed"],
            pursuit_speed=values["pursuit_speed"], escape_speed=values["escape_speed"],
            turn_rate=values["turn_rate"], capture_radius=values["capture_radius"],
            cooldown_seconds=values["cooldown_seconds"], group_id=group_id,
            field_response_tags=frozenset(field_tags),
        )
    return registry


def create_hunt_relationships(
    records: Iterable[Mapping], species_registry: Mapping[str, SpeciesSpec],
) -> tuple[HuntRelationship, ...]:
    """Validate explicit, directed predator-to-prey permissions."""
    relationships: list[HuntRelationship] = []
    ids: set[str] = set()
    for data in records:
        if not isinstance(data, Mapping):
            raise ValueError("hunt relationship must be a mapping")
        unknown = set(data) - _RELATIONSHIP_KEYS
        if unknown:
            raise ValueError(f"unknown relationship properties: {', '.join(sorted(unknown))}")
        relationship_id = data.get("id")
        predator_id = data.get("predator_species")
        prey_id = data.get("prey_species")
        if not all(_non_empty(value) for value in (relationship_id, predator_id, prey_id)):
            raise ValueError("relationship id and species IDs must be non-empty strings")
        if relationship_id in ids:
            raise ValueError(f"duplicate relationship id: {relationship_id}")
        ids.add(relationship_id)
        if predator_id == prey_id:
            raise ValueError("self-predation is forbidden")
        predator = species_registry.get(predator_id)
        prey = species_registry.get(prey_id)
        if predator is None or prey is None:
            raise ValueError("relationship references an unknown species")
        if predator.ecosystem_role != "predator" or "hunts" not in predator.behavior_tags:
            raise ValueError("predator species must have predator role and hunts capability")
        if prey.ecosystem_role != "prey" or "evades" not in prey.behavior_tags:
            raise ValueError("prey species must have prey role and evades capability")
        enabled = data.get("enabled", True)
        if not isinstance(enabled, bool):
            raise ValueError("enabled must be a boolean")
        min_count = data.get("min_predator_count", 1)
        if type(min_count) is not int or min_count < 1:
            raise ValueError("min_predator_count must be a positive integer")
        max_hunts = data.get("max_active_hunts")
        if max_hunts is not None and (type(max_hunts) is not int or max_hunts < 1):
            raise ValueError("max_active_hunts must be a positive integer")
        outcome = data.get("outcome")
        recovery = data.get("prey_recovery")
        if not isinstance(outcome, str) or outcome not in HUNT_OUTCOMES:
            raise ValueError("relationship requires a valid outcome")
        if not isinstance(recovery, str) or recovery not in PREY_RECOVERY_POLICIES:
            raise ValueError("relationship requires a valid prey_recovery policy")
        cooldown = data.get("cooldown_seconds")
        if cooldown is not None:
            cooldown = _finite_non_negative(cooldown, "relationship cooldown_seconds")
        puzzle_tags = data.get("puzzle_tags", ())
        if not isinstance(puzzle_tags, (list, tuple)) or any(not _non_empty(tag) for tag in puzzle_tags):
            raise ValueError("puzzle_tags must be non-empty strings")
        if len(set(puzzle_tags)) != len(puzzle_tags):
            raise ValueError("puzzle_tags must be unique")
        relationships.append(HuntRelationship(
            id=relationship_id, predator_species=predator_id, prey_species=prey_id,
            enabled=enabled, min_predator_count=min_count, max_active_hunts=max_hunts,
            outcome=outcome, prey_recovery=recovery, cooldown_seconds=cooldown,
            puzzle_tags=tuple(sorted(puzzle_tags)),
        ))
    return tuple(relationships)


def _segment_intersects_rect(a: Mapping, b: Mapping, rect: tuple[float, float, float, float]) -> bool:
    x, y, width, height = rect
    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, a["x"] - x), (dx, x + width - a["x"]),
        (-dy, a["y"] - y), (dy, y + height - a["y"]),
    ):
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


def select_prey_target(
    predator: Mapping,
    creatures: Iterable[Mapping],
    species_registry: Mapping[str, SpeciesSpec],
    relationships: Iterable[HuntRelationship],
    *,
    occluders: Iterable[tuple[float, float, float, float]] = (),
    predator_count: int = 1,
    active_hunts_by_relationship: Mapping[str, int] | None = None,
    claimed_prey_ids: Iterable[str] = (),
    active_puzzle_tags: Iterable[str] = (),
    current_target_id: str | None = None,
    target_release_multiplier: float = 1.25,
) -> PreyTargetSelection | None:
    """Select nearest eligible prey; ties use stable prey ID then relationship ID.

    Straight-line reachability is conservative: solid occluders block both
    perception and pursuit. This layer never changes actor or puzzle state.
    """
    if (not isinstance(predator, Mapping) or not _non_empty(predator.get("id")) or
            not _non_empty(predator.get("species_id")) or
            any(type(predator.get(key)) not in (int, float) or not math.isfinite(predator[key])
                for key in ("x", "y")) or predator.get("active") is not True):
        raise ValueError("predator must be an active actor with a stable ID and finite position")
    if type(predator_count) is not int or predator_count < 1:
        raise ValueError("predator_count must be a positive integer")
    if current_target_id is not None and not _non_empty(current_target_id):
        raise ValueError("current_target_id must be a non-empty string or None")
    if (type(target_release_multiplier) not in (int, float) or
            not math.isfinite(target_release_multiplier) or not 1 <= target_release_multiplier <= 2):
        raise ValueError("target_release_multiplier must be finite and between 1 and 2")
    for rect in walls:
        if len(rect) != 4 or any(type(value) not in (int, float) or not math.isfinite(value) for value in rect) or rect[2] < 0 or rect[3] < 0:
            raise ValueError("occluders must be finite [x, y, width, height] rectangles")
    if active_hunts_by_relationship is not None and not isinstance(active_hunts_by_relationship, Mapping):
        raise ValueError("active hunt counts must be a mapping")
    active_counts = active_hunts_by_relationship or {}
    claimed_ids = tuple(claimed_prey_ids)
    if any(not _non_empty(item) for item in claimed_ids):
        raise ValueError("claimed prey IDs must be non-empty strings")
    claimed = set(claimed_ids)
    active_tags = tuple(active_puzzle_tags)
    if any(not _non_empty(tag) for tag in active_tags):
        raise ValueError("active_puzzle_tags must contain non-empty strings")
    active_tags = set(active_tags)
    predator_spec = species_registry.get(predator["species_id"])
    if predator_spec is None or predator_spec.ecosystem_role != "predator":
        return None
    candidates: list[PreyTargetSelection] = []
    for relationship in relationships:
        if (not relationship.enabled or relationship.predator_species != predator["species_id"] or
                predator_count < relationship.min_predator_count or
                any(tag not in active_tags for tag in relationship.puzzle_tags)):
            continue
        active_count = active_counts.get(relationship.id, 0)
        if type(active_count) is not int or active_count < 0:
            raise ValueError("active hunt counts must be non-negative integers")
        if relationship.max_active_hunts is not None and active_count >= relationship.max_active_hunts:
            continue
        for prey in creatures:
            if (not isinstance(prey, Mapping) or prey.get("species_id") != relationship.prey_species or
                    prey.get("id") == predator["id"] or not _non_empty(prey.get("id")) or
                    any(type(prey.get(key)) not in (int, float) or not math.isfinite(prey[key]) for key in ("x", "y")) or
                    prey.get("active") is not True or prey.get("protected") is True or
                    prey.get("huntable") is False or
                    (prey.get("lifecycle_state") is not None and
                     (not isinstance(prey.get("lifecycle_state"), str) or
                      prey.get("lifecycle_state") not in {"active", "fleeing", "returned"})) or
                    prey.get("id") in claimed):
                continue
            dx, dy = prey["x"] - predator["x"], prey["y"] - predator["y"]
            distance_squared = dx * dx + dy * dy
            perception_limit = predator_spec.perception_radius * (
                target_release_multiplier if prey["id"] == current_target_id else 1
            )
            if distance_squared > perception_limit ** 2:
                continue
            if any(_segment_intersects_rect(predator, prey, rect) for rect in walls):
                continue
            candidates.append(PreyTargetSelection(relationship.id, prey["id"], distance_squared))
    if not candidates:
        return None
    return min(candidates, key=lambda item: (
        item.target_id != current_target_id, item.distance_squared,
        item.target_id, item.relationship_id,
    ))



@dataclass(frozen=True, slots=True)
class HuntOwnership:
    predator_id: str
    relationship_id: str
    target_id: str


def assign_hunt_ownership(
    candidates: Iterable[Mapping],
    existing_assignments: Iterable[Mapping] = (),
) -> tuple[HuntOwnership, ...]:
    """Resolve eligible candidates into stable, exclusive predator/prey ownership."""
    def validate(item: Mapping, label: str, with_distance: bool) -> None:
        if (not isinstance(item, Mapping) or
                not all(_non_empty(item.get(key)) for key in ("predator_id", "relationship_id", "target_id")) or
                (with_distance and (
                    type(item.get("distance_squared")) not in (int, float) or
                    not math.isfinite(item["distance_squared"]) or item["distance_squared"] < 0
                ))):
            suffix = " and finite non-negative distance_squared" if with_distance else ""
            raise ValueError(f"{label} require non-empty predator, relationship and target IDs{suffix}")

    candidate_list = tuple(candidates)
    existing_list = tuple(existing_assignments)
    for candidate in candidate_list:
        validate(candidate, "hunt candidates", True)
    for assignment in existing_list:
        validate(assignment, "existing assignments", False)
    def assignment_key(item: Mapping) -> tuple[str, str, str]:
        return item["predator_id"], item["relationship_id"], item["target_id"]

    by_predator: dict[str, list[Mapping]] = {}
    for candidate in candidate_list:
        by_predator.setdefault(candidate["predator_id"], []).append(candidate)
    for options in by_predator.values():
        options.sort(key=lambda item: (
            item["distance_squared"], item["target_id"], item["relationship_id"],
        ))

    # Still-valid assignments are locked before fresh arbitration.
    retained_keys = {assignment_key(item) for item in existing_list}
    retained_candidates = sorted(
        (item for item in candidate_list if assignment_key(item) in retained_keys),
        key=lambda item: (
            item["predator_id"], item["target_id"], item["relationship_id"],
        ),
    )
    locked_predators: set[str] = set()
    locked_prey: set[str] = set()
    chosen: dict[str, Mapping] = {}
    for candidate in retained_candidates:
        predator_id, target_id = candidate["predator_id"], candidate["target_id"]
        if predator_id in locked_predators or target_id in locked_prey:
            continue
        locked_predators.add(predator_id)
        locked_prey.add(target_id)
        chosen[predator_id] = candidate

    # Augmenting paths maximize assigned predators without displacing retained
    # ownership; distance and stable IDs make every path deterministic.
    owner_by_prey = {item["target_id"]: item["predator_id"] for item in chosen.values()}

    def visit(predator_id: str, seen_prey: set[str]) -> bool:
        for candidate in by_predator.get(predator_id, ()):
            prey_id = candidate["target_id"]
            if prey_id in locked_prey or prey_id in seen_prey:
                continue
            seen_prey.add(prey_id)
            previous_owner = owner_by_prey.get(prey_id)
            if previous_owner is None or (
                previous_owner not in locked_predators and visit(previous_owner, seen_prey)
            ):
                owner_by_prey[prey_id] = predator_id
                chosen[predator_id] = candidate
                return True
        return False

    for predator_id in sorted(by_predator):
        if predator_id not in locked_predators:
            visit(predator_id, set())

    result = tuple(HuntOwnership(
        item["predator_id"], item["relationship_id"], item["target_id"],
    ) for item in chosen.values())
    return tuple(sorted(result, key=lambda item: (item.predator_id, item.target_id)))



def _point_in_rect(point: Mapping, rect: tuple[float, float, float, float]) -> bool:
    return rect[0] <= point["x"] <= rect[0] + rect[2] and rect[1] <= point["y"] <= rect[1] + rect[3]


def step_predator_prey_steering(
    actor: Mapping,
    species: SpeciesSpec,
    mode: str,
    focus: Mapping,
    bounds: tuple[float, float, float, float],
    dt: float,
    *,
    occluders: Iterable[tuple[float, float, float, float]] = (),
    refuges: Iterable[tuple[float, float, float, float]] = (),
) -> dict:
    """Advance one bounded pursuit/evasion movement step, without capture or target selection."""
    if (not isinstance(actor, Mapping) or not _non_empty(actor.get("id")) or
            any(type(actor.get(key)) not in (int, float) or not math.isfinite(actor[key])
                for key in ("x", "y")) or
            any(type(actor.get(key, 0)) not in (int, float) or not math.isfinite(actor.get(key, 0))
                for key in ("vx", "vy")) or
            mode not in ("pursuit", "evade", "refuge") or not isinstance(focus, Mapping) or
            any(type(focus.get(key)) not in (int, float) or not math.isfinite(focus[key])
                for key in ("x", "y")) or
            not isinstance(bounds, (tuple, list)) or len(bounds) != 4 or
            any(type(value) not in (int, float) or not math.isfinite(value) for value in bounds) or
            bounds[2] < bounds[0] or bounds[3] < bounds[1] or
            type(dt) not in (int, float) or not math.isfinite(dt) or not 0 < dt <= 0.25):
        raise ValueError("invalid predator/prey steering input")
    for value in (species.turn_rate, species.pursuit_speed, species.escape_speed):
        if not math.isfinite(value) or value < 0:
            raise ValueError("invalid species steering values")
    walls = tuple(tuple(rect) for rect in occluders)
    safe_zones = tuple(tuple(rect) for rect in refuges)
    for rect in walls + safe_zones:
        if (len(rect) != 4 or any(type(value) not in (int, float) or not math.isfinite(value) for value in rect)
                or rect[2] < 0 or rect[3] < 0):
            raise ValueError("rectangles must contain finite x, y, width and height")
    if mode == "evade" and any(_point_in_rect(actor, rect) for rect in safe_zones):
        return {"x": actor["x"], "y": actor["y"], "vx": 0.0, "vy": 0.0,
                "heading": actor.get("heading", 0.0), "state": "in_refuge"}
    dx, dy = focus["x"] - actor["x"], focus["y"] - actor["y"]
    if dx == 0 and dy == 0:
        return {"x": actor["x"], "y": actor["y"], "vx": 0.0, "vy": 0.0,
                "heading": actor.get("heading", 0.0), "state": mode}
    desired = math.atan2(-dy if mode == "evade" else dy, -dx if mode == "evade" else dx)
    current = actor.get("heading")
    if type(current) not in (int, float) or not math.isfinite(current):
        vx0, vy0 = actor.get("vx", 0.0), actor.get("vy", 0.0)
        current = math.atan2(vy0, vx0) if math.hypot(vx0, vy0) > 0 else desired
    delta = (desired - current + math.pi) % (2 * math.pi) - math.pi
    heading = current + max(-species.turn_rate * dt, min(species.turn_rate * dt, delta))
    speed = species.pursuit_speed if mode == "pursuit" else species.escape_speed
    vx, vy = math.cos(heading) * speed, math.sin(heading) * speed
    next_x, next_y = actor["x"] + vx * dt, actor["y"] + vy * dt
    x_blocked = any(_segment_intersects_rect(actor, {"x": next_x, "y": actor["y"]}, rect) for rect in walls)
    x = max(bounds[0], min(bounds[2], actor["x"] if x_blocked else next_x))
    y_blocked = any(_segment_intersects_rect({"x": x, "y": actor["y"]}, {"x": x, "y": next_y}, rect) for rect in walls)
    y = max(bounds[1], min(bounds[3], actor["y"] if y_blocked else next_y))
    return {"x": x, "y": y, "vx": 0.0 if x == actor["x"] else vx, "vy": 0.0 if y == actor["y"] else vy,
            "heading": heading, "state": mode}



def _apply_ecosystem_field_movement(movement, actor, species, fields, source_states, dt, bounds, occluders):
    if (movement is None or not fields or not species.field_response_tags or
            movement.get("state") in {"in_refuge", "refuge"}):
        return movement
    acceleration = evaluate_fields(
        fields, (FieldTarget(actor["id"], actor["x"], actor["y"], species.field_response_tags),),
        source_states=source_states, occluders=occluders,
    ).get(actor["id"], (0.0, 0.0))
    vx = movement["vx"] + acceleration[0] * dt
    vy = movement["vy"] + acceleration[1] * dt
    max_speed = species.pursuit_speed if movement["state"] == "pursuit" else species.escape_speed
    speed = math.hypot(vx, vy)
    if speed > max_speed and speed > 0:
        vx *= max_speed / speed
        vy *= max_speed / speed
    walls = tuple(tuple(rect) for rect in occluders)
    next_x, next_y = actor["x"] + vx * dt, actor["y"] + vy * dt
    x_blocked = any(_segment_intersects_rect(actor, {"x": next_x, "y": actor["y"]}, rect) for rect in walls)
    x = max(bounds[0], min(bounds[2], actor["x"] if x_blocked else next_x))
    y_blocked = any(_segment_intersects_rect({"x": x, "y": actor["y"]}, {"x": x, "y": next_y}, rect) for rect in walls)
    y = max(bounds[1], min(bounds[3], actor["y"] if y_blocked else next_y))
    return {**movement, "x": x, "y": y, "vx": 0.0 if x == actor["x"] else vx,
            "vy": 0.0 if y == actor["y"] else vy}


def step_owned_hunt(
    *, predator, prey, relationship, ownership, species_registry, bounds, dt,
    hunt=None, occluders=(), refuges=(), ecosystem_fields=(), source_states=None,
):
    """Compose one exclusive encounter tick; return proposals without mutating actors."""
    if (not isinstance(predator, Mapping) or not isinstance(prey, Mapping) or
            not isinstance(relationship, HuntRelationship) or not isinstance(ownership, Mapping) or
            ownership.get("predator_id") != predator.get("id") or
            ownership.get("relationship_id") != relationship.id or
            ownership.get("target_id") != prey.get("id") or relationship.enabled is not True or
            relationship.predator_species != predator.get("species_id") or
            relationship.prey_species != prey.get("species_id") or
            predator.get("active") is not True or prey.get("active") is not True or
            prey.get("protected") is True or prey.get("huntable") is False or
            (prey.get("lifecycle_state") is not None and
             (not isinstance(prey.get("lifecycle_state"), str) or
              prey.get("lifecycle_state") not in {"active", "fleeing", "returned"}))):
        raise ValueError("owned hunt actors, relationship and ownership must match active eligible actors")
    predator_species = species_registry.get(predator["species_id"])
    prey_species = species_registry.get(prey["species_id"])
    if (predator_species is None or not prey_species or
            predator_species.ecosystem_role != "predator" or prey_species.ecosystem_role != "prey"):
        raise ValueError("owned hunt requires registered predator and prey species")
    distance = math.hypot(prey["x"] - predator["x"], prey["y"] - predator["y"])
    walls = tuple(tuple(rect) for rect in occluders)
    blocked = any(_segment_intersects_rect(predator, prey, rect) for rect in walls)
    target_visible = not blocked and distance <= predator_species.perception_radius
    state_input = dict(hunt or {})
    # These are derived output flags, not inputs accepted by step_hunt_state.
    state_input.pop("telegraph", None)
    state_input.pop("capture_ready", None)
    next_hunt = step_hunt_state(
        **state_input, dt=dt, target_visible=target_visible,
        target_reachable=target_visible, distance=distance,
        capture_radius=predator_species.capture_radius,
        cooldown_seconds=(relationship.cooldown_seconds if relationship.cooldown_seconds is not None else predator_species.cooldown_seconds),
    )
    predator_movement = _apply_ecosystem_field_movement(
        step_predator_prey_steering(
            predator, predator_species, "pursuit", prey, bounds, dt,
            occluders=walls, refuges=safe_zones,
        ) if next_hunt["state"] == "pursuit" else None,
        predator, predator_species, ecosystem_fields, source_states or {}, dt, bounds, walls,
    )
    prey_visible = not blocked and distance <= prey_species.perception_radius
    safe_zones = tuple(tuple(rect) for rect in refuges)
    refuge_targets = []
    if prey_visible and "refuge_seeking" in prey_species.behavior_tags:
        for rect in safe_zones:
            target = {"x": rect[0] + rect[2] / 2, "y": rect[1] + rect[3] / 2}
            if not any(_segment_intersects_rect(prey, target, wall) for wall in walls):
                refuge_targets.append(target)
    refuge_target = min(
        refuge_targets,
        key=lambda target: (math.hypot(target["x"] - prey["x"], target["y"] - prey["y"]),
                            target["x"], target["y"]),
        default=None,
    )
    prey_movement = _apply_ecosystem_field_movement(
        step_predator_prey_steering(
            prey, prey_species, "refuge" if refuge_target else "evade",
            refuge_target or predator, bounds, dt,
            occluders=walls, refuges=safe_zones,
        ) if prey_visible else None,
        prey, prey_species, ecosystem_fields, source_states or {}, dt, bounds, walls,
    )
    return {
        "ownership": dict(ownership), "target_visible": target_visible,
        "distance": distance, "hunt": next_hunt,
        "predator_movement": predator_movement, "prey_movement": prey_movement,
    }


def step_predator_prey_frame(
    *, predators, creatures, species_registry, relationships, bounds, dt,
    existing_assignments=(), hunt_states=None, occluders=(), refuges=(),
    active_puzzle_tags=(), target_release_multiplier=1.25,
    ecosystem_fields=(), source_states=None,
):
    """Acquire prey, arbitrate exclusive ownership and step each encounter once.

    Returns immutable-style proposals only; the scene caller owns committing
    movement and lifecycle outcomes in its fixed-step transaction.
    """
    if (not isinstance(predators, (list, tuple)) or
            not isinstance(creatures, (list, tuple)) or
            not isinstance(species_registry, Mapping) or
            not isinstance(relationships, (list, tuple)) or
            not isinstance(existing_assignments, (list, tuple)) or
            not isinstance(active_puzzle_tags, (list, tuple, set, frozenset))):
        raise ValueError("predators, creatures, registry, relationships and assignments have invalid shapes")
    if type(dt) not in (int, float) or not math.isfinite(dt) or not 0 < dt <= 0.25:
        raise ValueError("invalid predator/prey frame timestep")
    if (not isinstance(bounds, (list, tuple)) or len(bounds) != 4 or
            any(type(value) not in (int, float) or not math.isfinite(value) for value in bounds) or
            bounds[2] < bounds[0] or bounds[3] < bounds[1]):
        raise ValueError("invalid predator/prey frame bounds")
    if (hunt_states is not None and not isinstance(hunt_states, Mapping)) or (
            source_states is not None and not isinstance(source_states, Mapping)):
        raise ValueError("predator/prey frame state inputs must be mappings")
    if (type(target_release_multiplier) not in (int, float) or
            not math.isfinite(target_release_multiplier) or not 1 <= target_release_multiplier <= 2):
        raise ValueError("invalid predator/prey target release multiplier")
    if not isinstance(ecosystem_fields, (list, tuple)):
        raise ValueError("predator/prey ecosystem fields must be a sequence")

    def checked_rectangles(values, label):
        if not isinstance(values, (list, tuple)) or len(values) > 32:
            raise ValueError(f"predator/prey {label} must contain at most 32 rectangles")
        checked = []
        for rect in values:
            if (not isinstance(rect, (list, tuple)) or len(rect) != 4 or
                    any(type(value) not in (int, float) or not math.isfinite(value) for value in rect) or
                    rect[2] < 0 or rect[3] < 0):
                raise ValueError(f"predator/prey {label} contains an invalid rectangle")
            checked.append(tuple(rect))
        return tuple(checked)

    walls = checked_rectangles(occluders, "occluders")
    safe_zones = checked_rectangles(refuges, "refuges")
    if any(not isinstance(item, HuntRelationship) for item in relationships):
        raise ValueError("predator/prey relationships must be validated relationship records")
    if len({item.id for item in relationships}) != len(relationships):
        raise ValueError("predator/prey relationship IDs must be unique")
    # Reuse the ownership validator before inspecting caller-provided assignments.
    assign_hunt_ownership((), existing_assignments)
    predator_by_id, creature_by_id = {}, {}
    for predator in predators:
        predator_id = predator.get("id") if isinstance(predator, Mapping) else None
        if not _non_empty(predator_id) or predator_id in predator_by_id:
            raise ValueError("predator IDs must be non-empty and unique")
        predator_by_id[predator_id] = predator
    for creature in creatures:
        creature_id = creature.get("id") if isinstance(creature, Mapping) else None
        if not _non_empty(creature_id) or creature_id in creature_by_id:
            raise ValueError("creature IDs must be non-empty and unique")
        creature_by_id[creature_id] = creature
    relationship_by_id = {item.id: item for item in relationships}
    predator_counts = {}
    for predator in predators:
        if predator.get("active") is True:
            species_id = predator.get("species_id")
            predator_counts[species_id] = predator_counts.get(species_id, 0) + 1
    walls = tuple(tuple(rect) for rect in occluders)
    if any(not _non_empty(tag) for tag in active_puzzle_tags):
        raise ValueError("active puzzle tags must contain non-empty strings")
    active_tags = set(active_puzzle_tags)
    valid_existing = []
    for item in existing_assignments:
        predator = predator_by_id.get(item["predator_id"])
        prey = creature_by_id.get(item["target_id"])
        relationship = relationship_by_id.get(item["relationship_id"])
        predator_spec = species_registry.get(predator.get("species_id")) if predator else None
        if (predator and prey and predator.get("active") is True and
                (hunt_states or {}).get(item["predator_id"], {}).get("state") != "cooldown" and
                prey.get("active") is True and
                all(type(predator.get(key)) in (int, float) and math.isfinite(predator[key]) for key in ("x", "y")) and
                all(type(prey.get(key)) in (int, float) and math.isfinite(prey[key]) for key in ("x", "y")) and
                prey.get("protected") is not True and prey.get("huntable") is not False and
                (prey.get("lifecycle_state") is None or
                 (isinstance(prey.get("lifecycle_state"), str) and
                  prey.get("lifecycle_state") in {"active", "fleeing", "returned"})) and
                relationship and relationship.enabled is True and
                relationship.predator_species == predator.get("species_id") and
                relationship.prey_species == prey.get("species_id") and
                relationship.min_predator_count <= predator_counts.get(predator.get("species_id"), 0) and
                all(tag in active_tags for tag in relationship.puzzle_tags) and
                predator_spec and predator_spec.ecosystem_role == "predator" and
                math.hypot(prey["x"] - predator["x"], prey["y"] - predator["y"]) <=
                predator_spec.perception_radius * target_release_multiplier and
                not any(_segment_intersects_rect(predator, prey, rect) for rect in walls)):
            valid_existing.append(item)
    capacity_assignments = []
    retained_counts = {}
    for item in sorted(valid_existing, key=lambda value: (
        value["relationship_id"], value["predator_id"],
    )):
        relationship = relationship_by_id[item["relationship_id"]]
        count = retained_counts.get(item["relationship_id"], 0)
        if relationship.max_active_hunts is not None and count >= relationship.max_active_hunts:
            continue
        capacity_assignments.append(item)
        retained_counts[item["relationship_id"]] = count + 1
    candidates = []
    states = hunt_states or {}
    for predator in predators:
        if (predator.get("active") is not True or
                states.get(predator["id"], {}).get("state") == "cooldown"):
            continue
        current = next((item for item in capacity_assignments
                        if item["predator_id"] == predator["id"]), None)
        claimed = []
        active_counts = {
            relationship.id: sum(
                1 for item in capacity_assignments
                if item["relationship_id"] == relationship.id and
                item["predator_id"] != predator["id"]
            )
            for relationship in relationships
        }
        for _ in range(len(creatures)):
            selection = select_prey_target(
                predator, creatures, species_registry, relationships,
                occluders=walls,
                predator_count=predator_counts.get(predator.get("species_id"), 1),
                active_hunts_by_relationship=active_counts,
                claimed_prey_ids=claimed, active_puzzle_tags=active_puzzle_tags,
                current_target_id=current["target_id"] if current else None,
                target_release_multiplier=target_release_multiplier,
            )
            if selection is None:
                break
            candidates.append({
                "predator_id": predator["id"],
                "relationship_id": selection.relationship_id,
                "target_id": selection.target_id,
                "distance_squared": selection.distance_squared,
            })
            claimed.append(selection.target_id)
    proposed_assignments = assign_hunt_ownership(candidates, capacity_assignments)
    active_counts = {}
    assignments = []
    for ownership in proposed_assignments:
        count = active_counts.get(ownership.relationship_id, 0)
        relationship = relationship_by_id[ownership.relationship_id]
        if relationship.max_active_hunts is not None and count >= relationship.max_active_hunts:
            continue
        assignments.append(ownership)
        active_counts[ownership.relationship_id] = count + 1
    encounters = []
    for ownership in assignments:
        predator = predator_by_id[ownership.predator_id]
        prey = creature_by_id[ownership.target_id]
        relationship = relationship_by_id[ownership.relationship_id]
        encounters.append(step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship,
            ownership={
                "predator_id": ownership.predator_id,
                "relationship_id": ownership.relationship_id,
                "target_id": ownership.target_id,
            },
            species_registry=species_registry, bounds=bounds, dt=dt,
            hunt=states.get(ownership.predator_id, {}),
            occluders=walls, refuges=refuges,
            ecosystem_fields=ecosystem_fields, source_states=source_states or {},
        ))
    return {"assignments": tuple(assignments), "encounters": tuple(encounters)}


def step_hunt_state(
    *, state: str = "idle", dt: float, target_visible: bool = False,
    target_reachable: bool = False, distance: float = math.inf,
    capture_radius: float, telegraph_remaining: float = 0.0,
    unreachable_for: float = 0.0, cooldown_remaining: float = 0.0,
    telegraph_seconds: float = 0.6, unreachable_grace_seconds: float = 1.5,
    cooldown_seconds: float = 3.0,
) -> dict:
    """Advance hunt intent/timing without mutating prey lifecycle or applying capture."""
    states = {"idle", "alert", "pursuit", "capture", "cooldown", "recover"}
    timers = (telegraph_remaining, unreachable_for, cooldown_remaining,
              telegraph_seconds, unreachable_grace_seconds, cooldown_seconds)
    if (state not in states or type(dt) not in (int, float) or not math.isfinite(dt) or not 0 < dt <= 0.25 or
            type(target_visible) is not bool or type(target_reachable) is not bool or
            (type(distance) not in (int, float) or math.isnan(distance) or distance < 0) or
            type(capture_radius) not in (int, float) or not math.isfinite(capture_radius) or capture_radius < 0 or
            any(type(value) not in (int, float) or not math.isfinite(value) or value < 0 for value in timers)):
        raise ValueError("invalid hunt state input")
    next_state = state
    capture_ready = False
    next_telegraph, next_unreachable, next_cooldown = telegraph_remaining, unreachable_for, cooldown_remaining
    if state == "idle":
        if target_visible and target_reachable:
            next_state, next_telegraph, next_unreachable = "alert", telegraph_seconds, 0.0
    elif state == "alert":
        if not target_visible or not target_reachable:
            next_state, next_telegraph = "idle", 0.0
        else:
            next_telegraph = max(0.0, telegraph_remaining - dt)
            if next_telegraph == 0:
                next_state = "pursuit"
    elif state == "pursuit":
        if target_visible and target_reachable:
            next_unreachable = 0.0
            if distance <= capture_radius:
                next_state, capture_ready = "capture", True
        else:
            next_unreachable = unreachable_for + dt
            if next_unreachable >= unreachable_grace_seconds:
                next_state = "recover"
    elif state == "capture":
        next_state, next_cooldown = "cooldown", cooldown_seconds
    elif state == "cooldown":
        next_cooldown = max(0.0, cooldown_remaining - dt)
        if next_cooldown == 0:
            next_state = "idle"
    elif state == "recover":
        next_state, next_unreachable = "idle", 0.0
    return {"state": next_state, "telegraph": next_state == "alert",
            "capture_ready": capture_ready, "telegraph_remaining": next_telegraph,
            "unreachable_for": next_unreachable, "cooldown_remaining": next_cooldown}


def resolve_hunt_outcome(
    *,
    event_id: str,
    relationship: Mapping,
    predator: Mapping,
    prey: Mapping,
    ownership: Mapping,
    hunt_state: str,
    processed_event_ids: Iterable[str] = (),
    predator_cooldown_seconds: float = 0.0,
) -> dict:
    """Resolve one authorized capture into an idempotent caller-applied lifecycle event.

    This pure helper never mutates actors, rosters, puzzles or persistence.
    """
    if not isinstance(processed_event_ids, (list, tuple)):
        raise ValueError("invalid creature roster lifecycle input")
    processed = tuple(processed_event_ids)
    outcomes = {"consume", "scatter", "drive_off"}
    recovery = {"respawn_at_origin", "return_to_school", "remain_absent"}
    if (not _non_empty(event_id) or any(not _non_empty(item) for item in processed) or
            len(set(processed)) != len(processed) or
            type(predator_cooldown_seconds) not in (int, float) or
            not math.isfinite(predator_cooldown_seconds) or predator_cooldown_seconds < 0 or
            not isinstance(relationship, Mapping) or not isinstance(relationship.get("outcome"), str) or
            relationship.get("outcome") not in outcomes or
            not isinstance(relationship.get("prey_recovery"), str) or relationship.get("prey_recovery") not in recovery or
            not _non_empty(relationship.get("id")) or relationship.get("enabled", True) is not True or
            not _non_empty(relationship.get("predator_species")) or
            not _non_empty(relationship.get("prey_species")) or
            not isinstance(predator, Mapping) or not _non_empty(predator.get("id")) or
            not isinstance(prey, Mapping) or not _non_empty(prey.get("id")) or
            relationship.get("predator_species") != predator.get("species_id") or
            relationship.get("prey_species") != prey.get("species_id") or
            not isinstance(ownership, Mapping) or
            ownership.get("predator_id") != predator.get("id") or
            ownership.get("relationship_id") != relationship.get("id") or
            ownership.get("target_id") != prey.get("id")):
        raise ValueError("invalid authorized hunt outcome input")
    if event_id in processed:
        return {
            "applied": False, "duplicate": True, "event_id": event_id,
            "processed_event_ids": processed,
        }
    if (hunt_state != "capture" or predator.get("active") is not True or
            prey.get("active") is not True or prey.get("protected") is True or
            prey.get("huntable") is False or predator.get("id") == prey.get("id")):
        raise ValueError("hunt outcome requires an active authorized capture")
    outcome = relationship["outcome"]
    lifecycle_state = {"consume": "consumed", "scatter": "scattered", "drive_off": "displaced"}[outcome]
    return {
        "applied": True,
        "duplicate": False,
        "event_id": event_id,
        "outcome": outcome,
        "prey_transition": {
            "id": prey["id"],
            "active": outcome != "consume" and relationship["prey_recovery"] != "remain_absent",
            "lifecycle_state": lifecycle_state,
            "recovery_policy": relationship["prey_recovery"],
        },
        "predator_transition": {
            "id": predator["id"],
            "state": "cooldown",
            "cooldown_seconds": predator_cooldown_seconds,
        },
        "processed_event_ids": processed + (event_id,),
    }


def commit_predator_prey_frame(
    *, frame, roster, relationships, species_registry, hunt_states=None,
    processed_event_ids=(), event_prefix, tick_id,
):
    """Commit movement and capture lifecycle proposals to one copied roster."""
    if (not isinstance(frame, Mapping) or not isinstance(frame.get("assignments"), (list, tuple)) or
            not isinstance(frame.get("encounters"), (list, tuple)) or
            not isinstance(roster, (list, tuple)) or len(roster) > 256 or
            any(not isinstance(actor, Mapping) or not _non_empty(actor.get("id")) or
                type(actor.get("active")) is not bool for actor in roster) or
            len({actor["id"] for actor in roster}) != len(roster) or
            not isinstance(relationships, (list, tuple)) or
            len({item.id for item in relationships}) != len(relationships) or
            not isinstance(species_registry, Mapping) or
            not isinstance(processed_event_ids, (list, tuple)) or len(processed_event_ids) > MAX_PROCESSED_EVENT_IDS or
            any(not _non_empty(event_id) for event_id in processed_event_ids) or
            len(set(processed_event_ids)) != len(processed_event_ids) or not _non_empty(event_prefix) or
            not (isinstance(tick_id, str) or (type(tick_id) is int and tick_id >= 0))):
        raise ValueError("invalid predator-prey frame commit input")
    relationship_by_id = {item.id: item for item in relationships}
    next_roster = [dict(actor) for actor in roster]
    actor_by_id = {actor["id"]: actor for actor in next_roster}
    if len(actor_by_id) != len(next_roster):
        raise ValueError("committed roster actor IDs must be unique")
    next_hunt_states = dict(hunt_states or {})
    ledger = tuple(processed_event_ids)
    outcomes, completed_predators = [], set()
    for encounter in frame["encounters"]:
        ownership = encounter.get("ownership")
        if not isinstance(ownership, Mapping):
            raise ValueError("frame encounter ownership is required")
        predator_id, prey_id = ownership.get("predator_id"), ownership.get("target_id")
        if predator_id not in actor_by_id or prey_id not in actor_by_id:
            raise ValueError("frame encounter actors must exist in the committed roster")
        next_hunt_states[predator_id] = dict(encounter["hunt"])
        for actor_id, movement in ((predator_id, encounter.get("predator_movement")),
                                   (prey_id, encounter.get("prey_movement"))):
            if movement is not None:
                movement_keys = ("x", "y", "vx", "vy", "heading")
                if (not isinstance(movement, Mapping) or
                        any(type(movement.get(key)) not in (int, float) or
                            not math.isfinite(movement[key]) for key in movement_keys)):
                    raise ValueError("frame movement proposals require finite x, y, vx, vy and heading")
                actor_by_id[actor_id].update({key: movement[key] for key in movement_keys})
        if not encounter["hunt"].get("capture_ready"):
            continue
        predator, prey = actor_by_id[predator_id], actor_by_id[prey_id]
        relationship = relationship_by_id.get(ownership.get("relationship_id"))
        if relationship is None:
            raise ValueError("frame encounter relationship is not authored")
        predator_species = species_registry.get(predator.get("species_id"))
        if predator_species is None:
            raise ValueError("capture predator species is not registered")
        cooldown = relationship.cooldown_seconds if relationship.cooldown_seconds is not None else predator_species.cooldown_seconds
        relationship_data = {
            "id": relationship.id, "predator_species": relationship.predator_species,
            "prey_species": relationship.prey_species, "enabled": relationship.enabled,
            "outcome": relationship.outcome, "prey_recovery": relationship.prey_recovery,
        }
        event_id = f"{event_prefix}:{tick_id}:{predator_id}:{prey_id}"
        outcome = resolve_hunt_outcome(
            event_id=event_id, relationship=relationship_data, predator=predator, prey=prey,
            ownership=ownership, hunt_state="capture", processed_event_ids=ledger,
            predator_cooldown_seconds=cooldown,
        )
        if not outcome["applied"]:
            continue
        transition = apply_hunt_outcome_to_roster(
            roster=next_roster, outcome=outcome, processed_event_ids=ledger,
        )
        if not transition["applied"]:
            raise ValueError("capture roster transaction was not applied")
        next_roster = [dict(actor) for actor in transition["roster"]]
        actor_by_id = {actor["id"]: actor for actor in next_roster}
        # Captures have monotonically increasing tick IDs, so persist only the
        # newest bounded event window while keeping this frame idempotent.
        ledger = tuple(transition["processed_event_ids"][-MAX_PROCESSED_EVENT_IDS:])
        next_hunt_states[predator_id] = {"state": "cooldown", "cooldown_remaining": cooldown}
        completed_predators.add(predator_id)
        outcomes.append(outcome)
    assignments = tuple(item for item in frame["assignments"]
                         if item.predator_id not in completed_predators)
    return {
        "roster": tuple(next_roster), "assignments": assignments,
        "hunt_states": next_hunt_states, "processed_event_ids": ledger,
        "outcomes": tuple(outcomes),
    }

def step_school_scatter_reform(
    *,
    state: str = "schooling",
    dt: float,
    threat_present: bool = False,
    scatter_remaining: float = 0.0,
    reform_remaining: float = 0.0,
    scatter_seconds: float = 1.5,
    reform_seconds: float = 1.0,
) -> dict:
    """Advance deterministic school scatter/reform intent timers, without moving actors."""
    states = {"schooling", "scattered", "reforming"}
    timers = (scatter_remaining, reform_remaining, scatter_seconds, reform_seconds)
    if (state not in states or type(dt) not in (int, float) or not math.isfinite(dt) or
            not 0 < dt <= 0.5 or type(threat_present) is not bool or
            any(type(value) not in (int, float) or not math.isfinite(value) or
                not 0 <= value <= 10 for value in timers)):
        raise ValueError("invalid school scatter/reform input")

    next_state = state
    next_scatter, next_reform = scatter_remaining, reform_remaining
    if state == "schooling":
        if threat_present:
            next_state, next_scatter, next_reform = "scattered", scatter_seconds, 0.0
        else:
            next_scatter = next_reform = 0.0
    elif state == "scattered":
        if threat_present:
            next_scatter = max(scatter_remaining, scatter_seconds)
            next_reform = 0.0
        else:
            next_scatter = max(0.0, scatter_remaining - dt)
            if next_scatter == 0:
                next_state, next_reform = "reforming", reform_seconds
    elif threat_present:
        next_state, next_scatter, next_reform = "scattered", scatter_seconds, 0.0
    else:
        next_reform = max(0.0, reform_remaining - dt)
        if next_reform == 0:
            next_state = "schooling"
    return {"state": next_state, "scatter_remaining": next_scatter,
            "reform_remaining": next_reform}



def plan_school_scatter_destinations(*, members, safe_points, threat, obstacles=()):
    """Assign stable safe points whose destination and direct route are unobstructed."""
    valid_id = lambda value: (
        isinstance(value, str) and len(value) <= 64 and
        bool(re.fullmatch(r"[a-z0-9][a-z0-9._:-]{0,63}", value))
    )
    valid_point = lambda point: (
        isinstance(point, Mapping) and valid_id(point.get("id")) and
        type(point.get("x")) in (int, float) and math.isfinite(point["x"]) and
        type(point.get("y")) in (int, float) and math.isfinite(point["y"])
    )
    if (not isinstance(members, (list, tuple)) or len(members) > 32 or
            not isinstance(safe_points, (list, tuple)) or len(safe_points) > 64 or
            len(safe_points) < len(members) or not isinstance(threat, Mapping) or
            type(threat.get("x")) not in (int, float) or not math.isfinite(threat["x"]) or
            type(threat.get("y")) not in (int, float) or not math.isfinite(threat["y"]) or
            not isinstance(obstacles, (list, tuple)) or len(obstacles) > 32 or
            any(not isinstance(rect, (list, tuple)) or len(rect) != 4 or
                any(type(value) not in (int, float) or not math.isfinite(value) for value in rect) or
                rect[2] <= 0 or rect[3] <= 0 for rect in obstacles) or
            any(not valid_point(member) for member in members) or
            any(not valid_point(point) for point in safe_points) or
            len({member["id"] for member in members}) != len(members) or
            len({point["id"] for point in safe_points}) != len(safe_points)):
        raise ValueError("invalid school scatter destination input")
    usable_points = [
        point for point in safe_points
        if not any(_point_in_rect(point, rect) for rect in obstacles)
    ]
    ordered_members = sorted(members, key=lambda member: member["id"])
    ordered_points = sorted(
        usable_points,
        key=lambda point: (
            -(point["x"] - threat["x"]) ** 2 - (point["y"] - threat["y"]) ** 2,
            point["id"],
        ),
    )
    # Reachability is member-specific: a wall may separate two valid safe
    # points while leaving each member a clear route to its own side. Resolve
    # the resulting bipartite graph deterministically rather than globally
    # discarding every point that any member cannot reach.
    reachable = {
        member["id"]: tuple(
            point for point in ordered_points
            if not any(_segment_intersects_rect(member, point, rect) for rect in obstacles)
        )
        for member in ordered_members
    }
    point_owner = {}

    def assign(member_id, seen_points):
        options = reachable[member_id]
        # Preserve the straightforward stable ordering whenever an unused
        # destination is available; only reroute an earlier member when needed
        # to complete a full matching.
        for point in options:
            point_id = point["id"]
            if point_id not in point_owner and point_id not in seen_points:
                point_owner[point_id] = member_id
                return True
        for point in options:
            point_id = point["id"]
            if point_id in seen_points:
                continue
            seen_points.add(point_id)
            previous = point_owner.get(point_id)
            if previous is not None and assign(previous, seen_points):
                point_owner[point_id] = member_id
                return True
        return False

    for member in ordered_members:
        if not assign(member["id"], set()):
            raise ValueError("school requires enough unobstructed safe points for every member")

    assigned = {member_id: point_id for point_id, member_id in point_owner.items()}
    points_by_id = {point["id"]: point for point in ordered_points}
    return [
        {"member_id": member["id"], "destination_id": assigned[member["id"]],
         "x": points_by_id[assigned[member["id"]]]["x"],
         "y": points_by_id[assigned[member["id"]]]["y"]}
        for member in ordered_members
    ]


def step_school_member_movement(*, member, target, bounds, dt, speed, obstacles=()):
    """Move one member toward a planned point with bounded, axis-resolved collision."""
    valid_actor = (
        isinstance(member, Mapping) and _non_empty(member.get("id")) and
        type(member.get("x")) in (int, float) and math.isfinite(member["x"]) and
        type(member.get("y")) in (int, float) and math.isfinite(member["y"])
    )
    valid_target = (
        isinstance(target, Mapping) and
        type(target.get("x")) in (int, float) and math.isfinite(target["x"]) and
        type(target.get("y")) in (int, float) and math.isfinite(target["y"])
    )
    if (not valid_actor or not valid_target or not isinstance(bounds, (list, tuple)) or
            len(bounds) != 4 or any(type(value) not in (int, float) or not math.isfinite(value) for value in bounds) or
            bounds[0] > bounds[2] or bounds[1] > bounds[3] or
            not bounds[0] <= member["x"] <= bounds[2] or
            not bounds[1] <= member["y"] <= bounds[3] or
            type(dt) not in (int, float) or not math.isfinite(dt) or not 0 < dt <= 0.25 or
            type(speed) not in (int, float) or not math.isfinite(speed) or not 0 <= speed <= 260 or
            not isinstance(obstacles, (list, tuple)) or len(obstacles) > 32 or
            any(not isinstance(rect, (list, tuple)) or len(rect) != 4 or
                any(type(value) not in (int, float) or not math.isfinite(value) for value in rect) or
                rect[2] <= 0 or rect[3] <= 0 for rect in obstacles)):
        raise ValueError("invalid school member movement input")
    dx, dy = target["x"] - member["x"], target["y"] - member["y"]
    distance = math.hypot(dx, dy)
    travel = min(distance, speed * dt)
    if distance == 0 or travel == 0:
        return {"x": member["x"], "y": member["y"], "vx": 0.0, "vy": 0.0,
                "arrived": distance <= 0.5}
    desired_x = member["x"] + dx / distance * travel
    desired_y = member["y"] + dy / distance * travel
    x_blocked = any(_segment_intersects_rect(
        member, {"x": desired_x, "y": member["y"]}, rect) for rect in obstacles)
    x = max(bounds[0], min(bounds[2], member["x"] if x_blocked else desired_x))
    y_blocked = any(_segment_intersects_rect(
        {"x": x, "y": member["y"]}, {"x": x, "y": desired_y}, rect) for rect in obstacles)
    y = max(bounds[1], min(bounds[3], member["y"] if y_blocked else desired_y))
    return {"x": x, "y": y, "vx": (x - member["x"]) / dt, "vy": (y - member["y"]) / dt,
            "arrived": math.hypot(target["x"] - x, target["y"] - y) <= 0.5}


ROSTER_LIFECYCLE_STATES = frozenset({
    "active", "fleeing", "in-refuge", "consumed", "scattered", "displaced",
    "recovering", "returned",
})


def step_prey_recovery_grace(*, actor, dt, duration=1.5):
    """Advance the short hunt-immunity window after prey reaches its recovery target."""
    if (not isinstance(actor, Mapping) or type(dt) not in (int, float) or
            not math.isfinite(dt) or not 0 <= dt <= 5 or
            type(duration) not in (int, float) or not math.isfinite(duration) or
            not 0 < duration <= 5):
        raise ValueError("invalid prey recovery grace input")
    if actor.get("lifecycle_state") != "returned" or actor.get("huntable") is not False:
        return dict(actor)
    remaining = actor.get("recovery_grace_remaining")
    if (type(remaining) not in (int, float) or not math.isfinite(remaining) or
            not 0 < remaining <= duration):
        raise ValueError("invalid returned prey grace timer")
    remaining = max(0.0, remaining - dt)
    if remaining <= 1e-9:
        result = {**actor, "huntable": True}
        result.pop("recovery_grace_remaining", None)
        return result
    return {**actor, "recovery_grace_remaining": remaining}


def step_prey_lifecycle_recovery(*, actor, target, bounds, dt, speed=90.0, obstacles=()):
    """Advance a prey actor through its authored post-hunt recovery policy."""
    recoverable = {"consumed", "scattered", "displaced", "recovering"}
    if (not isinstance(actor, Mapping) or not _non_empty(actor.get("id")) or
            type(actor.get("active")) is not bool or
            any(type(actor.get(key)) not in (int, float) or not math.isfinite(actor[key])
                for key in ("x", "y")) or
            not isinstance(actor.get("lifecycle_state"), str) or actor.get("lifecycle_state") not in recoverable or
            not isinstance(actor.get("recovery_policy"), str) or actor.get("recovery_policy") not in PREY_RECOVERY_POLICIES):
        raise ValueError("invalid prey lifecycle recovery actor")
    if actor["recovery_policy"] == "remain_absent":
        return {"actor": {**actor, "active": False}, "recovered": False, "absent": True}
    if not isinstance(target, Mapping):
        raise ValueError("prey recovery requires an authored target")
    movement = step_school_member_movement(
        member=actor, target=target, bounds=bounds, dt=dt, speed=speed,
        obstacles=obstacles,
    )
    next_actor = {
        **actor, "x": movement["x"], "y": movement["y"],
        "vx": movement["vx"], "vy": movement["vy"],
        "active": movement["arrived"],
        "lifecycle_state": "returned" if movement["arrived"] else "recovering",
    }
    return {"actor": next_actor, "movement": movement,
            "recovered": movement["arrived"], "absent": False}


def apply_hunt_outcome_to_roster(*, roster, outcome, processed_event_ids=()):
    """Atomically apply one resolved event; return copied state without mutating inputs."""
    processed = tuple(processed_event_ids)
    valid_id = lambda value: (
        isinstance(value, str) and bool(re.fullmatch(r"[a-z0-9][a-z0-9._:-]{0,63}", value))
    )
    if (not isinstance(roster, (list, tuple)) or len(roster) > 256 or
            any(not isinstance(actor, Mapping) or not valid_id(actor.get("id")) or
                type(actor.get("active")) is not bool or
                (actor.get("lifecycle_state") is not None and
                 (not isinstance(actor.get("lifecycle_state"), str) or
                  actor.get("lifecycle_state") not in ROSTER_LIFECYCLE_STATES))
                for actor in roster) or
            len({actor["id"] for actor in roster}) != len(roster) or
            len(processed) > 4096 or any(not _non_empty(event_id) for event_id in processed) or
            len(set(processed)) != len(processed) or
            not isinstance(outcome, Mapping) or not _non_empty(outcome.get("event_id"))):
        raise ValueError("invalid creature roster lifecycle input")
    if outcome["event_id"] in processed:
        return {"applied": False, "duplicate": True,
                "roster": [dict(actor) for actor in roster],
                "processed_event_ids": processed}
    prey, predator = outcome.get("prey_transition"), outcome.get("predator_transition")
    if (outcome.get("applied") is not True or outcome.get("duplicate") is not False or
            not isinstance(prey, Mapping) or not isinstance(predator, Mapping) or
            not valid_id(prey.get("id")) or not valid_id(predator.get("id")) or
            prey["id"] == predator["id"] or
            not isinstance(prey.get("lifecycle_state"), str) or prey.get("lifecycle_state") not in ROSTER_LIFECYCLE_STATES or
            type(prey.get("active")) is not bool or
            not isinstance(prey.get("recovery_policy"), str) or prey.get("recovery_policy") not in PREY_RECOVERY_POLICIES or
            (prey["lifecycle_state"] == "consumed") != (prey["active"] is False) or
            predator.get("state") != "cooldown" or
            type(predator.get("cooldown_seconds")) not in (int, float) or
            not math.isfinite(predator["cooldown_seconds"]) or
            not 0 <= predator["cooldown_seconds"] <= 60):
        raise ValueError("invalid resolved hunt lifecycle event")
    prey_index = next((i for i, actor in enumerate(roster) if actor["id"] == prey["id"]), -1)
    predator_index = next((i for i, actor in enumerate(roster) if actor["id"] == predator["id"]), -1)
    if (prey_index < 0 or predator_index < 0 or
            roster[prey_index]["active"] is not True or roster[predator_index]["active"] is not True):
        raise ValueError("hunt lifecycle actors must exist and be active in roster")
    next_roster = [dict(actor) for actor in roster]
    next_roster[prey_index].update({
        "active": prey["active"], "lifecycle_state": prey["lifecycle_state"],
        "recovery_policy": prey["recovery_policy"],
    })
    next_roster[predator_index].update({
        "hunt_state": "cooldown", "cooldown_remaining": predator["cooldown_seconds"],
    })
    return {"applied": True, "duplicate": False, "roster": next_roster,
            "processed_event_ids": processed + (outcome["event_id"],)}
