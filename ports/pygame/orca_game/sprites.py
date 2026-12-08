"""Load and animate the project's original SVG player sprite sheets."""

from __future__ import annotations

from pathlib import Path
from typing import Final

import pygame

from .models import Player
from .sprite_manifest import (
    CHARACTER_SHEETS,
    FRAME_WIDTH,
    FRAME_HEIGHT,
    COLUMNS,
    FPS,
    SUPPORTED_CHARACTERS,
    animation_state,
    frame_index,
    resolve_character_state,
)

# Compatibility names used by existing Python port tests and campaign code.
CHARACTER_MANIFESTS: Final = CHARACTER_SHEETS
CLASSIC_PALETTE: Final = "classic"


class CharacterSpriteSheets:
    """Lazily rasterize original SVG sheets and cache animation frames."""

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
            load_sized_svg = getattr(pygame.image, "load_sized_svg", None)
            try:
                if load_sized_svg is not None:
                    sheet = load_sized_svg(str(path), expected)
                else:
                    sheet = pygame.image.load(str(path))
            except (AttributeError, NotImplementedError, pygame.error):
                # Preserve compatibility with pygame-ce builds that expose SVG
                # through image.load but not the explicit sized-SVG helper.
                sheet = pygame.image.load(str(path))

            if sheet.get_width() < expected[0] or sheet.get_height() < expected[1]:
                raise pygame.error(
                    f"rasterized size {sheet.get_width()}×{sheet.get_height()}, "
                    f"expected at least {expected[0]}×{expected[1]}"
                )

            sheet = sheet.convert_alpha()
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
            self.errors[character_type] = (
                f"Could not load original {character_type} sprite sheet from {path}: {error}"
            )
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
        state = resolve_character_state(character_type, state)
        row = int(manifest["states"][state])
        fps = int(manifest["attack_fps"] if state == "attack" else manifest["fps"])
        column = frame_index(animation_time, fps)

        # The artwork has transparent padding around the animal. A small display
        # scale makes the original character clear without changing collision size.
        width = max(1, round(player.width * 1.32))
        height = max(1, round(player.height * 1.32))
        flipped = player.facing < 0
        key = (character_type, row, column, width, height, flipped)

        frame = self._scaled.get(key)
        if frame is None:
            source = self._frames[character_type][row][column]
            frame = pygame.transform.smoothscale(source, (width, height))
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
            self._scaled[key] = frame

        if player.invulnerability_seconds > 0:
            blink_phase = int(player.invulnerability_seconds * 1000 / 75) % 2
            if blink_phase == 0:
                return True

        left = round(screen_x - (width - player.width) / 2)
        top = round(screen_y - (height - player.height) / 2)
        target.blit(frame, (left, top))

        if player.protection_hits > 0:
            pygame.draw.ellipse(
                target,
                (125, 231, 255),
                pygame.Rect(left - 5, top - 4, width + 10, height + 8),
                width=2,
            )
        return True


# The old first-slice class name remains available for external references.
CharacterSpriteBank = CharacterSpriteSheets
