"""Data-driven moving one-way platforms for custom levels.

The runtime keeps floe motion independent of campaign puzzle classes while
retaining the centre-based basin, current, push and mooring rules of Level 14.


Requirements: OG-MOVING-PLATFORM-001.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

from .models import Platform, Player


def _same_typed_state(actual: Any, expected: Any) -> bool:
    """Match puzzle gates with JavaScript strict-equality semantics."""
    return type(actual) is type(expected) and actual == expected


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
                "vx": 0.0, "vy": 0.0, "angle": 0.0, "angular_velocity": 0.0,
            }
            water = item.get("water")
            if isinstance(water, Mapping):
                self.water_surfaces[object_id] = float(water.get("surface_y", item["y"]))

    def reset(self) -> None:
        """Restore authored positions, zero motion and reset water surfaces."""
        self.motion = {
            str(item["id"]): {
                "x": float(item["x"]), "y": float(item["y"]),
                "vx": 0.0, "vy": 0.0, "angle": 0.0,
                "angular_velocity": 0.0,
            }
            for item in self.definitions
        }
        self.water_surfaces = {
            str(item["id"]): float(item["water"].get("surface_y", item["y"]))
            for item in self.definitions
            if isinstance(item.get("water"), Mapping)
        }

    def transform(self, object_id: str) -> tuple[float, float]:
        motion = self.motion[object_id]
        return motion["x"], motion["y"]

    def transform_with_angle(self, object_id: str) -> tuple[float, float, float]:
        """Return the centre and rotation used to preserve rider transforms."""
        motion = self.motion[object_id]
        return motion["x"], motion["y"], motion["angle"]

    def platforms(self) -> tuple[Platform, ...]:
        """Return one-way collision tops below the centre-based floe body."""
        result = []
        for item in self.definitions:
            object_id = str(item["id"])
            motion = self.motion[object_id]
            width, height = float(item["w"]), float(item["h"])
            surface_x = motion["x"] - math.sin(motion["angle"]) * height / 2
            surface_y = motion["y"] + math.cos(motion["angle"]) * height / 2
            result.append(Platform(
                surface_x - width / 2, surface_y,
                width, 16.0, True, f"moving-platform-{object_id}",
                angle=motion["angle"],
            ))
        return tuple(result)

    def is_riding(self, player: Player, object_id: str) -> bool:
        if not player.grounded:
            return False
        item = self._definition(object_id)
        x, y = self.transform(object_id)
        angle = self.motion[object_id]["angle"]
        cosine, sine = math.cos(angle), math.sin(angle)
        centre = (x - sine * float(item["h"]) / 2, y + cosine * float(item["h"]) / 2)
        tangent = (cosine, sine)
        normal = (sine, -cosine)
        corners = (
            (player.x, player.y),
            (player.x + player.width, player.y),
            (player.x + player.width, player.y + player.height),
            (player.x, player.y + player.height),
        )
        along = [(px - centre[0]) * tangent[0] + (py - centre[1]) * tangent[1] for px, py in corners]
        above = [(px - centre[0]) * normal[0] + (py - centre[1]) * normal[1] for px, py in corners]
        support_distance = min(above)
        overlaps = max(along) >= -float(item["w"]) / 2 and min(along) <= float(item["w"]) / 2
        return overlaps and -5.0 <= support_distance <= 5.0

    def carry(self, player: Player, object_id: str, previous: tuple[float, ...]) -> None:
        """Carry a rider by translating and rotating about the floe centre."""
        if len(previous) == 3:
            old_x, old_y, old_angle = previous
            new_x, new_y, new_angle = self.transform_with_angle(object_id)
            relative_x = player.center_x - old_x
            relative_y = player.center_y - old_y
            rotation = new_angle - old_angle
            cosine, sine = math.cos(rotation), math.sin(rotation)
            carried_x = new_x + relative_x * cosine - relative_y * sine
            carried_y = new_y + relative_x * sine + relative_y * cosine
            player.x = carried_x - player.width / 2
            player.y = carried_y - player.height / 2
            return
        if len(previous) != 2:
            raise ValueError("previous moving-platform transform must contain x/y and optional angle")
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
        if dt <= 0.0:
            self._refresh_states(states)
            return
        self._apply_water_to_players(dt, players)
        for item in self.definitions:
            object_id = str(item["id"])
            motion = self.motion[object_id]
            width, height = float(item["w"]), float(item["h"])
            x, y = motion["x"], motion["y"]
            ax = 0.0
            ay = (float(item.get("y", y)) - y) * float(item.get("buoyancy_stiffness", 15.0))
            water = item.get("water")
            if isinstance(water, Mapping):
                valve_id = water.get("valve_device")
                active = valve_id is not None and _same_typed_state(
                    states.get(str(valve_id)), water.get("device_value", True),
                )
                target_surface = float(water.get("active_surface_y" if active else "surface_y", y))
                surface = self.water_surfaces[object_id]
                transition = float(water.get("transition_speed", 90.0))
                change = max(-transition * dt, min(transition * dt, target_surface - surface))
                surface += change
                self.water_surfaces[object_id] = surface
                basin_left = float(water.get("x", -math.inf))
                basin_top = float(water.get("y", -math.inf))
                basin_right = basin_left + float(water.get("w", math.inf))
                basin_bottom = basin_top + float(water.get("h", math.inf))
                body_left, body_right = x - width / 2, x + width / 2
                body_top, body_bottom = y - height / 2, y + height / 2
                if (body_right > basin_left and body_left < basin_right
                        and body_bottom > surface and body_top < basin_bottom):
                    submerged = max(0.0, min(1.0,
                        (body_bottom - max(body_top, surface)) / height))
                    ay -= float(water.get("buoyancy", 0.0)) * submerged
                    water_damping = math.exp(-float(water.get("drag", 0.0)) * submerged * dt)
                    motion["vx"] *= water_damping
                    motion["vy"] *= water_damping
            current = item.get("current")
            torque = 0.0
            if isinstance(current, Mapping):
                gate_id = current.get("device_id")
                gate_open = gate_id is None or _same_typed_state(
                    states.get(str(gate_id)), current.get("device_value", True),
                )
                if gate_open and (
                    x + width / 2 > float(current["x"])
                    and x - width / 2 < float(current["x"]) + float(current["w"])
                    and y + height / 2 > float(current["y"])
                    and y - height / 2 < float(current["y"]) + float(current["h"])
                ):
                    ax += float(current.get("flow_x", 0.0)) * 2.0
                    ay += float(current.get("flow_y", 0.0)) * 2.0
                    torque += 0.06

            # Resolve pushes in the floe's local frame and accumulate angular torque.
            cosine, sine = math.cos(motion["angle"]), math.sin(motion["angle"])
            tangent = (cosine, sine)
            across = (-sine, cosine)
            for player in players:
                relative_x = player.center_x - x
                relative_y = player.center_y - y
                along = relative_x * tangent[0] + relative_y * tangent[1]
                cross = relative_x * across[0] + relative_y * across[1]
                half_along = abs(tangent[0]) * player.width / 2 + abs(tangent[1]) * player.height / 2
                half_cross = abs(across[0]) * player.width / 2 + abs(across[1]) * player.height / 2
                if not (cross - half_cross < height * 0.45 and cross + half_cross > -height * 0.45):
                    continue
                relative_speed = (player.vx - motion["vx"]) * tangent[0] + (player.vy - motion["vy"]) * tangent[1]
                left_gap = -width / 2 - (along + half_along)
                right_gap = (along - half_along) - width / 2
                if along < 0 and -player.width <= left_gap <= float(item.get("push_band", 15.0)) and relative_speed > 12.0:
                    impulse = min(float(item.get("max_push_acceleration", 520.0)), relative_speed * 2.2)
                    ax += tangent[0] * impulse
                    ay += tangent[1] * impulse
                    torque += 0.45
                elif along > 0 and -player.width <= right_gap <= float(item.get("push_band", 15.0)) and relative_speed < -12.0:
                    impulse = max(-float(item.get("max_push_acceleration", 520.0)), relative_speed * 2.2)
                    ax += tangent[0] * impulse
                    ay += tangent[1] * impulse
                    torque -= 0.45

            max_speed = float(item.get("max_speed", 185.0))
            damping = float(item.get("damping", 3.6))
            motion["vx"] = max(-max_speed, min(max_speed, motion["vx"] + ax * dt))
            motion["vy"] += ay * dt
            motion["x"] += motion["vx"] * dt
            motion["y"] += motion["vy"] * dt
            motion["vx"] *= math.exp(-damping * dt)
            motion["angular_velocity"] = max(-1.25, min(1.25, motion["angular_velocity"] + torque * dt))
            motion["angular_velocity"] *= math.exp(-float(item.get("angular_damping", 3.6)) * dt)
            motion["angle"] = max(-0.18, min(0.18, motion["angle"] + motion["angular_velocity"] * dt))

            min_x = float(item.get("min_x", item["x"]))
            max_x = float(item.get("max_x", item["target_x"]))
            min_y = float(item.get("min_y", item["y"] - 22.0))
            max_y = float(item.get("max_y", item["y"] + 22.0))
            motion["x"] = max(min_x, min(max_x, motion["x"]))
            motion["y"] = max(min_y, min(max_y, motion["y"]))

            target_x = float(item["target_x"])
            docked = (
                abs(motion["x"] - target_x) <= float(item.get("mooring_radius", 12.0))
                and abs(motion["vx"]) <= float(item.get("dock_speed", 22.0))
            )
            if docked:
                motion["x"], motion["y"] = target_x, float(item["y"])
                motion["vx"] = motion["vy"] = motion["angular_velocity"] = 0.0
                motion["angle"] = 0.0
            states[object_id] = 1 if docked else 0
            mooring_id = item.get("mooring_device")
            if mooring_id:
                states[str(mooring_id)] = bool(docked)

    def _apply_water_to_players(self, delta_time: float, players: Sequence[Player]) -> None:
        """Apply basin buoyancy and drag to divers as in the authored floe puzzle."""
        for item in self.definitions:
            water = item.get("water")
            if not isinstance(water, Mapping):
                continue
            surface = self.water_surfaces[str(item["id"])]
            left = float(water["x"])
            top = float(water["y"])
            right = left + float(water["w"])
            bottom = top + float(water["h"])
            for player in players:
                if (player.x + player.width <= left or player.x >= right
                        or player.y + player.height <= surface or player.y >= bottom):
                    continue
                submerged = max(0.0, min(1.0,
                    (player.y + player.height - max(player.y, surface)) / player.height))
                if submerged <= 0.0:
                    continue
                player.vy = max(-260.0, min(260.0,
                    player.vy - float(water.get("buoyancy", 0.0)) * submerged * delta_time))
                damping = math.exp(-float(water.get("drag", 0.0)) * submerged * delta_time)
                player.vx *= damping
                player.vy *= damping

    def _refresh_states(self, states: dict[str, Any]) -> None:
        for item in self.definitions:
            object_id = str(item["id"])
            motion = self.motion[object_id]
            docked = (
                abs(motion["x"] - float(item["target_x"])) <= float(item.get("mooring_radius", 12.0))
                and abs(motion["vx"]) <= float(item.get("dock_speed", 22.0))
            )
            states[object_id] = 1 if docked else 0
            if item.get("mooring_device"):
                states[str(item["mooring_device"])] = bool(docked)

    def _definition(self, object_id: str) -> dict[str, Any]:
        return next(item for item in self.definitions if str(item["id"]) == object_id)
