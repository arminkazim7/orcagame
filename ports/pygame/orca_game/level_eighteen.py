"""Hadal Depths Dive 3: pressure survival and valve-gated engine intake water.

The Pygame port models the authored pressure-coil water gate here; the rest of
the original engine puzzle remains a separate gameplay-parity item.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice
from .environment import DirectionalPressureField, apply_pressure_fields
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


LEVEL_EIGHTEEN_PRESSURE_FIELDS = (
    DirectionalPressureField(
        "engine-lift-pressure", 2200.0, 280.0, 850.0, 180.0,
        0.0, -125.0, device_id="pressure-coil", device_value=True,
    ),
    DirectionalPressureField(
        "engine-crossflow-pressure", 3200.0, 280.0, 850.0, 180.0,
        100.0, 0.0, strength=0.9, device_id="light-coil", device_value=3,
    ),
)


class LevelEighteenPuzzle:
    """Pressure-throne approach with the authored valve-gated intake basin."""

    water_volume = (2200.0, 250.0, 850.0, 220.0)
    water_surface_y = 440.0
    water_target_y = 315.0
    water_transition_speed = 110.0
    water_buoyancy = 165.0
    water_drag = 1.9

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {"pressure-coil": False, "light-coil": 0}
        self.devices = (
            PuzzleDevice("pressure-coil", 3000, 340, "Open the pressure coil"),
            PuzzleDevice("light-coil", 3600, 335, "Align the engine light coil"),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""

    @property
    def pressure_field_render_data(self) -> tuple[dict[str, object], ...]:
        return tuple({
            "id": field.id, "x": field.x, "y": field.y,
            "width": field.width, "height": field.height,
            "vx": field.vx, "vy": field.vy,
            "active": self.states.get(field.device_id) == field.device_value,
        } for field in LEVEL_EIGHTEEN_PRESSURE_FIELDS)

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
        return (0, 0)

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
        actors = (player, partner)
        apply_pressure_fields(LEVEL_EIGHTEEN_PRESSURE_FIELDS, self.states, actors, step)
        # The authored current lanes overlap the pressure fields and add their
        # own sustained flow: lift (-115 Y) and crossflow (+120 X).
        current_regions = (
            (self.states["pressure-coil"] is True, 2200.0, 280.0, 850.0, 180.0, 0.0, -115.0),
            (self.states["light-coil"] == 3, 3200.0, 280.0, 850.0, 180.0, 120.0, 0.0),
        )
        for active, rx, ry, rw, rh, flow_x, flow_y in current_regions:
            if not active:
                continue
            for actor in actors:
                if actor is not None and actor.x < rx + rw and actor.x + actor.width > rx and actor.y < ry + rh and actor.y + actor.height > ry:
                    actor.vx = max(-300.0, min(300.0, actor.vx + flow_x * step))
                    actor.vy = max(-260.0, min(260.0, actor.vy + flow_y * step))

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
        elif device.id == "pressure-coil":
            self.states["pressure-coil"] = not self.states["pressure-coil"]
            self.last_hint = ("The pressure coil opens; the intake basin drains and the lift field engages."
                              if self.states["pressure-coil"] else
                              "The pressure coil closes; the intake basin refills and the lift field fades.")
        else:
            self.states["light-coil"] = (int(self.states["light-coil"]) + 1) % 4
            self.last_hint = ("The light coil aligns to 3; the engine crossflow field engages."
                              if self.states["light-coil"] == 3 else
                              f"The light coil turns to orientation {self.states['light-coil']}; align it to 3.")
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
