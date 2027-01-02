"""Small data-driven objective adapter for v1 custom levels.

Requirements: OG-CUSTOM-PUZZLE-001, OG-CUSTOM-PUZZLE-002.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Mapping

from .light_beams import trace_light_network
from .campaign_state_machines import DeviceStateMachines
from .predator_prey_runtime import PredatorPreyRuntime
from .school_runtime import SchoolMemberRuntime


def _same_typed_state(actual: Any, expected: Any) -> bool:
    """Compare authored puzzle states without Python's bool/int aliasing."""
    return type(actual) is type(expected) and actual == expected


@dataclass(frozen=True, slots=True)
class CustomPuzzleDevice:
    id: str
    label: str
    x: float
    y: float
    initial_state: bool | int = False
    required: bool = True
    interaction_radius: float = 112.0
    requires: tuple[dict[str, Any], ...] = ()
    hidden: bool = False
    shootable: bool = False
    transitions: tuple[dict[str, Any], ...] = ()
    interaction_enabled: bool = True
    reveal_requires: tuple[dict[str, Any], ...] = ()
    sonar_reveal: bool = True
    state_cycle: int = 0



@dataclass(frozen=True, slots=True)
class CustomEchoSurface:
    id: str
    x: float
    y: float
    width: float
    height: float
    material: str




def _campaign_runtime_view(runtime: Mapping[str, Any]) -> dict[str, Any]:
    """Project the versioned editor schema onto the runtime's stable mechanic contract.

    Older v1 files with the original flat campaign payload remain readable.
    New files store only typed, editor-owned sections; this adapter supplies the
    compact lookup view used by the shared runtime without writing legacy fields
    back to the document.
    """
    raw = dict(runtime)
    kind = raw.get("kind")
    # A partially migrated Level 12 document may retain typed sequence sections
    # while losing only the schema marker. Do not send that payload through the
    # legacy flat-schema adapter, which cannot see ordered_sequences prerequisites.
    has_typed_kelp_sequence = (
        kind == "kelp_cathedral_sequence"
        and isinstance(raw.get("ordered_sequences"), (list, tuple))
    )
    if raw.get("schema_version") != 1 and not has_typed_kelp_sequence:
        if kind == "kelp_cathedral_sequence":
            sequence = [str(item) for item in raw.get("sequence", ())]
            deflector_id = str(raw.get("deflector_device", "tide-deflector"))
            target = int(raw.get("deflector_orientation", 1))
            cycle = max(2, int(raw.get("deflector_cycle", 4)))
            raw["device_state_machines"] = [
                {"id": "tide-deflector", "mode": "cycle", "device_id": deflector_id,
                 "states": list(range(cycle)), "target_state": target,
                 "requires": [{"id": "tide-valve", "state": True}],
                 "blocked_hint": "Open the tide valve before adjusting the deflector.",
                 "aligned_hint": "The tide deflector aligns with the receiver.",
                 "step_hint": "Tide deflector orientation {state}; align it to the receiver."},
                {"id": "root-pillars", "mode": "ordered",
                 "steps": [{"device_id": item, "state": True} for item in sequence],
                 "requires": ([dict(raw["first_step_requires"])]
                              if isinstance(raw.get("first_step_requires"), Mapping)
                              and raw.get("first_step_requires")
                              else [{"id": "tide-receiver", "state": True}]),
                 "reset_on_wrong": True, "reset_state": False,
                 "blocked_hint": "Focus the tide deflector until its beam lights the receiver.",
                 "wrong_hint": "The root-pillar harmony breaks. Begin again with the first spore pillar.",
                 "step_hint": "Root pillar restored in sequence."},
            ]
            aligned_gate = [
                {"id": "tide-valve", "state": True},
                {"id": deflector_id, "state": target},
            ]
            raw["light_effects"] = [
                {"action": "append_segments", "when": [{"id": "tide-valve", "state": True}],
                 "segments": list(raw.get("base_light_segments", ()))},
                {"action": "append_segments", "when": aligned_gate,
                 "segments": list(raw.get("aligned_light_segments", ()))},
                {"action": "derive_state", "device_id": "tide-receiver", "when": aligned_gate},
            ]
        elif kind == "aurora_vault":
            sequence = [str(item) for item in raw.get("beacon_sequence", ())]
            target = int(raw.get("aligned_orientation", 2))
            wheel_gate = [{"id": "prism-wheel", "state": target}]
            raw["device_state_machines"] = [
                {"id": "aurora-beacons", "mode": "ordered",
                 "steps": [{"device_id": item, "state": True} for item in sequence],
                 "reset_on_wrong": False,
                 "wrong_hints": {
                     "low-beacon": "Begin with the low aurora beacon.",
                     "vault-beacon": "Activate the low aurora beacon before the vault beacon.",
                     "crown-beacon": "Activate the vault aurora beacon before the crown beacon.",
                 },
                 "wrong_hint": "Restore the aurora beacons in order.",
                 "step_hint": "Aurora beacon restored in sequence."},
                {"id": "prism-wheel", "mode": "cycle", "device_id": "prism-wheel",
                 "states": [0, 1, 2, 3], "target_state": target,
                 "requires": [{"id": "crown-beacon", "state": True}],
                 "blocked_hint": "Restore all three aurora beacons before turning the prism wheel.",
                 "aligned_hint": "The prism wheel focuses the aurora route.",
                 "step_hint": "Prism wheel orientation {state}; align it to the aurora route."},
            ]
            raw["light_effects"] = [
                {"action": "append_segments", "segments": list(raw.get("base_light_segments", ()))},
                {"action": "append_segments", "when": wheel_gate,
                 "segments": list(raw.get("aligned_light_segments", ()))},
                {"action": "derive_state", "device_id": "aurora-prism", "when": wheel_gate},
                {"action": "derive_state", "device_id": "aurora-ice-prism", "when": wheel_gate},
            ]
        return raw

    def first(section: str) -> dict[str, Any]:
        values = raw.get(section, ())
        return dict(values[0]) if isinstance(values, (list, tuple)) and values and isinstance(values[0], Mapping) else {}

    sequences = raw.get("ordered_sequences", ())
    sequence_by_id = {
        str(item.get("id")): dict(item)
        for item in sequences if isinstance(item, Mapping)
    } if isinstance(sequences, (list, tuple)) else {}
    output: dict[str, Any] = {"kind": raw.get("kind", "")}

    if output["kind"] == "spore_garden_sequence":
        sequence = sequence_by_id.get("spore-bells", {})
        fan = first("rotating_fans")
        output.update({
            "sequence": list(sequence.get("steps", ())),
            "fan_device": fan.get("device_id", "crosswind-fan"),
            "fan_orientation": int(fan.get("orientation", 1)),
            "fan_cycle": int(fan.get("orientation_cycle", 4)),
            "rotating_fan": dict(fan),
        })
    elif output["kind"] == "kelp_cathedral_sequence":
        sequence = sequence_by_id.get("root-pillars", {})
        deflector = first("deflectors")
        sequence_steps = list(sequence.get("steps", ()))
        deflector_id = str(deflector.get("device_id", "tide-deflector"))
        deflector_target = int(deflector.get("orientation", 1))
        # Compute the gate first: the dict literal passed to ``update`` is built
        # before the update runs, so it cannot read the value it is about to set.
        first_step_requires = (
            {"id": str(sequence["requires_device_id"]),
             "state": sequence.get("requires_state", True)}
            if isinstance(sequence.get("requires_device_id"), str)
            and sequence.get("requires_device_id")
            else {"id": "tide-receiver", "state": True}
        )
        output.update({
            "sequence": sequence_steps,
            "first_step_requires": first_step_requires,
            "deflector_device": deflector_id,
            "deflector_orientation": deflector_target,
            "deflector_cycle": int(deflector.get("orientation_cycle", 4)),
            "device_state_machines": [
                {"id": "tide-deflector", "mode": "cycle", "device_id": deflector_id,
                 "states": list(range(max(2, int(deflector.get("orientation_cycle", 4))))),
                 "target_state": deflector_target,
                 "requires": [{"id": "tide-valve", "state": True}],
                 "blocked_hint": "Open the tide valve before adjusting the deflector.",
                 "aligned_hint": "The tide deflector aligns with the receiver.",
                 "step_hint": "Tide deflector orientation {state}; align it to the receiver."},
                {"id": "root-pillars", "mode": "ordered",
                 "steps": [{"device_id": str(item), "state": True} for item in sequence_steps],
                 "requires": [dict(first_step_requires)],
                 "reset_on_wrong": True, "reset_state": False,
                 "blocked_hint": "Focus the tide deflector until its beam lights the receiver.",
                 "wrong_hint": "The root-pillar harmony breaks. Begin again with the first spore pillar.",
                 "step_hint": "Root pillar restored in sequence."},
            ],
            "base_light_segments": [
                dict(item) for item in raw.get("base_light_segments", ())
                if isinstance(item, Mapping)
            ],
            "aligned_light_segments": [
                dict(item) for item in raw.get("aligned_light_segments", ())
                if isinstance(item, Mapping)
            ],
        })
        aligned_gate = [
            {"id": "tide-valve", "state": True},
            {"id": deflector_id, "state": deflector_target},
        ]
        output["light_effects"] = [
            {"action": "append_segments", "when": [{"id": "tide-valve", "state": True}],
             "segments": output["base_light_segments"]},
            {"action": "append_segments", "when": aligned_gate,
             "segments": output["aligned_light_segments"]},
            {"action": "derive_state", "device_id": "tide-receiver", "when": aligned_gate},
        ]
    elif output["kind"] == "aurora_vault":
        sequence = sequence_by_id.get("aurora-beacons", {})
        frost = first("frost_zones")
        frost_zones = [
            dict(item) for item in raw.get("frost_zones", ())
            if isinstance(item, Mapping)
        ]
        beacon_steps = list(sequence.get("steps", ()))
        aligned_orientation = int(raw.get("aligned_orientation", 2))
        output.update({
            "beacon_sequence": beacon_steps,
            "aligned_orientation": aligned_orientation,
            "device_state_machines": [
                {"id": "aurora-beacons", "mode": "ordered",
                 "steps": [{"device_id": str(item), "state": True} for item in beacon_steps],
                 "reset_on_wrong": False,
                 "wrong_hint": "Restore the aurora beacons in order.",
                 "wrong_hints": {
                     "low-beacon": "Begin with the low aurora beacon.",
                     "vault-beacon": "Activate the low aurora beacon before the vault beacon.",
                     "crown-beacon": "Activate the vault aurora beacon before the crown beacon.",
                 },
                 "step_hint": "Aurora beacon restored in sequence."},
                {"id": "prism-wheel", "mode": "cycle", "device_id": "prism-wheel",
                 "states": [0, 1, 2, 3], "target_state": aligned_orientation,
                 "requires": [{"id": "crown-beacon", "state": True}],
                 "blocked_hint": "Restore all three aurora beacons before turning the prism wheel.",
                 "aligned_hint": "The prism wheel focuses the aurora route.",
                 "step_hint": "Prism wheel orientation {state}; align it to the aurora route."},
            ],
            "frost_zones": frost_zones,
            "frost_profile": {
                "bounds": [
                    float(frost.get("x", 2760.0)), float(frost.get("y", 250.0)),
                    float(frost.get("w", 520.0)), float(frost.get("h", 205.0)),
                ],
                "max_exposure_seconds": float(frost.get("max_exposure_seconds", 9.0)),
                "recovery_seconds": float(frost.get("recovery_seconds", 5.0)),
                "damage_interval_seconds": float(frost.get("damage_interval_seconds", 2.5)),
                "temperature": float(frost.get("temperature", -42.0)),
                "control_activate_at": float(frost.get("control_activate_at", -30.0)),
                "control_release_at": float(frost.get("control_release_at", -20.0)),
            },
            "base_light_segments": [
                dict(item) for item in raw.get("base_light_segments", ())
                if isinstance(item, Mapping)
            ],
            "aligned_light_segments": [
                dict(item) for item in raw.get("aligned_light_segments", ())
                if isinstance(item, Mapping)
            ],
        })
        wheel_gate = [{"id": "prism-wheel", "state": aligned_orientation}]
        output["light_effects"] = [
            {"action": "append_segments", "segments": output["base_light_segments"]},
            {"action": "append_segments", "when": wheel_gate,
             "segments": output["aligned_light_segments"]},
            {"action": "derive_state", "device_id": "aurora-prism", "when": wheel_gate},
            {"action": "derive_state", "device_id": "aurora-ice-prism", "when": wheel_gate},
        ]
    elif output["kind"] == "smoker_fields":
        currents = [dict(item) for item in raw.get("phased_currents", ()) if isinstance(item, Mapping)]
        pulse = first("pressure_pulses")
        first_current = currents[0] if currents else {}
        output.update({
            "phase_period_seconds": float(first_current.get("phase_period_seconds", 4.2)),
            "phase_active_seconds": float(first_current.get("phase_active_seconds", 1.8)),
            "pressure_warning_seconds": float(pulse.get("warning_seconds", 0.35)),
            "pressure_cooldown_seconds": float(pulse.get("cooldown_seconds", 1.8)),
            "pressure_device_id": pulse.get("device_id", "smoker-burst-valve"),
            "pulse_seconds": float(pulse.get("pulse_seconds", 0.26)),
            "pressure_origin": [float(pulse.get("x", 2180.0)), float(pulse.get("y", 345.0))],
            "pressure_range": float(pulse.get("range", 720.0)),
            "pressure_half_angle": float(pulse.get("half_angle", 0.42)),
            "pressure_impulse": float(pulse.get("impulse", 320.0)),
            "current_regions": currents,
            "thermal_fields": [
                dict(item) for item in raw.get("thermal_fields", ()) if isinstance(item, Mapping)
            ],
        })
    elif output["kind"] == "world_tree_roots":
        roots: dict[str, dict[str, Any]] = {}
        weights = [dict(item) for item in raw.get("root_weights", ()) if isinstance(item, Mapping)]
        for item in weights:
            key = str(item.get("position_key", ""))
            start = [float(item.get("start_x", item.get("x", 0.0))),
                     float(item.get("start_y", item.get("y", 0.0)))]
            target = [float(item.get("target_x", start[0])),
                      float(item.get("target_y", start[1]))]
            roots[key] = {
                "id": str(item.get("object_id", "")),
                "plate_id": str(item.get("plate_id", "")),
                "start": start, "stops": [start, target],
                "target_stop": int(item.get("target_stop", 1)),
                "snap_radius": float(item.get("snap_radius", 34.0)),
                "bounds": [float(item.get("min_x", 0.0)), float(item.get("max_x", 1.0)),
                           float(item.get("min_y", 0.0)), float(item.get("max_y", 1.0))],
                "object_size": [float(item.get("w", 52.0)), float(item.get("h", 42.0))],
                "plate_bounds": [float(item.get("plate_x", 0.0)), float(item.get("plate_y", 0.0)),
                                 float(item.get("plate_w", 1.0)), float(item.get("plate_h", 1.0))],
                "movement_speed": float(item.get("movement_speed", 220.0)),
                "gate": [dict(value) for value in item.get("gate", ()) if isinstance(value, Mapping)],
            }
        output.update({
            "root_objects": roots,
            "west_weight_start": list(roots.get("west", {}).get("start", (850.0, 345.0))),
            "west_weight_target": list(roots.get("west", {}).get("stops", [(1200.0, 345.0), (1200.0, 345.0)])[-1]),
            "east_weight_start": list(roots.get("east", {}).get("start", (3300.0, 345.0))),
            "east_weight_target": list(roots.get("east", {}).get("stops", [(3600.0, 345.0), (3600.0, 345.0)])[-1]),
            "weight_speed": max((float(item.get("movement_speed", 220.0)) for item in weights), default=220.0),
            "west_weight_gate": roots.get("west", {}).get("gate", []),
            "east_weight_gate": roots.get("east", {}).get("gate", []),
            "mirror_gate": [dict(item) for item in raw.get("mirror_requirements", ()) if isinstance(item, Mapping)],
        })
    elif output["kind"] == "ragnarok_sanctum":
        anchor = first("anchors")
        start = [float(anchor.get("start_x", anchor.get("x", 3000.0))),
                 float(anchor.get("start_y", anchor.get("y", 345.0)))]
        target = [float(anchor.get("target_x", 3400.0)),
                  float(anchor.get("target_y", start[1]))]
        output.update({
            "anchor_start": start,
            "anchor_target_x": target[0],
            "anchor_speed": float(anchor.get("movement_speed", 220.0)),
            "root_objects": {
                "anchor": {
                    "id": str(anchor.get("object_id", "root-anchor")),
                    "plate_id": str(anchor.get("plate_id", "root-cradle")),
                    "start": start, "stops": [start, target],
                    "target_stop": int(anchor.get("target_stop", 1)),
                    "snap_radius": float(anchor.get("snap_radius", 34.0)),
                    "bounds": [float(anchor.get("min_x", 0.0)), float(anchor.get("max_x", 1.0)),
                               float(anchor.get("min_y", 0.0)), float(anchor.get("max_y", 1.0))],
                    "object_size": [float(anchor.get("w", 56.0)), float(anchor.get("h", 46.0))],
                    "plate_bounds": [float(anchor.get("plate_x", 0.0)), float(anchor.get("plate_y", 0.0)),
                                     float(anchor.get("plate_w", 1.0)), float(anchor.get("plate_h", 1.0))],
                    "movement_speed": float(anchor.get("movement_speed", 220.0)),
                    "gate": [dict(value) for value in anchor.get("gate", ()) if isinstance(value, Mapping)],
                }
            },
        })
    return output


def _segment_hits_rect(start, end, rect) -> bool:
    """Bounded segment/rectangle collision for school movement obstacles."""
    x, y, width, height = rect
    dx, dy = end[0] - start[0], end[1] - start[1]
    t_min, t_max = 0.0, 1.0
    for p, q in ((-dx, start[0] - x), (dx, x + width - start[0]),
                 (-dy, start[1] - y), (dy, y + height - start[1])):
        if abs(p) < 1e-9:
            if q < 0:
                return False
            continue
        ratio = q / p
        if p < 0:
            t_min = max(t_min, ratio)
        else:
            t_max = min(t_max, ratio)
        if t_min > t_max:
            return False
    return True


