"""Small data models shared by the Python game systems.

Requirements: OG-MODEL-001.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Platform:
    """A world-space rectangular collision surface."""

    x: float
    y: float
    width: float
    height: float
    one_way: bool = False
    id: str = ""
    # Radians, positive clockwise in screen coordinates. For a one-way
    # platform this rotates the top collision edge about its centre.
    angle: float = 0.0

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Platform width and height must be positive")
        if not math.isfinite(self.angle):
            raise ValueError("Platform angle must be finite")


@dataclass(slots=True)
class Player:
    """Runtime state for one playable character."""

    x: float = 80.0
    y: float = 300.0
    base_width: float = 66.0
    base_height: float = 43.0
    vx: float = 0.0
    vy: float = 0.0
    facing: int = 1
    grounded: bool = False
    size_scale: float = 1.0
    jump_scale: float = 1.0
    current_flow_x: float = 0.0
    current_flow_y: float = 0.0
    current_surf_multiplier: float = 1.0
    is_surfing_current: bool = False
    animation_state: str = "idle"
    animation_time: float = 0.0
    character_type: str = "orca"
    invulnerability_seconds: float = 0.0
    protection_hits: int = 0
    active_power_up: str | None = None
    double_shot: bool = False
    kelp_anchor_id: str | None = None
    kelp_anchor_launch_impulse: bool = False

    @property
    def width(self) -> float:
        return self.base_width * self.size_scale

    @property
    def height(self) -> float:
        return self.base_height * self.size_scale

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2


@dataclass(slots=True)
class Projectile:
    """Player seedshot projectile in world coordinates."""

    x: float
    y: float
    vx: float
    vy: float = 0.0
    radius: float = 5.0
    alive: bool = True
    damage: int = 1
