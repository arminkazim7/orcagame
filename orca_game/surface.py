"""Opt-in Arctic surface, ice-cover, breach and spyhop simulation.

The JavaScript reference currently supplies under-ice breath zones but not the
surface actions. This module implements the documented F-05 Pygame extension as
authored level data; it does not change non-Arctic levels.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Iterable


@dataclass(frozen=True, slots=True)
class SurfaceProfile:
    waterline_y: float
    holes: tuple[tuple[str, float, float, float, float], ...]
    breach_min_speed: float = 155.0
    air_gravity: float = 620.0
    max_airtime: float = 1.15
    spyhop_hold_seconds: float = 0.18
    spyhop_offset: float = 10.0
    surface_drag: float = 0.985

    def __post_init__(self) -> None:
        values = (self.waterline_y, self.breach_min_speed, self.air_gravity,
                  self.max_airtime, self.spyhop_hold_seconds, self.spyhop_offset,
                  self.surface_drag)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Surface profile values must be finite")
        if self.waterline_y <= 0 or self.breach_min_speed <= 0 or self.air_gravity <= 0:
            raise ValueError("Invalid waterline or breach tuning")
        if self.max_airtime <= 0 or self.spyhop_hold_seconds <= 0 or not 0 < self.surface_drag <= 1:
            raise ValueError("Invalid surface timing or drag")
        if len(self.holes) > 16:
            raise ValueError("Surface profile exceeds the bounded air-hole limit")
        for hole_id, x, y, width, height in self.holes:
            if not hole_id or not all(math.isfinite(v) for v in (x, y, width, height)) or width <= 0 or height <= 0:
                raise ValueError("Invalid authored surface opening")


def arctic_surface_profile() -> SurfaceProfile:
    """Five source-aligned Arctic air holes; only this world opts into the surface."""
    centres = (480.0, 1510.0, 2580.0, 3690.0, 4470.0)
    holes = tuple(
        (f"arctic-surface-hole-{index + 1}", max(0.0, min(4610.0, centre - 95.0)),
         70.0, 190.0, 180.0)
        for index, centre in enumerate(centres)
    )
    return SurfaceProfile(waterline_y=70.0, holes=holes)


@dataclass(frozen=True, slots=True)
class SurfaceOpening:
    """Compatibility view of an authored opening in the ice cover."""

    id: str
    x: float
    width: float

    def __post_init__(self) -> None:
        if not self.id or not all(math.isfinite(value) for value in (self.x, self.width)) or self.width <= 0:
            raise ValueError("Invalid surface opening.")


@dataclass(frozen=True, slots=True)
class SurfaceCrossing:
    """Result of attempting to cross an authored surface."""

    crossed: bool
    opening_id: str | None
    reason: str


@dataclass(slots=True)
class SurfaceState:
    airborne: bool = False
    airtime: float = 0.0
    spyhop_seconds: float = 0.0
    spyhop_active: bool = False
    breached: bool = False


class SurfaceSystem:
    """Per-diver surface state with momentum-gated breaches and low-speed spyhops."""

    def __init__(
        self,
        profile: SurfaceProfile | None = None,
        *,
        surface_y: float | None = None,
        openings: Iterable[SurfaceOpening] | None = None,
        minimum_breach_speed: float = 175.0,
        breach_damping: float = 0.72,
    ) -> None:
        # Keep the original isolated primitive API usable while the integrated
        # campaign path uses the richer authored SurfaceProfile.
        if profile is None:
            if surface_y is None or openings is None:
                raise ValueError("Supply a surface profile or an authored surface and openings.")
            openings = tuple(openings)
            if len({opening.id for opening in openings}) != len(openings):
                raise ValueError("Surface opening IDs must be unique.")
            profile = SurfaceProfile(
                waterline_y=float(surface_y),
                holes=tuple((opening.id, opening.x, float(surface_y), opening.width, 180.0)
                            for opening in openings),
                breach_min_speed=float(minimum_breach_speed),
            )
        if not math.isfinite(breach_damping) or not 0 < breach_damping <= 1:
            raise ValueError("Invalid breach damping.")
        self.profile = profile
        self.surface_y = profile.waterline_y
        self.openings = tuple(
            SurfaceOpening(hole_id, x, width)
            for hole_id, x, _y, width, _height in profile.holes
        )
        self.breach_damping = float(breach_damping)
        self.states: dict[int, SurfaceState] = {}

    def state_for(self, player_index: int) -> SurfaceState:
        if type(player_index) is not int or player_index < 0:
            raise ValueError("Player index must be a non-negative integer")
        return self.states.setdefault(player_index, SurfaceState())

    def _in_opening(self, player: Any) -> bool:
        centre = player.x + player.width / 2
        return any(x <= centre <= x + width for _, x, _, width, _ in self.profile.holes)

    def update_after_swim(
        self, player: Any, controls: Any, delta_time: float,
        player_index: int = 0, previous_bottom: float | None = None,
        previous_top: float | None = None,
    ) -> dict[str, Any]:
        dt = max(0.0, min(float(delta_time), 0.05))
        state = self.state_for(player_index)
        waterline = self.profile.waterline_y
        bottom = player.y + player.height
        old_bottom = bottom if previous_bottom is None else previous_bottom
        up = bool(controls and controls.is_down("up"))
        opening = self._in_opening(player)

        if state.airborne:
            return self.update_airborne(player, dt, player_index)

        if state.spyhop_active:
            if up and opening:
                player.y = waterline - player.height + self.profile.spyhop_offset
                player.vy = 0.0
                return self._result(state, opening)
            state.spyhop_active = False
            state.spyhop_seconds = 0.0

        crossed = old_bottom >= waterline and bottom < waterline
        ice_top = waterline - 10.0
        returned = previous_bottom is not None and previous_bottom <= ice_top < bottom
        returned_from_above = (
            previous_top is not None and previous_top < waterline <= player.y
        )
        touched_ice_from_below = (
            previous_top is not None and previous_top >= waterline and player.y < waterline
        )
        overlaps_solid_ice = not opening and player.y < waterline and bottom > ice_top
        near_surface = bottom <= waterline + 18.0
        if overlaps_solid_ice:
            # A spyhopping diver cannot slide sideways out of the opening while
            # their body still overlaps the solid roof.
            player.y = waterline if touched_ice_from_below else ice_top - player.height
            player.vy = 0.0
            state.spyhop_seconds = 0.0
            state.spyhop_active = False
        elif touched_ice_from_below and not opening:
            player.y = waterline
            player.vy = 0.0
            state.spyhop_seconds = 0.0
        elif returned_from_above and not opening:
            # The diver crossed downward through the waterline outside an
            # authored opening. Stop at the waterline boundary rather than
            # allowing the diver to pass through the solid ice.
            player.y = waterline - player.height
            player.vy = 0.0
            state.spyhop_seconds = 0.0
            state.spyhop_active = False
        elif returned:
            if not opening:
                player.y = ice_top - player.height
                player.vy = 0.0
            else:
                state.spyhop_active = False
                state.spyhop_seconds = 0.0
        elif crossed:
            if not opening:
                player.y = waterline
                player.vy = 0.0
                state.spyhop_seconds = 0.0
            elif player.vy <= -self.profile.breach_min_speed:
                state.airborne = True
                state.airtime = 0.0
                state.breached = True
                player.y = min(player.y, waterline - player.height - 1.0)
            else:
                player.y = waterline - player.height + self.profile.spyhop_offset
                player.vy = 0.0
                state.spyhop_seconds = state.spyhop_seconds + dt if up else 0.0
                if state.spyhop_seconds >= self.profile.spyhop_hold_seconds:
                    state.spyhop_active = True
        elif near_surface and opening and up and abs(player.vy) < self.profile.breach_min_speed:
            state.spyhop_seconds += dt
            player.vy = 0.0
            if state.spyhop_seconds >= self.profile.spyhop_hold_seconds:
                state.spyhop_active = True
                player.y = waterline - player.height + self.profile.spyhop_offset
                player.vy = 0.0
        else:
            state.spyhop_seconds = 0.0

        return self._result(state, opening)

    def update_airborne(self, player: Any, delta_time: float, player_index: int = 0) -> dict[str, Any]:
        dt = max(0.0, min(float(delta_time), 0.05))
        state = self.state_for(player_index)
        if not state.airborne:
            return self._result(state, self._in_opening(player))
        state.airtime += dt
        player.vy += self.profile.air_gravity * dt
        player.vx *= self.profile.surface_drag
        player.x += player.vx * dt
        player.y += player.vy * dt
        hit_ice = player.y + player.height >= self.profile.waterline_y - 10.0
        hit_waterline = player.y + player.height >= self.profile.waterline_y
        timed_out = state.airtime >= self.profile.max_airtime
        opening = self._in_opening(player)
        if (hit_ice and not opening) or (hit_waterline and opening) or timed_out:
            # The ice roof is solid from above too. A diver may return to the
            # water only through an authored opening; otherwise they settle on
            # top of the ice and can swim across it to find a gap.
            if opening and (hit_waterline or timed_out):
                player.y = self.profile.waterline_y - player.height + 1.0
            else:
                player.y = self.profile.waterline_y - 10.0 - player.height
            player.vy = 0.0
            state.airborne = False
            state.airtime = 0.0
            state.spyhop_seconds = 0.0
            state.spyhop_active = False
        return self._result(state, self._in_opening(player))

    def try_cross(self, player: Any, *, previous_top: float | None = None) -> Any:
        """Compatibility crossing API used by the original isolated surface slice."""
        before = player.y if previous_top is None else float(previous_top)
        if before < self.surface_y or player.y >= self.surface_y:
            return SurfaceCrossing(False, None, "no-crossing")
        opening = next((item for item in self.openings
                        if item.x <= player.center_x <= item.x + item.width), None)
        if opening is None:
            player.y = self.surface_y
            player.vy = 0.0
            return SurfaceCrossing(False, None, "blocked-by-ice")
        if player.vy > -self.profile.breach_min_speed:
            player.y = self.surface_y
            player.vy = 0.0
            return SurfaceCrossing(False, opening.id, "insufficient-momentum")
        player.vy *= self.breach_damping
        return SurfaceCrossing(True, opening.id, "breached")

    def resolve_return(self, player: Any, *, previous_top: float) -> Any:
        """Resolve a return from above; solid ice blocks every non-opening."""
        if previous_top >= self.surface_y or player.y < self.surface_y:
            return SurfaceCrossing(False, None, "no-return")
        opening = next((item for item in self.openings
                        if item.x <= player.center_x <= item.x + item.width), None)
        if opening is None:
            player.y = self.surface_y - player.height
            player.vy = 0.0
            return SurfaceCrossing(False, None, "blocked-by-ice")
        return SurfaceCrossing(True, opening.id, "returned")

    def is_above_surface(self, player: Any) -> bool:
        return player.y + player.height <= self.surface_y and self._in_opening(player)

    def camera_look_ahead(self, player: Any | None = None, *, maximum: float = 105.0) -> float:
        if player is None:
            return self.camera_lookahead()
        if not math.isfinite(maximum) or maximum < 0:
            raise ValueError("Camera look-ahead maximum must be finite and non-negative")
        distance_to_surface = max(0.0, player.y - self.surface_y)
        proximity = max(0.0, 1.0 - distance_to_surface / 180.0)
        upward_motion = max(0.0, min(1.0, -player.vy / self.profile.breach_min_speed))
        return -maximum * proximity * upward_motion

    def camera_lookahead(self) -> float:
        if any(state.airborne for state in self.states.values()):
            return -108.0
        if any(state.spyhop_active for state in self.states.values()):
            return -82.0
        return 0.0

    def resume_state(self) -> dict[str, Any]:
        """Return bounded JSON-safe state for active divers."""
        return {
            "version": 1,
            "states": {
                str(index): {
                    "airborne": state.airborne,
                    "airtime": state.airtime,
                    "spyhop_seconds": state.spyhop_seconds,
                    "spyhop_active": state.spyhop_active,
                    "breached": state.breached,
                }
                for index, state in sorted(self.states.items())
            },
        }

    def validate_resume_state(self, data: Any, *, coop: bool) -> bool:
        if not isinstance(data, dict) or set(data) != {"version", "states"} or data.get("version") != 1:
            return False
        states = data.get("states")
        if not isinstance(states, dict) or len(states) > (2 if coop else 1):
            return False
        allowed = {"0", "1"} if coop else {"0"}
        for index, saved in states.items():
            if index not in allowed or not isinstance(saved, dict) or set(saved) != {
                "airborne", "airtime", "spyhop_seconds", "spyhop_active", "breached"
            }:
                return False
            if any(type(saved[key]) is not bool for key in ("airborne", "spyhop_active", "breached")):
                return False
            for key in ("airtime", "spyhop_seconds"):
                value = saved[key]
                if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                    return False
            if saved["airtime"] > self.profile.max_airtime or saved["spyhop_seconds"] > self.profile.spyhop_hold_seconds + 1e-6:
                return False
            if saved["airborne"] and saved["spyhop_active"]:
                return False
        return True

    def restore_resume_state(self, data: Any) -> None:
        if not self.validate_resume_state(data, coop=("1" in data.get("states", {}))):
            raise ValueError("Invalid Arctic surface resume state.")
        restored: dict[int, SurfaceState] = {}
        for index, saved in data["states"].items():
            state = SurfaceState(
                airborne=saved["airborne"],
                airtime=float(saved["airtime"]),
                spyhop_seconds=float(saved["spyhop_seconds"]),
                spyhop_active=saved["spyhop_active"],
                breached=saved["breached"],
            )
            if state.airtime > self.profile.max_airtime or state.spyhop_seconds > self.profile.spyhop_hold_seconds + 1e-6:
                raise ValueError("Arctic surface resume timer exceeds its authored limit.")
            restored[int(index)] = state
        self.states = restored

    def reset(self, player_index: int | None = None) -> None:
        if player_index is None:
            self.states.clear()
        else:
            self.states.pop(player_index, None)

    @staticmethod
    def _result(state: SurfaceState, opening: bool) -> dict[str, Any]:
        return {
            "airborne": state.airborne,
            "spyhop": state.spyhop_active,
            "opening": opening,
            "breached": state.breached,
        }
