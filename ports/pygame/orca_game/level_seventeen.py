"""Black Smoker Fields puzzle runtime for Hadal Depths level 17."""
from __future__ import annotations

import math

from .models import Player
from .puzzle import PuzzleDevice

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
    """Stabilize three smoker vents around a timed pressure-pulse lane."""

    interaction_radius = 112.0
    sonar_range = 850.0
    phase_period = 4.2
    phase_active = 1.8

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
            PuzzleDevice("hidden-smoker-receiver", 760, 335, "Hidden smoker receiver", hidden=True),
            PuzzleDevice("west-basalt-baffle", 1500, 335, "Turn the western basalt baffle"),
            PuzzleDevice("smoker-burst-valve", 2180, 345, "Fire the basalt pressure burst"),
            PuzzleDevice("smoker-core", 2500, 345, "Guide the basalt core through the pulse lane"),
            PuzzleDevice("smoker-cradle", 2840, 345, "Basalt smoker cradle"),
            PuzzleDevice("east-basalt-baffle", 3600, 335, "Turn the eastern basalt baffle"),
            PuzzleDevice("smoker-regulator", 4250, 330, "Stabilize the smoker regulator"),
            PuzzleDevice("smoker-thermal-relay", 2650, 335, "Smoker thermal relay"),
        )
        self.revealed: set[str] = set()
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.phase_elapsed = 0.0
        self.pressure_cooldown = 0.0
        self.pressure_pulse_remaining = 0.0
        self.hot_exposure_seconds = 0.0
        self.cold_exposure_seconds = 0.0
        self.thermal_recovery_seconds = 0.0

    @property
    def phase_active_now(self) -> bool:
        return (self.phase_elapsed % self.phase_period) < self.phase_active

    @property
    def phase_label(self) -> str:
        return "SURGE" if self.phase_active_now else "QUIET"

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
        return requirement is None or self.states[requirement[0]] == requirement[1]

    def _blocked_hint(self, key: str) -> str:
        return {
            "west-basalt-baffle": "Use sonar to find and wake the hidden smoker receiver before turning the western baffle.",
            "smoker-burst-valve": "Align the western basalt baffle before firing the pressure burst.",
            "smoker-core": "Align the western basalt baffle and fire the pressure burst before guiding the core through the pulse lane.",
            "east-basalt-baffle": "Seat the basalt core in its cradle before turning the eastern baffle.",
            "smoker-regulator": "Align the eastern basalt baffle before stabilizing the regulator.",
        }.get(key, "The smoker field is not ready.")

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            key = device.id
            if device.hidden and key not in self.revealed:
                continue
            if key in ("smoker-cradle", "smoker-thermal-relay"):
                continue
            if key == "west-basalt-baffle" and self.states[key] == 2:
                continue
            if key == "smoker-burst-valve" and self.states[key]:
                continue
            if key == "smoker-core" and self.states[key] == 1:
                continue
            if key == "east-basalt-baffle" and self.states[key] == 3:
                continue
            if key == "smoker-regulator" and self.states[key]:
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Use sonar to find the hidden smoker receiver, align both basalt baffles and guide the core into its cradle."
            return self.last_hint
        key = device.id
        if not self._requirements_met(key):
            self.last_hint = self._blocked_hint(key)
            return self.last_hint
        if key == "hidden-smoker-receiver":
            self.states[key] = True
            self.last_hint = "HIDDEN SMOKER RECEIVER AWAKENED — Western baffle unlocked."
        elif key == "west-basalt-baffle":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "Western basalt baffle aligned." if self.states[key] == 2 else f"Western baffle orientation {self.states[key]}; align it to 2."
        elif key == "smoker-burst-valve":
            self.states[key] = True
            self.last_hint = "BASALT PRESSURE BURST ACTIVE — Time the surge and guide the core east."
            self.pressure_cooldown = 0.0
        elif key == "smoker-core":
            # The source has two stops (2500,345) and (2840,345). This is
            # the bounded interaction fallback; timed pressure impulses also move it.
            self._seat_core()
            self.last_hint = "The pressure burst carries the basalt core into its cradle."
        elif key == "east-basalt-baffle":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "Eastern basalt baffle aligned." if self.states[key] == 3 else f"Eastern baffle orientation {self.states[key]}; align it to 3."
        elif key == "smoker-regulator":
            self.states[key] = True
            self.last_hint = "THREE SMOKER VENTS STABILIZED — Swim to the exit."
        return self.last_hint

    def _seat_core(self) -> None:
        self.states["smoker-core"] = 1
        self.states["smoker-cradle"] = True
        core = next(item for item in self.devices if item.id == "smoker-core")
        core.x, core.y = 2840.0, 345.0

    def sonar(self, player: Player) -> tuple[str, ...]:
        distance = math.hypot(player.center_x - 760.0, player.center_y - 335.0)
        if distance <= self.sonar_range and not self.states["hidden-smoker-receiver"]:
            self.revealed.add("hidden-smoker-receiver")
            self.last_hint = "SONAR REVEAL — Hidden smoker receiver detected."
        else:
            self.last_hint = "Sonar traces the basalt pressure network."
        return tuple(self.revealed)

    @staticmethod
    def _overlaps(player: Player, x: float, y: float, width: float, height: float) -> bool:
        return player.x < x + width and player.x + player.width > x and player.y < y + height and player.y + player.height > y

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        fields = (
            (self.states["west-basalt-baffle"] == 2, 1320, 280, 560, 180, 95, -8),
            (self.phase_active_now, 2440, 280, 440, 180, 105, 0),
            (self.states["east-basalt-baffle"] == 3, 3340, 280, 560, 180, 90, 8),
        )
        for active, x, y, width, height, vx, vy in fields:
            if active and self._overlaps(player, x, y, width, height):
                player.current_flow_x, player.current_flow_y = vx, vy
                break

    def update(self, delta_time: float) -> None:
        dt = max(0.0, delta_time)
        self.phase_elapsed = (self.phase_elapsed + dt) % self.phase_period
        self.pressure_cooldown = max(0.0, self.pressure_cooldown - dt)
        self.pressure_pulse_remaining = max(0.0, self.pressure_pulse_remaining - dt)
        if self.states["smoker-burst-valve"] and self.pressure_cooldown <= 0.0 and self.pressure_pulse_remaining <= 0.0:
            self.pressure_pulse_remaining = 0.28
            self.pressure_cooldown = 1.8

    def update_environment(self, player: Player, delta_time: float) -> bool:
        """Apply pressure pulses and authored hot/cold exposure limits; return damage event."""
        dt = max(0.0, delta_time)
        hot_active = self.phase_active_now and self._overlaps(player, 2380, 270, 520, 185)
        cold_active = self.states["smoker-burst-valve"] and self._overlaps(player, 2940, 270, 430, 185)

        # The thermal relay uses a 45°C activation / 30°C release hysteresis.
        temperature = 58.0 if hot_active else -34.0 if cold_active else 0.0
        if temperature >= 45.0:
            self.states["smoker-thermal-relay"] = True
        elif temperature <= 30.0:
            self.states["smoker-thermal-relay"] = False

        if hot_active:
            self.hot_exposure_seconds += dt
            self.thermal_recovery_seconds = 4.5
        elif cold_active:
            self.cold_exposure_seconds += dt
            self.thermal_recovery_seconds = 5.0
        elif self.thermal_recovery_seconds > 0.0:
            self.thermal_recovery_seconds = max(0.0, self.thermal_recovery_seconds - dt)
            if self.thermal_recovery_seconds == 0.0:
                self.hot_exposure_seconds = max(0.0, self.hot_exposure_seconds - dt * 2.0)
                self.cold_exposure_seconds = max(0.0, self.cold_exposure_seconds - dt * 2.0)
        else:
            self.hot_exposure_seconds = max(0.0, self.hot_exposure_seconds - dt)
            self.cold_exposure_seconds = max(0.0, self.cold_exposure_seconds - dt)

        damage = self.hot_exposure_seconds >= 7.0 or self.cold_exposure_seconds >= 11.0
        if damage:
            self.hot_exposure_seconds = 0.0
            self.cold_exposure_seconds = 0.0

        if self.pressure_pulse_remaining > 0.0 and self.states["smoker-burst-valve"]:
            # Source emitter: origin (2180,345), +X cone, range 720, half-angle .42 rad.
            dx, dy = player.center_x - 2180.0, player.center_y - 345.0
            distance = math.hypot(dx, dy)
            if 1.0 < distance <= 720.0 and math.atan2(abs(dy), dx) <= 0.42:
                player.vx += 320.0 * dt
            core = next(item for item in self.devices if item.id == "smoker-core")
            if self.states["smoker-core"] == 0 and self.states["west-basalt-baffle"] == 2:
                core.x = min(2840.0, core.x + 320.0 * dt)
                if core.x >= 2840.0:
                    self._seat_core()
                    self.last_hint = "Pressure pulse seats the basalt core in its cradle."
        return damage
