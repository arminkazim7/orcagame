"""Original Coral Warden SVG sprite-sheet loader for the Pygame port.

Uses the source 4-column × 6-row boss sheet. No procedural boss substitute is
drawn if the artwork cannot be loaded; the renderer reports an asset warning.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from .bosses import BossEncounter

COLUMNS = 4
ROWS = 6
FRAME_SIZE = 512
STATE_ROWS = {
    "idle": 0,
    "move": 1,
    "telegraph": 2,
    "attack": 3,
    "hurt": 4,
    "defeat": 5,
}
STATE_FPS = {
    "idle": 6,
    "move": 7,
    "telegraph": 8,
    "attack": 10,
    "hurt": 24,
    "defeat": 3,
}
DRAW_SCALE = 1.6


class BossSpriteSheets:
    """Lazy load and animate the original Coral Warden sheet."""

    def __init__(self, asset_root: Path | None = None) -> None:
        self.asset_root = asset_root or (
            Path(__file__).resolve().parents[1] / "assets" / "bosses"
        )
        self._frames: tuple[tuple[pygame.Surface, ...], ...] | None = None
        self.error: str | None = None
        self._scaled: dict[tuple[int, int, int, bool], pygame.Surface] = {}

    def _load(self) -> bool:
        if self._frames is not None:
            return True
        if self.error is not None:
            return False

        path = self.asset_root / BossEncounter.BOSS_ID / "sheet.svg"
        if not path.is_file():
            self.error = f"Missing original Coral Warden sprite sheet: {path}"
            return False

        expected = (COLUMNS * FRAME_SIZE, ROWS * FRAME_SIZE)
        try:
            try:
                sheet = pygame.image.load_sized_svg(str(path), expected).convert_alpha()
            except (AttributeError, NotImplementedError, pygame.error):
                sheet = pygame.image.load(str(path)).convert_alpha()

            if sheet.get_width() < expected[0] or sheet.get_height() < expected[1]:
                raise pygame.error(
                    f"rasterized size {sheet.get_width()}×{sheet.get_height()}, "
                    f"expected at least {expected[0]}×{expected[1]}"
                )

            self._frames = tuple(
                tuple(
                    sheet.subsurface(
                        pygame.Rect(
                            column * FRAME_SIZE,
                            row * FRAME_SIZE,
                            FRAME_SIZE,
                            FRAME_SIZE,
                        )
                    ).copy()
                    for column in range(COLUMNS)
                )
                for row in range(ROWS)
            )
            return True
        except (OSError, pygame.error) as error:
            self.error = f"Could not load Coral Warden sprites from {path}: {error}"
            return False

    def ready(self) -> bool:
        return self._load()

    def error_message(self) -> str | None:
        self._load()
        return self.error

    @staticmethod
    def state_for(encounter: BossEncounter) -> tuple[str, float]:
        boss = encounter.boss
        if boss.defeated:
            return "defeat", max(0.0, BossEncounter.DEFEAT_DURATION - boss.defeat_timer)
        if boss.hit_flash > 0:
            return "hurt", max(0.0, 0.12 - boss.hit_flash)
        state = encounter.combat_state()
        return (state if state in STATE_ROWS else "move"), boss.animation_time

    def draw(
        self,
        target: pygame.Surface,
        encounter: BossEncounter,
        camera_x: float = 0.0,
        camera_y: float = 0.0,
    ) -> bool:
        if not self._load():
            return False

        state, state_time = self.state_for(encounter)
        row = STATE_ROWS[state]
        column = int(max(0.0, state_time) * STATE_FPS[state]) % COLUMNS
        boss = encounter.boss
        size = max(1, round(max(boss.width, boss.height) * DRAW_SCALE))
        flipped = boss.direction < 0
        key = (row, column, size, flipped)

        frame = self._scaled.get(key)
        if frame is None:
            assert self._frames is not None
            frame = pygame.transform.smoothscale(self._frames[row][column], (size, size))
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
            self._scaled[key] = frame

        centre_x = boss.x + boss.width / 2 - camera_x
        centre_y = boss.y + boss.height / 2 - camera_y
        target.blit(frame, (round(centre_x - size / 2), round(centre_y - size / 2)))
        return True
