"""Data-driven moving one-way platforms for custom levels.

The runtime keeps platform motion independent of campaign puzzle classes. Each
platform can be pushed by divers, accelerated by a gated current, buoyed within
an authored basin and latched at a completion mooring.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

from .models import Platform, Player


class MovingPlatformSet:
    """Bounded floating platforms with player pushing, current and mooring state."""

    def __init__(self, definitions: Sequence[Mapping[str, Any]]) -> None:
        self.definitions = tuple(dict(item) for item in definitions)
        self.motion: dict[str, dict[str, float]] = {}
        self.water_surfaces: dict[str, float] = {}
        for item in self.definitions:
            object_id = str(item["id"])
            self.motion[object_id] = {
                "x": float(item["x"]), "y": float(item["y"]),
                "vx": 0.0, "vy": 0.0,
            }
            water = item.get("water")
            if isinstance(water, Mapping):
                water_id = object_id
                self.water_surfaces[water_id] = float(water.get("surface_y", item["y"]))

    def transform(self, object_id: str) -> tuple[float, float]:
        motion = self.motion[object_id]
        return motion["x"], motion["y"]

    def platforms(self) -> tuple[Platform, ...]:
        """Return one-way collision tops at each platform's current transform."""
        result = []
        for item in self.definitions:
            object_id = str(item["id"])
            motion = self.motion[object_id]
            result.append(Platform(
                motion["x"], motion["y"],
                float(item["w"]), 16.0, True, f"moving-platform-{object_id}",
            ))
        return tuple(result)

    def is_riding(self, player: Player, object_id: str) -> bool:
        if not player.grounded:
            return False
        item = self._definition(object_id)
        motion = self.motion[object_id]
        top = motion["y"]
        overlaps = (
            player.x + player.width > motion["x"]
            and player.x < motion["x"] + float(item["w"])
        )
        return overlaps and abs((player.y + player.height) - top) <= 7.0

    def carry(self, player: Player, object_id: str, previous: tuple[float, float]) -> None:
        old_x, old_y = previous
        new_x, new_y = self.transform(object_id)
        player.x += new_x - old_x
        player.y += new_y - old_y

    def update(
        self,
        delta_time: float,
        players: Sequence[Player],
        states: dict[str, Any],
    ) -> None:
        dt = max(0.0, min(float(delta_time), 1.0 / 30.0))
        for item in self.definitions:
            object_id = str(item["id"])
            motion = self.motion[object_id]
            width, height = float(item["w"]), float(item["h"])
            x, y = motion["x"], motion["y"]
            ax = 0.0
            ay = (float(item.get("y", y)) - y) * float(item.get("buoyancy_stiffness", 15.0))
            water = item.get("water")
            submerged = 0.0
            if isinstance(water, Mapping):
                valve_id = water.get("valve_device")
                active = valve_id is not None and states.get(str(valve_id)) == water.get("device_value", True)
                target_surface = float(water.get("active_surface_y" if active else "surface_y", y + height))
                surface = self.water_surfaces[object_id]
                transition = float(water.get("transition_speed", 90.0))
                change = max(-transition * dt, min(transition * dt, target_surface - surface))
                surface += change
                self.water_surfaces[object_id] = surface
                basin_left = float(water.get("x", -math.inf))
                basin_top = float(water.get("y", -math.inf))
                basin_right = basin_left + float(water.get("w", math.inf))
                basin_bottom = basin_top + float(water.get("h", math.inf))
                if (x + width > basin_left and x < basin_right
                        and y + height > surface and y < basin_bottom):
                    submerged = max(0.0, min(1.0, (y + height - max(y, surface)) / height))
                    ay -= float(water.get("buoyancy", 0.0)) * submerged
                    damping = math.exp(-float(water.get("drag", 0.0)) * submerged * dt)
                    motion["vx"] *= damping
                    motion["vy"] *= damping
            current = item.get("current")
            if isinstance(current, Mapping):
                gate_id = current.get("device_id")
                gate_open = gate_id is None or states.get(str(gate_id)) == current.get("device_value", True)
                if gate_open and (
                    x + width > float(current["x"])
                    and x < float(current["x"]) + float(current["w"])
                    and y + height > float(current["y"])
                    and y < float(current["y"]) + float(current["h"])
                ):
                    ax += float(current.get("flow_x", 0.0)) * 2.0
                    ay += float(current.get("flow_y", 0.0)) * 2.0

            # Physical pushes are evaluated in the platform's horizontal frame.
            for player in players:
                if (player.y + player.height <= y + 3.0
                        or player.y >= y + height - 3.0):
                    continue
                relative_speed = player.vx - motion["vx"]
                left_gap = x - (player.x + player.width)
                right_gap = player.x - (x + width)
                push_band = float(item.get("push_band", 15.0))
                if -player.width <= left_gap <= push_band and relative_speed > 12.0:
                    ax += min(float(item.get("push_acceleration", 2.2 * relative_speed)),
                              float(item.get("max_push_acceleration", 520.0)))
                elif -player.width <= right_gap <= push_band and relative_speed < -12.0:
                    ax += max(float(item.get("push_acceleration", 2.2 * relative_speed)),
                              -float(item.get("max_push_acceleration", 520.0)))

            max_speed = float(item.get("max_speed", 185.0))
            damping = float(item.get("damping", 1.25))
            motion["vx"] = max(-max_speed, min(max_speed, motion["vx"] + ax * dt))
            motion["vy"] += ay * dt
            motion["x"] += motion["vx"] * dt
            motion["y"] += motion["vy"] * dt
            motion["vx"] *= math.exp(-damping * dt)

            min_x, max_x = float(item.get("min_x", item["x"])), float(item.get("max_x", item["target_x"]))
            motion["x"] = max(min_x, min(max_x, motion["x"]))
            base_y = float(item["y"])
            motion["y"] = max(base_y - 22.0, min(base_y + 22.0, motion["y"]))

            target_x = float(item["target_x"])
            docked = (
                abs(motion["x"] - target_x) <= float(item.get("mooring_radius", 12.0))
                and abs(motion["vx"]) <= float(item.get("dock_speed", 22.0))
            )
            if docked:
                motion["x"], motion["y"] = target_x, base_y
                motion["vx"] = motion["vy"] = 0.0
            states[object_id] = 1 if docked else 0
            mooring_id = item.get("mooring_device")
            if mooring_id:
                states[str(mooring_id)] = bool(docked)

    def _definition(self, object_id: str) -> dict[str, Any]:
        return next(item for item in self.definitions if str(item["id"]) == object_id)
