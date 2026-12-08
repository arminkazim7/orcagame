"""Initial migration practice area.

This is deliberately not presented as a converted campaign level. Campaign data
will be imported from the authored JavaScript catalogue in a later migration slice.
"""

from __future__ import annotations

from dataclasses import dataclass

from .config import GROUND_Y, WORLD_HEIGHT, WORLD_WIDTH
from .models import Platform


@dataclass(frozen=True, slots=True)
class PracticeWorld:
    name: str = "Swimming Practice Area"
    width: int = WORLD_WIDTH
    height: int = WORLD_HEIGHT
    platforms: tuple[Platform, ...] = (
        Platform(0, GROUND_Y, WORLD_WIDTH, WORLD_HEIGHT - GROUND_Y, False),
        Platform(420, 382, 230, 18, True),
        Platform(930, 318, 210, 18, True),
        Platform(1_520, 400, 270, 18, True),
        Platform(2_050, 350, 190, 18, True),
    )
