"""Lazy-loaded original character sprite sheets for the Pygame port.

All artwork comes from src/assets/characters and is kept as SVG in this package.
Pygame CE rasterizes the authored 4-column sheets through SDL_image/NanoSVG.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

import pygame

from .models import Player

COLUMNS: Final = 4
FRAME_WIDTH: Final = 384
FRAME_HEIGHT: Final = 256
CLASSIC_PALETTE: Final = "classic"

CHARACTER_MANIFESTS: Final = {
    "orca": {
        "rows": 7,
        "states": {
            "idle": 0,
            "swim": 1,
            "swimUp": 2,
            "swimDown": 3,
            "attack": 4,
            "hurt": 5,
            "victory": 6,
        },
        "fps": 8,
    },
    "raccoon": {
        "rows": 6,
        "states": {"idle": 0, "swim": 1, "jump": 2, "fall": 3, "attack": 4, "hurt": 5},
        "fps": 7,
        "attack_fps": 10,
    },
    "octopus": {
        "rows": 6,
        "states": {"idle": 0, "swim": 1, "jump": 2, "fall": 3, "attack": 4, "hurt": 5},
        "fps": 7,
        "attack_fps": 12,
    },
    "fox": {
        "rows": 6,
        "states": {"idle": 0, "swim": 1, "jump": 2, "fall": 3, "attack": 4, "hurt": 5},
        "fps": 7,
        "attack_fps": 10,
    },
}

SUPPORTED_CHARACTERS: Final = tuple(CHARACTER_MANIFESTS)


def animation_state(player: Player, character_type: str, shooting: bool = False) -> str:
    """Map player movement to the row names used by each original sprite sheet."""
    manifest = CHARACTER_MANIFESTS.get(character_type, CHARACTER_MANIFESTS["orca"])
    states = manifest["states"]

    # The source player selects attack before hurt when fire is held.
    if shooting and "attack" in states:
        return "attack"
    if player.invulnerability_seconds > 0:
        return "hurt"

    if character_type == "orca":
        if player.vy < -12:
            return "swimUp"
        if player.vy > 12:
            return "swimDown"
    else:
        if player.vy < -12:
            return "jump"
        if player.vy > 12:
            return "fall"

    if abs(player.vx) > 12:
        return "swim"
    return "idle"


class CharacterSpriteSheets:
    """Load each character on demand and draw its authored animation frames."""

    def __init__(self, asset_root: Path | None = None) -> None:
        self.asset_root = asset_root or (
            Path(__file__).resolve().parents[1] / "assets" / "characters"
        )
        self._frames: dict[str, tuple[tuple[pygame.Surface, ...], ...]] = {}
        self.errors: dict[str, str] = {}
        self._scaled: dict[tuple[str, int, int, int, int, bool], pygame.Surface] = {}

    def _load(self, character_type: str) -> bool:
        if character_type in self._frames:
            return True
        if character_type in self.errors:
            return False
        manifest = CHARACTER_MANIFESTS.get(character_type)
        if manifest is None:
            self.errors[character_type] = f"Unknown character sprite: {character_type}"
            return False

        path = self.asset_root / character_type / "sheet-classic.svg"
        if not path.is_file():
            self.errors[character_type] = f"Missing original character sheet: {path}"
            return False

        expected = (COLUMNS * FRAME_WIDTH, int(manifest["rows"]) * FRAME_HEIGHT)
        try:
            try:
                sheet = pygame.image.load_sized_svg(str(path), expected).convert_alpha()
            except (AttributeError, NotImplementedError, pygame.error):
                # Fallback for pygame-ce builds that expose SVG through image.load only.
                sheet = pygame.image.load(str(path)).convert_alpha()

            if sheet.get_width() < expected[0] or sheet.get_height() < expected[1]:
                raise pygame.error(
                    f"rasterized size {sheet.get_width()}×{sheet.get_height()}, "
                    f"expected at least {expected[0]}×{expected[1]}"
                )

            rows = int(manifest["rows"])
            self._frames[character_type] = tuple(
                tuple(
                    sheet.subsurface(
                        pygame.Rect(
                            column * FRAME_WIDTH,
                            row * FRAME_HEIGHT,
                            FRAME_WIDTH,
                            FRAME_HEIGHT,
                        )
                    ).copy()
                    for column in range(COLUMNS)
                )
                for row in range(rows)
            )
            return True
        except (OSError, pygame.error) as error:
            self.errors[character_type] = f"Could not load {character_type} sprites from {path}: {error}"
            return False

    def ready(self, character_type: str) -> bool:
        return self._load(character_type)

    def error_for(self, character_type: str) -> str | None:
        self._load(character_type)
        return self.errors.get(character_type)

    def draw(
        self,
        target: pygame.Surface,
        player: Player,
        screen_x: float,
        screen_y: float,
        animation_time: float,
        *,
        shooting: bool = False,
    ) -> bool:
        character_type = player.character_type
        if not self._load(character_type):
            return False

        manifest = CHARACTER_MANIFESTS[character_type]
        state = animation_state(player, character_type, shooting)
        row = int(manifest["states"][state])
        fps = int(manifest["attack_fps"] if state == "attack" else manifest["fps"])
        column = int(max(0.0, animation_time) * fps) % COLUMNS
        width = max(1, round(player.width))
        height = max(1, round(player.height))
        flipped = player.facing < 0
        key = (character_type, row, column, width, height, flipped)

        frame = self._scaled.get(key)
        if frame is None:
            source = self._frames[character_type][row][column]
            frame = pygame.transform.smoothscale(source, (width, height))
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
            self._scaled[key] = frame

        # Brief damage invulnerability blinks the sprite, matching the browser game.
        if player.invulnerability_seconds > 0:
            blink_phase = int(player.invulnerability_seconds * 1000 / 75) % 2
            if blink_phase == 0:
                return True

        target.blit(frame, (round(screen_x), round(screen_y)))
        if player.protection_hits > 0 or player.invulnerability_seconds > 0:
            pygame.draw.ellipse(
                target,
                (125, 231, 255),
                pygame.Rect(
                    round(screen_x - width * 0.08),
                    round(screen_y - height * 0.16),
                    round(width * 1.16),
                    round(height * 1.32),
                ),
                width=2,
            )
        return True


# Backward-compatible name used by the first Orca-only migration slice.
OrcaSpriteSheet = CharacterSpriteSheetsfrom .sprite_manifest import (
    CHARACTER_SHEETS,
    FRAME_WIDTH,
    FRAME_HEIGHT,
    COLUMNS,
    FPS,
    animation_state,
    frame_index,
    resolve_character_state,
)
