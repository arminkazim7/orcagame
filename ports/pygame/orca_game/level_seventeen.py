"""Hadal Depths Dive 2 runtime shell.

The JavaScript puzzle catalogue has no level-17 entry. This level therefore
uses the authored traversal layout and hazards without borrowing another
level's puzzle objective.
"""
from __future__ import annotations

from .models import Player


class LevelSeventeenPuzzle:
    """No authored device puzzle is defined for level 17 in puzzle-data.js."""

    devices: tuple[()] = ()
    states: dict[str, bool] = {}
    last_hint = ""

    @property
    def completed(self) -> bool:
        return True

    @property
    def progress(self) -> tuple[int, int]:
        return (0, 0)

    def nearest(self, player: Player) -> None:
        return None

    def interact(self, player: Player) -> str:
        self.last_hint = "No pressure-station controls remain here. Swim to the abyss gate."
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def update(self, delta_time: float) -> None:
        return None
