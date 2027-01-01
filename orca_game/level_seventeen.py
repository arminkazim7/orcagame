"""Hadal Depths Dive 2: Black Smoker Fields puzzle and environmental hazards.

Requirements: OG-L17-001, OG-L17-002, OG-L17-003, OG-L17-004.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .models import Player


@dataclass(slots=True)
class LevelSeventeenDevice:
    """Mutable world-space prop for the pressure-reactive basalt core."""

    id: str
    x: float
    y: float
    label: str
    hidden: bool = False
    external: bool = False
    shootable: bool = False


LEVEL_SEVENTEEN_REQUIRED = (
    ("hidden-smoker-receiver", True),
    ("west-basalt-baffle", 2),
    ("smoker-burst-valve", True),
    ("smoker-core", 1),
    ("smoker-cradle", True),
    ("east-basalt-baffle", 3),
    ("smoker-regulator", True),
)
LEVEL_SEVENTEEN_STATE_TYPES = {
    "hidden-smoker-receiver": bool,
    "west-basalt-baffle": int,
    "smoker-burst-valve": bool,
    "smoker-core": int,
    "smoker-cradle": bool,
    "east-basalt-baffle": int,
    "smoker-regulator": bool,
    "smoker-thermal-relay": bool,
}
LEVEL_SEVENTEEN_INTEGER_STATE_RANGES = {
    "west-basalt-baffle": range(4),
    "smoker-core": range(2),
    "east-basalt-baffle": range(4),
}


class LevelSeventeenPuzzle:
    """Reveal the smoker receiver, align baffles and propel the basalt core."""

    interaction_radius = 112.0
    sonar_range = 850.0
    phase_period_seconds = 4.2
    phase_active_seconds = 1.8
    resume_state_fields = (
        "elapsed_phase_seconds", "phase_active", "pressure_warning_seconds",
        "pressure_pulse_seconds", "pressure_cooldown_seconds", "core_vx", "core_vy",
        "thermal_exposure", "thermal_warned", "thermal_warning", "revealed",
    )
    enemy_pressure_burst = {
        "x": 2180.0, "y": 345.0, "radius": 720.0,
        "direction": (1.0, 0.0), "half_angle": 0.42, "strength": 320.0,
    }

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "hidden-smoker-receiver": False,
            "west-basalt-baffle": 0,
            "smoker-burst-valve": False,
            "smoker-core": 0,
            "smoker-cradle": False,
            "east-basalt-baffle": 0,
            "smoker-regulator": False,
            "smoker-thermal-relay": False,
        }
        self.devices = (
            LevelSeventeenDevice("hidden-smoker-receiver", 760, 335, "Hidden smoker receiver", hidden=True),
            LevelSeventeenDevice("west-basalt-baffle", 1500, 335, "Turn the western basalt baffle"),
            LevelSeventeenDevice("smoker-burst-valve", 2180, 345, "Fire the basalt pressure burst"),
            LevelSeventeenDevice("smoker-core", 2500, 345, "Guide the basalt core through the pulse lane"),
            LevelSeventeenDevice("smoker-cradle", 2840, 345, "Basalt smoker cradle"),
            LevelSeventeenDevice("east-basalt-baffle", 3600, 335, "Turn the eastern basalt baffle"),
            LevelSeventeenDevice("smoker-regulator", 4250, 330, "Stabilize the smoker regulator"),
            LevelSeventeenDevice("smoker-thermal-relay", 2650, 335, "Smoker thermal relay", external=True),
        )
        self.revealed: set[str] = set()
        self.nearby: LevelSeventeenDevice | None = None
        self.last_hint = ""
        self.elapsed_phase_seconds = 0.0
        self.phase_active = True
        self.pressure_warning_seconds = 0.0
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.core_vx = 0.0
        self.core_vy = 0.0
        self.thermal_exposure = {"smoker-hot-plume": 0.0, "smoker-cooling-current": 0.0}
        self.thermal_warned: set[str] = set()
        self.thermal_warning = ""

    @property
    def core(self) -> LevelSeventeenDevice:
        return next(item for item in self.devices if item.id == "smoker-core")

    @staticmethod
    def _matches_state(actual: object, expected: bool | int) -> bool:
        """Keep boolean device states distinct from integer baffle/core states."""
        return type(actual) is type(expected) and actual == expected

    @classmethod
    def validate_puzzle_state(cls, value: object) -> bool:
        if not isinstance(value, dict) or set(value) != set(LEVEL_SEVENTEEN_STATE_TYPES):
            return False
        for key, expected_type in LEVEL_SEVENTEEN_STATE_TYPES.items():
            state = value[key]
            if type(state) is not expected_type:
                return False
            if key in LEVEL_SEVENTEEN_INTEGER_STATE_RANGES and state not in LEVEL_SEVENTEEN_INTEGER_STATE_RANGES[key]:
                return False
        return True

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_SEVENTEEN_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(
                self._matches_state(self.states[key], expected)
                for key, expected in LEVEL_SEVENTEEN_REQUIRED
            ),
            len(LEVEL_SEVENTEEN_REQUIRED),
        )

    def _requirements_met(self, key: str) -> bool:
        dependencies = {
            "west-basalt-baffle": ("hidden-smoker-receiver", True),
            "smoker-burst-valve": ("west-basalt-baffle", 2),
            "smoker-core": ("smoker-burst-valve", True),
            "east-basalt-baffle": ("smoker-cradle", True),
            "smoker-regulator": ("east-basalt-baffle", 3),
        }
        requirement = dependencies.get(key)
        if key == "smoker-core":
            return (
                self._matches_state(self.states["west-basalt-baffle"], 2)
                and self._matches_state(self.states["smoker-burst-valve"], True)
            )
        return requirement is None or self._matches_state(
            self.states[requirement[0]], requirement[1]
        )

    def _blocked_hint(self, key: str) -> str:
        return {
            "west-basalt-baffle": "Use sonar to find and wake the hidden smoker receiver before turning the western baffle.",
            "smoker-burst-valve": "Align the western basalt baffle before firing the pressure burst.",
            "smoker-core": "Align the western basalt baffle and fire the pressure burst before guiding the core through the pulse lane.",
            "east-basalt-baffle": "Seat the basalt core in its cradle before turning the eastern baffle.",
            "smoker-regulator": "Align the eastern basalt baffle before stabilizing the regulator.",
        }.get(key, "The smoker field is not ready.")

    def nearest(self, player: Player) -> LevelSeventeenDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.hidden and device.id not in self.revealed:
                continue
            if device.external or device.id == "smoker-cradle":
                continue
            if device.id == "smoker-core" and self._matches_state(self.states["smoker-core"], 1):
                continue
            if device.id == "smoker-regulator" and self._matches_state(self.states["smoker-regulator"], True):
                continue
            if device.id == "west-basalt-baffle" and self._matches_state(self.states[device.id], 2):
                continue
            if device.id == "east-basalt-baffle" and self._matches_state(self.states[device.id], 3):
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Reveal the smoker receiver, align both basalt baffles and stabilize the smoker regulator."
            return self.last_hint
        key = device.id
        if not self._requirements_met(key):
            self.last_hint = self._blocked_hint(key)
            return self.last_hint
        if key == "smoker-core":
            self.last_hint = "The basalt core is pressure-reactive. Stand to its left and swim into it after firing the smoker burst."
        elif key == "hidden-smoker-receiver":
            self.states[key] = True
            self.last_hint = "HIDDEN SMOKER RECEIVER AWAKENED — the western baffle is unlocked."
        elif key == "west-basalt-baffle":
            orientation = self.states[key]
            if type(orientation) is not int or orientation not in range(4):
                orientation = 0
            self.states[key] = (orientation + 1) % 4
            self.last_hint = "Western basalt baffle aligned." if self._matches_state(self.states[key], 2) else f"Western baffle orientation {self.states[key]}; align it to 2."
        elif key == "smoker-burst-valve":
            current = self.states[key] if type(self.states[key]) is bool else False
            self.states[key] = not current
            if self._matches_state(self.states[key], True) and self.pressure_cooldown_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.35
            elif not self.states[key]:
                self.pressure_warning_seconds = 0.0
            self.last_hint = ("SMOKER PRESSURE WARNING — clear the pulse lane."
                              if self._matches_state(self.states[key], True) else "SMOKER BURST VALVE CLOSED — the pulse lane is quiet.")
        elif key == "east-basalt-baffle":
            orientation = self.states[key]
            if type(orientation) is not int or orientation not in range(4):
                orientation = 0
            self.states[key] = (orientation + 1) % 4
            self.last_hint = "Eastern basalt baffle aligned." if self._matches_state(self.states[key], 3) else f"Eastern baffle orientation {self.states[key]}; align it to 3."
        elif key == "smoker-regulator":
            self.states[key] = True
            self.last_hint = "SMOKER REGULATOR STABILIZED — the abyss gate is open."
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        distance = math.hypot(player.center_x - 760.0, player.center_y - 335.0)
        if distance <= self.sonar_range and not self._matches_state(self.states["hidden-smoker-receiver"], True):
            self.revealed.add("hidden-smoker-receiver")
            self.last_hint = "SONAR REVEAL — Hidden smoker receiver detected."
        else:
            self.last_hint = "Sonar traces the repeating smoker pulse through the basalt fields."
        return tuple(self.revealed)

    @staticmethod
    def _inside_cone(
        origin_x: float, origin_y: float, target_x: float, target_y: float,
        *, radius: float, half_angle: float, direction: tuple[float, float],
    ) -> bool:
        dx, dy = target_x - origin_x, target_y - origin_y
        distance = math.hypot(dx, dy)
        if distance > radius:
            return False
        direction_length = math.hypot(*direction)
        if direction_length <= 1e-9:
            return False
        return distance < 1 or (
            dx * direction[0] + dy * direction[1]
        ) / (distance * direction_length) >= math.cos(half_angle)

    def _fire_pressure_burst(self, player: Player | tuple[Player, ...] | None) -> None:
        burst = self.enemy_pressure_burst
        self.pressure_pulse_seconds = 0.26
        actors = player if isinstance(player, (tuple, list)) else ((player,) if player is not None else ())
        for actor in actors:
            if self._inside_cone(
                burst["x"], burst["y"], actor.center_x, actor.center_y,
                radius=burst["radius"], half_angle=burst["half_angle"],
                direction=burst["direction"],
            ):
                actor.vx = max(-360.0, min(360.0, actor.vx + burst["strength"]))
        if self._inside_cone(
            burst["x"], burst["y"], self.core.x, self.core.y,
            radius=burst["radius"], half_angle=burst["half_angle"],
            direction=burst["direction"],
        ):
            self.core_vx = max(-360.0, min(360.0, self.core_vx + burst["strength"]))
        self.pressure_cooldown_seconds = 1.8
        self.last_hint = "PRESSURE BURST — the basalt core is moving through the pulse lane."

    def _sync_cradle(self) -> None:
        self.states["smoker-cradle"] = (
            self.core.x > 2758 and abs(self.core.y - 345) < 49
        )
        at_authored_stop = math.hypot(self.core.x - 2840, self.core.y - 345) <= 34
        self.states["smoker-core"] = 1 if at_authored_stop else 0
        if at_authored_stop:
            self.core.x, self.core.y = 2840.0, 345.0
            self.core_vx = self.core_vy = 0.0

    def _update_thermal(self, dt: float, players: Player | tuple[Player, ...] | None) -> None:
        hot_active = self.phase_active
        cooling_active = self._matches_state(self.states["smoker-burst-valve"], True)
        relay_temperature = 58.0 if hot_active else 0.0
        was_active = self._matches_state(self.states["smoker-thermal-relay"], True)
        self.states["smoker-thermal-relay"] = relay_temperature >= (30.0 if was_active else 45.0)

        fields = (
            ("smoker-hot-plume", (2380, 270, 520, 185), hot_active, 7.0, 4.5),
            ("smoker-cooling-current", (2940, 270, 430, 185), cooling_active, 11.0, 5.0),
        )
        actors = players if isinstance(players, (tuple, list)) else ((players,) if players is not None else ())
        warnings = []
        for player_index in range(2):
            actor = actors[player_index] if player_index < len(actors) else None
            for field_id, (x, y, width, height), active, max_exposure, recovery in fields:
                key = field_id if player_index == 0 else f"player2:{field_id}"
                if not active or actor is None:
                    self.thermal_exposure[key] = 0.0
                    self.thermal_warned.discard(key)
                    continue
                overlaps = (actor.x < x + width and actor.x + actor.width > x
                            and actor.y < y + height and actor.y + actor.height > y)
                elapsed = self.thermal_exposure.get(key, 0.0)
                if overlaps:
                    elapsed = min(max_exposure, elapsed + dt)
                    if elapsed >= max_exposure and key not in self.thermal_warned:
                        self.thermal_warned.add(key)
                        warnings.append(
                            ("PLAYER 2 — " if player_index == 1 else "")
                            + "THERMAL EXPOSURE LIMIT — leave the field to recover."
                        )
                else:
                    elapsed = max(0.0, elapsed - max_exposure / recovery * dt)
                    if elapsed == 0:
                        self.thermal_warned.discard(key)
                self.thermal_exposure[key] = elapsed
        self.thermal_warning = " ".join(warnings)

    def update(self, delta_time: float, player: Player | tuple[Player, ...] | None = None) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        actors = player if isinstance(player, (tuple, list)) else ((player,) if player is not None else ())
        self.elapsed_phase_seconds = (self.elapsed_phase_seconds + step) % self.phase_period_seconds
        self.phase_active = self.elapsed_phase_seconds < self.phase_active_seconds
        self.pressure_cooldown_seconds = max(0.0, self.pressure_cooldown_seconds - step)
        if self.pressure_cooldown_seconds <= 1e-9:
            self.pressure_cooldown_seconds = 0.0
        if self.pressure_warning_seconds > 0:
            self.pressure_warning_seconds = max(0.0, self.pressure_warning_seconds - step)
            if self.pressure_warning_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.0
                if self._matches_state(self.states["smoker-burst-valve"], True):
                    self._fire_pressure_burst(actors)
        self.pressure_pulse_seconds = max(0.0, self.pressure_pulse_seconds - step)

        # Both active divers receive the same authored current fields.
        current_regions = (
            (self._matches_state(self.states["west-basalt-baffle"], 2), 1320, 280, 560, 180, 95, -8),
            (self.phase_active, 2440, 280, 440, 180, 105, 0),
            (self._matches_state(self.states["east-basalt-baffle"], 3), 3340, 280, 560, 180, 90, 8),
        )
        for actor in actors:
            for active, x, y, width, height, vx, vy in current_regions:
                if active and actor.x < x + width and actor.x + actor.width > x and actor.y < y + height and actor.y + actor.height > y:
                    actor.vx = max(-300.0, min(300.0, actor.vx + vx * step))
                    actor.vy = max(-260.0, min(260.0, actor.vy + vy * step))

        # The active smoker pulse lane pushes its linked core; either diver can
        # add swimming momentum when approaching it from the left.
        if (self.phase_active and self._matches_state(self.states["west-basalt-baffle"], 2)
                and self._matches_state(self.states["smoker-burst-valve"], True)
                and self.core.x + 28 > 2440 and self.core.x - 28 < 2880
                and self.core.y + 23 > 280 and self.core.y - 23 < 460):
            self.core_vx = max(-360.0, min(360.0, self.core_vx + 105.0 * step))
        if (self._matches_state(self.states["smoker-burst-valve"], True)
                and self._matches_state(self.states["smoker-core"], 0)):
            for actor in actors:
                overlaps = (actor.x < self.core.x + 28 and actor.x + actor.width > self.core.x - 28
                            and actor.y < self.core.y + 23 and actor.y + actor.height > self.core.y - 23)
                if overlaps and actor.center_x < self.core.x and actor.vx > 0:
                    self.core_vx = max(-220.0, min(220.0, self.core_vx + actor.vx * step * 1.15))

        if self.core_vx or self.core_vy:
            next_x = self.core.x + self.core_vx * step
            next_y = self.core.y + self.core_vy * step
            self.core.x = max(2440.0, min(2840.0, next_x))
            self.core.y = max(295.0, min(425.0, next_y))
            damping = math.exp(-0.9 * step)
            self.core_vx *= damping
            self.core_vy *= damping
            if self.core.x != next_x or self.core.y != next_y or math.hypot(self.core_vx, self.core_vy) < 8:
                self.core_vx = self.core_vy = 0.0
        self._sync_cradle()
        self._update_thermal(step, actors)

    def resume_state(self) -> dict[str, object]:
        """Persist the linked core position and deterministic SURGE/QUIET phase."""
        return {
            "version": 1,
            "core_position": [self.core.x, self.core.y],
            "elapsed_phase_seconds": self.elapsed_phase_seconds,
        }

    @classmethod
    def validate_resume_state(cls, value: object) -> bool:
        if not isinstance(value, dict) or set(value) != {
            "version", "core_position", "elapsed_phase_seconds",
        }:
            return False
        if type(value.get("version")) is not int or value["version"] != 1:
            return False
        position = value.get("core_position")
        if (not isinstance(position, list) or len(position) != 2
                or any(type(item) not in (int, float) or not math.isfinite(item) for item in position)
                or not 2440.0 <= position[0] <= 2840.0
                or not 295.0 <= position[1] <= 425.0):
            return False
        elapsed = value.get("elapsed_phase_seconds")
        return (
            type(elapsed) in (int, float) and math.isfinite(elapsed)
            and 0.0 <= elapsed < cls.phase_period_seconds
        )

    def restore_resume_state(self, value: dict[str, object]) -> None:
        if not self.validate_resume_state(value):
            raise ValueError("Invalid Level 17 smoker-core resume state.")
        self.core.x, self.core.y = map(float, value["core_position"])
        self.elapsed_phase_seconds = float(value["elapsed_phase_seconds"])
        self.phase_active = self.elapsed_phase_seconds < self.phase_active_seconds
        # Core impulse, burst timing, sonar reveal and thermal exposure are transient.
        self.core_vx = self.core_vy = 0.0
        self.pressure_warning_seconds = 0.0
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.revealed.clear()
        self.thermal_exposure = {
            "smoker-hot-plume": 0.0,
            "smoker-cooling-current": 0.0,
        }
        self.thermal_warned.clear()
        self.thermal_warning = ""
        self.nearby = None
        self._update_thermal(0.0, None)

    def reset_legacy_resume_state(self) -> None:
        """Load pre-specialized snapshots without trusting transient puzzle fields."""
        self.core.x, self.core.y = 2500.0, 345.0
        self.elapsed_phase_seconds = 0.0
        self.phase_active = True
        self.core_vx = self.core_vy = 0.0
        self.pressure_warning_seconds = 0.0
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.revealed.clear()
        self.thermal_exposure = {
            "smoker-hot-plume": 0.0,
            "smoker-cooling-current": 0.0,
        }
        self.thermal_warned.clear()
        self.thermal_warning = ""
        self.nearby = None
        self._update_thermal(0.0, None)

    def update_currents(self, player: Player) -> None:
        # These authored lanes apply force directly; no surf bonus is defined.
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
