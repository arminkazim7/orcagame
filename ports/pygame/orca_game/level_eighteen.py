"""Hadal Depths Dive 3: pressure survival and the no-device boss approach.

The JavaScript level has no PUZZLE_LEVELS[18] entry. It therefore enters with
an already-complete, empty puzzle and uses pressure domes as its environmental
survival mechanic before the Hadal Sovereign encounter.
"""
from __future__ import annotations

from .models import Player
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
