"""Hadal Depths Dive 3: Abyssal Engine puzzle and Hadal Sovereign station.

Puzzle devices, dependencies, optical network, pressure emitter/relay, water
volume, pressure fields, currents and boss station are transcribed from
src/worlds/puzzle-data.js (level 18).
"""
from __future__ import annotations

import math

from .models import Player
from .puzzle import PuzzleDevice


LEVEL_EIGHTEEN_REQUIRED = (
    ("intake-valve", True),
    ("intake-deflector", 2),
    ("hidden-echo-receiver", True),
    ("pressure-coil", True),
    ("light-coil", 3),
    ("intake-prism", True),
    ("engine-prism", True),
    ("engine-heart", True),
)


class LevelEighteenPuzzle:
    """Restart the Abyssal Engine, then expose the Hadal Sovereign core."""

    interaction_radius = 112.0
    sonar_range = 900.0
    boss_weakness_window_seconds = 1.7
    boss_station_position = (4480.0, 335.0)
    boss_station_radius = 132.0
    boss_station_cooldown_seconds = 3.0
    pressure_cooldown_seconds_max = 1.4
    pressure_emitter_origin = (3000.0, 340.0)
    water_volume = (2200.0, 250.0, 850.0, 220.0)

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "intake-valve": False,
            "intake-deflector": 0,
            "hidden-echo-receiver": False,
            "pressure-coil": False,
            "light-coil": 0,
            "intake-prism": False,
            "engine-prism": False,
            "engine-heart": False,
        }
        self.devices = (
            PuzzleDevice("intake-valve", 700, 340, "Open the engine intake valve"),
            PuzzleDevice("intake-deflector", 1450, 335, "Align the intake deflector"),
            PuzzleDevice("hidden-echo-receiver", 2300, 330, "Wake the hidden echo coil", hidden=True),
            PuzzleDevice("pressure-coil", 3000, 340, "Open the pressure coil"),
            PuzzleDevice("light-coil", 3600, 335, "Focus the engine light coil"),
            PuzzleDevice("intake-prism", 1900, 335, "Intake prism"),
            PuzzleDevice("engine-prism", 4400, 335, "Engine prism"),
            PuzzleDevice("engine-heart", 4250, 330, "Restart the abyssal engine heart"),
        )
        self.revealed: set[str] = set()
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.beam_segments: list[dict[str, object]] = []
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.water_surface_y = 440.0
        self.boss_window_seconds = 0.0
        self.boss_station_cooldown = 0.0
        self._refresh_light_network()

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_EIGHTEEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[key] == value for key, value in LEVEL_EIGHTEEN_REQUIRED), len(LEVEL_EIGHTEEN_REQUIRED)

    def _dependencies_met(self, key: str) -> bool:
        if key == "intake-deflector":
            return bool(self.states["intake-valve"])
        if key == "hidden-echo-receiver":
            return bool(self.states["intake-prism"])
        if key == "pressure-coil":
            return bool(self.states["hidden-echo-receiver"])
        if key == "light-coil":
            return bool(self.states["pressure-coil"])
        if key == "engine-heart":
            return bool(self.states["light-coil"] == 3 and self.states["engine-prism"])
        return True

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.id in ("intake-prism", "engine-prism"):
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            if device.id == "hidden-echo-receiver" and self.states[device.id]:
                continue
            if device.id == "engine-heart" and self.states[device.id]:
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Open the intake valve, route light through the deflector, then restart the abyssal engine."
            return self.last_hint
        key = device.id
        if not self._dependencies_met(key):
            self.last_hint = {
                "intake-deflector": "Open the engine intake valve before turning the intake deflector.",
                "hidden-echo-receiver": "Align the intake deflector until the intake prism lights before waking the echo coil.",
                "pressure-coil": "Use sonar to locate and wake the hidden echo coil before opening the pressure coil.",
                "light-coil": "Open the pressure coil before focusing the engine light coil.",
                "engine-heart": "Focus the light coil until the engine prism is illuminated.",
            }[key]
            return self.last_hint

        if key in ("intake-valve", "pressure-coil"):
            self.states[key] = not bool(self.states[key])
            self.last_hint = f"{device.label}: {'open' if self.states[key] else 'closed'}."
        elif key in ("intake-deflector", "light-coil"):
            self.states[key] = (int(self.states[key]) + 1) % 4
            target = 2 if key == "intake-deflector" else 3
            self.last_hint = (
                f"{device.label} aligned."
                if self.states[key] == target
                else f"{device.label} orientation {self.states[key]}; align it to {target}."
            )
        elif key == "hidden-echo-receiver":
            self.states[key] = True
            self.last_hint = "The hidden echo coil wakes. The pressure coil is now unlocked."
        elif key == "engine-heart":
            self.states[key] = True
            self.last_hint = "ABYSSAL ENGINE RESTARTED — the Hadal Sovereign station is powered."

        self._refresh_light_network()
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        if not self.states["hidden-echo-receiver"]:
            distance = math.hypot(player.center_x - 2300.0, player.center_y - 330.0)
            if distance <= self.sonar_range:
                self.revealed.add("hidden-echo-receiver")
                self.last_hint = "SONAR REVEAL — Hidden echo coil detected in the biolume cavern."
            else:
                self.last_hint = "Sonar traces the engine intake and its reflected light path."
        elif self.completed and math.hypot(
            player.center_x - self.boss_station_position[0],
            player.center_y - self.boss_station_position[1],
        ) <= self.boss_station_radius:
            if self.boss_station_cooldown <= 0:
                self.boss_window_seconds = self.boss_weakness_window_seconds
                self.boss_station_cooldown = self.boss_station_cooldown_seconds
                self.last_hint = "HADAL SOVEREIGN CORE EXPOSED — FIRE!"
            else:
                self.last_hint = "The pressure station is recharging. Hold position and try again."
        else:
            self.last_hint = "The abyssal engine is stable. Approach the Hadal Sovereign pressure station to expose its core."
        return tuple(self.revealed)

    @staticmethod
    def _segment(
        start: tuple[float, float], end: tuple[float, float],
        colour: str, source: str, width: float = 6.0,
    ) -> dict[str, object]:
        return {
            "from": start, "to": end, "colour": colour, "width": width,
            "harmful": False, "source": source,
        }

    def _refresh_light_network(self) -> None:
        intake_aligned = self.states["intake-deflector"] == 2
        engine_aligned = self.states["light-coil"] == 3 and self.states["pressure-coil"]
        self.states["intake-prism"] = bool(intake_aligned)
        self.states["engine-prism"] = bool(engine_aligned)
        self.beam_segments = [
            self._segment((700.0, 205.0), (1450.0, 335.0), "#e8fbff", "intake lantern", 7),
            self._segment((3000.0, 205.0), (3600.0, 335.0), "#d8f6ff", "engine lantern", 7),
        ]
        if intake_aligned:
            self.beam_segments.append(
                self._segment((1450.0, 335.0), (1900.0, 335.0), "#62e7ff", "intake deflector → prism", 6)
            )
        if engine_aligned:
            self.beam_segments.append(
                self._segment((3600.0, 335.0), (4400.0, 335.0), "#9eeaff", "light coil → engine prism", 6)
            )

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_seconds > 0.0

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        regions = (
            (820.0, 280.0, 820.0, 180.0, 115.0, 0.0, self.states["intake-deflector"] == 2),
            (2200.0, 280.0, 850.0, 180.0, 0.0, -115.0, self.states["pressure-coil"]),
            (3200.0, 280.0, 850.0, 180.0, 120.0, 0.0, self.states["light-coil"] == 3),
        )
        for x, y, width, height, vx, vy, active in regions:
            if active and x <= player.center_x <= x + width and y <= player.center_y <= y + height:
                player.current_flow_x += vx
                player.current_flow_y += vy
        # The source pressureFields overlap the two downstream current corridors.
        if self.states["pressure-coil"] and 2200 <= player.center_x <= 3050 and 280 <= player.center_y <= 460:
            player.current_flow_y -= 125.0
        if self.states["light-coil"] == 3 and 3200 <= player.center_x <= 4050 and 280 <= player.center_y <= 460:
            player.current_flow_x += 90.0

    def update_environment(self, player: Player, delta_time: float) -> None:
        dt = max(0.0, delta_time)
        x, y, width, height = self.water_volume
        active = bool(self.states["pressure-coil"])
        target = 315.0 if active else 440.0
        self.water_surface_y += max(-110.0 * dt, min(110.0 * dt, target - self.water_surface_y))
        if not active or not (
            player.x < x + width and player.x + player.width > x
            and player.y < y + height and player.y + player.height > self.water_surface_y
        ):
            return
        submerged = max(
            0.0,
            min(1.0, (player.y + player.height - max(player.y, self.water_surface_y)) / player.height),
        )
        player.vy = max(-300.0, min(300.0, player.vy - 165.0 * submerged * dt))
        damping = math.exp(-1.9 * submerged * dt)
        player.vx *= damping
        player.vy *= damping

    def update(self, delta_time: float, player: Player | None = None) -> None:
        dt = max(0.0, delta_time)
        self.boss_window_seconds = max(0.0, self.boss_window_seconds - dt)
        self.boss_station_cooldown = max(0.0, self.boss_station_cooldown - dt)
        self.pressure_pulse_seconds = max(0.0, self.pressure_pulse_seconds - dt)
        if self.states["pressure-coil"] and self.pressure_cooldown_seconds <= 0:
            self.pressure_pulse_seconds = 0.28
            self.pressure_cooldown_seconds = self.pressure_cooldown_seconds_max
            if player is not None:
                self._apply_pressure_impulse(player)
        self.pressure_cooldown_seconds = max(0.0, self.pressure_cooldown_seconds - dt)
        self._refresh_light_network()

    @staticmethod
    def _inside_cone(
        origin: tuple[float, float], target: tuple[float, float],
        direction: tuple[float, float], radius: float, half_angle: float,
    ) -> bool:
        dx, dy = target[0] - origin[0], target[1] - origin[1]
        distance = math.hypot(dx, dy)
        if distance > radius or distance < 1e-6:
            return False
        dot = (dx * direction[0] + dy * direction[1]) / distance
        return dot >= math.cos(half_angle)

    def _apply_pressure_impulse(self, player: Player) -> None:
        # Source emitter: upward impulse; the authored relay turns part of it east.
        centre = (player.center_x, player.center_y)
        origin = self.pressure_emitter_origin
        if self._inside_cone(origin, centre, (0.0, -1.0), 760.0, 0.52):
            player.vy = max(-360.0, min(360.0, player.vy - 190.0))
        relay_origin = (3000.0, 280.0)
        if self._inside_cone(relay_origin, centre, (1.0, 0.0), 620.0, 0.8):
            player.vx = max(-360.0, min(360.0, player.vx + 190.0 * 0.82))
