"""Letterboxed scaling of the fixed-size logical canvas to a resizable window.

The game always draws to a ``logical`` sized surface; this module computes where
that surface sits inside the real window and converts pointer/touch events back
to logical coordinates, so resizing, fullscreen and high-DPI windows all work.


Requirements: OG-DISPLAY-001.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pygame is imported lazily so the geometry stays unit-testable without it
    import pygame

Size = tuple[int, int]


def fit(window: Size, logical: Size) -> tuple[float, int, int, int, int]:
    """Return ``(scale, left, top, width, height)`` of the letterboxed canvas."""
    window_w, window_h = max(1, int(window[0])), max(1, int(window[1]))
    scale = min(window_w / logical[0], window_h / logical[1])
    width, height = max(1, round(logical[0] * scale)), max(1, round(logical[1] * scale))
    return scale, (window_w - width) // 2, (window_h - height) // 2, width, height


def to_logical(position: tuple[float, float], window: Size, logical: Size) -> tuple[int, int]:
    scale, left, top, _width, _height = fit(window, logical)
    return round((position[0] - left) / scale), round((position[1] - top) / scale)


def map_event(event: pygame.event.Event, window: Size, logical: Size) -> pygame.event.Event:
    """Return a copy of pointer/touch events expressed in logical canvas coordinates."""
    import pygame

    if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
        data = dict(event.dict)
        data["pos"] = to_logical(event.pos, window, logical)
        if "rel" in data:
            scale = fit(window, logical)[0]
            data["rel"] = (round(event.rel[0] / scale), round(event.rel[1] / scale))
        return pygame.event.Event(event.type, data)
    if event.type in (pygame.FINGERDOWN, pygame.FINGERUP, pygame.FINGERMOTION):
        scale, left, top, width, height = fit(window, logical)
        data = dict(event.dict)
        # Do not clamp touches in the letterbox bars onto the canvas edge:
        # menu and virtual-control hit testing must see them as out of bounds.
        data["x"] = (event.x * window[0] - left) / width
        data["y"] = (event.y * window[1] - top) / height
        return pygame.event.Event(event.type, data)
    return event


def present(window: pygame.Surface, canvas: pygame.Surface) -> None:
    """Scale the logical canvas into the window with black letterbox bars."""
    import pygame

    _scale, left, top, width, height = fit(window.get_size(), canvas.get_size())
    window.fill((0, 0, 0))
    if (width, height) == canvas.get_size():
        window.blit(canvas, (left, top))
    else:
        window.blit(pygame.transform.smoothscale(canvas, (width, height)), (left, top))
