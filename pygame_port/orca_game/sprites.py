"""Original Orca sprite-sheet loader for the Pygame port.

The SVG is the same authored 4-column × 7-row sheet used by the browser game.
Pygame CE's SDL_image NanoSVG support rasterizes it at load time; frames are
then extracted once and reused by the renderer.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from .models import Player

COLUMNS = 4
ROWS = 7
FRAME_WIDTH = 384
FRAME_HEIGHT = 256
FPS = 8
STATE_ROWS = {
    "idle": 0,
    "swim": 1,
    "swimUp": 2,
    "swimDown": 3,
    "attack": 4,
    "hurt": 5,
    "victory": 6,
}
SPRITE_PATH = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "characters"
    / "orca"
    / "sheet-classic.svg"
)


class OrcaSpriteSheet:
    """Loads and draws actual authored Orca frames, with no procedural body fallback."""

    def __init__(self, path: Path = SPRITE_PATH) -> None:
        self.path = Path(path)
        self.frames: tuple[tuple[pygame.Surface, ...], ...] = ()
        self.error: str | None = None
        self._scaled: dict[tuple[int, int, int, int, bool], pygame.Surface] = {}

        try:
            expected = (COLUMNS * FRAME_WIDTH, ROWS * FRAME_HEIGHT)
            try:
                sheet = pygame.image.load_sized_svg(str(self.path), expected).convert_alpha()
            except (AttributeError, NotImplementedError, pygame.error):
                # Older pygame-ce / SDL_image builds can still load SVG through image.load.
                sheet = pygame.image.load(str(self.path)).convert_alpha()
            if sheet.get_width() < expected[0] or sheet.get_height() < expected[1]:
                raise pygame.error(
                    f"sprite sheet is {sheet.get_width()}×{sheet.get_height()}, "
                    f"expected at least {expected[0]}×{expected[1]}"
                )
            self.frames = tuple(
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
                for row in range(ROWS)
            )
        except (OSError, pygame.error) as exc:
            self.error = f"Could not load Orca sprites from {self.path}: {exc}"

    @property
    def ready(self) -> bool:
        return bool(self.frames)

    @staticmethod
    def state_for(player: Player, shooting: bool = False) -> str:
        if player.invulnerability_seconds > 0:
            return "hurt"
        if shooting:
            return "attack"
        if abs(player.vy) > 12:
            return "swimUp" if player.vy < 0 else "swimDown"
        if abs(player.vx) > 12:
            return "swim"
        return player.animation_state if player.animation_state in STATE_ROWS else "idle"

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
        """Draw the current frame at the player's world-size rectangle."""
        if not self.ready:
            return False

        state = self.state_for(player, shooting)
        row = STATE_ROWS[state]
        column = int(max(0.0, animation_time) * FPS) % COLUMNS
        width = max(1, round(player.width))
        height = max(1, round(player.height))
        flipped = player.facing < 0
        key = (row, column, width, height, flipped)

        frame = self._scaled.get(key)
        if frame is None:
            source = self.frames[row][column]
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
            centre = (round(screen_x + width / 2), round(screen_y + height / 2))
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
