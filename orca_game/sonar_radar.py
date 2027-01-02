"""Shared bearing, range and screen-edge helpers for sonar feedback.

Requirements: OG-SONAR-001.
"""

from __future__ import annotations

import math


def direction_label(dx: float, dy: float) -> str:
    """Return an eight-way bearing from the listener to a sonar return."""
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return "nearby"
    angle = math.atan2(dy, dx)
    sectors = ("right", "down-right", "below", "down-left",
               "left", "up-left", "above", "up-right")
    index = int(round(angle / (math.pi / 4.0))) % 8
    return sectors[index]


def distance_label(distance: float) -> str:
    """Convert world distance into a short, stable accessibility cue."""
    amount = max(0.0, float(distance))
    if amount <= 240.0:
        return "close"
    if amount <= 520.0:
        return "mid-range"
    return "far"


def sonar_caption(label: str, dx: float, dy: float, distance: float) -> str:
    """Build the concise caption used by the HUD and optional screen reader."""
    name = " ".join(str(label).split()) or "unknown return"
    return f"Echo: {direction_label(dx, dy)}, {distance_label(distance)} — {name}"


def edge_indicator_position(
    screen_x: float,
    screen_y: float,
    width: int,
    height: int,
    *,
    margin: float = 22.0,
    top_reserved: float = 116.0,
    bottom_reserved: float = 42.0,
) -> tuple[float, float] | None:
    """Clamp an off-screen target ray to the playable viewport edge."""
    x, y = float(screen_x), float(screen_y)
    if 0.0 <= x <= width and 0.0 <= y <= height:
        return None
    left, right = margin, max(margin, width - margin)
    top, bottom = top_reserved, max(top_reserved, height - bottom_reserved)
    cx, cy = width / 2.0, (top + bottom) / 2.0
    dx, dy = x - cx, y - cy
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return cx, cy
    intersections = []
    if dx > 0:
        intersections.append((right - cx) / dx)
    elif dx < 0:
        intersections.append((left - cx) / dx)
    if dy > 0:
        intersections.append((bottom - cy) / dy)
    elif dy < 0:
        intersections.append((top - cy) / dy)
    positive = [value for value in intersections if value >= 0.0]
    scale = min(positive) if positive else 0.0
    return (
        max(left, min(right, cx + dx * scale)),
        max(top, min(bottom, cy + dy * scale)),
    )