class CustomLevelPuzzle:
    """Implements data-driven objectives and explicitly adapted campaign mechanics."""

    resume_state_fields = (
        "boss_vulnerability_remaining", "boss_station_cooldown_remaining",
        "boss_station_ready", "boss_station_started",
    )

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, light_network: Mapping[str, Any] | None = None, ecosystem_fields=(), current_zones=(), kelp_fields=(), predator_prey: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
        runtime = self.objective.get("campaign_runtime")
        self.campaign_runtime = _campaign_runtime_view(runtime) if isinstance(runtime, Mapping) else {}
        self.campaign_state_machines = DeviceStateMachines(
            self.campaign_runtime.get("device_state_machines", ())
        )
        frost_profile = self.campaign_runtime.get("frost_profile")
        self.frost_profile = dict(frost_profile) if isinstance(frost_profile, Mapping) else {}
        self.frost_zones = tuple(
            dict(item) for item in self.campaign_runtime.get("frost_zones", ())
            if isinstance(item, Mapping)
        )
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_zone_exposure_by_player: list[dict[str, float]] = [{}, {}]
        self.frost_zone_recovery_by_player: list[dict[str, float]] = [{}, {}]
        self.frost_zone_damage_cooldown_by_player: list[dict[str, float]] = [{}, {}]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.smoker_config = (
            dict(self.campaign_runtime)
            if self.campaign_runtime.get("kind") == "smoker_fields" else {}
        )
        self.smoker_phase_elapsed = 0.0
        self.smoker_phase_active = True
        self.smoker_pressure_warning = 0.0
        self.smoker_pressure_cooldown = 0.0
        self.smoker_pressure_pulse = 0.0
        self.smoker_thermal_exposure: dict[str, float] = {}
        self.smoker_thermal_warned: set[str] = set()
        self.smoker_thermal_warning = ""
        self.thermal_warning = ""
        root_objects = self.campaign_runtime.get("root_objects", {})
        self.campaign_root_objects = (
            {str(key): dict(value) for key, value in root_objects.items()
             if isinstance(value, Mapping)}
            if isinstance(root_objects, Mapping) else {}
        )
        self.campaign_positions = {}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
            }
        elif self.campaign_runtime.get("kind") == "ragnarok_sanctum":
            self.campaign_positions = {"anchor": float(self.campaign_runtime["anchor_start"][0])}
        self.campaign_object_positions = {
            str(root["id"]): [float(root["start"][0]), float(root["start"][1])]
            for root in self.campaign_root_objects.values()
            if isinstance(root.get("start"), (tuple, list)) and len(root["start"]) == 2
        }
        for position_key, root in self.campaign_root_objects.items():
            object_id = str(root["id"])
            if object_id in self.campaign_object_positions:
                self.campaign_positions[position_key] = self.campaign_object_positions[object_id][0]
        self.campaign_sequence_index = 0
        self.kind = str(self.objective.get("type", "reach_exit"))
        self.target = max(1, int(self.objective.get("count", 1)))
        self.target_kind = str(self.objective.get("target", "powerup"))
        self.badge_total = sum(item.kind == "badge" for item in collectibles)
        self.progress_count = 0
        self.enemy_remaining = max(0, int(enemy_count))
        self.initial_enemy_count = self.enemy_remaining
        self.required_states = tuple(
            (str(item["id"]), item.get("state", True))
            for item in self.objective.get("required_states", ())
        )
        self.sequence_steps = tuple(
            (str(item["id"]), item.get("state", True))
            for item in self.objective.get("steps", ())
        )
        self.sequence_index = 0
        self.sequence_timeout = max(0.0, float(self.objective.get("timeout_seconds", 0.0)))
        self.sequence_remaining = 0.0
        self.sequence_failed = False
        self.boss_station = dict(self.objective.get("boss_station") or {})
        self.boss_vulnerability_remaining = 0.0
        self.boss_station_cooldown_remaining = 0.0
        self.boss_station_ready = False
        self.boss_station_started = False
        self.boss_station_safe_seconds_by_player = [0.0, 0.0]
        self.completed = self.kind == "reach_exit" or (
            self.kind == "defeat_all_enemies" and self.enemy_remaining == 0
        )
        self.last_hint = ""
        self.last_interaction_id = None
        self.call_cooldowns: dict[int, float] = {}
        self.call_waves: list[tuple[float, float, str, int, float]] = []
        companion = self.objective.get("companion")
        self.companion_config = dict(companion) if isinstance(companion, Mapping) else {}
        self.companion_enabled = bool(self.companion_config.get("enabled", bool(self.companion_config)))
        start = self.companion_config.get("start", {})
        self.companion_x = float(start.get("x", 320.0)) if isinstance(start, Mapping) else 320.0
        self.companion_y = float(start.get("y", 245.0)) if isinstance(start, Mapping) else 245.0
        self.companion_mode = "follow"
        self.companion_wait_position = (self.companion_x, self.companion_y)
        self.companion_owner = None
        self.companion_task = self.companion_config.get("task", {})
        if not isinstance(self.companion_task, Mapping):
            self.companion_task = {}
        school = self.objective.get("school")
        self.school_config = dict(school) if isinstance(school, Mapping) else {}
        school_start = self.school_config.get("start", (430.0, 320.0))
        if isinstance(school_start, Mapping):
            self.school_x = float(school_start.get("x", 430.0))
            self.school_y = float(school_start.get("y", 320.0))
        else:
            if not isinstance(school_start, (tuple, list)) or len(school_start) != 2:
                school_start = (430.0, 320.0)
            self.school_x, self.school_y = float(school_start[0]), float(school_start[1])
        self.school_follow_remaining = 0.0
        self.school_owner = None
        self.school_lure_satisfied = False
        self.school_elapsed_ms = 0.0
        self.school_plate_seconds = 0.0
        entity_current = self.school_config.get("entity_current", {})
        self.school_members = tuple(
            dict(item) for item in entity_current.get("members", ())
            if isinstance(item, Mapping)
        ) if isinstance(entity_current, Mapping) else ()
        self.ecosystem_fields = tuple(ecosystem_fields)
        self.current_zones = tuple(dict(item) for item in current_zones)
        self.kelp_fields = tuple(dict(item) for item in kelp_fields)
        self.kelp_growth = {
            str(item["id"]): float(item.get("initial_growth", 0.0))
            for item in self.kelp_fields
        }
        self.kelp_contacts: set[str] = set()
        self.predator_prey_runtime = PredatorPreyRuntime(predator_prey) if isinstance(predator_prey, Mapping) else None
        self.school_runtimes = {}
        shade_config = self.objective.get("shade") or {}
        if not isinstance(shade_config, Mapping):
            shade_config = {}
        self.shade_interactions = frozenset(
            str(item) for item in shade_config.get("interactions", ())
            if isinstance(item, str)
        )
        self.shade_plates = tuple(
            dict(item) for item in shade_config.get("plates", ())
            if isinstance(item, Mapping)
        )
        self.devices = tuple(CustomPuzzleDevice(
            id=str(device["id"]), label=str(device.get("label", device["id"])),
            x=float(device.get("x", 0.0)), y=float(device.get("y", 0.0)),
            initial_state=device.get("initial_state", False),
            required=bool(device.get("required", True)),
            interaction_radius=float(device.get("interaction_radius", 112)),
            requires=tuple(dict(item) for item in device.get("requires", [])),
            hidden=bool(device.get("hidden", False)),
            shootable=bool(device.get("shootable", False)),
            transitions=tuple(dict(item) for item in device.get("transitions", [])),
            interaction_enabled=bool(device.get("interaction_enabled", True)),
            reveal_requires=tuple(dict(item) for item in device.get("reveal_requires", [])),
            sonar_reveal=bool(device.get("sonar_reveal", True)),
            state_cycle=max(0, int(device.get("state_cycle", 0))),
        ) for device in devices)
        self.states: dict[str, Any] = {device.id: device.initial_state for device in self.devices}
        self.companion_plates = tuple(
            dict(item) for item in self.companion_config.get("plates", ())
            if isinstance(item, Mapping)
        )
        self.diver_plates = tuple(
            dict(item) for item in self.objective.get("diver_plates", ())
            if isinstance(item, Mapping)
        )
        self.diver_plate_dwell_elapsed = {
            str(item.get("id", item.get("device_id", f"diver-plate-{index + 1}"))): 0.0
            for index, item in enumerate(self.diver_plates)
        }
        duet = self.objective.get("duet")
        self.duet_config = dict(duet) if isinstance(duet, Mapping) else {}
        self.duet_ready = False
        self._active_player_count: int | None = None
        self.device_transition_timers: dict[tuple[str, int], float] = {}
        self.initial_states: dict[str, Any] = dict(self.states)
        if self.kind == "complete_devices":
            self.completed = self._required_devices_complete()
        self.movable_object_ids = frozenset(str(item) for item in movable_object_ids)
        self.movable_object_stops: dict[str, int] = {}
        self.revealed: set[str] = set()
        self.sonar_range = max(1.0, float(sonar_range))
        self.echo_surfaces = tuple(CustomEchoSurface(
            id=str(item["id"]), x=float(item["x"]), y=float(item["y"]),
            width=float(item["w"]), height=float(item["h"]), material=str(item["material"]),
        ) for item in echo_surfaces)
        self.revealed_surfaces: set[str] = set()
        self.last_echoes: tuple[tuple[str, str, float], ...] = ()
        acoustic_memory = self.objective.get("acoustic_memory")
        self.acoustic_memory_config = (
            dict(acoustic_memory) if isinstance(acoustic_memory, Mapping) else {}
        )
        self.acoustic_recordings: list[dict[str, Any]] = []
        self.acoustic_playback: list[dict[str, Any]] = []
        self.acoustic_playback_elapsed = 0.0
        self.acoustic_playback_index = 0
        self.acoustic_wave_remaining = 0.0
        self.acoustic_cache_reveal_remaining = 0.0
        self.acoustic_last_replayed: dict[str, Any] | None = None
        self._nearest_device: CustomPuzzleDevice | None = None
        self.definition: dict[str, Any] = {"title": "Custom level objective"}
        self.light_network = dict(light_network) if isinstance(light_network, Mapping) else None
        # A receiver is a runtime state even when a minimal custom document does
        # not also declare it as an interactive puzzle device.
        if self.light_network is not None:
            for receiver in self.light_network.get("receivers", ()):
                if isinstance(receiver, Mapping) and isinstance(receiver.get("id"), str):
                    self.states.setdefault(receiver["id"], bool(receiver.get("active", False)))
        self.light_obstacles: tuple[Any, ...] = ()
        self.beam_segments: tuple[Any, ...] = ()
        self.thermal_warning = False
        self.player_is_riding_floe = False
        self.gate_blocked = False
        self.floe_transform = None
        self._refresh_campaign_mechanics()

    def reset_runtime(self) -> None:
        """Restore custom puzzle state after a co-op restart.

        This resets shared puzzle mechanics, not the Game's diver positions or
        world simulation. Occupancy plates return to their authored inactive
        state and are recomputed from live actors on the next game step.
        """
        self.states = dict(self.initial_states)
        self.campaign_state_machines.reset(self.states)
        self.campaign_sequence_index = 0
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.frost_zone_exposure_by_player = [{}, {}]
        self.frost_zone_recovery_by_player = [{}, {}]
        self.frost_zone_damage_cooldown_by_player = [{}, {}]
        self.boss_station_safe_seconds_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        # Level 17's phase, pressure pulse and thermal exposure are runtime
        # state too; a co-op restart must not resume a hazard mid-cycle.
        self.smoker_phase_elapsed = 0.0
        self.smoker_phase_active = True
        self.smoker_pressure_warning = 0.0
        self.smoker_pressure_cooldown = 0.0
        self.smoker_pressure_pulse = 0.0
        self.smoker_thermal_exposure.clear()
        self.smoker_thermal_warned.clear()
        self.smoker_thermal_warning = ""
        self.thermal_warning = ""
        self.diver_plate_dwell_elapsed = {key: 0.0 for key in self.diver_plate_dwell_elapsed}
        if self.campaign_runtime.get("kind") == "world_tree_roots":
            self.campaign_positions = {
                "west": float(self.campaign_runtime["west_weight_start"][0]),
                "east": float(self.campaign_runtime["east_weight_start"][0]),
            }
        elif self.campaign_runtime.get("kind") == "ragnarok_sanctum":
            self.campaign_positions = {"anchor": float(self.campaign_runtime["anchor_start"][0])}
        for plate in (*self.diver_plates, *self.shade_plates):
            device_id = str(plate.get("device_id", ""))
            if device_id in self.states:
                self.states[device_id] = plate.get("inactive_state", False)
        self.device_transition_timers.clear()
        self.progress_count = 0
        self.enemy_remaining = self.initial_enemy_count
        self.sequence_index = 0
        self.sequence_remaining = 0.0
        self.sequence_failed = False
        self.boss_vulnerability_remaining = 0.0
        self.boss_station_cooldown_remaining = 0.0
        self.boss_station_ready = False
        self.boss_station_started = False
        self.completed = self.kind == "reach_exit" or (
            self.kind == "defeat_all_enemies" and self.enemy_remaining == 0
        )
        if self.kind == "complete_devices":
            self.completed = self._required_devices_complete()
        self.companion_x = float(self.companion_config.get("start", {}).get("x", 320.0))
        self.companion_y = float(self.companion_config.get("start", {}).get("y", 245.0))
        self.companion_mode = "follow"
        self.companion_wait_position = (self.companion_x, self.companion_y)
        self.companion_owner = None
        self.call_cooldowns.clear()
        self.call_waves.clear()
        school_start = self.school_config.get("start", (430.0, 320.0))
        if isinstance(school_start, Mapping):
            self.school_x = float(school_start.get("x", 430.0))
            self.school_y = float(school_start.get("y", 320.0))
        else:
            self.school_x, self.school_y = float(school_start[0]), float(school_start[1])
        self.school_follow_remaining = 0.0
        self.school_owner = None
        self.school_lure_satisfied = False
        self.school_elapsed_ms = 0.0
        self.school_plate_seconds = 0.0
        if self.predator_prey_runtime is not None:
            self.predator_prey_runtime.reset()
        self.school_runtimes = {}
        self.movable_object_stops.clear()
        self.revealed.clear()
        self.revealed_surfaces.clear()
        self.acoustic_recordings.clear()
        self.acoustic_playback.clear()
        self.acoustic_playback_elapsed = 0.0
        self.acoustic_playback_index = 0
        self.acoustic_wave_remaining = 0.0
        self.acoustic_cache_reveal_remaining = 0.0
        self.acoustic_last_replayed = None
        self.duet_ready = False
        self._active_player_count = None
        self.last_echoes = ()
        self.light_obstacles = ()
        self.beam_segments = ()
        self._nearest_device = None
        self.last_hint = ""
        self.last_interaction_id = None
        self._refresh_campaign_mechanics()

    @property
    def progress(self) -> tuple[int, int]:
        if self.kind == "collect_all_badges":
            return min(self.progress_count, self.badge_total), self.badge_total
        if self.kind == "collect_n":
            return min(self.progress_count, self.target), self.target
        if self.kind == "defeat_all_enemies":
            return max(0, self.initial_enemy_count - self.enemy_remaining), self.initial_enemy_count
        if self.kind == "complete_sequence":
            return self.sequence_index, len(self.sequence_steps)
        if self.kind == "complete_devices":
            total = len(self.required_states)
            solved = sum(
                _same_typed_state(self.states.get(device_id), expected)
                for device_id, expected in self.required_states
            )
            return solved, total
        if self.kind == "sequence_devices":
            return self.sequence_index, len(self.sequence_steps)
        return (1, 1) if self.completed else (0, 1)

    @property
    def completed(self) -> bool:
        if getattr(self, "kind", None) == "complete_devices":
            return self._required_devices_complete()
        return self._completed

    @completed.setter
    def completed(self, value: bool) -> None:
        self._completed = bool(value)

    def _required_devices_complete(self) -> bool:
        return bool(self.required_states) and all(
            _same_typed_state(self.states.get(device_id), expected)
            for device_id, expected in self.required_states
        )

    def _refresh_completion(self) -> None:
        if self.kind == "complete_devices":
            self.completed = self._required_devices_complete()
        elif self.kind in {"sequence_devices", "complete_sequence"}:
            self.completed = bool(self.sequence_steps) and self.sequence_index >= len(self.sequence_steps)

    def _schedule_device_transitions(self, device_id: str, state: Any) -> None:
        device = next((item for item in self.devices if item.id == device_id), None)
        if device is None:
            return
        for key in tuple(self.device_transition_timers):
            if key[0] == device_id:
                self.device_transition_timers.pop(key, None)
        for index, transition in enumerate(device.transitions):
            if _same_typed_state(transition.get("from_state"), state):
                self.device_transition_timers[(device_id, index)] = float(transition["after_seconds"])

    def update(self, delta_time: float = 0.0, *args: Any, **kwargs: Any) -> None:
        """Advance sequence deadlines and authored per-device state timers."""
        dt = max(0.0, float(delta_time))
        elapsed_ms = dt * 1000.0
        self.call_cooldowns = {
            actor: remaining - elapsed_ms
            for actor, remaining in self.call_cooldowns.items()
            if remaining > elapsed_ms
        }
        self.call_waves = [
            (x, y, call, owner, remaining - elapsed_ms)
            for x, y, call, owner, remaining in self.call_waves
            if remaining > elapsed_ms
        ]
        if self.kind in {"sequence_devices", "complete_sequence"} and not self.completed and self.sequence_timeout > 0:
            if self.sequence_remaining > 0:
                self.sequence_remaining = max(0.0, self.sequence_remaining - dt)
                if self.sequence_remaining <= 1e-9:
                    self.sequence_index = 0
                    self._reset_sequence_devices()
                    self.sequence_failed = True
                    self.last_hint = "Puzzle sequence timed out. Start the sequence again."

        due: list[tuple[str, int]] = []
        for key, remaining in tuple(self.device_transition_timers.items()):
            remaining = max(0.0, remaining - dt)
            if remaining <= 1e-9:
                due.append(key)
            else:
                self.device_transition_timers[key] = remaining
        for device_id, transition_index in due:
            self.device_transition_timers.pop((device_id, transition_index), None)
            device = next((item for item in self.devices if item.id == device_id), None)
            if device is None or transition_index >= len(device.transitions):
                continue
            transition = device.transitions[transition_index]
            if not _same_typed_state(self.states.get(device_id), transition.get("from_state")):
                continue
            next_state = transition.get("to_state")
            self.states[device_id] = next_state
            self.last_hint = f"{device.label} changed state automatically"
            self._schedule_device_transitions(device_id, next_state)
            self._record_sequence_state(device_id, next_state)
            self._refresh_completion()
        self._update_acoustic_memory(dt)

    def _reset_sequence_devices(self) -> None:
        for device_id, _ in self.sequence_steps:
            if device_id in self.initial_states:
                self.states[device_id] = self.initial_states[device_id]
            for key in tuple(self.device_transition_timers):
                if key[0] == device_id:
                    self.device_transition_timers.pop(key, None)

    def _record_sequence_state(self, device_id: str, next_state: Any) -> None:
        if self.kind not in {"sequence_devices", "complete_sequence"} or self.completed or not self.sequence_steps:
            return
        expected_id, expected_state = self.sequence_steps[self.sequence_index]
        if device_id == expected_id and _same_typed_state(next_state, expected_state):
            self.sequence_index += 1
            self.sequence_failed = False
            if self.sequence_index == 1 and self.sequence_timeout > 0:
                self.sequence_remaining = self.sequence_timeout
            if self.sequence_index >= len(self.sequence_steps):
                self.sequence_remaining = 0.0
                self.completed = True
            self.last_hint = f"Sequence step {self.sequence_index}/{len(self.sequence_steps)} complete"
        else:
            first_id, first_state = self.sequence_steps[0]
            self.sequence_index = 1 if device_id == first_id and _same_typed_state(next_state, first_state) else 0
            self.sequence_remaining = self.sequence_timeout if self.sequence_index and self.sequence_timeout > 0 else 0.0
            self._reset_sequence_devices()
            if self.sequence_index == 1:
                self.states[first_id] = first_state
                self._schedule_device_transitions(first_id, first_state)
            self.sequence_failed = True
            self.last_hint = "Wrong sequence step. Sequence reset and restarted."

    def set_movable_object_stops(
        self, stops: Mapping[str, int],
        *, positions: Mapping[str, Mapping[str, float]] | None = None,
    ) -> None:
        """Publish physical root positions and nearest stops for puzzle dependencies."""
        self.movable_object_stops = {
            str(object_id): int(stop_index)
            for object_id, stop_index in stops.items()
            if str(object_id) in self.movable_object_ids
        }
        if positions is not None:
            for position_key, root in self.campaign_root_objects.items():
                object_id = str(root["id"])
                position = positions.get(object_id)
                if not isinstance(position, Mapping):
                    continue
                x, y = float(position["x"]), float(position["y"])
                self.campaign_object_positions[object_id] = [x, y]
                self.campaign_positions[position_key] = x
        self._refresh_campaign_mechanics()
        self._refresh_completion()

    def update_light_network(self, obstacles: tuple[dict[str, Any], ...] | list[dict[str, Any]] = ()) -> None:
        """Trace the authored light graph and publish its receiver states.

        Obstacle rectangles are supplied by Game so movable blockers are sampled
        at their current world positions on every simulation step.
        """
        if self.light_network is None:
            self.beam_segments = ()
            self.light_obstacles = ()
            return
        self.light_obstacles = tuple(dict(item) for item in obstacles)
        result = trace_light_network(self.light_network, self.states, self.light_obstacles)
        self.beam_segments = tuple(result["segments"])
        active_receivers = {
            str(receiver["id"]): bool(receiver.get("active", False))
            for receiver in result["receivers"]
        }
        changed = False
        for receiver_id, active in active_receivers.items():
            if receiver_id in self.states and self.states[receiver_id] is not active:
                self.states[receiver_id] = active
                changed = True
        if changed:
            self._refresh_completion()

    def _dependency_state(self, dependency_id: str) -> Any:
        if dependency_id.startswith("object:"):
            return self.movable_object_stops.get(dependency_id.removeprefix("object:"), -1)
        return self.states.get(dependency_id)

    def collect(self, collectible: Any) -> None:
        if self.completed:
            return
        if self.kind == "collect_all_badges" and collectible.kind == "badge":
            self.progress_count += 1
            self.completed = self.progress_count >= self.badge_total
        elif self.kind == "collect_n" and collectible.kind in (
            ("badge", "powerup") if self.target_kind == "either" else (self.target_kind,)
        ):
            self.progress_count += 1
            self.completed = self.progress_count >= self.target

    def enemy_defeated(self) -> None:
        self.enemy_remaining = max(0, self.enemy_remaining - 1)
        if self.kind == "defeat_all_enemies" and self.enemy_remaining == 0:
            self.completed = True

    def set_enemies_remaining(self, count: int) -> None:
        self.enemy_remaining = max(0, int(count))
        if self.kind == "defeat_all_enemies" and self.enemy_remaining == 0:
            self.completed = True

    def boss_defeated(self) -> None:
        if self.kind == "defeat_boss":
            self.completed = True

    def _open_boss_station(self) -> bool:
        if not self.boss_station or self.boss_station_cooldown_remaining > 0.0:
            return False
        if self.boss_station.get("requires_complete") and not self.completed:
            return False
        if self.boss_station.get("requires_boss_recovery") and not self.boss_station_ready:
            self.last_hint = "Wait for the guardian's recovery before activating its station."
            return False
        self.boss_vulnerability_remaining = float(self.boss_station.get("window_seconds", 3.0))
        self.boss_station_cooldown_remaining = (
            self.boss_vulnerability_remaining
            + float(self.boss_station.get("cooldown_seconds", 2.0))
        )
        self.last_hint = "Boss exposed! Strike during the recovery window."
        return True

    def _arm_boss_station(self, device_id: str, state: Any) -> None:
        if (
            self.boss_station
            and self.boss_station.get("trigger", "device") == "device"
            and device_id == self.boss_station.get("device_id")
            and _same_typed_state(state, self.boss_station.get("active_state", True))
        ):
            self._open_boss_station()

    def sonar(self, actor: Any, *args: Any, **kwargs: Any) -> tuple[str, ...]:
        origin_x, origin_y = float(actor.center_x), float(actor.center_y)
        newly_revealed = []
        acoustic_reveal_id = str(self.acoustic_memory_config.get("reveal_device_id", ""))
        for device in self.devices:
            if (
                not device.hidden or not device.sonar_reveal or device.id in self.revealed
                or (
                    device.reveal_requires
                    and not all(
                        _same_typed_state(self._dependency_state(str(requirement["id"])), requirement.get("state", True))
                        for requirement in device.reveal_requires
                    )
                )
                or (acoustic_reveal_id and device.id == acoustic_reveal_id
                    and self.acoustic_cache_reveal_remaining <= 0.0
                    and not self.states.get(acoustic_reveal_id, False))
            ):
                continue
            if math.hypot(origin_x - device.x, origin_y - device.y) <= self.sonar_range:
                self.revealed.add(device.id)
                newly_revealed.append(device.id)
        echoes = []
        for surface in self.echo_surfaces:
            centre_x = surface.x + surface.width / 2
            centre_y = surface.y + surface.height / 2
            distance = math.hypot(origin_x - centre_x, origin_y - centre_y)
            if distance <= self.sonar_range:
                self.revealed_surfaces.add(surface.id)
                echoes.append((surface.id, surface.material, distance))
        self.last_echoes = tuple(echoes)
        player_index = kwargs.get("player_index", args[0] if args else 0)
        acoustic_recorded = self._record_acoustic_memory_pulse(
            (origin_x, origin_y), player_index,
        )
        station_opened = False
        station = self.boss_station
        if station and station.get("trigger", "device") == "sonar":
            complete_gate = bool(station.get("requires_complete", False))
            complete = bool(self.completed)
            sx, sy = station.get("x"), station.get("y")
            in_station_range = True
            if sx is not None or sy is not None or "radius" in station:
                radius = float(station.get("radius", 0.0))
                in_station_range = (
                    sx is not None and sy is not None
                    and math.hypot(origin_x - float(sx), origin_y - float(sy)) <= radius
                )
            min_safe = max(0.0, float(station.get("min_safe_seconds", 0.0)))
            safe_recovered = True
            if min_safe > 0.0:
                safe_elapsed = self.boss_station_safe_seconds_by_player[
                    max(0, min(1, int(player_index)))
                ]
                safe_recovered = safe_elapsed >= min_safe
            if (not complete_gate or complete) and in_station_range and safe_recovered:
                station_opened = self._open_boss_station()
            elif complete_gate and complete and in_station_range and not safe_recovered:
                self.last_hint = "Recover outside the frost field before exposing the guardian's heart."
        if station_opened:
            if min_safe > 0.0:
                safe_index = max(0, min(1, int(player_index)))
                self.boss_station_safe_seconds_by_player[safe_index] = 0.0
            self.last_hint = str(station.get(
                "hint", "BOSS WEAKNESS WINDOW OPEN — STRIKE NOW!"
            ))
        elif acoustic_recorded:
            self.last_hint = (
                f"Echo recorded ({len(self.acoustic_recordings)}/"
                f"{int(self.acoustic_memory_config.get('max_pulses', 4))}). "
                "Return to the console to replay."
            )
        elif echoes:
            self.last_hint = "Sonar returns: " + ", ".join(
                f"{material} ({round(distance)}px)" for _, material, distance in echoes
            ) + "."
        elif newly_revealed:
            self.last_hint = "Sonar reveals " + ", ".join(newly_revealed) + "."
        else:
            self.last_hint = "Sonar sweep complete. No echo surfaces in range."
        return tuple(newly_revealed)
    def _record_acoustic_memory_pulse(
        self, origin: tuple[float, float], player_index: int = 0,
    ) -> bool:
        """Capture bounded, attenuated sonar returns inside the configured memory chamber."""
        config = self.acoustic_memory_config
        if not config or self.acoustic_playback or self.acoustic_wave_remaining > 0.0:
            return False
        if type(player_index) is not int or player_index not in (0, 1):
            raise ValueError("player_index must identify Player 1 or Player 2.")
        bounds = config.get("bounds", {})
        if not isinstance(bounds, Mapping):
            return False
        left, top = float(bounds.get("x", 0.0)), float(bounds.get("y", 0.0))
        width, height = float(bounds.get("w", 0.0)), float(bounds.get("h", 0.0))
        if not (left <= origin[0] <= left + width and top <= origin[1] <= top + height):
            return False
        profiles = {
            "stone": ("sharp", 0.9, 0.08, 1.05),
            "hollow": ("ring", 1.0, 0.04, 1.8),
            "absorbing": ("damped", 0.52, 0.92, 0.85),
            "crystal": ("faceted", 0.96, 0.12, 1.55),
            "soft": ("muffled", 0.48, 0.38, 0.9),
        }
        echoes: list[dict[str, Any]] = []
        surfaces = sorted(
            self.echo_surfaces,
            key=lambda surface: math.hypot(
                surface.x + surface.width / 2 - origin[0],
                surface.y + surface.height / 2 - origin[1],
            ),
        )
        max_echoes = max(1, int(config.get("max_echoes_per_pulse", 12)))
        for surface in surfaces:
            target = (
                surface.x + surface.width / 2,
                surface.y + surface.height / 2,
            )
            if not (
                left <= target[0] <= left + width
                and top <= target[1] <= top + height
            ):
                continue
            distance = math.hypot(origin[0] - target[0], origin[1] - target[1])
            if distance > self.sonar_range:
                continue
            absorber = next(
                (item for item in surfaces if item.id == "sound-absorbing-wall"),
                None,
            )
            if (
                absorber is not None
                and surface.id != absorber.id
                and _segment_hits_rect(
                    origin, target,
                    (absorber.x, absorber.y, absorber.width, absorber.height),
                )
            ):
                continue
            signature, reflectivity, attenuation, duration = profiles.get(
                surface.material, ("sharp", 0.8, 0.1, 1.0)
            )
            transmission = 1.0
            for other in surfaces:
                if other.id == surface.id:
                    continue
                if _segment_hits_rect(
                    origin, target,
                    (other.x, other.y, other.width, other.height),
                ):
                    other_attenuation = profiles.get(
                        other.material, ("sharp", 0.8, 0.1, 1.0)
                    )[2]
                    transmission *= 1.0 - other_attenuation
            intensity = reflectivity * transmission
            if intensity < 0.08:
                continue
            echoes.append({
                "surface_id": surface.id,
                "material": surface.material,
                "signature": signature,
                "intensity": intensity,
                "origin": origin,
                "target": target,
                "remaining": duration * max(0.35, intensity),
            })
            if len(echoes) >= max_echoes:
                break
        self.acoustic_recordings.append({
            "origin": origin,
            "player_index": player_index,
            "range": self.sonar_range,
            "echoes": echoes,
        })
        maximum = max(1, int(config.get("max_pulses", 4)))
        self.acoustic_recordings = self.acoustic_recordings[-maximum:]
        return True

    def _evaluate_acoustic_memory_solution(self) -> bool:
        config = self.acoustic_memory_config
        if not config:
            return False
        reveal_id = str(config.get("reveal_device_id", ""))
        if self.states.get(reveal_id, False):
            return False
        minimum = max(1, int(config.get("min_pulses", 2)))
        if len(self.acoustic_recordings) < minimum:
            return False
        required = {
            str(item) for item in config.get("required_surface_ids", ())
        }
        captured = {
            str(echo.get("surface_id"))
            for pulse in self.acoustic_recordings
            for echo in pulse.get("echoes", ())
        }
        if not required.issubset(captured):
            return False
        origins = [pulse.get("origin", (0.0, 0.0)) for pulse in self.acoustic_recordings]
        separation = float(config.get("min_origin_separation", 220.0))
        distinct = any(
            math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1])) >= separation
            for index, a in enumerate(origins) for b in origins[index + 1:]
        )
        if not distinct:
            return False
        self.revealed.add(reveal_id)
        self.acoustic_cache_reveal_remaining = float(
            config.get("reveal_duration_seconds", 9.0)
        )
        return True

    def _update_acoustic_memory(self, delta_time: float) -> None:
        config = self.acoustic_memory_config
        if not config:
            return
        dt = max(0.0, float(delta_time))
        reveal_id = str(config.get("reveal_device_id", ""))
        self.acoustic_cache_reveal_remaining = max(
            0.0, self.acoustic_cache_reveal_remaining - dt
        )
        if (
            self.acoustic_cache_reveal_remaining <= 0.0
            and not self.states.get(reveal_id, False)
        ):
            self.revealed.discard(reveal_id)
        previous_wave = self.acoustic_wave_remaining
        self.acoustic_wave_remaining = max(0.0, previous_wave - dt)
        if self.acoustic_playback:
            if self.acoustic_playback_index:
                self.acoustic_playback_elapsed += dt
                interval = float(config.get("replay_interval_seconds", 0.65))
                if self.acoustic_playback_elapsed < interval:
                    return
            self.acoustic_playback_elapsed = 0.0
            pulse = self.acoustic_playback.pop(0)
            self.acoustic_playback_index += 1
            self.acoustic_last_replayed = pulse
            self.acoustic_wave_remaining = 1.25
            return
        if (
            self.acoustic_playback_index > 0
            and previous_wave > 0.0
            and self.acoustic_wave_remaining <= 1e-9
        ):
            if self._evaluate_acoustic_memory_solution():
                self.last_hint = (
                    "The stone and hollow echoes align. A memory cache has appeared."
                )
            else:
                self.last_hint = (
                    "The recorded echoes fade. Try two separated positions and capture both return types."
                )
            self.acoustic_playback_index = 0

    def update_boss_station(self, dt: float = 0.0, boss: Any = None) -> None:
        active_boss = boss is not None and not getattr(boss, "defeated", False)
        self.boss_station_started = active_boss
        elapsed = max(0.0, float(dt))
        vulnerability = self.boss_vulnerability_remaining - elapsed
        cooldown = self.boss_station_cooldown_remaining - elapsed
        self.boss_vulnerability_remaining = 0.0 if vulnerability <= 1e-9 else vulnerability
        self.boss_station_cooldown_remaining = 0.0 if cooldown <= 1e-9 else cooldown
        if self.boss_station.get("requires_boss_recovery"):
            minimum = max(0.0, float(self.boss_station.get("min_boss_recovery_seconds", 0.5)))
            safe_recovery = bool(
                active_boss
                and getattr(boss, "dash_state", None) is None
                and float(getattr(boss, "attack_timer", 0.0)) >= minimum
            )
            if not safe_recovery:
                # The campaign encounter cancels an open core window as soon as
                # the Sovereign leaves its safe recovery phase.
                self.boss_vulnerability_remaining = 0.0
            self.boss_station_ready = bool(
                safe_recovery and self.boss_station_cooldown_remaining <= 0.0
            )
        else:
            self.boss_station_ready = False

    def is_boss_vulnerable(self, *args: Any, **kwargs: Any) -> bool:
        return not self.boss_station or self.boss_vulnerability_remaining > 0.0
    def emit_call(self, player: Any, call: str, actor_index: int = 0) -> bool:
        """Emit a source-compatible call and apply authored school/companion responses."""
        if call not in ("whistle", "pulse", "contact") or type(actor_index) is not int or actor_index not in (0, 1):
            return False
        if self.call_cooldowns.get(actor_index, 0.0) > 0.0:
            return False
        self.call_cooldowns[actor_index] = 560.0
        self.call_waves.append((
            float(player.center_x), float(player.center_y), call, actor_index, 720.0,
        ))
        if call == "whistle" and self.school_config:
            radius = float(self.school_config.get("call_radius", 900.0))
            if math.hypot(self.school_x - player.center_x, self.school_y - player.center_y) <= radius:
                self.school_follow_remaining = float(self.school_config.get("follow_seconds", 8.0))
                self.school_owner = player
                self.last_hint = "The glowfish school answers your whistle. Lead them through the garden!"
        elif call == "contact" and self.companion_enabled:
            radius = max(0.0, float(self.companion_config.get("contact_radius", 900.0)))
            if math.hypot(self.companion_x - player.center_x, self.companion_y - player.center_y) <= radius:
                self.companion_owner = player
                self.companion_mode = "follow"
                self.last_hint = "Your companion answers the contact call and follows you."
        return True

    def record_contact_response(self, player: Any, actor_index: int) -> None:
        """Show the source-style contact response wave at the listening diver."""
        self.call_waves.append((
            float(player.center_x), float(player.center_y),
            "contact-response", actor_index, 620.0,
        ))

    def _update_campaign_frost_environment(self, actors: tuple[Any, ...], dt: float) -> bool | tuple[Any, ...] | None:
        """Advance independently timed frost zones and each diver's exposure state."""
        profile = self.frost_profile
        if not profile:
            return None
        bounds = profile.get("bounds", ())
        if not isinstance(bounds, (tuple, list)) or len(bounds) != 4:
            return False
        frost_zones = self.frost_zones or ({
            "id": "vault-frost-zone",
            "x": float(bounds[0]), "y": float(bounds[1]),
            "w": float(bounds[2]), "h": float(bounds[3]),
            **{key: profile.get(key) for key in (
                "max_exposure_seconds", "recovery_seconds", "damage_interval_seconds",
                "temperature", "control_activate_at", "control_release_at",
            )},
        },)
        if self.states.get("vault-frost-relay"):
            temperatures = [float(zone.get("temperature", profile.get("temperature", -42.0)))
                            for zone in frost_zones]
            activate_at = min(float(zone.get("control_activate_at", profile.get("control_activate_at", -30.0)))
                              for zone in frost_zones)
            release_at = max(float(zone.get("control_release_at", profile.get("control_release_at", -20.0)))
                             for zone in frost_zones)
            if not self.frost_control_active and min(temperatures) <= activate_at:
                self.frost_control_active = True
            elif self.frost_control_active and max(temperatures) >= release_at:
                self.frost_control_active = False

        damaged: list[Any] = []
        beacon_active = self.states.get("vault-beacon") is True
        for player_index in range(2):
            actor = actors[player_index] if player_index < len(actors) else None
            if actor is None:
                continue
            exposure_by_zone = self.frost_zone_exposure_by_player[player_index]
            recovery_by_zone = self.frost_zone_recovery_by_player[player_index]
            cooldown_by_zone = self.frost_zone_damage_cooldown_by_player[player_index]
            for zone_index, zone in enumerate(frost_zones):
                zone_id = str(zone.get("id") or f"frost-zone-{zone_index + 1}")
                maximum = max(0.01, float(zone.get(
                    "max_exposure_seconds", profile.get("max_exposure_seconds", 9.0)
                )))
                recovery_seconds = max(0.001, float(zone.get(
                    "recovery_seconds", profile.get("recovery_seconds", 5.0)
                )))
                damage_interval = max(0.0, float(zone.get(
                    "damage_interval_seconds", profile.get("damage_interval_seconds", 2.5)
                )))
                x, y = float(zone.get("x", 0.0)), float(zone.get("y", 0.0))
                width, height = float(zone.get("w", 0.0)), float(zone.get("h", 0.0))
                inside = (
                    beacon_active
                    and actor.x < x + width and actor.x + actor.width > x
                    and actor.y < y + height and actor.y + actor.height > y
                )
                # Do not materialize zero-valued state for zones this diver has
                # never entered. This keeps per-zone save data sparse and lets
                # callers distinguish untouched zones from recovered exposure.
                if (
                    not inside
                    and zone_id not in exposure_by_zone
                    and zone_id not in recovery_by_zone
                    and zone_id not in cooldown_by_zone
                ):
                    continue
                exposure = exposure_by_zone.get(zone_id, 0.0)
                recovery_remaining = recovery_by_zone.get(zone_id, 0.0)
                cooldown = max(0.0, cooldown_by_zone.get(zone_id, 0.0) - dt)
                if inside:
                    exposure = min(maximum, round(exposure + dt, 10))
                    recovery_remaining = recovery_seconds
                    if exposure >= maximum and cooldown <= 1e-9 and actor not in damaged:
                        damaged.append(actor)
                        cooldown = damage_interval
                    self.boss_station_safe_seconds_by_player[player_index] = 0.0
                else:
                    recovery_remaining = max(0.0, recovery_remaining - dt)
                    if recovery_remaining <= 1e-9:
                        recovery_remaining = 0.0
                    # The source frost system recovers exposure concurrently
                    # with its recovery timer. Waiting for the timer to expire
                    # before reducing exposure doubles the recovery duration
                    # and delays boss-station safety by a full extra interval.
                    exposure = max(0.0, round(
                        exposure - (maximum / recovery_seconds) * dt, 10
                    ))
                exposure_by_zone[zone_id] = 0.0 if exposure <= 1e-9 else exposure
                recovery_by_zone[zone_id] = recovery_remaining
                cooldown_by_zone[zone_id] = cooldown

            # Legacy status fields report the most severe active zone while
            # independent per-zone values remain authoritative for simulation.
            self.frost_exposure_by_player[player_index] = max(exposure_by_zone.values(), default=0.0)
            self.frost_recovery_by_player[player_index] = max(recovery_by_zone.values(), default=0.0)
            self.frost_damage_cooldown_by_player[player_index] = max(cooldown_by_zone.values(), default=0.0)
            recovering = (
                self.frost_exposure_by_player[player_index] > 0.0
                or self.frost_recovery_by_player[player_index] > 0.0
            )
            if recovering:
                self.boss_station_safe_seconds_by_player[player_index] = 0.0
            else:
                self.boss_station_safe_seconds_by_player[player_index] += dt

        self.frost_exposure_seconds = self.frost_exposure_by_player[0]
        self.frost_recovery_remaining = self.frost_recovery_by_player[0]
        self.frost_damage_cooldown = self.frost_damage_cooldown_by_player[0]
        self.frost_damage_due = bool(actors and actors[0] in damaged)
        self.boss_station_safe_seconds = self.boss_station_safe_seconds_by_player[0]
        if len(actors) <= 1:
            return self.frost_damage_due
        return tuple(damaged)

    def update_environment(self, players=(), delta_time: float = 0.0) -> bool | tuple[Any, ...] | None:
        """Advance growing kelp fields and campaign-specific environmental effects."""
        actors = players if isinstance(players, (tuple, list)) else (players,)
        actors = tuple(actor for actor in actors if actor is not None)
        dt = max(0.0, min(float(delta_time), 0.1))
        self._update_campaign_environment(actors, dt)
        self._update_smoker_environment(actors, dt)
        campaign_damage = self._update_campaign_frost_environment(actors, dt)
        station_bounds = self.boss_station.get("safe_recovery_bounds")
        if not self.frost_profile and isinstance(station_bounds, (tuple, list)) and len(station_bounds) == 4:
            bx, by, bw, bh = (float(value) for value in station_bounds)
            for player_index in range(2):
                actor = actors[player_index] if player_index < len(actors) else None
                if actor is None:
                    continue
                inside = (
                    actor.x < bx + bw and actor.x + actor.width > bx
                    and actor.y < by + bh and actor.y + actor.height > by
                )
                if inside:
                    self.boss_station_safe_seconds_by_player[player_index] = 0.0
                else:
                    self.boss_station_safe_seconds_by_player[player_index] += dt
        if self.kelp_fields:
            for field in self.kelp_fields:
                field_id = str(field["id"])
                target = 1.0 if _same_typed_state(
                    self.states.get(str(field["device_id"])), field.get("active_value", True),
                ) else 0.0
                flow_x = flow_y = 0.0
                centre_x = float(field["x"]) + float(field["w"]) / 2
                centre_y = float(field["y"]) + float(field["h"]) / 2
                for zone in self.current_zones:
                    zone_active = all(
                        _same_typed_state(self.states.get(str(requirement["id"])), requirement.get("state", True))
                        for requirement in zone.get("requires", ())
                    )
                    if not zone_active:
                        continue
                    if (
                        float(zone["x"]) <= centre_x <= float(zone["x"]) + float(zone["w"])
                        and float(zone["y"]) <= centre_y <= float(zone["y"]) + float(zone["h"])
                    ):
                        flow_x += float(zone["flow_x"])
                        flow_y += float(zone["flow_y"])
                boost = min(
                    0.35,
                    math.hypot(flow_x, flow_y) / 320.0 * 0.35 * float(field.get("flow_response", 0.0)),
                )
                rate = float(field.get("growth_rate", 0.0)) * (1.0 + boost)
                growth = self.kelp_growth[field_id]
                if target > growth:
                    growth = min(target, growth + rate * dt)
                else:
                    growth = max(target, growth - rate * dt)
                self.kelp_growth[field_id] = growth

        contacts: set[str] = set()
        for actor in actors:
            flow_x = float(getattr(actor, "current_flow_x", 0.0))
            flow_y = float(getattr(actor, "current_flow_y", 0.0))
            if flow_x or flow_y:
                actor.vx = max(-300.0, min(300.0, actor.vx + flow_x * dt))
                actor.vy = max(-260.0, min(260.0, actor.vy + flow_y * dt))
            for field in self.kelp_fields:
                field_id = str(field["id"])
                growth = self.kelp_growth.get(field_id, 0.0)
                strength = float(field.get("entangle_strength", 0.0))
                if growth <= 0.05 or strength <= 0.0:
                    continue
                x, y = float(field["x"]), float(field["y"])
                width, height = float(field["w"]), float(field["h"])
                grown_height = height * (0.28 + growth * 0.72)
                grown_top = y + height - grown_height
                if (
                    actor.x < x + width and actor.x + actor.width > x
                    and actor.y < y + height and actor.y + actor.height > grown_top
                ):
                    contacts.add(field_id)
                    damping = math.exp(-strength * growth * dt)
                    actor.vx *= damping
                    actor.vy *= damping
        self.kelp_contacts = contacts
        return campaign_damage

    def kelp_gate_blocked(self, field_id: str) -> bool:
        field = next((item for item in self.kelp_fields if str(item["id"]) == str(field_id)), None)
        if field is None or field.get("gate") is None:
            return False
        return self.kelp_growth.get(str(field_id), 0.0) >= float(field.get("gate_threshold", 0.94))

    @property
    def west_weight_position(self) -> tuple[float, float]:
        runtime = self.campaign_runtime
        if runtime.get("kind") == "world_tree_roots":
            return self.campaign_positions["west"], float(runtime["west_weight_start"][1])
        return (0.0, 0.0)

    @property
    def east_weight_position(self) -> tuple[float, float]:
        runtime = self.campaign_runtime
        if runtime.get("kind") == "world_tree_roots":
            return self.campaign_positions["east"], float(runtime["east_weight_start"][1])
        return (0.0, 0.0)

    @property
    def root_anchor_position(self) -> tuple[float, float]:
        runtime = self.campaign_runtime
        if runtime.get("kind") == "ragnarok_sanctum":
            return self.campaign_positions["anchor"], float(runtime["anchor_start"][1])
        return (0.0, 0.0)

    @property
    def school_position(self) -> tuple[float, float]:
        """Expose the same school-position contract as campaign puzzles."""
        return self.school_x, self.school_y

    def update_entities_current(self, delta_time: float, players=(), *, occluders=()) -> None:
        """Advance an authored school route and its bounded entity-group current."""
        if not self.school_config:
            return
        dt = max(0.0, min(float(delta_time), 0.1))
        route = self.school_config.get("route", ())
        bounds = self.school_config.get("bounds", (0.0, 0.0, 4800.0, 840.0))
        if not isinstance(bounds, (tuple, list)) or len(bounds) != 4:
            bounds = (0.0, 0.0, 4800.0, 840.0)
        min_x, min_y, max_x, max_y = (float(value) for value in bounds)
        target = None
        if self.school_follow_remaining > 0.0 and self.school_owner is not None:
            self.school_follow_remaining = max(0.0, self.school_follow_remaining - dt)
            owner = self.school_owner
            target = (
                float(owner.center_x) - float(getattr(owner, "facing", 1)) * 50.0,
                float(owner.center_y),
            )
        lure = self.school_config.get("lure")
        if target is None and isinstance(lure, Mapping):
            lure_id = str(lure.get("device_id", ""))
            if self.states.get(lure_id, False) and not self.school_lure_satisfied:
                lx, ly = float(lure["x"]), float(lure["y"])
                distance = math.hypot(lx - self.school_x, ly - self.school_y)
                if distance <= float(lure.get("radius", 1050.0)):
                    if distance <= float(lure.get("arrival_radius", 42.0)):
                        self.school_lure_satisfied = True
                    else:
                        target = (lx, ly)
        if target is None:
            for waypoint in route:
                if not isinstance(waypoint, Mapping):
                    continue
                device_id = str(waypoint.get("device_id", ""))
                expected = waypoint.get("state", True)
                if not _same_typed_state(self.states.get(device_id), expected):
                    target = (float(waypoint["x"]), float(waypoint["y"]))
                    break
        if target is None and route:
            last = route[-1]
            target = (float(last["x"]), float(last["y"]))
        # Match the campaign school route's authored detour around the
        # submerged garden obstruction. Derive the clearance corridor from
        # the school member's obstacle rectangle instead of cutting through it.
        school_member = next(
            (member for member in self.school_members
             if str(member.get("type", "school")) == "school"),
            {},
        )
        if target is not None and target[0] > self.school_x:
            for obstacle in school_member.get("obstacles", ()):
                if not isinstance(obstacle, (tuple, list)) or len(obstacle) != 4:
                    continue
                left, top, width, height = (float(value) for value in obstacle)
                right = left + width
                clearance = 70.0
                if target[0] > right and self.school_x < left - clearance:
                    target = (left - clearance, top - 30.0)
                    break
                if target[0] > right and left - clearance <= self.school_x < right + clearance:
                    target = (right + clearance, top - 30.0)
                    break

        if target is not None:
            dx, dy = target[0] - self.school_x, target[1] - self.school_y
            distance = math.hypot(dx, dy)
            step = float(self.school_config.get("speed", 145.0)) * dt
            if distance <= step or distance < 1.0:
                self.school_x, self.school_y = target
            elif distance > 0.0:
                self.school_x += dx / distance * step
                self.school_y += dy / distance * step
            self.school_x = max(min_x, min(max_x, self.school_x))
            self.school_y = max(min_y, min(max_y, self.school_y))

        if self.ecosystem_fields:
            from .ecosystem_fields import FieldTarget, evaluate_fields
            tags = frozenset(str(item) for item in self.school_config.get(
                "field_tags", ("attractible", "repellible", "lureable", "flee_light")
            ))
            source_states: dict[str, Any] = {}
            for field in self.ecosystem_fields:
                if getattr(field, "source_id", None):
                    source_states[field.source_id] = self.states.get(field.source_id, False)
                when = getattr(field, "when", None)
                if when:
                    source_states[when[0]] = self.states.get(when[0], False)
            influences = evaluate_fields(
                self.ecosystem_fields,
                (FieldTarget(
                    id="custom-school", x=self.school_x, y=self.school_y,
                    tags=tags, lure_active=self.school_follow_remaining > 0.0,
                ),),
                source_states=source_states,
                occluders=occluders,
                max_total_acceleration=120.0,
            ).get("custom-school", (0.0, 0.0))
            self.school_x = max(min_x, min(max_x, self.school_x + influences[0] * dt))
            self.school_y = max(min_y, min(max_y, self.school_y + influences[1] * dt))

        # Level 2's pressure plate is occupied by the five-member glowfish
        # school, not by a diver. Preserve the campaign's sinusoidal member
        # offsets and 0.5-second dwell before exposing the optional cache.
        plate = self.school_config.get("plate")
        if isinstance(plate, Mapping):
            self.school_elapsed_ms += dt * 1000.0
            offsets = self.school_config.get("member_offsets", (-18.0, -9.0, 0.0, 9.0, 18.0))
            count = max(1, min(12, int(self.school_config.get("member_count", len(offsets) or 5))))
            radius = max(1.0, float(plate.get("radius", 58.0)))
            px, py = float(plate["x"]), float(plate["y"])
            school_members = []
            for index in range(count):
                offset = float(offsets[index % len(offsets)]) if offsets else (index - (count - 1) / 2) * 9.0
                member_x = max(20.0, min(float(self.school_config.get("bounds", (0, 0, 4500, 720))[2]) - 20.0,
                                         self.school_x + offset))
                member_y = max(20.0, min(float(self.school_config.get("bounds", (0, 0, 4500, 720))[3]) - 20.0,
                                         self.school_y + math.sin(self.school_elapsed_ms / 280.0 + offset) * 5.0))
                school_members.append((member_x, member_y))
            occupied = any(math.hypot(member_x - px, member_y - py) <= radius
                           for member_x, member_y in school_members)
            plate_id = str(plate.get("device_id", ""))
            hold_seconds = max(0.0, float(plate.get("hold_seconds", 0.5)))
            if occupied and plate_id in self.states and self.states.get(plate_id) is not True:
                self.school_plate_seconds += dt
                if self.school_plate_seconds + 1e-9 >= hold_seconds:
                    self.states[plate_id] = True
                    self.school_plate_seconds = hold_seconds
                    self.last_hint = "The glowfish school settles on the hidden plate. A garden cache is revealed!"
                    self._reveal_dependency_gated_devices()
                    self._refresh_completion()
            elif not occupied and self.states.get(plate_id) is not True:
                self.school_plate_seconds = 0.0

        entity_current = self.school_config.get("entity_current")
        if not isinstance(entity_current, Mapping):
            return
        gate_id = entity_current.get("device_id")
        if gate_id is not None and not _same_typed_state(self.states.get(str(gate_id)), entity_current.get("device_value", True)):
            return
        x, y = float(entity_current["x"]), float(entity_current["y"])
        w, h = float(entity_current["w"]), float(entity_current["h"])
        exclusions = tuple(tuple(float(value) for value in rect)
                           for rect in entity_current.get("exclusions", ()))
        current_vx, current_vy = float(entity_current["flow_x"]), float(entity_current["flow_y"])
        members = self.school_members or ({"type": "school", "mass": 1.0, "drag": 0.0, "obstacles": []},)
        for member in members:
            kind = str(member.get("type", "school"))
            if kind == "school":
                member_x, member_y = self.school_x, self.school_y
                actor_bounds = (min_x, max_x, min_y, max_y)
            elif kind == "companion" and self.companion_enabled:
                member_x, member_y = self.companion_x, self.companion_y
                actor_bounds = tuple(float(value) for value in self.companion_config.get(
                    "bounds", (240.0, 4580.0, 180.0, 470.0)
                ))
            else:
                continue
            inside = x <= member_x <= x + w and y <= member_y <= y + h
            excluded = any(
                left <= member_x <= left + width and top <= member_y <= top + height
                for left, top, width, height in exclusions
            )
            if not inside or excluded:
                continue
            mass = max(0.1, float(member.get("mass", 1.0)))
            drag = max(0.0, float(member.get("drag", 0.0)))
            damping = 1.0 / (mass * (1.0 + drag))
            vx, vy = current_vx * damping, current_vy * damping
            speed = math.hypot(vx, vy)
            maximum = float(entity_current.get("max_speed", 145.0))
            if speed > maximum:
                vx, vy = vx / speed * maximum, vy / speed * maximum
            proposed = (
                max(actor_bounds[0], min(actor_bounds[1], member_x + vx * min(dt, 0.05))),
                max(actor_bounds[2], min(actor_bounds[3], member_y + vy * min(dt, 0.05))),
            )
            blocked = any(
                _segment_hits_rect(
                    (member_x, member_y), proposed,
                    tuple(float(value) for value in rect),
                )
                for rect in member.get("obstacles", ())
            )
            if blocked:
                continue
            if kind == "school":
                self.school_x, self.school_y = proposed
            else:
                self.companion_x, self.companion_y = proposed

    def update_predator_prey(self, delta_time: float, *, occluders=()) -> tuple[dict[str, Any], ...]:
        """Advance the optional custom-level predator/prey roster."""
        if self.predator_prey_runtime is None:
            return ()
        dt = min(0.25, max(0.0, float(delta_time)))
        outcomes = self.predator_prey_runtime.update(
            dt, self.states, ecosystem_fields=self.ecosystem_fields,
            occluders=occluders,
        )
        if dt <= 0.0:
            return outcomes
        # A scatter capture affects only the explicitly grouped prey school.
        for outcome in outcomes:
            if outcome.get("outcome") != "scatter":
                continue
            prey_id = outcome.get("prey_transition", {}).get("id")
            prey = next((item for item in self.predator_prey_runtime.roster
                         if item["id"] == prey_id), None)
            if prey is None or prey.get("protected") is True:
                continue
            species = self.predator_prey_runtime.species_registry[prey["species_id"]]
            group_id = prey.get("group_id") or species.group_id
            members = [item for item in self.predator_prey_runtime.roster
                       if (item.get("group_id") or self.predator_prey_runtime.species_registry[item["species_id"]].group_id) == group_id
                       ]
            if not group_id or not members or not self.predator_prey_runtime.refuges:
                continue
            refuges = self.predator_prey_runtime.refuges
            safe_points = [
                {"id": f"refuge-{index + 1}", "x": rect[0] + rect[2] / 2,
                 "y": rect[1] + rect[3] / 2}
                for index, rect in enumerate(refuges)
            ]
            while len(safe_points) < len(members):
                point = refuges[len(safe_points) % len(refuges)]
                safe_points.append({
                    "id": f"refuge-{len(safe_points) + 1}",
                    "x": point[0] + point[2] / 2, "y": point[1] + point[3] / 2,
                })
            school = SchoolMemberRuntime(
                school_id=group_id,
                members=[{"id": item["id"], "x": item["x"], "y": item["y"],
                          "vx": item.get("vx", 0.0), "vy": item.get("vy", 0.0)}
                         for item in members],
                safe_points=safe_points,
                bounds=self.predator_prey_runtime.bounds,
                anchor={"x": sum(item["x"] for item in members) / len(members),
                        "y": sum(item["y"] for item in members) / len(members)},
                speed=float(self.school_config.get("scatter_speed", 92.0)),
                scatter_seconds=float(self.school_config.get("scatter_seconds", 1.5)),
                reform_seconds=float(self.school_config.get("reform_seconds", 1.0)),
            )
            predator = min(
                (item for item in self.predator_prey_runtime.roster
                 if self.predator_prey_runtime.species_registry[item["species_id"]].ecosystem_role == "predator"
                 and item.get("active") is True),
                key=lambda item: ((item["x"] - prey["x"]) ** 2 + (item["y"] - prey["y"]) ** 2, item["id"]),
                default=None,
            )
            if predator is not None:
                school.scatter_school({"x": predator["x"], "y": predator["y"]}, obstacles=occluders)
                self.school_runtimes[group_id] = school
        for group_id, school in tuple(getattr(self, "school_runtimes", {}).items()):
            group_actors = [
                item for item in self.predator_prey_runtime.roster
                if (item.get("group_id") or self.predator_prey_runtime.species_registry[item["species_id"]].group_id) == group_id
            ]
            threat_species = {
                link.predator_species for link in self.predator_prey_runtime.relationships
                if link.outcome == "scatter" and any(
                    actor["species_id"] == link.prey_species for actor in group_actors
                )
            }
            threat_present = any(
                predator.get("active") is True
                and predator["species_id"] in threat_species
                and any(
                    actor.get("active") is True
                    and math.hypot(predator["x"] - actor["x"], predator["y"] - actor["y"])
                    <= self.predator_prey_runtime.species_registry[actor["species_id"]].perception_radius
                    for actor in group_actors
                )
                for predator in self.predator_prey_runtime.roster
                if self.predator_prey_runtime.species_registry[predator["species_id"]].ecosystem_role == "predator"
            )
            school.update(dt, obstacles=occluders, threat_present=threat_present)
            members = {item["id"]: item for item in school.members}
            for actor in self.predator_prey_runtime.roster:
                member = members.get(actor["id"])
                if member is not None and actor.get("active") is True:
                    actor.update({key: member[key] for key in ("x", "y", "vx", "vy")})
                    if school.state == "schooling" and actor.get("lifecycle_state") == "scattered":
                        actor["lifecycle_state"] = "active"
                        actor["huntable"] = True
        return outcomes

    def snapshot_ecosystem_state(self, players=()) -> dict[str, Any]:
        """Capture custom school, companion and predator/prey progression for save/resume."""
        player_list = tuple(players)
        def owner_index(owner):
            if owner is None:
                return None
            for index, player in enumerate(player_list):
                if player is owner:
                    return index
            raise ValueError("cannot checkpoint an ecosystem owner outside the active player roster")
        return {
            "schema_version": 1,
            "device_states": dict(self.states),
            "campaign_positions": dict(self.campaign_positions),
            "campaign_object_positions": {
                object_id: list(position)
                for object_id, position in sorted(self.campaign_object_positions.items())
            },
            "revealed_devices": sorted(self.revealed),
            "diver_plate_dwell_elapsed": dict(sorted(self.diver_plate_dwell_elapsed.items())),
            "campaign_environment": {
                "frost_exposure_by_player": list(self.frost_exposure_by_player),
                "frost_recovery_by_player": list(self.frost_recovery_by_player),
                "frost_damage_cooldown_by_player": list(self.frost_damage_cooldown_by_player),
                "frost_zone_exposure_by_player": [
                    dict(sorted(values.items())) for values in self.frost_zone_exposure_by_player
                ],
                "frost_zone_recovery_by_player": [
                    dict(sorted(values.items())) for values in self.frost_zone_recovery_by_player
                ],
                "frost_zone_damage_cooldown_by_player": [
                    dict(sorted(values.items())) for values in self.frost_zone_damage_cooldown_by_player
                ],
                "boss_station_safe_seconds_by_player": list(self.boss_station_safe_seconds_by_player),
                "frost_control_active": self.frost_control_active,
            },
            "school": {
                "x": self.school_x, "y": self.school_y,
                "follow_remaining": self.school_follow_remaining,
                "owner_index": owner_index(self.school_owner),
                "lure_satisfied": self.school_lure_satisfied,
                "elapsed_ms": self.school_elapsed_ms,
                "plate_seconds": self.school_plate_seconds,
            },
            "companion": {
                "x": self.companion_x, "y": self.companion_y,
                "mode": self.companion_mode,
                "wait_position": list(self.companion_wait_position),
                "owner_index": owner_index(self.companion_owner),
            },
            "predator_prey": self.snapshot_predator_prey_state(),
            "school_runtimes": {
                school_id: school.snapshot()
                for school_id, school in sorted(self.school_runtimes.items())
            },
        }

    def restore_ecosystem_state(self, snapshot: Mapping[str, Any], players=()) -> None:
        """Validate a custom ecosystem checkpoint completely before applying it."""
        if (not isinstance(snapshot, Mapping)
                or type(snapshot.get("schema_version")) is not int
                or snapshot.get("schema_version") != 1):
            raise ValueError("custom ecosystem snapshot requires schema_version 1")
        player_list = tuple(players)
        states = snapshot.get("device_states")
        if not isinstance(states, Mapping) or set(states) != set(self.states):
            raise ValueError("custom ecosystem snapshot device states do not match this level")
        if any(
            type(value) not in (bool, int, float, str)
            or (type(value) in (int, float) and not math.isfinite(value))
            for value in states.values()
        ):
            raise ValueError("custom ecosystem snapshot contains an invalid device state")

        def number(value, label, maximum=1e9):
            if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= maximum:
                raise ValueError(f"custom ecosystem snapshot has invalid {label}")
            return float(value)

        saved_revealed = snapshot.get("revealed_devices", ())
        if (
            not isinstance(saved_revealed, (tuple, list))
            or len(saved_revealed) > len(self.states)
            or any(not isinstance(item, str) or item not in self.states for item in saved_revealed)
        ):
            raise ValueError("custom ecosystem snapshot has invalid revealed devices")
        candidate_revealed = set(saved_revealed)

        saved_dwell = snapshot.get("diver_plate_dwell_elapsed", {})
        if not isinstance(saved_dwell, Mapping):
            raise ValueError("custom ecosystem snapshot has invalid diver plate dwell timers")
        authored_dwell = {
            str(plate.get("id", plate.get("device_id", f"diver-plate-{index + 1}"))):
            max(0.0, float(plate.get("required_dwell_seconds", 0.0)))
            for index, plate in enumerate(self.diver_plates)
        }
        if any(key not in authored_dwell for key in saved_dwell):
            raise ValueError("custom ecosystem snapshot contains an unknown diver plate dwell timer")
        candidate_dwell = {key: 0.0 for key in authored_dwell}
        for plate_id, raw_elapsed in saved_dwell.items():
            maximum = authored_dwell[str(plate_id)]
            if (not isinstance(plate_id, str) or type(raw_elapsed) not in (int, float)
                    or not math.isfinite(float(raw_elapsed))
                    or not 0.0 <= float(raw_elapsed) <= maximum):
                raise ValueError("custom ecosystem snapshot has an invalid diver plate dwell timer")
            candidate_dwell[plate_id] = float(raw_elapsed)

        saved_campaign_environment = snapshot.get("campaign_environment", {})
        if not isinstance(saved_campaign_environment, Mapping):
            raise ValueError("custom ecosystem snapshot has invalid campaign environment")
        def player_pair(key: str, label: str, maximum: float = 3600.0) -> list[float]:
            values = saved_campaign_environment.get(key, (0.0, 0.0))
            if not isinstance(values, (tuple, list)) or len(values) != 2:
                raise ValueError(f"custom ecosystem snapshot has invalid {label}")
            return [number(value, label, maximum) for value in values]
        candidate_frost_exposure = player_pair("frost_exposure_by_player", "frost exposure")
        candidate_frost_recovery = player_pair("frost_recovery_by_player", "frost recovery")
        candidate_frost_cooldown = player_pair("frost_damage_cooldown_by_player", "frost damage cooldown")
        candidate_station_safe = player_pair("boss_station_safe_seconds_by_player", "boss station recovery")

        # The scalar frost values above are retained for existing HUD/save
        # consumers. Zone maps are authoritative for independent hazards and
        # must also round-trip or a resumed diver can incorrectly skip recovery.
        frost_zones = self.frost_zones or (
            ({
                "id": "vault-frost-zone",
                "max_exposure_seconds": self.frost_profile.get("max_exposure_seconds", 9.0),
                "recovery_seconds": self.frost_profile.get("recovery_seconds", 5.0),
                "damage_interval_seconds": self.frost_profile.get("damage_interval_seconds", 2.5),
            },) if self.frost_profile else ()
        )
        frost_zone_limits = {}
        for index, zone in enumerate(frost_zones):
            zone_id = str(zone.get("id") or f"frost-zone-{index + 1}")
            frost_zone_limits[zone_id] = {
                "exposure": max(0.01, float(zone.get(
                    "max_exposure_seconds", self.frost_profile.get("max_exposure_seconds", 9.0)
                ))),
                "recovery": max(0.001, float(zone.get(
                    "recovery_seconds", self.frost_profile.get("recovery_seconds", 5.0)
                ))),
                "cooldown": max(0.0, float(zone.get(
                    "damage_interval_seconds", self.frost_profile.get("damage_interval_seconds", 2.5)
                ))),
            }

        def frost_zone_pair(key: str, legacy: list[float], value_kind: str) -> list[dict[str, float]]:
            saved = saved_campaign_environment.get(key)
            if saved is None:
                # Schema-1 checkpoints created before zone-specific fields
                # existed only kept the aggregate values. Preserve those values
                # in the first authored zone rather than silently granting a
                # fresh exposure/recovery window.
                restored = [{}, {}]
                if frost_zone_limits:
                    first_zone_id = next(iter(frost_zone_limits))
                    maximum = frost_zone_limits[first_zone_id][value_kind]
                    for player_index, value in enumerate(legacy):
                        if value > 0.0:
                            restored[player_index][first_zone_id] = min(value, maximum)
                return restored
            if not isinstance(saved, (tuple, list)) or len(saved) != 2:
                raise ValueError(f"custom ecosystem snapshot has invalid {key}")
            restored = []
            for player_index, player_values in enumerate(saved):
                if not isinstance(player_values, Mapping):
                    raise ValueError(f"custom ecosystem snapshot has invalid {key}")
                current = {}
                for zone_id, raw_value in player_values.items():
                    if not isinstance(zone_id, str) or zone_id not in frost_zone_limits:
                        raise ValueError(f"custom ecosystem snapshot has an unknown frost zone in {key}")
                    current[zone_id] = number(
                        raw_value, f"{key} for player {player_index + 1}",
                        frost_zone_limits[zone_id][value_kind],
                    )
                restored.append(current)
            return restored

        candidate_frost_zone_exposure = frost_zone_pair(
            "frost_zone_exposure_by_player", candidate_frost_exposure, "exposure",
        )
        candidate_frost_zone_recovery = frost_zone_pair(
            "frost_zone_recovery_by_player", candidate_frost_recovery, "recovery",
        )
        candidate_frost_zone_cooldown = frost_zone_pair(
            "frost_zone_damage_cooldown_by_player", candidate_frost_cooldown, "cooldown",
        )
        saved_frost_control = saved_campaign_environment.get("frost_control_active", False)
        if type(saved_frost_control) is not bool:
            raise ValueError("custom ecosystem snapshot has invalid frost control state")

        saved_campaign_positions = snapshot.get("campaign_positions")
        if saved_campaign_positions is None:
            candidate_campaign_positions = dict(self.campaign_positions)
        elif not isinstance(saved_campaign_positions, Mapping) or set(saved_campaign_positions) != set(self.campaign_positions):
            raise ValueError("custom ecosystem snapshot campaign positions do not match this level")
        else:
            candidate_campaign_positions = {
                key: number(value, f"campaign position {key}", 20000.0)
                for key, value in saved_campaign_positions.items()
            }

        saved_root_positions = snapshot.get("campaign_object_positions")
        if saved_root_positions is None:
            # Backward compatibility for existing schema-1 resume sidecars:
            # preserve their saved X progress and use each authored start Y.
            candidate_campaign_object_positions = {}
            for position_key, root in self.campaign_root_objects.items():
                start = root["start"]
                object_id = str(root["id"])
                candidate_campaign_object_positions[object_id] = [
                    candidate_campaign_positions.get(position_key, float(start[0])),
                    float(start[1]),
                ]
        else:
            if (not isinstance(saved_root_positions, Mapping)
                    or set(saved_root_positions) != set(self.campaign_object_positions)):
                raise ValueError("custom ecosystem snapshot root-object positions do not match this level")
            candidate_campaign_object_positions = {}
            for object_id, raw_position in saved_root_positions.items():
                if not isinstance(raw_position, (tuple, list)) or len(raw_position) != 2:
                    raise ValueError(f"custom ecosystem snapshot has invalid root-object position {object_id!r}")
                x = number(raw_position[0], f"root-object {object_id} x", 20000.0)
                y = number(raw_position[1], f"root-object {object_id} y", 2000.0)
                root = next(
                    item for item in self.campaign_root_objects.values()
                    if str(item["id"]) == str(object_id)
                )
                bounds = root.get("bounds", ())
                if (not isinstance(bounds, (tuple, list)) or len(bounds) != 4
                        or not float(bounds[0]) <= x <= float(bounds[1])
                        or not float(bounds[2]) <= y <= float(bounds[3])):
                    raise ValueError(f"custom ecosystem snapshot root-object {object_id!r} is outside its authored bounds")
                candidate_campaign_object_positions[str(object_id)] = [x, y]
        for position_key, root in self.campaign_root_objects.items():
            object_id = str(root["id"])
            if object_id in candidate_campaign_object_positions:
                candidate_campaign_positions[position_key] = candidate_campaign_object_positions[object_id][0]

        def owner(value, label):
            if value is None:
                return None
            if type(value) is not int or not 0 <= value < len(player_list):
                raise ValueError(f"custom ecosystem snapshot has invalid {label} owner")
            return player_list[value]

        school_state = snapshot.get("school")
        if not isinstance(school_state, Mapping):
            raise ValueError("custom ecosystem snapshot has invalid school state")
        sx, sy = number(school_state.get("x"), "school x"), number(school_state.get("y"), "school y")
        school_bounds = self.school_config.get("bounds", (0.0, 0.0, 4800.0, 840.0))
        if (not isinstance(school_bounds, (list, tuple)) or len(school_bounds) != 4
                or not school_bounds[0] <= sx <= school_bounds[2]
                or not school_bounds[1] <= sy <= school_bounds[3]):
            raise ValueError("custom ecosystem snapshot school position is outside bounds")
        school_follow = number(school_state.get("follow_remaining"), "school follow timer", 3600)
        school_elapsed = number(school_state.get("elapsed_ms"), "school elapsed time")
        school_plate = number(school_state.get("plate_seconds"), "school plate timer", 3600)
        if type(school_state.get("lure_satisfied")) is not bool:
            raise ValueError("custom ecosystem snapshot has invalid school lure state")
        school_owner = owner(school_state.get("owner_index"), "school")

        companion = snapshot.get("companion")
        if not isinstance(companion, Mapping):
            raise ValueError("custom ecosystem snapshot has invalid companion state")
        cx, cy = number(companion.get("x"), "companion x"), number(companion.get("y"), "companion y")
        companion_bounds = self.companion_config.get("bounds", (240.0, 4580.0, 180.0, 470.0))
        if (not isinstance(companion_bounds, (list, tuple)) or len(companion_bounds) != 4
                or not companion_bounds[0] <= cx <= companion_bounds[1]
                or not companion_bounds[2] <= cy <= companion_bounds[3]):
            raise ValueError("custom ecosystem snapshot companion position is outside bounds")
        mode = companion.get("mode")
        if mode not in ("follow", "wait", "assist"):
            raise ValueError("custom ecosystem snapshot has invalid companion mode")
        wait = companion.get("wait_position")
        if not isinstance(wait, (list, tuple)) or len(wait) != 2:
            raise ValueError("custom ecosystem snapshot has invalid companion wait position")
        wx, wy = number(wait[0], "companion wait x"), number(wait[1], "companion wait y")
        if not (companion_bounds[0] <= wx <= companion_bounds[1]
                and companion_bounds[2] <= wy <= companion_bounds[3]):
            raise ValueError("custom ecosystem snapshot wait position is outside bounds")
        companion_owner = owner(companion.get("owner_index"), "companion")

        predator_state = snapshot.get("predator_prey")
        candidate_runtime = None
        candidate_school_runtimes = {}
        if self.predator_prey_runtime is None:
            if predator_state is not None:
                raise ValueError("snapshot contains predator/prey state for a level without that profile")
        else:
            if not isinstance(predator_state, Mapping):
                raise ValueError("snapshot is missing its authored predator/prey state")
            candidate_runtime = PredatorPreyRuntime(self.predator_prey_runtime.definition)
            candidate_runtime.restore_state(predator_state)
        saved_schools = snapshot.get("school_runtimes", {})
        if not isinstance(saved_schools, Mapping) or len(saved_schools) > 32:
            raise ValueError("custom ecosystem snapshot has invalid school runtimes")
        if candidate_runtime is not None:
            for group_id, school_snapshot in saved_schools.items():
                if not isinstance(group_id, str) or not isinstance(school_snapshot, Mapping):
                    raise ValueError("custom ecosystem snapshot has an invalid school runtime")
                members = [
                    item for item in candidate_runtime.roster
                    if (item.get("group_id") or candidate_runtime.species_registry[item["species_id"]].group_id) == group_id
                ]
                if not members or not candidate_runtime.refuges:
                    raise ValueError("saved school runtime has no matching authored actors or refuges")
                points = [
                    {"id": f"refuge-{index + 1}", "x": rect[0] + rect[2] / 2,
                     "y": rect[1] + rect[3] / 2}
                    for index, rect in enumerate(candidate_runtime.refuges)
                ]
                while len(points) < len(members):
                    rect = candidate_runtime.refuges[len(points) % len(candidate_runtime.refuges)]
                    points.append({
                        "id": f"refuge-{len(points) + 1}",
                        "x": rect[0] + rect[2] / 2, "y": rect[1] + rect[3] / 2,
                    })
                authored_members = [
                    item for item in candidate_runtime.definition["roster"]
                    if (item.get("group_id") or candidate_runtime.species_registry[item["species_id"]].group_id) == group_id
                ]
                school_runtime = SchoolMemberRuntime(
                    school_id=group_id,
                    members=[{"id": item["id"], "x": item["x"], "y": item["y"],
                              "vx": item.get("vx", 0.0), "vy": item.get("vy", 0.0)}
                             for item in members],
                    safe_points=points, bounds=candidate_runtime.bounds,
                    anchor={"x": sum(item["x"] for item in authored_members) / len(authored_members),
                            "y": sum(item["y"] for item in authored_members) / len(authored_members)},
                )
                school_runtime.restore(school_snapshot)
                candidate_school_runtimes[group_id] = school_runtime
        elif saved_schools:
            raise ValueError("school runtime state requires a predator/prey profile")

        # All input has been checked; apply the checkpoint as one commit.
        self.states = dict(states)
        self.campaign_positions = candidate_campaign_positions
        self.campaign_object_positions = candidate_campaign_object_positions
        self.revealed = candidate_revealed
        self.diver_plate_dwell_elapsed = candidate_dwell
        self.frost_exposure_by_player = candidate_frost_exposure
        self.frost_recovery_by_player = candidate_frost_recovery
        self.frost_damage_cooldown_by_player = candidate_frost_cooldown
        self.frost_zone_exposure_by_player = candidate_frost_zone_exposure
        self.frost_zone_recovery_by_player = candidate_frost_zone_recovery
        self.frost_zone_damage_cooldown_by_player = candidate_frost_zone_cooldown
        self.boss_station_safe_seconds_by_player = candidate_station_safe
        self.frost_control_active = saved_frost_control
        self.frost_exposure_seconds = candidate_frost_exposure[0]
        self.frost_recovery_remaining = candidate_frost_recovery[0]
        self.frost_damage_cooldown = candidate_frost_cooldown[0]
        self.boss_station_safe_seconds = candidate_station_safe[0]
        self.frost_damage_due = False
        self.school_x, self.school_y = sx, sy
        self.school_follow_remaining, self.school_owner = school_follow, school_owner
        self.school_lure_satisfied = school_state["lure_satisfied"]
        self.school_elapsed_ms, self.school_plate_seconds = school_elapsed, school_plate
        self.companion_x, self.companion_y = cx, cy
        self.companion_mode = mode
        self.companion_wait_position = (wx, wy)
        self.companion_owner = companion_owner
        if candidate_runtime is not None:
            self.predator_prey_runtime = candidate_runtime
        self.school_runtimes = candidate_school_runtimes
        self._refresh_campaign_mechanics()

    def snapshot_predator_prey_state(self) -> dict[str, Any] | None:
        """Expose a bounded checkpoint for an optional custom encounter."""
        if self.predator_prey_runtime is None:
            return None
        return self.predator_prey_runtime.snapshot_state()

    def restore_predator_prey_state(self, snapshot: Mapping[str, Any]) -> None:
        """Restore an optional encounter checkpoint without changing puzzle state."""
        if self.predator_prey_runtime is None:
            raise ValueError("this custom level has no predator/prey profile")
        self.predator_prey_runtime.restore_state(snapshot)

    @property
    def companion_position(self) -> tuple[float, float]:
        """Expose the campaign-compatible companion position for parity callers."""
        return self.companion_x, self.companion_y

    def update_companion(self, dt: float, player: Any) -> None:
        """Advance an optional authored companion without campaign-specific dependencies."""
        if not self.companion_enabled or player is None:
            return
        owner = self.companion_owner or player
        centre_x = float(getattr(owner, "center_x", getattr(owner, "x", 0.0)))
        centre_y = float(getattr(owner, "center_y", getattr(owner, "y", 0.0)))
        command_radius = max(1.0, float(self.companion_config.get("command_radius", 118.0)))
        follow_distance = max(1.0, float(self.companion_config.get("follow_distance", 98.0)))
        speed = max(0.0, float(self.companion_config.get("speed", 195.0)))
        recover_distance = max(command_radius, float(self.companion_config.get("recover_distance", 1500.0)))
        recover_during_assist = bool(self.companion_config.get("recover_during_assist", False))
        if self.companion_mode == "assist":
            unmet_task = [
                item for item in self.companion_task.get("prerequisites", ())
                if isinstance(item, Mapping)
                and not _same_typed_state(self.states.get(str(item.get("id"))), item.get("state", True))
            ]
            if unmet_task:
                self.last_hint = "The companion is waiting for its assigned task prerequisites."
        recovering = (
            (self.companion_mode != "assist" or recover_during_assist)
            and math.hypot(centre_x-self.companion_x, centre_y-self.companion_y) > recover_distance
        )
        if recovering:
            self.companion_mode = "follow"
        if self.companion_mode == "follow":
            target = (centre_x - float(getattr(owner, "facing", 1)) * follow_distance, centre_y - 18.0)
        elif self.companion_mode == "wait":
            target = self.companion_wait_position
        else:
            target = (float(self.companion_task.get("x", self.companion_x)),
                      float(self.companion_task.get("y", self.companion_y)))
        bounds = self.companion_config.get("bounds", (240.0, 4580.0, 180.0, 470.0))
        if not isinstance(bounds, (tuple, list)) or len(bounds) != 4:
            bounds = (240.0, 4580.0, 180.0, 470.0)
        min_x, max_x, min_y, max_y = (float(value) for value in bounds)
        tx, ty = max(min_x, min(max_x, target[0])), max(min_y, min(max_y, target[1]))
        if recovering:
            if self.companion_config.get("recover_to_start") is True:
                start = self.companion_config.get("start", {})
                if isinstance(start, Mapping):
                    self.companion_x = float(start.get("x", tx))
                    self.companion_y = float(start.get("y", ty))
                else:
                    self.companion_x, self.companion_y = tx, ty
            else:
                # Generic custom profiles recover beside the current owner.
                self.companion_x, self.companion_y = tx, ty
        dx, dy = tx-self.companion_x, ty-self.companion_y
        distance = math.hypot(dx, dy)
        step = speed * max(0.0, min(float(dt), 0.1))
        if distance <= step or distance < 1.0:
            self.companion_x, self.companion_y = tx, ty
        elif distance:
            self.companion_x += dx / distance * step
            self.companion_y += dy / distance * step
        if self.companion_mode == "assist":
            task_range = max(1.0, float(self.companion_config.get("task_range", 48.0)))
            if math.hypot(tx-self.companion_x, ty-self.companion_y) <= task_range:
                unmet_task = [
                    item for item in self.companion_task.get("prerequisites", ())
                    if isinstance(item, Mapping)
                    and not _same_typed_state(self.states.get(str(item.get("id"))), item.get("state", True))
                ]
                if unmet_task:
                    self.last_hint = "The companion is waiting for its assigned task prerequisites."
                    self.companion_mode = "assist"
                    self._update_companion_plates()
                    return
                device_id = str(self.companion_task.get("device_id", ""))
                device = next((item for item in self.devices if item.id == device_id), None)
                if device is None:
                    self.last_hint = "The companion has no valid device task configured."
                else:
                    unmet = [
                        requirement for requirement in device.requires
                        if not _same_typed_state(self._dependency_state(str(requirement["id"])), requirement.get("state", True))
                    ]
                    if unmet:
                        self.last_hint = "The companion cannot complete this task until its prerequisite is met."
                    else:
                        next_state = self.companion_task.get("state", True)
                        self.states[device_id] = next_state
                        self._schedule_device_transitions(device_id, next_state)
                        self._arm_boss_station(device_id, next_state)
                        if self.kind in {"sequence_devices", "complete_sequence"} and not self.completed:
                            self._record_sequence_state(device_id, next_state)
                        else:
                            self._refresh_completion()
                        self.last_hint = str(self.companion_task.get("hint", "Your companion completes its assigned task."))
                self.companion_mode = "follow"
        self._update_companion_plates()

    def _update_companion_plates(self) -> None:
        """Set authored occupancy devices from the companion's current footprint."""
        if not self.companion_plates:
            return
        left, top = self.companion_x - 18.0, self.companion_y - 14.0
        right, bottom = left + 36.0, top + 28.0
        changed = False
        for plate in self.companion_plates:
            device_id = str(plate.get("device_id", ""))
            if device_id not in self.states:
                continue
            x, y = float(plate.get("x", 0.0)), float(plate.get("y", 0.0))
            width = max(0.0, float(plate.get("w", 0.0)))
            height = max(0.0, float(plate.get("h", 0.0)))
            occupied = left < x + width and right > x and top < y + height and bottom > y
            state = plate.get("active_state", True) if occupied else plate.get("inactive_state", False)
            if not _same_typed_state(self.states[device_id], state):
                self.states[device_id] = state
                changed = True
        if changed:
            self._refresh_completion()

    def update_diver_occupancy(self, actors: Any = None, delta_time: float = 0.0) -> None:
        """Drive authored occupancy and duet rules from live local diver slots.

        A plate may opt into a specific player slot and a centre-point test.
        These options reproduce campaign role stations whose P1/P2 assignments
        and centre tolerances are part of the authored puzzle contract.
        """
        if not self.diver_plates and not self.duet_config:
            return
        candidates = (
            (actors,) if actors is not None and not isinstance(actors, (tuple, list))
            else tuple(item for item in (actors or ()) if item is not None)
        )
        changed = False
        for plate in self.diver_plates:
            device_id = str(plate.get("device_id", ""))
            if device_id not in self.states:
                continue
            x, y = float(plate.get("x", 0.0)), float(plate.get("y", 0.0))
            width, height = float(plate.get("w", 0.0)), float(plate.get("h", 0.0))
            actor_index = plate.get("actor_index")
            plate_actors = (
                (candidates[actor_index],)
                if type(actor_index) is int and 0 <= actor_index < len(candidates)
                else (() if type(actor_index) is int else candidates)
            )
            if plate.get("center_test") is True:
                occupied = any(
                    x <= float(getattr(actor, "center_x", getattr(actor, "x", 0.0)))
                    <= x + width
                    and y <= float(getattr(actor, "center_y", getattr(actor, "y", 0.0)))
                    <= y + height
                    for actor in plate_actors
                )
            else:
                occupied = any(
                    float(getattr(actor, "x", 0.0)) < x + width
                    and float(getattr(actor, "x", 0.0)) + float(getattr(actor, "width", 36.0)) > x
                    and float(getattr(actor, "y", 0.0)) < y + height
                    and float(getattr(actor, "y", 0.0)) + float(getattr(actor, "height", 28.0)) > y
                    for actor in plate_actors
                )
            plate_key = str(plate.get("id", device_id))
            dwell_required = max(0.0, float(plate.get("required_dwell_seconds", 0.0)))
            if occupied:
                elapsed = self.diver_plate_dwell_elapsed.get(plate_key, 0.0)
                elapsed = min(
                    dwell_required,
                    elapsed + max(0.0, min(float(delta_time), 0.1)),
                )
                self.diver_plate_dwell_elapsed[plate_key] = elapsed
                occupied = elapsed + 1e-9 >= dwell_required
            else:
                self.diver_plate_dwell_elapsed[plate_key] = 0.0
            state = plate.get("active_state", True) if occupied else plate.get("inactive_state", False)
            if not _same_typed_state(self.states[device_id], state):
                self.states[device_id] = state
                changed = True

        if self.duet_config:
            config = self.duet_config
            self._active_player_count = len(candidates)
            dawn_id = str(config.get("dawn_device", ""))
            dusk_id = str(config.get("dusk_device", ""))
            solo_id = str(config.get("solo_switch_device", ""))
            cache_id = str(config.get("cache_device", ""))
            required_players = int(config.get("min_players", 2))
            was_duet_ready = self.duet_ready
            was_cache_active = bool(self.states.get(cache_id, False))
            self.duet_ready = (
                len(candidates) >= required_players
                and bool(self.states.get(dawn_id, False))
                and bool(self.states.get(dusk_id, False))
            )
            # The cache opens when the two assigned diver slots resonate,
            # or when the solo release is used with fewer than two active slots.
            cache_active = (
                len(candidates) < required_players
                and bool(self.states.get(solo_id, False))
            )
            if cache_id in self.states and not _same_typed_state(self.states[cache_id], cache_active):
                self.states[cache_id] = cache_active
                changed = True
            # Reveal the optional cache when either the cooperative duet
            # is active or the solo fallback is used. The output state itself
            # remains solo-only, matching the campaign's state contract.
            if cache_active or self.duet_ready:
                self.revealed.add(cache_id)
            else:
                self.revealed.discard(cache_id)
            if self.duet_ready and not was_duet_ready:
                self.last_hint = "Dawn and dusk resonate together. The sanctum duet is active."
            elif cache_active and not was_cache_active:
                self.last_hint = "Solo release opens the optional sanctum cache."
            elif was_cache_active and not cache_active:
                self.last_hint = "The sanctum cache's release condition is no longer active."

        if changed:
            self._refresh_completion()

    def update_anchor(self, *args: Any, **kwargs: Any) -> bool: return False
    def nearest(self, actor: Any, *args: Any, **kwargs: Any) -> None:
        kind = self.campaign_runtime.get("kind")
        dynamic = (
            {"west-root-weight", "east-root-weight", "west-root-plate", "east-root-plate", "world-root-prism"}
            if kind == "world_tree_roots" else
            {"root-anchor", "root-cradle", "sanctum-prism", "sanctum-dawn-role", "sanctum-dusk-role", "sanctum-duet-cache"}
            if kind == "ragnarok_sanctum" else
            {"aurora-prism", "aurora-ice-prism"}
            if kind == "aurora_vault" else set()
        )
        if kind == "smoker_fields":
            if self.states.get("hidden-smoker-receiver") is True:
                dynamic.add("hidden-smoker-receiver")
            if _same_typed_state(self.states.get("west-basalt-baffle"), 2):
                dynamic.add("west-basalt-baffle")
            if _same_typed_state(self.states.get("east-basalt-baffle"), 3):
                dynamic.add("east-basalt-baffle")
            if self.states.get("smoker-regulator") is True:
                dynamic.add("smoker-regulator")
            if _same_typed_state(self.states.get("smoker-core"), 1):
                dynamic.add("smoker-core")
        if kind in {"spore_garden_sequence", "kelp_cathedral_sequence"}:
            sequence = tuple(str(item) for item in self.campaign_runtime.get("sequence", ()))
            dynamic.update(
                device_id for device_id in sequence
                if self.states.get(device_id) is True
            )
            if kind == "spore_garden_sequence":
                if self.states.get("glowfish-lure") is True:
                    dynamic.add("glowfish-lure")
            else:
                dynamic.update({"tide-receiver", "root-current-switch", "root-cradle"})
                if self.states.get("tide-valve") is True:
                    dynamic.add("tide-valve")
                if _same_typed_state(self.states.get("tide-deflector"), int(self.campaign_runtime.get("deflector_orientation", 1))):
                    dynamic.add("tide-deflector")
                if _same_typed_state(self.states.get("root-seed-stone"), 1):
                    dynamic.add("root-seed-stone")
        if kind == "aurora_vault":
            sequence = tuple(str(item) for item in self.campaign_runtime.get("beacon_sequence", ()))
            dynamic.update(
                device_id for device_id in sequence
                if self.states.get(device_id) is True
            )
            if self.states.get("hidden-archive-receiver") is True:
                dynamic.add("hidden-archive-receiver")
            if self.states.get("vault-frost-relay") is True:
                dynamic.add("vault-frost-relay")
            if _same_typed_state(self.states.get("prism-wheel"), int(self.campaign_runtime.get("aligned_orientation", 2))):
                dynamic.add("prism-wheel")
        actor_x = float(getattr(actor, "center_x", getattr(actor, "x", 0.0)))
        actor_y = float(getattr(actor, "center_y", getattr(actor, "y", 0.0)))
        candidates = [
            device for device in self.devices
            if device.id not in dynamic
            and device.interaction_enabled
            and (not device.hidden or device.id in self.revealed)
            and not (
                self.boss_station.get("requires_boss_recovery")
                and device.id == self.boss_station.get("device_id")
                and not self.boss_station_started
            )
            and (device.x - actor_x) ** 2
            + (device.y - actor_y) ** 2
            <= device.interaction_radius ** 2
        ]
        self._nearest_device = min(
            candidates,
            key=lambda device: (device.x - actor_x) ** 2
            + (device.y - actor_y) ** 2,
            default=None,
        )
        self.last_hint = (
            f"Interact: {self._nearest_device.label}"
            if self._nearest_device else ""
        )

    def _reveal_dependency_gated_devices(self) -> tuple[str, ...]:
        """Reveal authored hidden devices only when every reveal dependency is met."""
        newly_revealed = []
        for device in self.devices:
            if not device.hidden or device.id in self.revealed or not device.reveal_requires:
                continue
            if all(
                _same_typed_state(self._dependency_state(str(requirement["id"])), requirement.get("state", True))
                for requirement in device.reveal_requires
            ):
                self.revealed.add(device.id)
                newly_revealed.append(device.id)
        return tuple(newly_revealed)

    def activate_shootable(self, device_id: str) -> bool:
        """Apply a projectile hit only to the matching authored shootable device."""
        device = next(
            (item for item in self.devices if item.id == device_id and item.shootable),
            None,
        )
        if device is None:
            return False
        unmet = [
            requirement for requirement in device.requires
            if not _same_typed_state(
                self._dependency_state(str(requirement["id"])),
                requirement.get("state", True),
            )
        ]
        if unmet:
            self.last_hint = "This device is still locked by another puzzle mechanism."
            return False
        current = self.states.get(device_id, False)
        next_state = (
            not current if isinstance(current, bool)
            else (int(current) + 1) % device.state_cycle
            if device.state_cycle > 1 else int(current) + 1
        )
        self.states[device_id] = next_state
        self._reveal_dependency_gated_devices()
        self._schedule_device_transitions(device_id, next_state)
        if self.kind in {"sequence_devices", "complete_sequence"} and not self.completed:
            self._record_sequence_state(device_id, next_state)
        else:
            self._refresh_completion()
            self.last_hint = f"{device.label} activated"
        self.last_interaction_id = device_id
        return True

    def interact(self, actor: Any = None, *args: Any, **kwargs: Any) -> str:
        if self.companion_enabled and actor is not None:
            ax = float(getattr(actor, "center_x", getattr(actor, "x", 0.0)))
            ay = float(getattr(actor, "center_y", getattr(actor, "y", 0.0)))
            radius = max(1.0, float(self.companion_config.get("command_radius", 118.0)))
            if math.hypot(ax-self.companion_x, ay-self.companion_y) <= radius:
                self.companion_owner = actor
                modes = ("follow", "wait", "assist")
                self.companion_mode = modes[(modes.index(self.companion_mode)+1) % len(modes)]
                if self.companion_mode == "wait":
                    self.companion_wait_position = (self.companion_x, self.companion_y)
                self.last_hint = {
                    "follow": "Companion: follow.",
                    "wait": "Companion: hold position.",
                    "assist": "Companion: assist by completing the assigned task.",
                }[self.companion_mode]
                return self.last_hint
        if self.acoustic_memory_config and actor is not None:
            console = self.acoustic_memory_config.get("console", {})
            if isinstance(console, Mapping):
                cx, cy = float(console.get("x", 0.0)), float(console.get("y", 0.0))
                radius = float(console.get("radius", 0.0))
                ax = float(getattr(actor, "center_x", getattr(actor, "x", 0.0)))
                ay = float(getattr(actor, "center_y", getattr(actor, "y", 0.0)))
                if math.hypot(ax - cx, ay - cy) <= radius:
                    if self.acoustic_playback or self.acoustic_wave_remaining > 0.0:
                        self.acoustic_playback.clear()
                        self.acoustic_playback_elapsed = 0.0
                        self.acoustic_playback_index = 0
                        self.acoustic_wave_remaining = 0.0
                        self.acoustic_last_replayed = None
                        self.last_hint = "Acoustic memory playback cancelled. Recordings are preserved."
                    elif len(self.acoustic_recordings) < int(
                        self.acoustic_memory_config.get("min_pulses", 2)
                    ):
                        self.last_hint = (
                            "Record at least two sonar pulses inside the marked chamber before replaying."
                        )
                    else:
                        self.acoustic_playback = [
                            dict(pulse) for pulse in self.acoustic_recordings
                        ]
                        self.acoustic_playback_elapsed = 0.0
                        self.acoustic_playback_index = 0
                        self.acoustic_wave_remaining = 0.0
                        self.acoustic_last_replayed = None
                        self.last_hint = (
                            f"Replaying {len(self.acoustic_playback)} recorded sonar pulses."
                        )
                    return self.last_hint
        device = getattr(self, "_nearest_device", None)
        if device is None and actor is not None:
            self.nearest(actor)
            device = getattr(self, "_nearest_device", None)
        if device is None:
            return "There is no puzzle device within reach."
        device_id = device.id
        if (self.boss_station.get("trigger", "device") == "device"
                and self.boss_station.get("requires_boss_recovery")
                and device_id == self.boss_station.get("device_id")):
            self.last_interaction_id = None
            if self.boss_station_cooldown_remaining > 0.0:
                self.last_hint = "The Pressure Core Station is recharging."
                return self.last_hint
            if not self._open_boss_station():
                self.last_hint = "Wait for the Hadal Sovereign's recovery; then activate the Pressure Core Station."
                return self.last_hint
            self.last_interaction_id = device_id
            self.last_hint = str(self.boss_station.get(
                "hint", "PRESSURE CORE EXPOSED — Strike the guardian now!",
            ))
            return self.last_hint
        if self._interact_campaign_mechanic(device_id, device.label):
            self.last_interaction_id = device_id
            return self.last_hint
        unmet = [
            dependency for dependency in device.requires
            if not _same_typed_state(self._dependency_state(str(dependency["id"])), dependency.get("state", True))
        ]
        if unmet:
            return "This device is still locked by another puzzle mechanism."
        current = self.states.get(device_id, False)
        next_state = (
            not current if isinstance(current, bool)
            else (int(current) + 1) % device.state_cycle
            if device.state_cycle > 1 else int(current) + 1
        )
        self.states[device_id] = next_state
        if self.smoker_config and device_id == str(
            self.smoker_config.get("pressure_device_id") or "smoker-burst-valve"
        ):
            if next_state:
                if self.smoker_pressure_cooldown <= 1e-9:
                    self.smoker_pressure_warning = float(
                        self.smoker_config.get("pressure_warning_seconds", 0.35)
                    )
            else:
                self.smoker_pressure_warning = 0.0
        self._reveal_dependency_gated_devices()
        self._schedule_device_transitions(device_id, next_state)
        self._arm_boss_station(device_id, next_state)
        if self.kind in {"sequence_devices", "complete_sequence"} and not self.completed:
            self._record_sequence_state(device_id, next_state)
        else:
            self._refresh_completion()
            self.last_hint = f"{device.label} activated"
        self.last_interaction_id = device_id
        return self.last_hint
    def _interact_campaign_mechanic(self, device_id: str, label: str) -> bool:
        """Preserve bespoke ordered interactions from adapted campaign levels."""
        kind = self.campaign_runtime.get("kind")
        if kind == "kelp_cathedral_sequence":
            sequence = tuple(str(item) for item in self.campaign_runtime.get("sequence", ()))
            first_requirement = self.campaign_runtime.get("first_step_requires", {})
            if (
                sequence and device_id == sequence[0]
                and isinstance(first_requirement, Mapping)
                and first_requirement
            ):
                receiver_id = str(first_requirement.get("id", ""))
                receiver_state = first_requirement.get("state", True)
                deflector_id = str(self.campaign_runtime.get("deflector_device", "tide-deflector"))
                deflector_target = int(self.campaign_runtime.get("deflector_orientation", 1))
                # The receiver is a derived optical state. Require the authored
                # valve and deflector configuration as well, so a stale or
                # prematurely-derived receiver flag cannot unlock the pillars.
                optical_path_ready = (
                    _same_typed_state(self.states.get(receiver_id), receiver_state)
                    and self.states.get("tide-valve") is True
                    and _same_typed_state(self.states.get(deflector_id), deflector_target)
                )
                if not optical_path_ready:
                    self.last_hint = (
                        "Focus the tide deflector until its beam lights the receiver."
                    )
                    return True
        handled, machine_hint = self.campaign_state_machines.interact(device_id, self.states)
        if handled:
            sequence = (
                self.campaign_runtime.get("sequence", ())
                if kind == "kelp_cathedral_sequence"
                else self.campaign_runtime.get("beacon_sequence", ())
                if kind == "aurora_vault" else ()
            )
            self.campaign_sequence_index = 0
            while (
                self.campaign_sequence_index < len(sequence)
                and self.states.get(str(sequence[self.campaign_sequence_index])) is True
            ):
                self.campaign_sequence_index += 1
            if "{state}" in machine_hint:
                machine_hint = machine_hint.replace("{state}", str(self.states.get(device_id, 0)))
            self.last_hint = machine_hint
            self._refresh_campaign_mechanics()
            self._refresh_completion()
            return True
        if kind == "smoker_fields":
            if device_id == "smoker-core":
                self.last_hint = (
                    "The basalt core is pressure-reactive. Stand to its left and swim into it "
                    "after firing the smoker burst."
                )
                return True
            dependencies = {
                "west-basalt-baffle": ("hidden-smoker-receiver", True),
                "smoker-burst-valve": ("west-basalt-baffle", 2),
                "smoker-regulator": ("east-basalt-baffle", 3),
            }
            requirement = dependencies.get(device_id)
            if requirement and not _same_typed_state(self.states.get(requirement[0]), requirement[1]):
                self.last_hint = {
                    "west-basalt-baffle": "Use sonar to find and wake the hidden smoker receiver before turning the western baffle.",
                    "smoker-burst-valve": "Align the western basalt baffle before firing the pressure burst.",
                    "smoker-regulator": "Align the eastern basalt baffle before stabilizing the regulator.",
                }[device_id]
                return True
            return False
        if kind not in {"world_tree_roots", "ragnarok_sanctum", "aurora_vault", "spore_garden_sequence", "kelp_cathedral_sequence"}:
            return False

        def ready(*requirements):
            return all(_same_typed_state(self.states.get(key), value) for key, value in requirements)

        if kind == "spore_garden_sequence":
            sequence = tuple(str(item) for item in self.campaign_runtime.get("sequence", ()))
            if device_id in sequence:
                fan_id = str(self.campaign_runtime.get("fan_device", "crosswind-fan"))
                if (device_id == "violet-spore-bell"
                        and not ready((fan_id, int(self.campaign_runtime.get("fan_orientation", 1))))):
                    self.last_hint = "Align the crosswind fan to carry the glowfish to the violet bell."
                    return True
                expected = sequence[self.campaign_sequence_index] if self.campaign_sequence_index < len(sequence) else None
                if device_id != expected:
                    for sequence_id in sequence:
                        self.states[sequence_id] = False
                    self.campaign_sequence_index = 0
                    self.last_hint = "The spore-bell harmony breaks. Begin again with the amber bell."
                    return True
                self.states[device_id] = True
                self.campaign_sequence_index += 1
                self.last_hint = f"{label} rings in the garden sequence."
            elif device_id == str(self.campaign_runtime.get("fan_device", "crosswind-fan")):
                fan_id = str(self.campaign_runtime.get("fan_device", "crosswind-fan"))
                if not ready(("teal-spore-bell", True)):
                    self.last_hint = "Activate the teal spore bell before aligning the crosswind fan."
                    return True
                cycle = max(2, int(self.campaign_runtime.get("fan_cycle", 4)))
                self.states[device_id] = (int(self.states.get(device_id, 0)) + 1) % cycle
                target = int(self.campaign_runtime.get("fan_orientation", 1))
                self.last_hint = (
                    "The crosswind fan aligns."
                    if _same_typed_state(self.states[device_id], target)
                    else f"Crosswind fan orientation {self.states[device_id]}. Align it to {target}."
                )
            elif device_id == "mooncap-frond":
                if not (self.campaign_sequence_index >= len(sequence)
                        and ready((str(self.campaign_runtime.get("fan_device", "crosswind-fan")), int(self.campaign_runtime.get("fan_orientation", 1))))):
                    self.last_hint = "Restore all three spore bells and align the crosswind fan first."
                    return True
                self.states[device_id] = not bool(self.states.get(device_id, False))
                self.last_hint = "The mooncap frond folds back." if self.states[device_id] else "The mooncap frond closes."
            elif device_id == "glowfish-lure":
                self.states[device_id] = True
                self.last_hint = "The garden lure glows. The glowfish school turns toward it."
            else:
                return False
        elif kind == "kelp_cathedral_sequence":
            sequence = tuple(str(item) for item in self.campaign_runtime.get("sequence", ()))
            if device_id == "tide-valve":
                self.states[device_id] = True
                self.last_hint = "The tide pillar valve opens. The western current begins to flow."
            elif device_id == "tide-deflector":
                if not ready(("tide-valve", True)):
                    self.last_hint = "Open the tide valve before adjusting the deflector."
                    return True
                cycle = max(2, int(self.campaign_runtime.get("deflector_cycle", 4)))
                self.states[device_id] = (int(self.states.get(device_id, 0)) + 1) % cycle
                target = int(self.campaign_runtime.get("deflector_orientation", 1))
                self.last_hint = (
                    "The tide deflector aligns with the receiver."
                    if _same_typed_state(self.states[device_id], target)
                    else f"Tide deflector orientation {self.states[device_id]}. Align it to {target}."
                )
            elif device_id in sequence:
                first_requirement = self.campaign_runtime.get("first_step_requires", {})
                if (device_id == sequence[0] and isinstance(first_requirement, Mapping)
                        and not _same_typed_state(self.states.get(str(first_requirement.get("id"))), first_requirement.get("state", True))):
                    self.last_hint = "Focus the tide deflector until its beam lights the receiver."
                    return True
                expected = sequence[self.campaign_sequence_index] if self.campaign_sequence_index < len(sequence) else None
                if device_id != expected:
                    for sequence_id in sequence:
                        self.states[sequence_id] = False
                    self.campaign_sequence_index = 0
                    self.last_hint = "The root-pillar harmony breaks. Begin again with the first spore pillar."
                    return True
                self.states[device_id] = True
                self.campaign_sequence_index += 1
                self.last_hint = f"{label} restored in the root-pillar sequence."
            elif device_id == "root-seed-stone":
                if self.campaign_sequence_index < len(sequence):
                    self.last_hint = "Restore all three root pillars before moving the seed stone."
                    return True
                self.states[device_id] = 1
                if "root-cradle" in self.states:
                    self.states["root-cradle"] = True
                self.last_hint = "The seed stone settles into the root cradle. The three pillars are restored."
            else:
                return False
        elif kind == "aurora_vault":
            sequence = tuple(str(item) for item in self.campaign_runtime.get("beacon_sequence", ()))
            if device_id in sequence:
                expected = sequence[self.campaign_sequence_index] if self.campaign_sequence_index < len(sequence) else None
                if device_id != expected:
                    hints = {
                        "low-beacon": "Begin with the low aurora beacon.",
                        "vault-beacon": "Activate the low aurora beacon before the vault beacon.",
                        "crown-beacon": "Activate the vault aurora beacon before the crown beacon.",
                    }
                    self.last_hint = hints.get(device_id, "Restore the aurora beacons in order.")
                    return True
                self.states[device_id] = True
                self.campaign_sequence_index += 1
                self.last_hint = f"{label} restored in the aurora sequence."
            elif device_id == "prism-wheel":
                if not ready(("crown-beacon", True)):
                    self.last_hint = "Restore all three aurora beacons before turning the prism wheel."
                    return True
                self.states[device_id] = (int(self.states[device_id]) + 1) % 4
                orientation = int(self.campaign_runtime.get("aligned_orientation", 2))
                self.last_hint = (
                    "The prism wheel focuses the aurora route."
                    if _same_typed_state(self.states[device_id], orientation)
                    else f"Prism wheel orientation {self.states[device_id]}; align it to {orientation}."
                )
            elif device_id == "hidden-archive-receiver":
                if not ready(("aurora-prism", True), ("aurora-ice-prism", True)):
                    self.last_hint = "Focus the prism wheel and light both aurora prisms before activating the archive receiver."
                    return True
                self.states[device_id] = True
                self.last_hint = "The hidden archive receiver awakens. The vault is restored."
            elif device_id == "vault-frost-relay":
                self.states[device_id] = True
                temperature = float(self.frost_profile.get("temperature", -42.0))
                activate_at = float(self.frost_profile.get("control_activate_at", -30.0))
                self.frost_control_active = temperature <= activate_at
                self.last_hint = (
                    "VAULT FROST RELAY ENGAGED — thermal control online."
                    if self.frost_control_active else "Vault frost relay engaged."
                )
            else:
                return False
        elif kind == "world_tree_roots":
            if device_id == "root-current-valve":
                self.states[device_id] = not bool(self.states[device_id])
                self.last_hint = "World Tree current opened." if self.states[device_id] else "World Tree current closed."
            elif device_id in {"yggdrasil-gravity-anchor", "yggdrasil-repel-anchor"}:
                self.states[device_id] = (int(self.states[device_id]) + 1) % 3
                self.last_hint = f"{label}: {('neutral', 'attract', 'repel')[self.states[device_id]]}."
            elif device_id == "hidden-root-rune-a":
                if not ready(("root-current-valve", True)):
                    self.last_hint = "Open the World Tree current before searching for its root runes."
                    return True
                self.states[device_id] = True
                self.last_hint = "First hidden root rune restored."
            elif device_id == "hidden-root-rune-b":
                if not ready(("hidden-root-rune-a", True)):
                    self.last_hint = "Activate the first hidden root rune before the second."
                    return True
                self.states[device_id] = True
                self.last_hint = "Second hidden root rune restored. Eastern root path unlocked."
            elif device_id == "world-tree-mirror":
                if not ready(("west-root-plate", True), ("east-root-plate", True)):
                    self.last_hint = "Seat both root weights in their cradles before focusing the World Tree mirror."
                    return True
                self.states[device_id] = (int(self.states[device_id]) + 1) % 4
                self.last_hint = f"World Tree mirror rotated to orientation {self.states[device_id]}."
            else:
                return False
        else:
            if device_id == "fjord-rune-a":
                self.states[device_id] = True
                self.last_hint = "First fjord rune restored."
            elif device_id == "fjord-rune-b":
                if not ready(("fjord-rune-a", True)):
                    self.last_hint = "Activate the first fjord rune before the second."
                    return True
                self.states[device_id] = True
                self.last_hint = "Second fjord rune restored. Sonar can reveal the sky rune."
            elif device_id == "fjord-rune-c":
                if not ready(("fjord-rune-b", True)):
                    self.last_hint = "Activate the second fjord rune before the hidden sky rune."
                    return True
                self.states[device_id] = True
                self.last_hint = "The three fjord runes are restored."
            elif device_id == "ragnarok-gravity-anchor":
                self.states[device_id] = (int(self.states[device_id]) + 1) % 3
                self.last_hint = f"Sanctum gravity anchor: {('dormant', 'attract', 'repel')[self.states[device_id]]}."
            elif device_id == "root-valve":
                if not ready(("fjord-rune-c", True)):
                    self.last_hint = "Restore all three fjord runes before opening the World Root current."
                    return True
                self.states[device_id] = not bool(self.states[device_id])
                self.last_hint = "World Root current opened." if self.states[device_id] else "World Root current closed."
            elif device_id == "sanctum-wheel":
                if not ready(("root-cradle", True)):
                    self.last_hint = "Seat the World Root in its cradle before aligning the Ragnarok wheel."
                    return True
                self.states[device_id] = (int(self.states[device_id]) + 1) % 4
                self.last_hint = f"Ragnarok wheel rotated to orientation {self.states[device_id]}."
            elif device_id == "hidden-aurora-receiver":
                if not ready(("root-cradle", True), ("sanctum-prism", True)):
                    self.last_hint = "Seat the World Root and illuminate the sanctum prism first."
                    return True
                self.states[device_id] = True
                self.last_hint = "Hidden aurora seal awakened."
            elif device_id == "sanctum-solo-switch":
                self.states[device_id] = True
                self.last_hint = "Solo release stored."
            else:
                return False
        self._refresh_campaign_mechanics()
        self._reveal_dependency_gated_devices()
        self._refresh_completion()
        return True

    def _campaign_root_stop_index(self, root: Mapping[str, Any]) -> int:
        """Return the authored stop reached by a physical root object, or -1 while travelling."""
        position = self.campaign_object_positions.get(str(root.get("id", "")))
        if not isinstance(position, (tuple, list)) or len(position) != 2:
            return -1
        stops = root.get("stops", ())
        if not isinstance(stops, (tuple, list)):
            return -1
        snap_radius = max(0.0, float(root.get("snap_radius", 34.0)))
        best_distance, selected = snap_radius, -1
        for index, stop in enumerate(stops):
            if not isinstance(stop, (tuple, list)) or len(stop) != 2:
                continue
            distance = math.hypot(float(position[0]) - float(stop[0]),
                                  float(position[1]) - float(stop[1]))
            if distance <= best_distance:
                best_distance, selected = distance, index
        return selected

    def _campaign_root_plate_occupied(self, root: Mapping[str, Any]) -> bool:
        """Test the linked root object's rectangle against its own authored cradle."""
        position = self.campaign_object_positions.get(str(root.get("id", "")))
        size = root.get("object_size")
        plate = root.get("plate_bounds")
        if (not isinstance(position, (tuple, list)) or len(position) != 2
                or not isinstance(size, (tuple, list)) or len(size) != 2
                or not isinstance(plate, (tuple, list)) or len(plate) != 4):
            return False
        x, y = float(position[0]), float(position[1])
        half_width, half_height = float(size[0]) / 2.0, float(size[1]) / 2.0
        left, top = float(plate[0]), float(plate[1])
        right, bottom = left + float(plate[2]), top + float(plate[3])
        return (
            x + half_width > left and x - half_width < right
            and y + half_height > top and y - half_height < bottom
        )

    @staticmethod
    def _campaign_light_segment(item: Mapping[str, Any]) -> dict[str, Any]:
        """Convert an editable light segment record into world-space beam data."""
        start = item.get("from", (0.0, 0.0))
        end = item.get("to", (0.0, 0.0))
        return {
            "from": (float(start[0]), float(start[1])),
            "to": (float(end[0]), float(end[1])),
            "colour": str(item.get("colour", "#ffffff")),
            "width": float(item.get("width", 6.0)),
            "harmful": False,
            "source": str(item.get("source", "Campaign light")),
        }

    def _apply_campaign_light_effects(self) -> None:
        """Evaluate authored state-driven optical effects without level branches."""
        effects = self.campaign_runtime.get("light_effects", ())
        for effect in effects if isinstance(effects, (list, tuple)) else ():
            if not isinstance(effect, Mapping):
                continue
            requirements = effect.get("when", ())
            ready = all(
                isinstance(requirement, Mapping)
                and _same_typed_state(
                    self.states.get(str(requirement.get("id", ""))),
                    requirement.get("state", True),
                )
                for requirement in requirements
            ) if isinstance(requirements, (list, tuple)) else True
            action = effect.get("action")
            if action == "derive_state":
                device_id = effect.get("device_id")
                if isinstance(device_id, str) and device_id in self.states:
                    self.states[device_id] = bool(ready)
            elif action == "append_segments" and ready:
                segments = effect.get("segments", ())
                if isinstance(segments, (list, tuple)):
                    self.beam_segments = (*self.beam_segments, *(
                        self._campaign_light_segment(item)
                        for item in segments if isinstance(item, Mapping)
                    ))

    def _refresh_campaign_mechanics(self) -> None:
        kind = self.campaign_runtime.get("kind")
        campaign_sources = {
            "tide lantern", "tide deflector",
            "World Tree lantern", "World Tree mirror",
            "Sanctum aurora lantern", "Ragnarok wheel",
            "vault lantern", "aurora prism wheel",
            "cyan aurora refraction", "amber aurora refraction",
        }
        self.beam_segments = tuple(
            item for item in self.beam_segments
            if item.get("source") not in campaign_sources
        )
        self._apply_campaign_light_effects()
        if kind == "aurora_vault":
            sequence = tuple(str(item) for item in self.campaign_runtime.get("beacon_sequence", ()))
            self.campaign_sequence_index = 0
            while (
                self.campaign_sequence_index < len(sequence)
                and self.states.get(sequence[self.campaign_sequence_index]) is True
            ):
                self.campaign_sequence_index += 1
        elif kind == "world_tree_roots":
            roots = self.campaign_root_objects
            west_root, east_root = roots.get("west"), roots.get("east")
            if west_root is not None and east_root is not None:
                west_stop = self._campaign_root_stop_index(west_root)
                east_stop = self._campaign_root_stop_index(east_root)
                west = self._campaign_root_plate_occupied(west_root)
                east = self._campaign_root_plate_occupied(east_root)
                self.states[str(west_root["id"])] = int(
                    west_stop == int(west_root.get("target_stop", 1))
                )
                self.states[str(east_root["id"])] = int(
                    east_stop == int(east_root.get("target_stop", 1))
                )
                self.states[str(west_root["plate_id"])] = west
                self.states[str(east_root["plate_id"])] = east
            else:
                west_target = float(self.campaign_runtime["west_weight_target"][0])
                east_target = float(self.campaign_runtime["east_weight_target"][0])
                west = self.campaign_positions["west"] >= west_target - 28.0
                east = self.campaign_positions["east"] >= east_target - 28.0
                self.states["west-root-weight"] = int(west)
                self.states["east-root-weight"] = int(east)
                self.states["west-root-plate"] = west
                self.states["east-root-plate"] = east
            mirror_requirements = self.campaign_runtime.get("mirror_requirements", ())
            mirror_aligned = (
                all(
                    _same_typed_state(self.states.get(str(requirement.get("id"))), requirement.get("state", True))
                    for requirement in mirror_requirements
                    if isinstance(requirement, Mapping)
                )
                if mirror_requirements else _same_typed_state(self.states.get("world-tree-mirror"), 2)
            )
            self.states["world-root-prism"] = bool(
                mirror_aligned
                and self.states.get("west-root-plate") is True
                and self.states.get("east-root-plate") is True
            )
            if mirror_aligned:
                self.beam_segments = (*self.beam_segments,
                    {"from": (2650.0, 205.0), "to": (4150.0, 335.0), "width": 5, "harmful": False, "source": "World Tree lantern", "colour": "#e8fbff"},
                    {"from": (4150.0, 335.0), "to": (4600.0, 335.0), "width": 5, "harmful": False, "source": "World Tree mirror", "colour": "#d9c7ff"})
        elif kind == "ragnarok_sanctum":
            root = self.campaign_root_objects.get("anchor")
            if root is not None:
                stop = self._campaign_root_stop_index(root)
                self.states[str(root["id"])] = int(
                    stop == int(root.get("target_stop", 1))
                )
                seated = self._campaign_root_plate_occupied(root)
                self.states[str(root["plate_id"])] = seated
            else:
                seated = self.campaign_positions["anchor"] >= float(self.campaign_runtime["anchor_target_x"]) - 1.0
                self.states["root-anchor"] = int(seated)
                self.states["root-cradle"] = seated
            aligned = _same_typed_state(self.states.get("sanctum-wheel"), 2) and seated
            self.states["sanctum-prism"] = bool(aligned)
            if aligned:
                self.beam_segments = (*self.beam_segments,
                    {"from": (2500.0, 205.0), "to": (4250.0, 330.0), "width": 5, "harmful": False, "source": "Sanctum aurora lantern", "colour": "#a7eaff"},
                    {"from": (4250.0, 330.0), "to": (4650.0, 330.0), "width": 5, "harmful": False, "source": "Ragnarok wheel", "colour": "#d9c7ff"})

    def _update_smoker_environment(self, actors: tuple[Any, ...], dt: float) -> None:
        """Advance the Level 17 smoker phase, directional currents and thermal warnings."""
        config = self.smoker_config
        if not config:
            return
        period = max(0.01, float(config.get("phase_period_seconds", 4.2)))
        active_seconds = max(0.0, min(period, float(config.get("phase_active_seconds", 1.8))))
        self.smoker_phase_elapsed += dt
        self.smoker_phase_active = (self.smoker_phase_elapsed % period) < active_seconds
        self.smoker_pressure_cooldown = max(0.0, self.smoker_pressure_cooldown - dt)
        self.smoker_pressure_pulse = max(0.0, self.smoker_pressure_pulse - dt)

        if self.smoker_pressure_warning > 0.0:
            self.smoker_pressure_warning = max(0.0, self.smoker_pressure_warning - dt)
            pressure_device_id = self.smoker_config.get("pressure_device_id") or "smoker-burst-valve"
            if self.smoker_pressure_warning <= 1e-9 and self.states.get(str(pressure_device_id)):
                origin = config.get("pressure_origin", (2180.0, 345.0))
                ox, oy = float(origin[0]), float(origin[1])
                radius = float(config.get("pressure_range", 720.0))
                half_angle = float(config.get("pressure_half_angle", 0.42))
                impulse = float(config.get("pressure_impulse", 320.0))
                for actor in actors:
                    dx, dy = float(actor.center_x) - ox, float(actor.center_y) - oy
                    distance = math.hypot(dx, dy)
                    if distance <= radius and (distance < 1.0 or dx / distance >= math.cos(half_angle)):
                        actor.vx = max(-360.0, min(360.0, float(actor.vx) + impulse))
                self.smoker_pressure_pulse = float(config.get("pulse_seconds", 0.26))
                self.smoker_pressure_cooldown = float(config.get("pressure_cooldown_seconds", 1.8))
                self.last_hint = "SMOKER PRESSURE BURST — clear the pulse lane."

        for region in config.get("current_regions", ()):
            region_period = max(0.01, float(region.get("phase_period_seconds", period)))
            region_active_seconds = max(0.0, min(
                region_period, float(region.get("phase_active_seconds", active_seconds))
            ))
            phase_active = (
                (self.smoker_phase_elapsed % region_period) < region_active_seconds
                if region.get("phase_gated") else True
            )
            device_active = (
                _same_typed_state(self.states.get(str(region.get("device_id"))), region.get("device_value", True))
                if region.get("device_id") else True
            )
            active = phase_active and device_active
            if not active:
                continue
            x, y = float(region["x"]), float(region["y"])
            width, height = float(region["w"]), float(region["h"])
            for actor in actors:
                if (actor.x < x + width and actor.x + actor.width > x
                        and actor.y < y + height and actor.y + actor.height > y):
                    actor.vx = max(-300.0, min(300.0, float(actor.vx) + float(region["vx"]) * dt))
                    actor.vy = max(-260.0, min(260.0, float(actor.vy) + float(region["vy"]) * dt))

        warnings = []
        for actor_index, actor in enumerate(actors):
            for field in config.get("thermal_fields", ()):
                field_id = str(field["id"])
                key = field_id if actor_index == 0 else f"player{actor_index + 1}:{field_id}"
                field_period = max(0.01, float(field.get("phase_period_seconds", period)))
                field_active_seconds = max(0.0, min(
                    field_period, float(field.get("phase_active_seconds", active_seconds))
                ))
                phase_active = (
                    (self.smoker_phase_elapsed % field_period) < field_active_seconds
                    if field.get("phase_gated") else True
                )
                device_active = (
                    _same_typed_state(self.states.get(str(field.get("device_id"))), field.get("device_value", True))
                    if field.get("device_id") else True
                )
                active = phase_active and device_active
                if not active:
                    self.smoker_thermal_exposure[key] = 0.0
                    self.smoker_thermal_warned.discard(key)
                    continue
                x, y = float(field["x"]), float(field["y"])
                width, height = float(field["w"]), float(field["h"])
                overlaps = (actor.x < x + width and actor.x + actor.width > x
                            and actor.y < y + height and actor.y + actor.height > y)
                limit = float(field.get("warning_seconds", 7.0))
                elapsed = self.smoker_thermal_exposure.get(key, 0.0)
                if overlaps:
                    elapsed = min(limit, elapsed + dt)
                    if elapsed >= limit and key not in self.smoker_thermal_warned:
                        self.smoker_thermal_warned.add(key)
                        warnings.append("THERMAL EXPOSURE LIMIT — leave the field to recover.")
                else:
                    recovery = max(0.01, float(field.get("recovery_seconds", 4.5)))
                    elapsed = max(0.0, elapsed - limit / recovery * dt)
                    if elapsed <= 1e-9:
                        self.smoker_thermal_warned.discard(key)
                self.smoker_thermal_exposure[key] = elapsed
        self.smoker_thermal_warning = " ".join(warnings)
        self.thermal_warning = self.smoker_thermal_warning
        self.states["smoker-thermal-relay"] = bool(self.smoker_phase_active)

    def _update_campaign_environment(self, actors: tuple[Any, ...], dt: float) -> None:
        """Refresh campaign-derived outputs after shared physics moves authored objects.

        Root weights and anchors are no longer advanced by a timer here. Their
        positions are owned by Game.MovableObjectSet and published through
        set_movable_object_stops(), which keeps collision, gates and checkpoints
        consistent with the physical objects shown on the canvas.
        """
        fan = self.campaign_runtime.get("rotating_fan")
        if isinstance(fan, Mapping):
            device_id = str(fan.get("device_id", self.campaign_runtime.get("fan_device", "crosswind-fan")))
            cycle = max(2, int(fan.get("orientation_cycle", self.campaign_runtime.get("fan_cycle", 4))))
            orientation = int(self.states.get(device_id, self.campaign_runtime.get("fan_orientation", 1))) % cycle
            target_orientation = int(self.campaign_runtime.get("fan_orientation", 1)) % cycle
            angle = (orientation - target_orientation) * (2.0 * math.pi / cycle)
            direction_x, direction_y = math.cos(angle), math.sin(angle)
            radius = max(1.0, float(fan.get("range", 560.0)))
            half_angle = max(0.01, min(math.pi, float(fan.get("half_angle", 0.55))))
            acceleration = max(0.0, float(fan.get("acceleration", 155.0)))
            threshold = math.cos(half_angle)
            for actor in actors:
                ax = float(getattr(actor, "center_x", getattr(actor, "x", 0.0)))
                ay = float(getattr(actor, "center_y", getattr(actor, "y", 0.0)))
                dx, dy = ax - float(fan.get("x", 0.0)), ay - float(fan.get("y", 0.0))
                distance = math.hypot(dx, dy)
                if distance <= radius and (distance <= 1.0 or (dx * direction_x + dy * direction_y) / distance >= threshold):
                    actor.vx = max(-360.0, min(360.0, float(actor.vx) + direction_x * acceleration * dt))
                    actor.vy = max(-300.0, min(300.0, float(actor.vy) + direction_y * acceleration * dt))
        if self.campaign_runtime.get("kind") in {
            "aurora_vault", "world_tree_roots", "ragnarok_sanctum",
            "spore_garden_sequence", "kelp_cathedral_sequence",
        }:
            self._refresh_campaign_mechanics()

    def interact_from_shade(
        self, device_id: str, actor: Mapping[str, Any] | None,
    ) -> bool:
        """Apply a recorded shade interaction only to explicitly opted-in devices."""
        if actor is None or device_id not in self.shade_interactions:
            return False
        device = next((item for item in self.devices if item.id == device_id), None)
        if device is None:
            return False
        try:
            x, y = float(actor["x"]), float(actor["y"])
            width, height = float(actor["width"]), float(actor["height"])
        except (KeyError, TypeError, ValueError):
            return False
        if not all(math.isfinite(value) for value in (x, y, width, height)) or width <= 0 or height <= 0:
            return False
        if math.hypot(x + width / 2 - device.x, y + height / 2 - device.y) > device.interaction_radius:
            return False
        if any(
            not _same_typed_state(self._dependency_state(str(requirement["id"])), requirement.get("state", True))
            for requirement in device.requires
        ):
            return False
        next_state = next(
            (item.get("state", True) for item in self.shade_plates if item.get("device_id") == device_id),
            True,
        )
        self.states[device_id] = next_state
        self._reveal_dependency_gated_devices()
        self._schedule_device_transitions(device_id, next_state)
        self._arm_boss_station(device_id, next_state)
        if self.kind in {"sequence_devices", "complete_sequence"} and not self.completed:
            self._record_sequence_state(device_id, next_state)
        else:
            self._refresh_completion()
        self.last_interaction_id = device_id
        self.last_hint = f"{device.label} activated by the recorded shade"
        return True

    def update_shade_occupancy(self, actors: Any = None) -> None:
        """Drive authored plate states from shade actors, never live divers."""
        candidates = (
            (actors,) if isinstance(actors, Mapping)
            else tuple(item for item in (actors or ()) if isinstance(item, Mapping))
        )
        for plate in self.shade_plates:
            device_id = str(plate.get("device_id", ""))
            if device_id not in self.states:
                continue
            try:
                px, py = float(plate["x"]), float(plate["y"])
                pw, ph = float(plate["w"]), float(plate["h"])
                active = plate.get("active_state", True)
                inactive = plate.get("inactive_state", False)
            except (KeyError, TypeError, ValueError):
                continue
            occupied = any(
                float(actor.get("x", 0.0)) < px + pw
                and float(actor.get("x", 0.0)) + float(actor.get("width", 0.0)) > px
                and float(actor.get("y", 0.0)) < py + ph
                and float(actor.get("y", 0.0)) + float(actor.get("height", 0.0)) > py
                for actor in candidates
            )
            next_state = active if occupied else inactive
            if not _same_typed_state(self.states.get(device_id), next_state):
                self.states[device_id] = next_state
                self._refresh_completion()
    def update_floes(self, *args: Any, **kwargs: Any) -> None: return None
