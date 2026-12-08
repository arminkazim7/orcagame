"""Original 4 × 5 walker sprite-sheet loader for the Pygame port."""

from __future__ import annotations

from pathlib import Path

import pygame

from .enemies import Walker

COLUMNS = 4
ROWS = 5
FRAME_SIZE = 256
FPS_BY_STATE = {"move": 8, "hurt": 24}
STATE_ROWS = {"idle": 0, "move": 1, "telegraph": 2, "attack": 3, "hurt": 4}
SPRITE_PATH = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "enemies"
    / "walker"
    / "sheet.svg"
)


class WalkerSpriteSheet:
    """Load original walker art and draw animated movement / hurt frames."""

    def __init__(self, path: Path = SPRITE_PATH) -> None:
        self.path = Path(path)
        self.frames: tuple[tuple[pygame.Surface, ...], ...] = ()
        self.error: str | None = None
        self._scaled: dict[tuple[int, int, bool], pygame.Surface] = {}

        try:
            expected = (COLUMNS * FRAME_SIZE, ROWS * FRAME_SIZE)
            try:
                sheet = pygame.image.load_sized_svg(str(self.path), expected).convert_alpha()
            except (AttributeError, NotImplementedError, pygame.error):
                sheet = pygame.image.load(str(self.path)).convert_alpha()

            if sheet.get_width() < expected[0] or sheet.get_height() < expected[1]:
                raise pygame.error(
                    f"walker sheet is {sheet.get_width()}×{sheet.get_height()}, "
                    f"expected at least {expected[0]}×{expected[1]}"
                )

            self.frames = tuple(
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
        except (OSError, pygame.error) as exc:
            self.error = f"Could not load walker sprites from {self.path}: {exc}"

    @property
    def ready(self) -> bool:
        return bool(self.frames)

    def draw(self, target: pygame.Surface, enemy: Walker, camera_x: float, camera_y: float) -> bool:
        if enemy.dead or not self.ready:
            return False

        state = "hurt" if enemy.hit_flash > 0 else "move"
        row = STATE_ROWS[state]
        column = int(max(0.0, enemy.elapsed) * FPS_BY_STATE[state]) % COLUMNS
        size = max(1, round(max(enemy.width, enemy.height) * 1.6))
        flipped = enemy.direction < 0
        key = (row, column, flipped)
        frame = self._scaled.get(key)
        if frame is None:
            frame = pygame.transform.smoothscale(self.frames[row][column], (size, size))
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
            self._scaled[key] = frame

        centre_x = enemy.x + enemy.width / 2 - camera_x
        centre_y = enemy.y + enemy.height / 2 - camera_y
        target.blit(frame, (round(centre_x - size / 2), round(centre_y - size / 2)))
        return True
