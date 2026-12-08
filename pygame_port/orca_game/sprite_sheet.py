"""Load and animate the original Orca SVG sprite sheet with pygame-ce."""

from __future__ import annotations

from pathlib import Path
from typing import Final

import pygame

from .models import Player

_COLUMNS: Final = 4
_ROWS: Final = 7
_FRAME_WIDTH: Final = 384
_FRAME_HEIGHT: Final = 256
_FPS: Final = 8

STATE_ROWS: Final = {
    "idle": 0,
    "swim": 1,
    "swimUp": 2,
    "swimDown": 3,
    "attack": 4,
    "hurt": 5,
    "victory": 6,
}


def animation_state(player: Player, *, shooting: bool = False) -> str:
    """Resolve the same movement-to-row rules as the original OrcaAnimation."""
    if player.invulnerability_ms > 0:
        return "hurt"
    if shooting:
        return "attack"
    if player.vy < -12:
        return "swimUp"
    if player.vy > 12:
        return "swimDown"
    if abs(player.vx) > 12:
        return "swim"
    return "idle"


class OrcaSpriteSheet:
    """Four-frame, seven-state original Orca sheet (no procedural body fallback)."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "characters"
            / "orca"
            / "sheet-classic.svg"
        )
        if not self.path.is_file():
            raise FileNotFoundError(f"Original Orca sprite sheet is missing: {self.path}")

        try:
            # pygame-ce 2.4+ rasterizes SVG via SDL_image/NanoSVG.
            sheet = pygame.image.load_sized_svg(
                str(self.path),
                (_COLUMNS * _FRAME_WIDTH, _ROWS * _FRAME_HEIGHT),
            ).convert_alpha()
        except (AttributeError, pygame.error) as error:
            raise RuntimeError(
                "Could not load the original Orca SVG sprite sheet. "
                "Install pygame-ce 2.5.8 or newer and check SDL_image SVG support."
            ) from error

        expected_size = (_COLUMNS * _FRAME_WIDTH, _ROWS * _FRAME_HEIGHT)
        if sheet.get_size() != expected_size:
            raise RuntimeError(
                f"Orca sprite sheet rasterized to {sheet.get_size()}, expected {expected_size}"
            )

        self.frames: tuple[tuple[pygame.Surface, ...], ...] = tuple(
            tuple(
                sheet.subsurface(
                    pygame.Rect(
                        column * _FRAME_WIDTH,
                        row * _FRAME_HEIGHT,
                        _FRAME_WIDTH,
                        _FRAME_HEIGHT,
                    )
                ).copy()
                for column in range(_COLUMNS)
            )
            for row in range(_ROWS)
        )
        self._scaled_frames: dict[tuple[int, int, int, int], pygame.Surface] = {}

    def frame(self, state: str, animation_time: float) -> pygame.Surface:
        row = STATE_ROWS.get(state, STATE_ROWS["idle"])
        column = int(max(0.0, animation_time) * _FPS) % _COLUMNS
        return self.frames[row][column]

    def draw(
        self,
        target: pygame.Surface,
        player: Player,
        *,
        screen_x: float,
        screen_y: float,
        animation_time: float,
        shooting: bool = False,
    ) -> pygame.Rect | None:
        if player.invulnerability_ms > 0 and int(player.invulnerability_ms / 75) % 2 == 0:
            return None

        state = animation_state(player, shooting=shooting)
        source = self.frame(state, animation_time)
        width = max(1, round(player.width))
        height = max(1, round(player.height))
        cache_key = (STATE_ROWS[state], int(max(0.0, animation_time) * _FPS) % _COLUMNS, width, height)
        sprite = self._scaled_frames.get(cache_key)
        if sprite is None:
            sprite = pygame.transform.smoothscale(source, (width, height))
            self._scaled_frames[cache_key] = sprite

        if player.facing < 0:
            sprite = pygame.transform.flip(sprite, True, False)

        destination = pygame.Rect(round(screen_x), round(screen_y), width, height)
        target.blit(sprite, destination)

        if player.protection_hits > 0 or player.invulnerability_ms > 0:
            pygame.draw.ellipse(
                target,
                (125, 231, 255),
                destination.inflate(16, 12),
                width=2,
            )
        return destination
