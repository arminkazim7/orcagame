"""World-to-screen camera following the lead player."""

from __future__ import annotations

from dataclasses import dataclass

from .config import CAMERA_LEAD
from .models import Player


@dataclass(slots=True)
class Camera:
    viewport_width: int = 960
    viewport_height: int = 540
    world_width: int = 24_000
    world_height: int = 840
    lead: float = CAMERA_LEAD
    x: float = 0.0
    y: float = 0.0

    def follow(self, player: Player) -> None:
        target_x = player.x - self.viewport_width * self.lead
        target_y = player.center_y - self.viewport_height * 0.55
        max_x = max(0.0, self.world_width - self.viewport_width)
        max_y = max(0.0, self.world_height - self.viewport_height)
        self.x = min(max(target_x, 0.0), max_x)
        self.y = min(max(target_y, 0.0), max_y)

    def world_to_screen(self, x: float, y: float) -> tuple[float, float]:
        return x - self.x, y - self.y
