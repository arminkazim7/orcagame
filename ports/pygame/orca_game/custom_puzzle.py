"""Small data-driven objective adapter for v1 custom levels."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Mapping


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
    auto_reset_seconds: float = 0.0



@dataclass(frozen=True, slots=True)
class CustomEchoSurface:
    id: str
    x: float
    y: float
    width: float
    height: float
    material: str


class CustomLevelPuzzle:
    """Implements the puzzle surface consumed by Game without campaign mechanics."""

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0, devices=(), movable_object_ids=(), echo_surfaces=(), sonar_range: float = 800.0, boss_station: Mapping[str, Any] | None = None) -> None:
        self.objective = dict(objective)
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
        self.completed = self.kind == "reach_exit" or (
            self.kind == "defeat_all_enemies" and self.enemy_remaining == 0
        )
        self.last_hint = ""
        self.last_interaction_id = None
        self.devices = tuple(CustomPuzzleDevice(
            id=str(device["id"]), label=str(device.get("label", device["id"])),
            x=float(device["x"]), y=float(device["y"]),
            initial_state=device.get("initial_state", False),
            required=bool(device.get("required", True)),
            interaction_radius=float(device.get("interaction_radius", 112)),
            requires=tuple(dict(item) for item in device.get("requires", [])),
            hidden=bool(device.get("hidden", False)),
            shootable=bool(device.get("shootable", False)),
            auto_reset_seconds=max(0.0, float(device.get("auto_reset_seconds", 0.0))),
        ) for device in devices)
        self.states: dict[str, Any] = {device.id: device.initial_state for device in self.devices}
        self.initial_states: dict[str, Any] = dict(self.states)
        self.device_transition_remaining: dict[str, float] = {}
        if self.kind == "complete_devices":
            self.completed = self._required_devices_complete()
        self.movable_object_ids = frozenset(str(item) for item in movable_object_ids)
        self.movable_object_stops: dict[str, int] = {}
        self.revealed: set[str] = set()
        self.sonar_range = max(1.0, float(sonar_range))
        self.boss_station = dict(boss_station or {})
        self.boss_window_remaining = 0.0
        self.boss_cooldown_remaining = 0.0
        self.echo_surfaces = tuple(CustomEchoSurface(
            id=str(item["id"]), x=float(item["x"]), y=float(item["y"]),
            width=float(item["w"]), height=float(item["h"]), material=str(item["material"]),
        ) for item in echo_surfaces)
        self.revealed_surfaces: set[str] = set()
        self.last_echoes: tuple[tuple[str, str, float], ...] = ()
        self._nearest_device: CustomPuzzleDevice | None = None
        self.definition: dict[str, Any] = {"title": "Custom level objective"}
        self.light_obstacles: tuple[Any, ...] = ()
        self.beam_segments: tuple[Any, ...] = ()
        self.thermal_warning = False
        self.player_is_riding_floe = False
        self.gate_blocked = False
        self.floe_transform = None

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
                self.states.get(device_id) == expected
                for device_id, expected in self.required_states
            )
            return solved, total
        if self.kind == "sequence_devices":
            return self.sequence_index, len(self.sequence_steps)
        return (1, 1) if self.completed else (0, 1)

    def _required_devices_complete(self) -> bool:
        return bool(self.required_states) and all(
            self.states.get(device_id) == expected
            for device_id, expected in self.required_states
        )

    def _refresh_completion(self) -> None:
        if self.kind == "complete_devices":
            self.completed = self._required_devices_complete()
        elif self.kind == "sequence_devices":
            self.completed = bool(self.sequence_steps) and self.sequence_index >= len(self.sequence_steps)

    def _reset_sequence_devices(self) -> None:
        for device_id, _ in self.sequence_steps:
            if device_id in self.initial_states:
                self.states[device_id] = self.initial_states[device_id]

    def set_movable_object_stops(self, stops: Mapping[str, int]) -> None:
        """Publish current nearest authored stop indices for dependency checks."""
        self.movable_object_stops = {
            str(object_id): int(stop_index)
            for object_id, stop_index in stops.items()
            if str(object_id) in self.movable_object_ids
        }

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

    def update(self, dt: float = 0.0, *args: Any, **kwargs: Any) -> None:
        """Advance device transitions and sequence deadlines on simulation time."""
        delta = max(0.0, float(dt))
        self.boss_window_remaining = max(0.0, self.boss_window_remaining - delta)
        self.boss_cooldown_remaining = max(0.0, self.boss_cooldown_remaining - delta)
        for device_id, remaining in tuple(self.device_transition_remaining.items()):
            remaining = max(0.0, remaining - delta)
            if remaining > 0.0:
                self.device_transition_remaining[device_id] = remaining
                continue
            self.device_transition_remaining.pop(device_id, None)
            self.states[device_id] = self.initial_states[device_id]
            if self.kind == "sequence_devices" and any(
                step_id == device_id for step_id, _ in self.sequence_steps[self.sequence_index:]
            ):
                self.sequence_index = 0
                self.sequence_remaining = 0.0
                self._reset_sequence_devices()
                self.sequence_failed = True
            self._refresh_completion()
            self.last_hint = f"{device_id} returned to its initial state."

        if self.kind != "sequence_devices" or self.completed or self.sequence_timeout <= 0:
            return
        if self.sequence_remaining <= 0:
            return
        self.sequence_remaining = max(0.0, self.sequence_remaining - delta)
        if self.sequence_remaining == 0:
            self.sequence_index = 0
            self._reset_sequence_devices()
            self.sequence_failed = True
            self.last_hint = "Puzzle sequence timed out. Start the sequence again."

    def _record_sequence_interaction(self, device_id: str) -> None:
        if self.kind != "complete_sequence" or self.completed or not self.sequence_steps:
            return
        expected_id, expected_state = self.sequence_steps[self.sequence_index]
        if device_id == expected_id and self.states.get(device_id) == expected_state:
            self.sequence_index += 1
            self.sequence_elapsed = 0.0
            if self.sequence_index >= len(self.sequence_steps):
                self.completed = True
                self.last_hint = "Puzzle sequence complete."
            else:
                self.last_hint = f"Correct. Next: {self.sequence_steps[self.sequence_index][0]}."
            return
        self.sequence_index = 0
        self.sequence_elapsed = 0.0
        first_id, first_state = self.sequence_steps[0]
        if device_id == first_id and self.states.get(device_id) == first_state:
            self.sequence_index = 1
            if len(self.sequence_steps) == 1:
                self.completed = True
                self.last_hint = "Puzzle sequence complete."
            else:
                self.last_hint = f"Sequence started. Next: {self.sequence_steps[1][0]}."
        else:
            self.last_hint = "Wrong device or state. Sequence reset."

    def sonar(self, actor: Any, *args: Any, **kwargs: Any) -> tuple[str, ...]:
        origin_x, origin_y = float(actor.center_x), float(actor.center_y)
        newly_revealed = []
        for device in self.devices:
            if not device.hidden or device.id in self.revealed:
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
        if echoes:
            self.last_hint = "Sonar returns: " + ", ".join(
                f"{material} ({round(distance)}px)" for _, material, distance in echoes
            ) + "."
        elif newly_revealed:
            self.last_hint = "Sonar reveals " + ", ".join(newly_revealed) + "."
        else:
            self.last_hint = "Sonar sweep complete. No echo surfaces in range."
        if self.boss_station:
            station = self.boss_station
            distance = math.hypot(
                origin_x - float(station["x"]),
                origin_y - float(station["y"]),
            )
            if distance <= float(station["radius"]):
                requirements_met = all(
                    self.states.get(str(item["id"])) == item.get("state", True)
                    for item in station.get("requires", ())
                )
                if not requirements_met:
                    self.last_hint = "The guardian station is still locked by the puzzle."
                elif self.boss_cooldown_remaining > 0:
                    self.last_hint = "The guardian station is recharging."
                else:
                    self.boss_window_remaining = float(station["window_seconds"])
                    self.boss_cooldown_remaining = float(station["cooldown_seconds"])
                    self.last_hint = "GUARDIAN WEAKNESS WINDOW OPEN — fire now."
        return tuple(newly_revealed)
    def update_boss_station(self, *args: Any, **kwargs: Any) -> None: return None
    def is_boss_vulnerable(self, *args: Any, **kwargs: Any) -> bool:
        return not self.boss_station or self.boss_window_remaining > 0.0
    def emit_call(self, *args: Any, **kwargs: Any) -> None: return None
    def update_environment(self, *args: Any, **kwargs: Any) -> None: return None
    def update_entities_current(self, *args: Any, **kwargs: Any) -> None: return None
    def update_companion(self, *args: Any, **kwargs: Any) -> None: return None
    def update_anchor(self, *args: Any, **kwargs: Any) -> bool: return False
    def nearest(self, actor: Any, *args: Any, **kwargs: Any) -> None:
        candidates = [
            device for device in self.devices
            if (not device.hidden or device.id in self.revealed)
            and (device.x - float(actor.x)) ** 2
            + (device.y - float(actor.y)) ** 2
            <= device.interaction_radius ** 2
        ]
        self._nearest_device = min(
            candidates,
            key=lambda device: (device.x - float(actor.x)) ** 2
            + (device.y - float(actor.y)) ** 2,
            default=None,
        )
        self.last_hint = (
            f"Interact: {self._nearest_device.label}"
            if self._nearest_device else ""
        )

    def interact(self, actor: Any = None, *args: Any, **kwargs: Any) -> str:
        device = getattr(self, "_nearest_device", None)
        if device is None and actor is not None:
            self.nearest(actor)
            device = getattr(self, "_nearest_device", None)
        if device is None:
            return "There is no puzzle device within reach."
        unmet = [
            dependency for dependency in device.requires
            if self._dependency_state(str(dependency["id"])) != dependency.get("state", True)
        ]
        if unmet:
            return "This device is still locked by another puzzle mechanism."
        device_id = device.id
        current = self.states.get(device_id, False)
        next_state = not current if isinstance(current, bool) else int(current) + 1
        self.states[device_id] = next_state
        device_spec = next(item for item in self.devices if item.id == device_id)
        if device_spec.auto_reset_seconds > 0:
            self.device_transition_remaining[device_id] = device_spec.auto_reset_seconds
        else:
            self.device_transition_remaining.pop(device_id, None)
        if self.kind == "sequence_devices" and not self.completed:
            expected_id, expected_state = self.sequence_steps[self.sequence_index]
            if device_id == expected_id and next_state == expected_state:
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
                self.sequence_index = 1 if device_id == first_id and next_state == first_state else 0
                self.sequence_remaining = self.sequence_timeout if self.sequence_index and self.sequence_timeout > 0 else 0.0
                self._reset_sequence_devices()
                if self.sequence_index == 1:
                    self.states[first_id] = first_state
                self.sequence_failed = True
                self.last_hint = "Wrong sequence step. Sequence restarted."
        else:
            self._refresh_completion()
            self.last_hint = f"{device.label} activated"
        self.last_interaction_id = device_id
        return self.last_hint
    def interact_from_shade(self, *args: Any, **kwargs: Any) -> str: return self.interact(*args, **kwargs)
    def update_shade_occupancy(self, *args: Any, **kwargs: Any) -> None: return None
    def update_floes(self, *args: Any, **kwargs: Any) -> None: return None
