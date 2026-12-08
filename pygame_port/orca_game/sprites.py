"""Animated original character sprite sheets; no procedural blob fallback."""

from __future__ import annotations

from pathlib import Path

import pygame

from .models import Player
from .sprite_manifest import (
    CHARACTER_SHEETS,
    FRAME_WIDTH,
    FRAME_HEIGHT,
    COLUMNS,
    FPS,
    animation_state,
    frame_index,
    resolve_character_state,
    SUPPORTED_CHARACTERS,
)


class CharacterSpriteBank:
    """Load original SVG sprite sheets and cache cropped/scaled animation frames."""

    def __init__(self) -> None:
        self.asset_root = Path(__file__).resolve().parents[1] / "assets" / "characters"
        self._sheets: dict[str, pygame.Surface] = {}
        self._frames: dict[tuple[str, int, int], pygame.Surface] = {}
        self._scaled: dict[tuple[str, int, int, int, int, bool], pygame.Surface] = {}

    def _load_sheet(self, character_type: str) -> pygame.Surface:
        cached = self._sheets.get(character_type)
        if cached is not None:
            return cached

        manifest = CHARACTER_SHEETS.get(character_type)
        if manifest is None:
            raise ValueError(f"Unknown playable character: {character_type}")
        path = self.asset_root / character_type / "sheet-classic.svg"
        if not path.is_file():
            raise FileNotFoundError(f"Original {character_type} sprite sheet is missing: {path}")

        requested_size = (FRAME_WIDTH * COLUMNS, FRAME_HEIGHT * manifest["rows"])
        try:
            load_sized_svg = getattr(pygame.image, "load_sized_svg", None)
            if load_sized_svg is not None:
                sheet = load_sized_svg(str(path), requested_size)
            else:
                sheet = pygame.image.load(str(path))
            if sheet.get_width() < requested_size[0] or sheet.get_height() < requested_size[1]:
                raise pygame.error(
                    f"rasterized size {sheet.get_width()}x{sheet.get_height()} "
                    f"is smaller than expected {requested_size[0]}x{requested_size[1]}"
                )
            sheet = sheet.convert_alpha()
        except (pygame.error, OSError) as exc:
            raise RuntimeError(
                f"Could not load original {character_type} SVG sprite sheet at {path}. "
                "Install pygame-ce with SDL_image SVG support."
            ) from exc

        self._sheets[character_type] = sheet
        return sheet

    def _frame(self, character_type: str, row: int, column: int) -> pygame.Surface:
        key = (character_type, row, column)
        if key not in self._frames:
            sheet = self._load_sheet(character_type)
            rect = pygame.Rect(
                column * FRAME_WIDTH,
                row * FRAME_HEIGHT,
                FRAME_WIDTH,
                FRAME_HEIGHT,
            )
            self._frames[key] = sheet.subsurface(rect).copy()
        return self._frames[key]

    def draw(
        self,
        screen: pygame.Surface,
        player: Player,
        camera_x: float,
        camera_y: float,
        animation_time: float,
        shooting: bool = False,
    ) -> pygame.Rect:
        """Draw one animated source-art frame and return its destination rectangle."""
        character_type = player.character_type
        manifest = CHARACTER_SHEETS[character_type]
        semantic_state = animation_state(player, shooting)
        resolved_state = resolve_character_state(character_type, semantic_state)
        row = manifest["states"][resolved_state]
        fps = manifest.get("attack_fps", manifest["fps"]) if resolved_state == "attack" else manifest["fps"]
        column = frame_index(animation_time, fps)

        width = max(1, round(player.width))
        height = max(1, round(player.height))
        flipped = player.facing < 0
        key = (character_type, row, column, width, height, flipped)
        sprite = self._scaled.get(key)
        if sprite is None:
            sprite = pygame.transform.smoothscale(
                self._frame(character_type, row, column),
                (width, height),
            )
            if flipped:
                sprite = pygame.transform.flip(sprite, True, False)
            self._scaled[key] = sprite

        destination = pygame.Rect(
            round(player.x - camera_x),
            round(player.y - camera_y),
            width,
            height,
        )
        if player.invulnerability_seconds > 0 and int(player.invulnerability_seconds * 1000 / 75) % 2 == 0:
            return destination
        screen.blit(sprite, destination)
        if player.protection_hits > 0:
            pygame.draw.ellipse(screen, (125, 231, 255), destination.inflate(12, 8), width=2)
        return destination
