"""World-to-screen camera following the lead player.

Requirements: OG-CAMERA-001.
"""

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

    def follow(
        self,
        player: Player,
        partner: Player | None = None,
        *,
        look_ahead_y: float = 0.0,
        allow_above_world: bool = False,
    ) -> None:
        if partner is None:
            focus_x = player.center_x
            focus_y = player.center_y
        else:
            focus_x = (player.center_x + partner.center_x) / 2
            focus_y = (player.center_y + partner.center_y) / 2
        target_x = focus_x - self.viewport_width * self.lead
        target_y = focus_y - self.viewport_height * 0.55 + float(look_ahead_y)
        max_x = max(0.0, self.world_width - self.viewport_width)
        max_y = max(0.0, self.world_height - self.viewport_height)
        self.x = min(max(target_x, 0.0), max_x)
        minimum_y = min(0.0, float(look_ahead_y)) if allow_above_world else 0.0
        self.y = min(max(target_y, minimum_y), max_y)

    def world_to_screen(self, x: float, y: float) -> tuple[float, float]:
        return x - self.x, y - self.y
