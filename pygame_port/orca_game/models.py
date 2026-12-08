"""Small data models shared by the Python game systems."""

from __future__ import annotations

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

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Platform width and height must be positive")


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
    character_type: str = "orca"
    invulnerability_seconds: float = 0.0
    protection_hits: int = 0
    active_power_up: str | None = None
    double_shot: bool = False
    animation_time: float = 0.0
    character_type: str = "orca"
    invulnerability_seconds: float = 0.0
    protection_hits: int = 0
    active_power_up: str | None = None
    double_shot: bool = False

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


@dataclass(slots=True)
class Projectile:
    """Player seedshot projectile in world coordinates."""

    x: float
    y: float
    vx: float
    vy: float = 0.0
    radius: float = 5.0
    alive: bool = True
