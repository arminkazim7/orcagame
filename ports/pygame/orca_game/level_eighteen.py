"""Hadal Depths Dive 3: pressure survival and the no-device boss approach.

The JavaScript level has no PUZZLE_LEVELS[18] entry. It therefore enters with
an already-complete, empty puzzle and uses pressure domes as its environmental
survival mechanic before the Hadal Sovereign encounter.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice
from .environment import PressureDepthSystem as _PressureDepthSystem, PressureDome


PRESSURE_ZONE_BOUNDS = (0.0, 70.0, 4800.0, 410.0)
PRESSURE_DOMES = (
    PressureDome("hadal-18-entry-dome", 80, 220, 260, 170),
    PressureDome("hadal-18-intake-dome", 1320, 220, 260, 170, "intake-deflector", 2),
    PressureDome("hadal-18-coil-dome", 2870, 220, 260, 170, "pressure-coil", True),
    PressureDome("hadal-18-engine-dome", 4100, 220, 260, 170, "engine-heart", True),
)
PRESSURE_MAX_EXPOSURE = 100.0
PRESSURE_EXPOSURE_PER_SECOND = 16.0
PRESSURE_RECOVERY_PER_SECOND = 32.0
PRESSURE_WARNING_AT = 60.0
PRESSURE_GRACE_SECONDS = 5.0
PRESSURE_DAMAGE_INTERVAL_SECONDS = 2.5


class LevelEighteenPuzzle:
    """Pressure-throne approach with the authored valve-gated intake basin."""

    water_volume = (2200.0, 250.0, 850.0, 220.0)
    water_surface_y = 440.0
    water_target_y = 315.0
    water_transition_speed = 110.0
    water_buoyancy = 165.0
    water_drag = 1.9

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {"pressure-coil": False}
        self.devices = (PuzzleDevice("pressure-coil", 3000, 340, "Open the pressure coil"),)
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""

    @property
    def water_render_data(self) -> tuple[dict[str, object], ...]:
        x, y, width, height = self.water_volume
        return ({
            "id": "engine-intake-water", "x": x, "y": y, "width": width,
            "height": height, "surface_y": self.water_surface_y,
            "points": ((x, self.water_surface_y), (x + width, self.water_surface_y)),
        },)

    @property
    def completed(self) -> bool:
        # The full engine puzzle is a separate parity item; opening the water
        # valve does not gate entry to the already-authored guardian arena.
        return True

    @property
    def progress(self) -> tuple[int, int]:
        return (int(self.states["pressure-coil"] is True), 1)

    def update(self, delta_time: float, player: Player | None = None,
               partner: Player | None = None) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        target = self.water_target_y if self.states["pressure-coil"] else 440.0
        delta = target - self.water_surface_y
        self.water_surface_y += math.copysign(
            min(abs(delta), self.water_transition_speed * step), delta
        ) if abs(delta) > 1e-9 else target
        x, y, width, height = self.water_volume
        for actor in (player, partner):
            if actor is None or actor.x + actor.width <= x or actor.x >= x + width:
                continue
            if actor.y + actor.height <= self.water_surface_y or actor.y >= y + height:
                continue
            submerged = max(0.0, min(1.0,
                (actor.y + actor.height - max(actor.y, self.water_surface_y)) / actor.height))
            if submerged <= 0.0:
                continue
            actor.vy = max(-260.0, min(260.0,
                actor.vy - self.water_buoyancy * submerged * step))
            damping = math.exp(-self.water_drag * submerged * step)
            actor.vx *= damping
            actor.vy *= damping

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def nearest(self, player: Player):
        best, distance = None, 112.0
        for device in self.devices:
            candidate = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if candidate <= distance:
                best, distance = device, candidate
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Reach the pressure coil to lower the engine intake water."
        else:
            self.states["pressure-coil"] = not self.states["pressure-coil"]
            self.last_hint = ("The pressure coil opens; the intake basin begins to drain."
                              if self.states["pressure-coil"] else
                              "The pressure coil closes; the intake basin begins to refill.")
        return self.last_hint

    def is_boss_vulnerable(self) -> bool:
        return True


class PressureDepthSystem(_PressureDepthSystem):
    """Level 18 configuration of the reusable pressure-survival system."""

    def __init__(self) -> None:
        super().__init__(
            PRESSURE_ZONE_BOUNDS,
            PRESSURE_DOMES,
            max_exposure=PRESSURE_MAX_EXPOSURE,
            exposure_per_second=PRESSURE_EXPOSURE_PER_SECOND,
            recovery_per_second=PRESSURE_RECOVERY_PER_SECOND,
            warning_at=PRESSURE_WARNING_AT,
            grace_seconds=PRESSURE_GRACE_SECONDS,
            damage_interval_seconds=PRESSURE_DAMAGE_INTERVAL_SECONDS,
        )
