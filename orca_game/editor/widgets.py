"""Small pure layout/value helpers shared by editor widgets.

Requirements: OG-EDITOR-REQ-003.
"""
from __future__ import annotations


def clamp_ui_scale(value: float) -> float:
    return max(0.75, min(1.25, round(float(value), 2)))


def visible_window(total: int, selected: int, capacity: int) -> tuple[int, int]:
    """Return a stable [start, end) window keeping the selected item visible."""
    if total <= 0 or capacity <= 0:
        return 0, 0
    start = min(max(0, selected - capacity + 1), max(0, total - capacity))
    return start, min(total, start + capacity)
