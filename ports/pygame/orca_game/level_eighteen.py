"""Hadal Depths Dive 3: pressure survival and the no-device boss approach.

The JavaScript level has no PUZZLE_LEVELS[18] entry. It therefore enters with
an already-complete, empty puzzle and uses pressure domes as its environmental
survival mechanic before the Hadal Sovereign encounter.
"""
from __future__ import annotations

from dataclasses import dataclass

from .models import Player


@dataclass(frozen=True, slots=True)
class PressureDome:
    id: str
    x: float
    y: float
    width: float
    height: float
    device_id: str | None = None
    device_value: bool | int | str | None = None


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
    """Level 18 has no authored device puzzle; the guardian is immediately eligible."""

    devices: tuple[()] = ()
    states: dict[str, bool | int] = {}
    last_hint = ""

    @property
    def completed(self) -> bool:
        return True

    @property
    def progress(self) -> tuple[int, int]:
        return (0, 0)

    @property
    def nearby(self):
        return None

    def update(self, delta_time: float) -> None:
        return None

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def nearest(self, player: Player):
        return None

    def interact(self, player: Player) -> str:
        self.last_hint = "The pressure throne lies ahead. Reach the Hadal Sovereign."
        return self.last_hint

    def is_boss_vulnerable(self) -> bool:
        return True


class PressureDepthSystem:
    """Per-player exposure timer matching PressureDomeSystem's authored defaults."""

    def __init__(self) -> None:
        self.exposure = 0.0
        self.grace_remaining = 0.0
        self.damage_cooldown = 0.0
        self.warning = False
        self.dome_id: str | None = None

    def reset(self) -> None:
        self.exposure = 0.0
        self.grace_remaining = 0.0
        self.damage_cooldown = 0.0
        self.warning = False
        self.dome_id = None

    def update(self, player: Player, delta_time: float, puzzle_states: dict[str, bool | int]) -> dict[str, object]:
        dt = max(0.0, float(delta_time))
        x, y, width, height = PRESSURE_ZONE_BOUNDS
        in_zone = (
            player.x < x + width and player.x + player.width > x
            and player.y < y + height and player.y + player.height > y
        )
        active_dome = None
        if in_zone:
            for dome in PRESSURE_DOMES:
                overlaps = (
                    player.x < dome.x + dome.width and player.x + player.width > dome.x
                    and player.y < dome.y + dome.height and player.y + player.height > dome.y
                )
                powered = dome.device_id is None or puzzle_states.get(dome.device_id) == dome.device_value
                if overlaps and powered:
                    active_dome = dome
                    break

        previous_exposure = self.exposure
        previous_warning = self.warning
        damage = False
        if not in_zone or active_dome is not None:
            self.exposure = max(0.0, self.exposure - PRESSURE_RECOVERY_PER_SECOND * dt)
        else:
            self.exposure = min(PRESSURE_MAX_EXPOSURE, self.exposure + PRESSURE_EXPOSURE_PER_SECOND * dt)
            if self.exposure >= PRESSURE_MAX_EXPOSURE:
                if previous_exposure < PRESSURE_MAX_EXPOSURE:
                    self.grace_remaining = PRESSURE_GRACE_SECONDS
                    self.damage_cooldown = 0.0
                elif self.grace_remaining > 0:
                    self.grace_remaining = max(0.0, self.grace_remaining - dt)
                    if self.grace_remaining == 0:
                        self.damage_cooldown = PRESSURE_DAMAGE_INTERVAL_SECONDS
                        damage = True
                else:
                    self.damage_cooldown -= dt
                    if self.damage_cooldown <= 0:
                        self.damage_cooldown = PRESSURE_DAMAGE_INTERVAL_SECONDS
                        damage = True

        if self.exposure < PRESSURE_MAX_EXPOSURE:
            self.grace_remaining = 0.0
            self.damage_cooldown = 0.0

        self.warning = self.exposure >= PRESSURE_WARNING_AT
        self.dome_id = active_dome.id if active_dome else None
        return {
            "in_zone": in_zone,
            "protected": active_dome is not None,
            "dome_id": self.dome_id,
            "exposure": self.exposure,
            "max_exposure": PRESSURE_MAX_EXPOSURE,
            "warning": self.warning,
            "warning_started": self.warning and not previous_warning,
            "critical": self.exposure >= PRESSURE_MAX_EXPOSURE,
            "grace_remaining": self.grace_remaining,
            "damage": damage,
            "recovering": self.exposure < previous_exposure,
        }
