"""Data-driven custom-level predator/prey encounter runtime.

F-06 helpers remain pure. This adapter owns one bounded scene transaction:
movement proposals, authorized capture outcomes, lifecycle recovery and IDs.
Protected actors and the player are never part of the authored prey roster.


Requirements: OG-ECOLOGY-003, OG-ECOLOGY-004, OG-ECOLOGY-006.
"""
from __future__ import annotations

import copy
import math
from typing import Any, Mapping

from .predator_prey import (
    commit_predator_prey_frame,
    create_hunt_relationships,
    create_species_registry,
    step_predator_prey_frame,
    step_prey_lifecycle_recovery,
    step_prey_recovery_grace,
)


class PredatorPreyRuntime:
    """Bounded, deterministic runtime for an explicitly authored creature roster."""

    def __init__(self, definition: Mapping[str, Any]) -> None:
        if (not isinstance(definition, Mapping) or type(definition.get("schema_version")) is not int
                or definition.get("schema_version") != 1):
            raise ValueError("predator_prey requires schema_version 1")
        self.definition = copy.deepcopy(dict(definition))
        raw_bounds = definition.get("bounds")
        if (
            not isinstance(raw_bounds, (list, tuple))
            or len(raw_bounds) != 4
            or any(type(value) not in (int, float) or not math.isfinite(value) for value in raw_bounds)
            or raw_bounds[2] <= raw_bounds[0]
            or raw_bounds[3] <= raw_bounds[1]
        ):
            raise ValueError("predator_prey.bounds must be finite [min_x,min_y,max_x,max_y]")
        self.bounds = tuple(float(value) for value in raw_bounds)
        species = definition.get("species")
        relationships = definition.get("relationships")
        roster = definition.get("roster")
        if (
            not isinstance(species, (list, tuple))
            or not isinstance(relationships, (list, tuple))
            or not isinstance(roster, (list, tuple))
            or len(roster) > 256
        ):
            raise ValueError("predator_prey species, relationships and roster have invalid shapes")
        self.species_registry = create_species_registry(species)
        self.relationships = create_hunt_relationships(relationships, self.species_registry)
        if not self.relationships:
            raise ValueError("predator_prey requires an explicit hunt relationship")
        self.roster: list[dict[str, Any]] = []
        seen: set[str] = set()
        for raw_actor in roster:
            if not isinstance(raw_actor, Mapping):
                raise ValueError("predator_prey roster entries must be objects")
            actor = dict(raw_actor)
            actor_id = actor.get("id")
            species_id = actor.get("species_id")
            if (
                not isinstance(actor_id, str)
                or not actor_id.strip()
                or actor_id in seen
                or not isinstance(species_id, str)
                or species_id not in self.species_registry
                or type(actor.get("active")) is not bool
                or any(
                    type(actor.get(key)) not in (int, float)
                    or not math.isfinite(actor[key])
                    for key in ("x", "y")
                )
                or not self.bounds[0] <= actor["x"] <= self.bounds[2]
                or not self.bounds[1] <= actor["y"] <= self.bounds[3]
                or ("protected" in actor and type(actor["protected"]) is not bool)
                or ("huntable" in actor and type(actor["huntable"]) is not bool)
                or not isinstance(actor.get("lifecycle_state"), str)
                or actor.get("lifecycle_state") not in {
                    "active", "fleeing", "in-refuge", "consumed", "scattered",
                    "displaced", "recovering", "returned",
                }
                or ("recovery_policy" in actor and (
                    not isinstance(actor["recovery_policy"], str)
                    or actor["recovery_policy"] not in {
                        "respawn_at_origin", "return_to_school", "remain_absent",
                    }
                ))
                or ("recovery_grace_remaining" in actor and (
                    type(actor["recovery_grace_remaining"]) not in (int, float)
                    or not math.isfinite(actor["recovery_grace_remaining"])
                    or not 0 < actor["recovery_grace_remaining"] <= 1.5
                ))
            ):
                raise ValueError("predator_prey roster contains an invalid actor")
            seen.add(actor_id)
            actor.setdefault("vx", 0.0)
            actor.setdefault("vy", 0.0)
            actor.setdefault("heading", 0.0)
            if any(type(actor[key]) not in (int, float) or not math.isfinite(actor[key]) for key in ("vx", "vy", "heading")):
                raise ValueError("predator_prey roster contains invalid movement state")
            actor.setdefault("protected", False)
            actor.setdefault("huntable", True)
            actor.setdefault("lifecycle_state", "active")
            if not isinstance(actor["lifecycle_state"], str) or actor["lifecycle_state"] not in {
                "active", "fleeing", "in-refuge", "consumed", "scattered",
                "displaced", "recovering", "returned",
            }:
                raise ValueError("predator_prey roster contains an invalid lifecycle_state")
            if "recovery_policy" in actor and (
                not isinstance(actor["recovery_policy"], str)
                or actor["recovery_policy"] not in {
                    "respawn_at_origin", "return_to_school", "remain_absent",
                }
            ):
                raise ValueError("predator_prey roster contains an invalid recovery_policy")
            if "recovery_grace_remaining" in actor and (
                type(actor["recovery_grace_remaining"]) not in (int, float)
                or not math.isfinite(actor["recovery_grace_remaining"])
                or not 0 < actor["recovery_grace_remaining"] <= 1.5
            ):
                raise ValueError("predator_prey roster contains an invalid recovery grace timer")
            self.roster.append(actor)
        self.refuges = self._rectangles(definition.get("refuges", ()), "refuges")
        self.occluders = self._rectangles(definition.get("occluders", ()), "occluders")
        tags = definition.get("puzzle_tags", ())
        if (
            not isinstance(tags, (list, tuple))
            or any(not isinstance(item, str) or not item.strip() for item in tags)
            or len(set(tags)) != len(tags)
        ):
            raise ValueError("predator_prey.puzzle_tags must contain unique device IDs")
        self.puzzle_tags = tuple(tags)
        raw_targets = definition.get("recovery_targets", {})
        if not isinstance(raw_targets, Mapping) or len(raw_targets) > 256:
            raise ValueError("predator_prey.recovery_targets must be an object")
        self.recovery_targets: dict[str, dict[str, float]] = {}
        species_by_actor = {actor["id"]: actor["species_id"] for actor in self.roster}
        for actor_id, target in raw_targets.items():
            if (
                actor_id not in species_by_actor
                or self.species_registry[species_by_actor[actor_id]].ecosystem_role != "prey"
                or not isinstance(target, Mapping)
                or any(
                    type(target.get(key)) not in (int, float)
                    or not math.isfinite(target[key])
                    for key in ("x", "y")
                )
                or not self.bounds[0] <= target["x"] <= self.bounds[2]
                or not self.bounds[1] <= target["y"] <= self.bounds[3]
            ):
                raise ValueError("predator_prey recovery target is invalid")
            self.recovery_targets[str(actor_id)] = {
                "x": float(target["x"]), "y": float(target["y"]),
            }
        for relationship in self.relationships:
            if relationship.prey_recovery == "return_to_school":
                required = {
                    actor["id"] for actor in self.roster
                    if actor["species_id"] == relationship.prey_species
                }
                if not required.issubset(self.recovery_targets):
                    raise ValueError("return_to_school requires a recovery target for every prey actor")
        recovery_speed = definition.get("recovery_speed", 90.0)
        if (
            type(recovery_speed) not in (int, float)
            or not math.isfinite(recovery_speed)
            or not 1 <= recovery_speed <= 260
        ):
            raise ValueError("predator_prey.recovery_speed must be between 1 and 260")
        self.recovery_speed = float(recovery_speed)
        self.origin_positions = {
            actor["id"]: {"x": float(actor["x"]), "y": float(actor["y"])}
            for actor in self.roster
        }
        self.assignments: tuple[dict[str, str], ...] = ()
        self.hunt_states: dict[str, dict[str, Any]] = {}
        self.processed_event_ids: tuple[str, ...] = ()
        self.tick_id = 0

    @staticmethod
    def _rectangles(raw: Any, label: str) -> tuple[tuple[float, float, float, float], ...]:
        if not isinstance(raw, (list, tuple)) or len(raw) > 32:
            raise ValueError(f"predator_prey.{label} must contain at most 32 rectangles")
        rectangles = []
        for rect in raw:
            values = tuple(rect.get(key) for key in ("x", "y", "w", "h")) if isinstance(rect, Mapping) else rect
            if (
                not isinstance(values, (list, tuple))
                or len(values) != 4
                or any(type(value) not in (int, float) or not math.isfinite(value) for value in values)
                or values[2] < 0
                or values[3] < 0
            ):
                raise ValueError(f"predator_prey.{label} contains an invalid rectangle")
            rectangles.append(tuple(float(value) for value in values))
        return tuple(rectangles)

    def snapshot_state(self) -> dict[str, Any]:
        """Return a bounded, JSON-compatible encounter checkpoint.

        Authored definitions are deliberately not copied into the checkpoint;
        the receiving runtime must be constructed from the same level profile.
        """
        return {
            "schema_version": 1,
            "roster": copy.deepcopy(self.roster),
            "assignments": copy.deepcopy(list(self.assignments)),
            "hunt_states": copy.deepcopy(self.hunt_states),
            "processed_event_ids": list(self.processed_event_ids),
            "tick_id": self.tick_id,
        }

    def restore_state(self, snapshot: Mapping[str, Any]) -> None:
        """Restore a checkpoint atomically, rejecting stale or malformed actors."""
        if (not isinstance(snapshot, Mapping) or set(snapshot) != {
                "schema_version", "roster", "assignments", "hunt_states",
                "processed_event_ids", "tick_id",
        } or type(snapshot.get("schema_version")) is not int or snapshot.get("schema_version") != 1):
            raise ValueError("predator/prey snapshot requires schema_version 1")
        roster = snapshot.get("roster")
        if not isinstance(roster, list) or len(roster) != len(self.roster):
            raise ValueError("predator/prey snapshot roster does not match the authored profile")
        authored = {actor["id"]: actor for actor in self.roster}
        restored: list[dict[str, Any]] = []
        for actor in roster:
            if not isinstance(actor, Mapping):
                raise ValueError("predator/prey snapshot actors must be objects")
            actor_id = actor.get("id")
            original = authored.get(actor_id) if isinstance(actor_id, str) else None
            if (
                original is None
                or actor.get("species_id") != original["species_id"]
                or type(actor.get("active")) is not bool
                or any(
                    type(actor.get(key)) not in (int, float)
                    or not math.isfinite(actor[key])
                    for key in ("x", "y", "vx", "vy", "heading")
                )
                or not self.bounds[0] <= actor["x"] <= self.bounds[2]
                or not self.bounds[1] <= actor["y"] <= self.bounds[3]
                or ("protected" in actor and type(actor["protected"]) is not bool)
                or ("huntable" in actor and type(actor["huntable"]) is not bool)
                or not isinstance(actor.get("lifecycle_state"), str)
                or actor.get("lifecycle_state") not in {
                    "active", "fleeing", "in-refuge", "consumed", "scattered",
                    "displaced", "recovering", "returned",
                }
                or ("recovery_policy" in actor and (
                    not isinstance(actor["recovery_policy"], str)
                    or actor["recovery_policy"] not in {
                        "respawn_at_origin", "return_to_school", "remain_absent",
                    }
                ))
                or ("recovery_grace_remaining" in actor and (
                    type(actor["recovery_grace_remaining"]) not in (int, float)
                    or not math.isfinite(actor["recovery_grace_remaining"])
                    or not 0 < actor["recovery_grace_remaining"] <= 1.5
                ))
            ):
                raise ValueError("predator/prey snapshot contains an invalid actor")
            restored.append(copy.deepcopy(dict(actor)))
        if {actor["id"] for actor in restored} != set(authored):
            raise ValueError("predator/prey snapshot actor IDs do not match the authored profile")

        assignments = snapshot.get("assignments")
        if not isinstance(assignments, list) or len(assignments) > len(restored):
            raise ValueError("predator/prey snapshot assignments have an invalid shape")
        actor_by_id = {actor["id"]: actor for actor in restored}
        relationship_ids = {item.id for item in self.relationships}
        used_predators: set[str] = set()
        used_prey: set[str] = set()
        predator_counts: dict[str, int] = {}
        for actor in restored:
            if actor["active"] and self.species_registry[actor["species_id"]].ecosystem_role == "predator":
                predator_counts[actor["species_id"]] = predator_counts.get(actor["species_id"], 0) + 1
        relationship_counts: dict[str, int] = {}
        normalized_assignments = []
        for item in assignments:
            if not isinstance(item, Mapping):
                raise ValueError("predator/prey snapshot assignments must be objects")
            predator_id = item.get("predator_id")
            target_id = item.get("target_id")
            relationship_id = item.get("relationship_id")
            predator = actor_by_id.get(predator_id) if isinstance(predator_id, str) else None
            prey = actor_by_id.get(target_id) if isinstance(target_id, str) else None
            if (
                predator is None or prey is None
                or not isinstance(relationship_id, str)
                or relationship_id not in relationship_ids
                or predator_id in used_predators or target_id in used_prey
                or not predator["active"]
                or self.species_registry[predator["species_id"]].ecosystem_role != "predator"
                or self.species_registry[prey["species_id"]].ecosystem_role != "prey"
            ):
                raise ValueError("predator/prey snapshot contains invalid hunt ownership")
            relationship = next(item for item in self.relationships if item.id == relationship_id)
            if (
                relationship.enabled is not True
                or relationship.predator_species != predator["species_id"]
                or relationship.prey_species != prey["species_id"]
                or predator_counts.get(predator["species_id"], 0) < relationship.min_predator_count
                or (relationship.max_active_hunts is not None and
                    relationship_counts.get(relationship_id, 0) >= relationship.max_active_hunts)
                or prey["active"] is not True
                or prey.get("protected") is True
                or prey.get("huntable") is False
                or prey.get("lifecycle_state") not in {"active", "fleeing", "returned"}
            ):
                raise ValueError("predator/prey snapshot ownership conflicts with its relationship")
            used_predators.add(predator_id)
            used_prey.add(target_id)
            relationship_counts[relationship_id] = relationship_counts.get(relationship_id, 0) + 1
            normalized_assignments.append({
                "predator_id": predator_id,
                "relationship_id": relationship_id,
                "target_id": target_id,
            })

        hunt_states = snapshot.get("hunt_states")
        if not isinstance(hunt_states, Mapping) or len(hunt_states) > len(restored):
            raise ValueError("predator/prey snapshot hunt states are invalid")
        allowed_hunt_fields = {
            "state", "telegraph", "capture_ready", "telegraph_remaining",
            "unreachable_for", "cooldown_remaining",
        }
        valid_hunt_states = {"idle", "alert", "pursuit", "capture", "cooldown", "recover"}
        for predator_id, state in hunt_states.items():
            if (
                not isinstance(predator_id, str) or predator_id not in actor_by_id
                or self.species_registry[actor_by_id[predator_id]["species_id"]].ecosystem_role != "predator"
                or not isinstance(state, Mapping)
                or set(state) - allowed_hunt_fields
                or not isinstance(state.get("state"), str)
                or state.get("state") not in valid_hunt_states
                or any(type(state[key]) is not bool for key in ("telegraph", "capture_ready") if key in state)
                or any(
                    type(state[key]) not in (int, float) or not math.isfinite(state[key]) or state[key] < 0
                    for key in ("telegraph_remaining", "unreachable_for", "cooldown_remaining") if key in state
                )
            ):
                raise ValueError("predator/prey snapshot hunt states are invalid")
        event_ids = snapshot.get("processed_event_ids")
        if (
            not isinstance(event_ids, list) or len(event_ids) > 512
            or any(not isinstance(value, str) or not value.strip() for value in event_ids)
            or len(set(event_ids)) != len(event_ids)
        ):
            raise ValueError("predator/prey snapshot event ledger is invalid")
        tick_id = snapshot.get("tick_id")
        if type(tick_id) is not int or tick_id < 0:
            raise ValueError("predator/prey snapshot tick_id must be a non-negative integer")

        # Commit only after every section has passed validation.
        self.roster = restored
        self.assignments = tuple(normalized_assignments)
        self.hunt_states = copy.deepcopy(dict(hunt_states))
        self.processed_event_ids = tuple(event_ids)
        self.tick_id = tick_id

    def reset(self) -> None:
        """Restore the roster, assignments and idempotency ledger to authored state."""
        self.__init__(self.definition)

    def update(
        self,
        delta_time: float,
        states: Mapping[str, Any],
        *,
        ecosystem_fields=(),
        occluders=(),
    ) -> tuple[dict[str, Any], ...]:
        """Advance one bounded transaction and return committed lifecycle outcomes."""
        if type(delta_time) not in (int, float) or not math.isfinite(delta_time) or delta_time < 0:
            raise ValueError("predator_prey delta_time must be finite and non-negative")
        if not isinstance(states, Mapping):
            raise ValueError("predator_prey requires the current puzzle state mapping")
        dt = min(float(delta_time), 0.25)
        if dt <= 0.0:
            return ()
        predators = [
            actor for actor in self.roster
            if actor["active"]
            and self.species_registry[actor["species_id"]].ecosystem_role == "predator"
        ]
        creatures = [
            actor for actor in self.roster
            if self.species_registry[actor["species_id"]].ecosystem_role == "prey"
        ]
        active_tags = tuple(tag for tag in self.puzzle_tags if states.get(tag) is True)
        walls = list(self.occluders)
        walls.extend(tuple(rect) for rect in occluders)
        source_states: dict[str, Any] = {}
        for field in ecosystem_fields:
            source_id = getattr(field, "source_id", None)
            when = getattr(field, "when", None)
            for device_id in (
                *((source_id,) if source_id is not None else ()),
                *((when[0],) if when is not None else ()),
            ):
                if device_id in states:
                    source_states[device_id] = states[device_id]
        frame = step_predator_prey_frame(
            predators=predators,
            creatures=creatures,
            species_registry=self.species_registry,
            relationships=self.relationships,
            bounds=self.bounds,
            dt=dt,
            existing_assignments=self.assignments,
            hunt_states=self.hunt_states,
            occluders=walls,
            refuges=self.refuges,
            active_puzzle_tags=active_tags,
            ecosystem_fields=ecosystem_fields,
            source_states=source_states,
        )
        committed = commit_predator_prey_frame(
            frame=frame,
            roster=self.roster,
            relationships=self.relationships,
            species_registry=self.species_registry,
            hunt_states=self.hunt_states,
            processed_event_ids=self.processed_event_ids[-511:],
            event_prefix="custom-level",
            tick_id=self.tick_id,
        )
        next_roster = [dict(actor) for actor in committed["roster"]]
        recovery_obstacles = tuple(rect for rect in walls if rect[2] > 0 and rect[3] > 0)[:32]
        for index, actor in enumerate(next_roster):
            if actor.get("recovery_grace_remaining") is not None:
                next_roster[index] = step_prey_recovery_grace(actor=actor, dt=dt)
                continue
            if (
                actor.get("lifecycle_state") not in {"consumed", "scattered", "displaced", "recovering"}
                or actor.get("recovery_policy") not in {"respawn_at_origin", "return_to_school"}
            ):
                continue
            target = (
                self.origin_positions.get(actor["id"])
                if actor["recovery_policy"] == "respawn_at_origin"
                else self.recovery_targets.get(actor["id"])
            )
            if target is None:
                continue
            recovery = step_prey_lifecycle_recovery(
                actor=actor,
                target=target,
                bounds=self.bounds,
                dt=dt,
                speed=self.recovery_speed,
                obstacles=recovery_obstacles,
            )
            recovered = recovery["actor"]
            next_roster[index] = {
                **actor,
                "x": recovered["x"],
                "y": recovered["y"],
                "active": recovered["active"],
                "lifecycle_state": recovered["lifecycle_state"],
                **(
                    {"huntable": False, "recovery_grace_remaining": 1.5}
                    if recovery["recovered"] and actor.get("huntable") is not False
                    else {}
                ),
            }
        self.roster = next_roster
        self.assignments = tuple({
            "predator_id": item.predator_id,
            "relationship_id": item.relationship_id,
            "target_id": item.target_id,
        } for item in committed["assignments"])
        self.hunt_states = dict(committed["hunt_states"])
        self.processed_event_ids = tuple(committed["processed_event_ids"])
        self.tick_id += 1
        return tuple(dict(item) for item in committed["outcomes"])
