"""Hadal Depths Dive 1: pressure-station puzzle and bounded pressure physics."""
from __future__ import annotations

import math
from dataclasses import dataclass

from .models import Player


@dataclass(slots=True)
class LevelSixteenDevice:
    """Mutable world-space puzzle prop; shared PuzzleDevice instances are frozen."""

    id: str
    x: float
    y: float
    label: str
    hidden: bool = False
    shootable: bool = False


LEVEL_SIXTEEN_REQUIRED = (
    ("north-station-valve", True),
    ("north-pressure-core", 1),
    ("north-pressure-cradle", True),
    ("north-deflector", 2),
    ("hidden-sponge-receiver", True),
    ("lower-lock-valve", True),
    ("transit-relief-wheel", 1),
)


class LevelSixteenPuzzle:
    """Open the north station, propel its core into the cradle, then route transit."""

    interaction_radius = 112.0
    sonar_range = 900.0
    emitter = (700.0, 340.0, 760.0, 0.48, 300.0)
    water_volume = (920.0, 280.0, 520.0, 180.0)
    core_half_width = 27.0
    core_half_height = 22.0
    core_mass = 2.4
    core_restitution = 0.18
    core_bounds = (1000.0, 1320.0, 320.0, 360.0)

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "north-station-valve": False,
            "north-pressure-core": 0,
            "north-pressure-cradle": False,
            "north-deflector": 0,
            "hidden-sponge-receiver": False,
            "lower-lock-valve": False,
            "transit-relief-wheel": 0,
        }
        self.devices = (
            LevelSixteenDevice("north-station-valve", 700, 340, "Open the north station valve"),
            LevelSixteenDevice("north-pressure-core", 1000, 340, "Ride the pressure burst into the north cradle"),
            LevelSixteenDevice("north-pressure-cradle", 1320, 340, "North pressure cradle"),
            LevelSixteenDevice("north-deflector", 1450, 335, "Align the north pressure deflector"),
            LevelSixteenDevice("hidden-sponge-receiver", 2500, 330, "Wake the sponge gallery receiver", hidden=True),
            LevelSixteenDevice("lower-lock-valve", 3500, 340, "Open the lower transit lock"),
            LevelSixteenDevice("transit-relief-wheel", 4250, 330, "Set the transit relief wheel"),
        )
        self.revealed: set[str] = set()
        self.nearby: LevelSixteenDevice | None = None
        self.last_hint = ""
        self.pressure_warning_seconds = 0.0
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.core_vx = 0.0
        self.core_vy = 0.0
        self.water_surface_y = 395.0

    @property
    def core(self) -> LevelSixteenDevice:
        return next(item for item in self.devices if item.id == "north-pressure-core")

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_SIXTEEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[key] == value for key, value in LEVEL_SIXTEEN_REQUIRED), len(LEVEL_SIXTEEN_REQUIRED)

    def _requirements_met(self, key: str) -> bool:
        if key == "north-pressure-core":
            return self.states["north-station-valve"] is True
        if key == "north-deflector":
            return (self.states["north-station-valve"] is True
                    and self.states["north-pressure-cradle"] is True)
        dependencies = {
            "hidden-sponge-receiver": ("north-deflector", 2),
            "lower-lock-valve": ("hidden-sponge-receiver", True),
            "transit-relief-wheel": ("lower-lock-valve", True),
        }
        requirement = dependencies.get(key)
        return requirement is None or self.states[requirement[0]] == requirement[1]

    def _blocked_hint(self, key: str) -> str:
        return {
            "north-pressure-core": "Open the north station valve to release a pressure burst.",
            "north-deflector": "Seat the pressure core in its cradle before turning the pressure deflector.",
            "hidden-sponge-receiver": "Align the north pressure deflector to send flow into the sponge gallery.",
            "lower-lock-valve": "Use sonar to find and activate the sponge gallery relay first.",
            "transit-relief-wheel": "Open the lower transit lock before setting the relief wheel.",
        }.get(key, "The pressure station is not ready.")

    def nearest(self, player: Player) -> LevelSixteenDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            key = device.id
            if device.hidden and key not in self.revealed:
                continue
            if key == "north-pressure-cradle":
                continue
            if key == "north-pressure-core" and self.states[key] == 1:
                continue
            if key == "north-deflector" and self.states[key] == 2:
                continue
            if key == "transit-relief-wheel" and self.states[key] == 1:
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Open the north valve, let its pressure burst seat the core, align the deflector, then wake the hidden sponge relay and open transit."
            return self.last_hint
        key = device.id
        if not self._requirements_met(key):
            self.last_hint = self._blocked_hint(key)
            return self.last_hint
        if key == "north-pressure-core":
            self.last_hint = "The core is pressure-reactive. Stand to its left and swim into it after opening the north valve."
            return self.last_hint
        if key == "north-station-valve":
            self.states[key] = not bool(self.states[key])
            if self.states[key] and self.pressure_cooldown_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.35
            elif not self.states[key]:
                self.pressure_warning_seconds = 0.0
            self.last_hint = ("NORTH STATION OPEN — pressure warning. Clear the emitter lane."
                              if self.states[key] else "NORTH STATION CLOSED — the pressure basin is settling.")
        elif key == "north-deflector":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "North pressure deflector aligned." if self.states[key] == 2 else f"Deflector orientation {self.states[key]}; align it to 2."
        elif key == "hidden-sponge-receiver":
            self.states[key] = True
            self.last_hint = "SPONGE GALLERY AWAKENED — the transit pressure field is flowing."
        elif key == "lower-lock-valve":
            self.states[key] = not bool(self.states[key])
            self.last_hint = ("LOWER TRANSIT LOCK OPEN — lower current engaged."
                              if self.states[key] else "LOWER TRANSIT LOCK CLOSED — lower current sealed.")
        elif key == "transit-relief-wheel":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "Transit relief wheel set." if self.states[key] == 1 else f"Relief wheel orientation {self.states[key]}; align it to 1."
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        distance = math.hypot(player.center_x - 2500.0, player.center_y - 330.0)
        if self.states["north-deflector"] == 2 and distance <= self.sonar_range and not self.states["hidden-sponge-receiver"]:
            self.revealed.add("hidden-sponge-receiver")
            self.last_hint = "SONAR REVEAL — Hidden sponge gallery receiver detected."
        elif self.states["north-deflector"] != 2:
            self.last_hint = "Sonar detects a sealed sponge gallery. Align the north pressure deflector first."
        else:
            self.last_hint = "Sonar traces the Hadal pressure network."
        return tuple(self.revealed)

    @staticmethod
    def _inside_cone(origin_x: float, origin_y: float, target_x: float, target_y: float,
                     direction_x: float, direction_y: float, radius: float, half_angle: float) -> bool:
        dx, dy = target_x - origin_x, target_y - origin_y
        distance = math.hypot(dx, dy)
        if distance > radius:
            return False
        return distance < 1 or (dx * direction_x + dy * direction_y) / distance >= math.cos(half_angle)

    def _fire_pressure_burst(self) -> None:
        # The authored emitter targets north-pressure-core only (objectIds).
        ox, oy, radius, half_angle, strength = self.emitter
        self.pressure_pulse_seconds = 0.26
        if self._inside_cone(ox, oy, self.core.x, self.core.y, 1, 0, radius, half_angle):
            self.core_vx = max(-360.0, min(360.0, self.core_vx + strength))
        self.pressure_cooldown_seconds = 1.2
        self.last_hint = "PRESSURE BURST — the north core is moving toward its cradle."
    def _sync_cradle(self) -> None:
        self.states["north-pressure-cradle"] = (
            self.core.x > 1241 and abs(self.core.y - 340) < 48
        )
        at_authored_stop = math.hypot(self.core.x - 1320, self.core.y - 340) <= 34
        self.states["north-pressure-core"] = 1 if at_authored_stop else 0
        if at_authored_stop:
            self.core.x, self.core.y = 1320.0, 340.0
            self.core_vx = self.core_vy = self.core_angular_velocity = 0.0
            self.core_angle = 0.0

    def _apply_water(self, dt: float, player: Player | None = None) -> None:
        # The basin affects every swimming player plus the linked core in objectIds.
        x, y, width, height = self.water_volume
        target_surface = 350.0 if self.states["north-station-valve"] else 395.0
        self.water_surface_y += max(-75.0 * dt, min(75.0 * dt, target_surface - self.water_surface_y))
        if (player and player.x + player.width > x and player.x < x + width
                and player.y + player.height > self.water_surface_y and player.y < y + height):
            submerged = max(0.0, min(1.0, (player.y + player.height - max(player.y, self.water_surface_y)) / player.height))
            if submerged > 0:
                player.vy = max(-260.0, min(260.0, player.vy - 48.0 * submerged * dt))
                damping = math.exp(-2.2 * submerged * dt)
                player.vx *= damping
                player.vy *= damping
        if (self.core.x + self.core_half_width > x and self.core.x - self.core_half_width < x + width
                and self.core.y + self.core_half_height > self.water_surface_y
                and self.core.y - self.core_half_height < y + height):
            submerged_depth = max(
                0.0,
                min(self.core.y + self.core_half_height, y + height)
                - max(self.core.y - self.core_half_height, self.water_surface_y),
            )
            submerged = max(0.0, min(1.0, submerged_depth / (2 * self.core_half_height)))
            # Approximate displaced-fluid lift and drag with mass scaling.
            self.core_vy = max(-180.0, min(
                180.0, self.core_vy - (48.0 / self.core_mass) * submerged * dt
            ))
            damping = math.exp(-2.2 * submerged * dt / self.core_mass)
            self.core_vx *= damping
            self.core_vy *= damping
    def update(self, delta_time: float, player: Player | None = None) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        self.pressure_cooldown_seconds = max(0.0, self.pressure_cooldown_seconds - step)
        if self.pressure_cooldown_seconds <= 1e-9:
            self.pressure_cooldown_seconds = 0.0
        if self.pressure_warning_seconds > 0:
            self.pressure_warning_seconds = max(0.0, self.pressure_warning_seconds - step)
            if self.pressure_warning_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.0
                if self.states["north-station-valve"]:
                    self._fire_pressure_burst(player)
        self.pressure_pulse_seconds = max(0.0, self.pressure_pulse_seconds - step)

        # Apply the three authored current corridors to players and the linked pushable core.
        current_regions = (
            (self.states["north-deflector"] == 2, 820, 280, 820, 180, 120, 0),
            (self.states["hidden-sponge-receiver"], 1900, 280, 820, 180, 105, 0),
            (self.states["lower-lock-valve"], 3000, 280, 900, 180, 115, 0),
        )
        for active, x, y, width, height, vx, vy in current_regions:
            if not active:
                continue
            if player and player.x < x + width and player.x + player.width > x and player.y < y + height and player.y + player.height > y:
                player.vx = max(-300.0, min(300.0, player.vx + vx * step))
                player.vy = max(-260.0, min(260.0, player.vy + vy * step))
            if (self.core.x + 27 > x and self.core.x - 27 < x + width
                    and self.core.y + 22 > y and self.core.y - 22 < y + height
                    and self.states["north-station-valve"]):
                self.core_vx = max(-220.0, min(220.0, self.core_vx + vx * step))

        self._apply_water(step, player)
        if self.core_vx or self.core_vy:
            min_x, max_x, min_y, max_y = self.core_bounds
            next_x = self.core.x + self.core_vx * step
            next_y = self.core.y + self.core_vy * step

            # Axis-separated wall contacts preserve tangential motion.
            if next_x < min_x:
                self.core.x = min_x
                self.core_vx = abs(self.core_vx) * self.core_restitution
            elif next_x > max_x:
                self.core.x = max_x
                self.core_vx = -abs(self.core_vx) * self.core_restitution
            else:
                self.core.x = next_x
            if next_y < min_y:
                self.core.y = min_y
                self.core_vy = abs(self.core_vy) * self.core_restitution
            elif next_y > max_y:
                self.core.y = max_y
                self.core_vy = -abs(self.core_vy) * self.core_restitution
            else:
                self.core.y = next_y

            damping = math.exp(-0.9 * step / self.core_mass)
            self.core_vx *= damping
            self.core_vy *= damping

            # Resolve player/core overlap with a mass-weighted normal impulse.
            if player is not None and self.states["north-pressure-core"] == 0:
                dx = player.center_x - self.core.x
                dy = player.center_y - self.core.y
                overlap_x = self.core_half_width + player.width / 2 - abs(dx)
                overlap_y = self.core_half_height + player.height / 2 - abs(dy)
                if overlap_x > 0 and overlap_y > 0:
                    if overlap_x < overlap_y:
                        normal = 1.0 if dx >= 0 else -1.0
                        player.x += normal * overlap_x * self.core_mass / (self.core_mass + 1.0)
                        self.core.x -= normal * overlap_x / (self.core_mass + 1.0)
                        relative = player.vx - self.core_vx
                        if relative * normal < 0:
                            impulse = -(1 + self.core_restitution) * relative / (1 + 1 / self.core_mass)
                            player.vx += impulse * normal
                            self.core_vx -= impulse * normal / self.core_mass
                    else:
                        normal = 1.0 if dy >= 0 else -1.0
                        player.y += normal * overlap_y * self.core_mass / (self.core_mass + 1.0)
                        self.core.y -= normal * overlap_y / (self.core_mass + 1.0)
                        relative = player.vy - self.core_vy
                        if relative * normal < 0:
                            impulse = -(1 + self.core_restitution) * relative / (1 + 1 / self.core_mass)
                            player.vy += impulse * normal
                            self.core_vy -= impulse * normal / self.core_mass

            if math.hypot(self.core_vx, self.core_vy) < 2:
                self.core_vx = self.core_vy = 0.0
        self._sync_cradle()

        # The authored sponge-gallery pressure field is a sustained player acceleration.
        if player and self.states["hidden-sponge-receiver"]:
            if player.x < 2720 and player.x + player.width > 1900 and player.y < 460 and player.y + player.height > 280:
                player.vx = max(-300.0, min(300.0, player.vx + 92.0 * step))
                player.vy = max(-260.0, min(260.0, player.vy - 12.0 * step))

    def update_currents(self, player: Player) -> None:
        # These authored lanes apply force directly; no surf bonus is defined.
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
