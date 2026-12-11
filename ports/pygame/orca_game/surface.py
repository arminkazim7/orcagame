"""Momentum-gated surface crossings for under-ice swimming.

The system is deliberately data-driven: level authors provide the ice line and
openings. It does not own player movement or air budgets; SwimPhysics remains
the movement authority and BreathSystem remains the survival authority.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable

from .models import Player


@dataclass(frozen=True, slots=True)
class SurfaceOpening:
    """A world-space gap in an otherwise solid water surface."""

    id: str
    x: float
    width: float

    def __post_init__(self) -> None:
        if not self.id or not all(math.isfinite(v) for v in (self.x, self.width)):
            raise ValueError("Surface opening requires an ID and finite bounds")
        if self.width <= 0:
            raise ValueError(f"Surface opening {self.id!r} must have positive width")


@dataclass(frozen=True, slots=True)
class SurfaceCrossing:
    """Result of attempting to cross an authored water surface."""

    crossed: bool
    opening_id: str | None
    reason: str


class SurfaceSystem:
    """Resolve upward crossings through authored openings using swim momentum."""

    def __init__(
        self,
        *,
        surface_y: float,
        openings: Iterable[SurfaceOpening],
        minimum_breach_speed: float = 175.0,
        breach_damping: float = 0.72,
    ) -> None:
        values = (surface_y, minimum_breach_speed, breach_damping)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Surface system values must be finite")
        if minimum_breach_speed <= 0 or not 0 < breach_damping <= 1:
            raise ValueError("Invalid breach speed or damping")
        self.surface_y = float(surface_y)
        self.openings = tuple(openings)
        if len({opening.id for opening in self.openings}) != len(self.openings):
            raise ValueError("Surface opening IDs must be unique")
        self.minimum_breach_speed = float(minimum_breach_speed)
        self.breach_damping = float(breach_damping)

    def opening_for(self, player: Player) -> SurfaceOpening | None:
        """Return the opening containing the player's horizontal centre."""
        centre_x = player.center_x
        return next((
            opening for opening in self.openings
            if opening.x <= centre_x <= opening.x + opening.width
        ), None)

    def try_cross(self, player: Player, *, previous_top: float | None = None) -> SurfaceCrossing:
        """Attempt a surface crossing after a physics step.

        A diver must approach from below, overlap an authored opening, and
        carry enough upward velocity. Failed attempts are resolved against the
        surface instead of allowing an accidental clip-through.
        """
        before = player.y if previous_top is None else float(previous_top)
        if before < self.surface_y or player.y >= self.surface_y:
            return SurfaceCrossing(False, None, "no-crossing")
        opening = self.opening_for(player)
        if opening is None:
            player.y = self.surface_y
            player.vy = 0.0
            return SurfaceCrossing(False, None, "blocked-by-ice")
        if player.vy > -self.minimum_breach_speed:
            player.y = self.surface_y
            player.vy = 0.0
            return SurfaceCrossing(False, opening.id, "insufficient-momentum")
        player.vy *= self.breach_damping
        return SurfaceCrossing(True, opening.id, "breached")

    def resolve_return(self, player: Player, *, previous_top: float) -> SurfaceCrossing:
        """Resolve a diver returning from above the ice surface.

        Returning through an authored opening is allowed; solid ice catches
        the diver from above and removes downward velocity.
        """
        if previous_top >= self.surface_y or player.y < self.surface_y:
            return SurfaceCrossing(False, None, "no-return")
        opening = self.opening_for(player)
        if opening is None:
            player.y = self.surface_y - player.height
            player.vy = 0.0
            return SurfaceCrossing(False, None, "blocked-by-ice")
        return SurfaceCrossing(True, opening.id, "returned")

    def is_above_surface(self, player: Player) -> bool:
        """Whether the diver is in open air above an authored surface gap."""
        return player.y + player.height <= self.surface_y and self.opening_for(player) is not None

    def camera_look_ahead(self, player: Player, *, maximum: float = 105.0) -> float:
        """Return a bounded upward camera bias for a breach/spyhop."""
        if not math.isfinite(maximum) or maximum < 0:
            raise ValueError("Camera look-ahead maximum must be finite and non-negative")
        distance_to_surface = max(0.0, player.y - self.surface_y)
        proximity = max(0.0, 1.0 - distance_to_surface / 180.0)
        upward_motion = max(0.0, min(1.0, -player.vy / self.minimum_breach_speed))
        return -maximum * proximity * upward_motion
