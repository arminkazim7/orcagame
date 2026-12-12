"""Small data-driven objective adapter for v1 custom levels."""
from __future__ import annotations

from typing import Any, Mapping


class CustomLevelPuzzle:
    """Implements the puzzle surface consumed by Game without campaign mechanics."""

    def __init__(self, objective: Mapping[str, Any], collectibles=(), enemy_count: int = 0) -> None:
        self.objective = dict(objective)
        self.kind = str(self.objective.get("type", "reach_exit"))
        self.target = max(1, int(self.objective.get("count", 1)))
        self.target_kind = str(self.objective.get("target", "powerup"))
        self.badge_total = sum(item.kind == "badge" for item in collectibles)
        self.progress_count = 0
        self.enemy_remaining = max(0, int(enemy_count))
        self.completed = self.kind == "reach_exit"
        self.last_hint = ""
        self.last_interaction_id = None
        self.states: dict[str, Any] = {}
        self.definition: dict[str, Any] = {"title": "Custom level objective"}
        self.devices: tuple[Any, ...] = ()
        self.light_obstacles: tuple[Any, ...] = ()
        self.beam_segments: tuple[Any, ...] = ()
        self.thermal_warning = False
        self.player_is_riding_floe = False
        self.gate_blocked = False
        self.floe_transform = None

    @property
    def progress(self) -> tuple[int, int]:
        if self.kind == "collect_all_badges":
            return min(self.progress_count, self.badge_total), self.badge_total
        if self.kind == "collect_n":
            return min(self.progress_count, self.target), self.target
        if self.kind == "defeat_all_enemies":
            return max(0, int(self._initial_enemy_count - self.enemy_remaining)), self._initial_enemy_count
        return (1, 1) if self.completed else (0, 1)

    @property
    def _initial_enemy_count(self) -> int:
        return max(0, int(getattr(self, "initial_enemy_count", self.enemy_remaining)))

    def collect(self, collectible: Any) -> None:
        if self.completed:
            return
        if self.kind == "collect_all_badges" and collectible.kind == "badge":
            self.progress_count += 1
            self.completed = self.progress_count >= self.badge_total
        elif self.kind == "collect_n" and collectible.kind in (
            ("badge", "powerup") if self.target_kind == "either" else (self.target_kind,)
        ):
            self.progress_count += 1
            self.completed = self.progress_count >= self.target

    def enemy_defeated(self) -> None:
        self.enemy_remaining = max(0, self.enemy_remaining - 1)
        if self.kind == "defeat_all_enemies" and self.enemy_remaining == 0:
            self.completed = True

    def set_enemies_remaining(self, count: int) -> None:
        self.enemy_remaining = max(0, int(count))
        if self.kind == "defeat_all_enemies" and self.enemy_remaining == 0:
            self.completed = True

    def boss_defeated(self) -> None:
        if self.kind == "defeat_boss":
            self.completed = True

    def update(self, *args: Any, **kwargs: Any) -> None:
        return None

    def sonar(self, *args: Any, **kwargs: Any) -> None:
        return None

    def update_boss_station(self, *args: Any, **kwargs: Any) -> None:
        return None

    def is_boss_vulnerable(self, *args: Any, **kwargs: Any) -> bool:
        return True

    def emit_call(self, *args: Any, **kwargs: Any) -> None:
        return None

    def update_environment(self, *args: Any, **kwargs: Any) -> None:
        return None

    def update_entities_current(self, *args: Any, **kwargs: Any) -> None:
        return None

    def update_companion(self, *args: Any, **kwargs: Any) -> None:
        return None

    def update_anchor(self, *args: Any, **kwargs: Any) -> bool:
        return False

    def nearest(self, *args: Any, **kwargs: Any) -> None:
        return None

    def interact(self, *args: Any, **kwargs: Any) -> str:
        return "There are no puzzle devices in this custom level."

    def interact_from_shade(self, *args: Any, **kwargs: Any) -> str:
        return self.interact(*args, **kwargs)

    def update_shade_occupancy(self, *args: Any, **kwargs: Any) -> None:
        return None

    def update_floes(self, *args: Any, **kwargs: Any) -> None:
        return None
