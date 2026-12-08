"""Hadal Depths pressure-station puzzle for campaign level 16.

Authored device IDs, dependencies, pressure emitter, basin, fields and currents
follow src/worlds/puzzle-data.js. The pushable pressure core advances between
its authored stops on interaction; continuous rigid-body pressure simulation
remains a known simplification.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .models import Player


@dataclass(slots=True)
class LevelSixteenDevice:
    """Mutable world-space puzzle prop; the shared PuzzleDevice is immutable."""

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
    """Equalize the north station, wake the sponge gallery and open transit."""

    interaction_radius = 112.0
    sonar_range = 900.0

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
        self.pressure_pulse_cooldown = 0.0

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_SIXTEEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[key] == value for key, value in LEVEL_SIXTEEN_REQUIRED), len(LEVEL_SIXTEEN_REQUIRED)

    def _requirements_met(self, key: str) -> bool:
        dependencies = {
            "north-pressure-core": ("north-station-valve", True),
            "north-deflector": ("north-pressure-cradle", True),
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
            if key == "north-pressure-core" and self.states[key] == 1:
                continue
            if key == "north-pressure-cradle":
                continue
            if key == "north-station-valve" and self.states[key]:
                continue
            if key == "lower-lock-valve" and self.states[key]:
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
            self.last_hint = "Open the north valve, seat its pressure core, align the deflector, then wake the hidden sponge relay and open transit."
            return self.last_hint
        key = device.id
        if not self._requirements_met(key):
            self.last_hint = self._blocked_hint(key)
            return self.last_hint
        if key == "north-station-valve":
            self.states[key] = True
            self.last_hint = "NORTH STATION OPEN — pressure burst released."
        elif key == "north-pressure-core":
            # The source object has two authored stops (x=1000 and x=1320).
            # This interaction models the pressure-reactive push as a bounded stop transition.
            self.states[key] = 1
            core = next(item for item in self.devices if item.id == "north-pressure-core")
            core.x = 1320.0
            self.states["north-pressure-cradle"] = True
            self.last_hint = "Pressure burst carries the core into the north cradle."
        elif key == "north-deflector":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "North pressure deflector aligned." if self.states[key] == 2 else f"Deflector orientation {self.states[key]}; align it to 2."
        elif key == "hidden-sponge-receiver":
            self.states[key] = True
            self.last_hint = "SPONGE GALLERY AWAKENED — the transit pressure field is flowing."
        elif key == "lower-lock-valve":
            self.states[key] = True
            self.last_hint = "LOWER TRANSIT LOCK OPEN — lower current engaged."
        elif key == "transit-relief-wheel":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "Transit relief wheel set." if self.states[key] == 1 else f"Relief wheel orientation {self.states[key]}; align it to 1."
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        distance = math.hypot(player.center_x - 2500.0, player.center_y - 330.0)
        if self.states["north-deflector"] == 2 and distance <= self.sonar_range and not self.states["hidden-sponge-receiver"]:
            self.revealed.add("hidden-sponge-receiver")
            self.last_hint = "SONAR REVEAL — Hidden sponge gallery receiver detected."
        elif not self.states["north-deflector"] == 2:
            self.last_hint = "Sonar detects a sealed sponge gallery. Align the north pressure deflector first."
        else:
            self.last_hint = "Sonar traces the Hadal pressure network."
        return tuple(self.revealed)

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        regions = (
            (self.states["north-deflector"] == 2, 820, 280, 820, 180, 120, 0),
            (self.states["hidden-sponge-receiver"], 1900, 280, 820, 180, 105, -12),
            (self.states["lower-lock-valve"], 3000, 280, 900, 180, 115, 0),
        )
        for active, x, y, width, height, vx, vy in regions:
            if active and player.x < x + width and player.x + player.width > x and player.y < y + height and player.y + player.height > y:
                player.current_flow_x = vx
                player.current_flow_y = vy
                break

    def update(self, delta_time: float) -> None:
        self.pressure_pulse_cooldown = max(0.0, self.pressure_pulse_cooldown - max(0.0, delta_time))
        if self.states["north-station-valve"] and self.states["north-pressure-core"] == 0 and self.pressure_pulse_cooldown == 0:
            self.pressure_pulse_cooldown = 1.2
