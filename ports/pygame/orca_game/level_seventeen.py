"""Hadal Depths Dive 2: Black Smoker Fields puzzle and environmental hazards."""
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


class LevelSeventeenPuzzle:
    """Reveal the smoker receiver, align baffles and propel the basalt core."""

    interaction_radius = 112.0
    sonar_range = 850.0
    phase_period_seconds = 4.2
    phase_active_seconds = 1.8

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
        self.partner_thermal_exposure = {"smoker-hot-plume": 0.0, "smoker-cooling-current": 0.0}
        self.partner_thermal_warned: set[str] = set()
        self.thermal_warning = ""
        self.partner_thermal_warning = ""

    @property
    def core(self) -> LevelSeventeenDevice:
        return next(item for item in self.devices if item.id == "smoker-core")

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_SEVENTEEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[key] == value for key, value in LEVEL_SEVENTEEN_REQUIRED), len(LEVEL_SEVENTEEN_REQUIRED)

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
            return self.states["west-basalt-baffle"] == 2 and self.states["smoker-burst-valve"] is True
        return requirement is None or self.states[requirement[0]] == requirement[1]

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
            if device.id == "smoker-core" and self.states["smoker-core"] == 1:
                continue
            if device.id == "smoker-regulator" and self.states["smoker-regulator"]:
                continue
            if device.id == "west-basalt-baffle" and self.states[device.id] == 2:
                continue
            if device.id == "east-basalt-baffle" and self.states[device.id] == 3:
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
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "Western basalt baffle aligned." if self.states[key] == 2 else f"Western baffle orientation {self.states[key]}; align it to 2."
        elif key == "smoker-burst-valve":
            self.states[key] = not bool(self.states[key])
            if self.states[key] and self.pressure_cooldown_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.35
            elif not self.states[key]:
                self.pressure_warning_seconds = 0.0
            self.last_hint = ("SMOKER PRESSURE WARNING — clear the pulse lane."
                              if self.states[key] else "SMOKER BURST VALVE CLOSED — the pulse lane is quiet.")
        elif key == "east-basalt-baffle":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "Eastern basalt baffle aligned." if self.states[key] == 3 else f"Eastern baffle orientation {self.states[key]}; align it to 3."
        elif key == "smoker-regulator":
            self.states[key] = True
            self.last_hint = "SMOKER REGULATOR STABILIZED — the abyss gate is open."
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        distance = math.hypot(player.center_x - 760.0, player.center_y - 335.0)
        if distance <= self.sonar_range and not self.states["hidden-smoker-receiver"]:
            self.revealed.add("hidden-smoker-receiver")
            self.last_hint = "SONAR REVEAL — Hidden smoker receiver detected."
        else:
            self.last_hint = "Sonar traces the repeating smoker pulse through the basalt fields."
        return tuple(self.revealed)

    @staticmethod
    def _inside_cone(origin_x: float, origin_y: float, target_x: float, target_y: float,
                     radius: float = 720.0, half_angle: float = 0.42) -> bool:
        dx, dy = target_x - origin_x, target_y - origin_y
        distance = math.hypot(dx, dy)
        if distance > radius:
            return False
        return distance < 1 or dx / distance >= math.cos(half_angle)

    def _fire_pressure_burst(self, player: Player | None, partner: Player | None = None) -> None:
        self.pressure_pulse_seconds = 0.26
        for diver in (player, partner):
            if diver and self._inside_cone(2180, 345, diver.center_x, diver.center_y):
                diver.vx = max(-360.0, min(360.0, diver.vx + 320.0))
        if self._inside_cone(2180, 345, self.core.x, self.core.y):
            self.core_vx = max(-360.0, min(360.0, self.core_vx + 320.0))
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

    def _update_thermal(self, dt: float, player: Player | None, *, player_index: int = 0) -> None:
        exposure = self.thermal_exposure if player_index == 0 else self.partner_thermal_exposure
        warned = self.thermal_warned if player_index == 0 else self.partner_thermal_warned
        hot_active = self.phase_active
        cooling_active = bool(self.states["smoker-burst-valve"])
        relay_temperature = 58.0 if hot_active else 0.0
        was_active = bool(self.states["smoker-thermal-relay"])
        self.states["smoker-thermal-relay"] = relay_temperature >= (30.0 if was_active else 45.0)

        fields = (
            ("smoker-hot-plume", (2380, 270, 520, 185), hot_active, 7.0, 4.5),
            ("smoker-cooling-current", (2940, 270, 430, 185), cooling_active, 11.0, 5.0),
        )
        if player_index == 0:
            self.thermal_warning = ""
        else:
            self.partner_thermal_warning = ""
        for field_id, (x, y, width, height), active, max_exposure, recovery in fields:
            if not active or player is None:
                exposure[field_id] = 0.0
                warned.discard(field_id)
                continue
            overlaps = player.x < x + width and player.x + player.width > x and player.y < y + height and player.y + player.height > y
            elapsed = exposure[field_id]
            if overlaps:
                elapsed = min(max_exposure, elapsed + dt)
                if elapsed >= max_exposure and field_id not in warned:
                    warned.add(field_id)
                    warning = "THERMAL EXPOSURE LIMIT — leave the field to recover."
                    if player_index == 0:
                        self.thermal_warning = warning
                    else:
                        self.partner_thermal_warning = warning
            else:
                elapsed = max(0.0, elapsed - max_exposure / recovery * dt)
                if elapsed == 0:
                    warned.discard(field_id)
            exposure[field_id] = elapsed

    def update(
        self, delta_time: float, player: Player | None = None, partner: Player | None = None
    ) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        self.elapsed_phase_seconds = (self.elapsed_phase_seconds + step) % self.phase_period_seconds
        self.phase_active = self.elapsed_phase_seconds < self.phase_active_seconds
        self.pressure_cooldown_seconds = max(0.0, self.pressure_cooldown_seconds - step)
        if self.pressure_cooldown_seconds <= 1e-9:
            self.pressure_cooldown_seconds = 0.0
        if self.pressure_warning_seconds > 0:
            self.pressure_warning_seconds = max(0.0, self.pressure_warning_seconds - step)
            if self.pressure_warning_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.0
                if self.states["smoker-burst-valve"]:
                    self._fire_pressure_burst(player, partner)
        self.pressure_pulse_seconds = max(0.0, self.pressure_pulse_seconds - step)

        # The three authored current corridors accelerate players directly.
        current_regions = (
            (self.states["west-basalt-baffle"] == 2, 1320, 280, 560, 180, 95, -8),
            (self.phase_active, 2440, 280, 440, 180, 105, 0),
            (self.states["east-basalt-baffle"] == 3, 3340, 280, 560, 180, 90, 8),
        )
        for diver in (player, partner):
            for active, x, y, width, height, vx, vy in current_regions:
                if active and diver and diver.x < x + width and diver.x + diver.width > x and diver.y < y + height and diver.y + diver.height > y:
                    diver.vx = max(-300.0, min(300.0, diver.vx + vx * step))
                    diver.vy = max(-260.0, min(260.0, diver.vy + vy * step))

        # The active smoker pulse lane also pushes its explicitly linked core.
        if (self.phase_active and self.states["west-basalt-baffle"] == 2
                and self.states["smoker-burst-valve"]
                and self.core.x + 28 > 2440 and self.core.x - 28 < 2880
                and self.core.y + 23 > 280 and self.core.y - 23 < 460):
            self.core_vx = max(-360.0, min(360.0, self.core_vx + 105.0 * step))

        # The player can also shove the core while swimming into it from the left.
        if self.states["smoker-burst-valve"] and self.states["smoker-core"] == 0:
            for diver in (player, partner):
                if diver is None:
                    continue
                overlaps = (diver.x < self.core.x + 28 and diver.x + diver.width > self.core.x - 28
                            and diver.y < self.core.y + 23 and diver.y + diver.height > self.core.y - 23)
                if overlaps and diver.center_x < self.core.x and diver.vx > 0:
                    self.core_vx = max(-220.0, min(220.0, self.core_vx + diver.vx * step * 1.15))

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
        self._update_thermal(step, player, player_index=0)
        if partner is not None:
            self._update_thermal(step, partner, player_index=1)

    def update_currents(self, player: Player) -> None:
        # These authored lanes apply force directly; no surf bonus is defined.
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
