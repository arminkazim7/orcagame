"""Buoyant swimming physics ported from src/player/OrcaPhysics.js."""

from __future__ import annotations

import math
from collections.abc import Iterable
from typing import Protocol

from .config import (
    ACCELERATION,
    MAX_PHYSICS_STEP,
    MOVE_SPEED,
    SWIM_ACCELERATION,
    SWIM_SPEED,
    WATER_DRAG,
)
from .models import Platform, Player


class Controls(Protocol):
    def is_down(self, action: str) -> bool: ...


def _approach(value: float, target: float, amount: float) -> float:
    if value < target:
        return min(target, value + amount)
    return max(target, value - amount)


def _platform_width(platform: Platform) -> float:
    return platform.width


def _platform_height(platform: Platform) -> float:
    return platform.height


class SwimPhysics:
    """Frame-rate-independent swimming and rectangle/platform collision."""

    def __init__(
        self,
        *,
        move_speed: float = MOVE_SPEED,
        acceleration: float = ACCELERATION,
        swim_speed: float = SWIM_SPEED,
        swim_acceleration: float = SWIM_ACCELERATION,
        water_drag: float = WATER_DRAG,
    ) -> None:
        self.move_speed = move_speed
        self.acceleration = acceleration
        self.swim_speed = swim_speed
        self.swim_acceleration = swim_acceleration
        self.water_drag = water_drag

    def update(
        self,
        player: Player,
        delta_time: float,
        controls: Controls,
        platforms: Iterable[Platform] = (),
    ) -> None:
        """Advance the player by at most 1/30 second and resolve collisions."""
        dt = min(max(float(delta_time), 0.0), MAX_PHYSICS_STEP)
        surfaces = tuple(platforms)

        left = controls.is_down("left")
        right = controls.is_down("right")
        up = controls.is_down("up")
        down = controls.is_down("down")

        horizontal_direction = int(right) - int(left)
        vertical_direction = int(down) - int(up)
        if horizontal_direction:
            player.facing = horizontal_direction

        flow_x = player.current_flow_x if math.isfinite(player.current_flow_x) else 0.0
        flow_y = player.current_flow_y if math.isfinite(player.current_flow_y) else 0.0
        flow_length = math.hypot(flow_x, flow_y)
        input_length = math.hypot(horizontal_direction, vertical_direction)
        alignment = (
            (horizontal_direction * flow_x + vertical_direction * flow_y)
            / (flow_length * input_length)
            if flow_length > 0 and input_length > 0
            else 0.0
        )
        configured_multiplier = (
            max(1.0, min(1.4, player.current_surf_multiplier))
            if math.isfinite(player.current_surf_multiplier)
            else 1.0
        )
        surf_multiplier = configured_multiplier if alignment >= 0.5 else 1.0
        player.is_surfing_current = surf_multiplier > 1.0

        target_vx = horizontal_direction * self.move_speed * player.size_scale * surf_multiplier
        player.vx = _approach(player.vx, target_vx, self.acceleration * dt)
        if not horizontal_direction:
            player.vx *= math.exp(-self.water_drag * dt)

        vertical_scale = player.jump_scale if vertical_direction < 0 else 1.0
        target_vy = vertical_direction * self.swim_speed * vertical_scale * surf_multiplier
        player.vy = _approach(player.vy, target_vy, self.swim_acceleration * dt)
        if not vertical_direction:
            player.vy *= math.exp(-self.water_drag * dt)

        previous_top = player.y
        previous_bottom = player.y + player.height
        previous_left = player.x
        previous_right = player.x + player.width

        player.x += player.vx * dt
        self._resolve_horizontal(player, surfaces, previous_left, previous_right)

        player.y += player.vy * dt
        player.grounded = False
        self._resolve_vertical(player, surfaces, previous_top, previous_bottom)

        if abs(player.vy) < 0.01:
            feet = player.y + player.height
            player.grounded = any(
                player.x + player.width > surface.x
                and player.x < surface.x + _platform_width(surface)
                and abs(feet - surface.y) <= 0.5
                for surface in surfaces
            )

        player.animation_state = (
            "swim" if abs(player.vx) > 12 or abs(player.vy) > 12 else "idle"
        )

    @staticmethod
    def _resolve_horizontal(
        player: Player,
        platforms: tuple[Platform, ...],
        previous_left: float,
        previous_right: float,
    ) -> None:
        for surface in platforms:
            if (
                surface.one_way
                or player.y + player.height <= surface.y
                or player.y >= surface.y + _platform_height(surface)
            ):
                continue

            if (
                player.vx > 0
                and previous_right <= surface.x
                and player.x + player.width > surface.x
            ):
                player.x = surface.x - player.width
                player.vx = 0.0
            elif (
                player.vx < 0
                and previous_left >= surface.x + _platform_width(surface)
                and player.x < surface.x + _platform_width(surface)
            ):
                player.x = surface.x + _platform_width(surface)
                player.vx = 0.0

    @staticmethod
    def _resolve_vertical(
        player: Player,
        platforms: tuple[Platform, ...],
        previous_top: float,
        previous_bottom: float,
    ) -> None:
        for surface in platforms:
            if (
                player.x + player.width <= surface.x
                or player.x >= surface.x + _platform_width(surface)
            ):
                continue

            if surface.one_way:
                if player.vy <= 0:
                    continue
                if previous_bottom <= surface.y + 2 and player.y + player.height >= surface.y:
                    player.y = surface.y - player.height
                    player.vy = 0.0
                continue

            if (
                player.vy > 0
                and previous_bottom <= surface.y + 2
                and player.y + player.height > surface.y
            ):
                player.y = surface.y - player.height
                player.vy = 0.0
            elif (
                player.vy < 0
                and previous_top >= surface.y + _platform_height(surface) - 2
                and player.y < surface.y + _platform_height(surface)
            ):
                player.y = surface.y + _platform_height(surface)
                player.vy = 0.0
