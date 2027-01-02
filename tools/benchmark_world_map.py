"""Measure steady-state cached campaign-atlas draw time.

Run from the repository root with:
    python3 -m tools.benchmark_world_map

For headless environments (for example, CI), set SDL's dummy drivers:
    SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 -m tools.benchmark_world_map


Requirements: OG-TOOL-001.
"""
from __future__ import annotations

import os
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from orca_game.world_map import draw_world_map


def main() -> None:
    pygame.init()
    surface = pygame.Surface((960, 540))
    completed = {1, 2, 3, 7, 8, 12}
    draw_world_map(surface, completed, selected=4)
    for _ in range(20):
        draw_world_map(surface, completed, selected=4)

    frames = 500
    started = time.perf_counter()
    for _ in range(frames):
        draw_world_map(surface, completed, selected=4)
    elapsed_ms = (time.perf_counter() - started) * 1000 / frames
    print(f"Cached atlas draw: {elapsed_ms:.3f} ms/frame at 960x540")
    if elapsed_ms >= 3.0:
        raise SystemExit("Cached atlas draw exceeded the 3 ms review target.")
    pygame.quit()


if __name__ == "__main__":
    main()
