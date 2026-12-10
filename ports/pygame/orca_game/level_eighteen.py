"""Hadal Depths Dive 3: pressure survival and valve-gated intake water.

This slice ports the authored pressure-coil water gate. The rest of the
multi-device engine puzzle remains a separate parity task.
"""
from __future__ import annotations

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
    """Port the source pressure-coil switch and its linked intake water volume."""

    interaction_radius = 112.0
    water_volume = (2200.0, 250.0, 850.0, 220.0)
    water_surface_start = 440.0
    water_surface_active = 315.0
    water_transition_speed = 110.0
    water_buoyancy = 165.0
    water_drag = 1.9

    def __init__(self) -> None:
        self.devices = (PuzzleDevice("pressure-coil", 3000, 340, "Open the pressure coil"),)
        self.states: dict[str, bool | int] = {"pressure-coil": False}
        self.water_surface_y = self.water_surface_start
        self._nearby: PuzzleDevice | None = None
        self.last_hint = ""

    @property
    def completed(self) -> bool:
        # Preserve the existing Pygame boss-approach unlock behavior. This does
        # not claim that the full authored engine puzzle has been ported.
        return True

    @property
    def progress(self) -> tuple[int, int]:
        # The environmental valve is optional and is not part of the current
        # campaign completion contract.
        return (0, 0)

    @property
    def nearby(self):
        return self._nearby

    @property
    def water_surface_points(self) -> tuple[tuple[float, float], ...]:
        x, _, width, _ = self.water_volume
        return ((x, self.water_surface_y), (x + width, self.water_surface_y))

    @property
    def water_draw_volumes(self) -> tuple[dict[str, float | str], ...]:
        x, y, width, height = self.water_volume
        target = self.water_surface_active if self.states["pressure-coil"] else self.water_surface_start
        return ({"id": "engine-intake-water", "x": x, "y": y, "w": width,
                 "h": height, "surface_y": self.water_surface_y, "target_y": target},)

    def update(self, delta_time: float) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        target = self.water_surface_active if self.states["pressure-coil"] else self.water_surface_start
        difference = target - self.water_surface_y
        self.water_surface_y += math.copysign(
            min(abs(difference), self.water_transition_speed * step), difference
        ) if abs(difference) > 1e-9 else 0.0

    def apply_water_volumes(self, delta_time: float, players: tuple[Player, ...]) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        x, y, width, height = self.water_volume
        for player in players:
            if (player.x + player.width <= x or player.x >= x + width
                    or player.y + player.height <= self.water_surface_y
                    or player.y >= y + height):
                continue
            submerged = max(0.0, min(1.0, (
                player.y + player.height - max(player.y, self.water_surface_y)
            ) / player.height))
            if submerged <= 0:
                continue
            player.vy = max(-260.0, min(260.0,
                player.vy - self.water_buoyancy * submerged * step))
            damping = math.exp(-self.water_drag * submerged * step)
            player.vx *= damping
            player.vy *= damping

    def nearest(self, player: Player):
        self._nearby = None
        best_distance = self.interaction_radius
        for device in self.devices:
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                self._nearby = device
                best_distance = distance
        return self._nearby

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to the pressure coil."
            return self.last_hint
        self.states[device.id] = not bool(self.states[device.id])
        self.last_hint = (
            "PRESSURE COIL OPEN — engine intake water is rising."
            if self.states[device.id]
            else "PRESSURE COIL CLOSED — engine intake water is settling."
        )
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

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
