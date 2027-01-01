"""Shared loader for all 15 original enemy SVG sprite sheets.

Requirements: OG-SPRITE-001, OG-SPRITE-002, OG-SPRITE-003, OG-SPRITE-004, OG-SPRITE-005.
"""

from __future__ import annotations

import math
from pathlib import Path

import pygame

from .svg_spritesheet import load_svg_sprite_frames

ENEMY_TYPES = (
    "walker", "flyer", "shooter", "angelfish", "clownfish", "piranha",
    "swordfish", "barracuda", "razorfin", "lionfish", "lanternfish",
    "electricRay", "undertowEel", "bubbleMine", "frostWisp",
)

COLUMNS = 4
ROWS = 5
FRAME_SIZE = 256
DRAW_SCALE = 1.6
ENEMY_STATES = {"idle": 0, "move": 1, "telegraph": 2, "attack": 3, "hurt": 4}
FPS = {"default": 6, "move": 8, "telegraph": 8, "attack": 10, "hurt": 24}
PHASES = {
    "swordfish": ("chargeState", "windup", "charge"),
    "barracuda": ("chaseState", "windup", "dash"),
    "piranha": ("biteState", None, "bite"),
    "undertowEel": ("lungeState", "windup", "lunge"),
    "frostWisp": ("blinkState", None, "vanish"),
}
SHOOTERS = {
    "shooter": "fireTimer",
    "electricRay": "fireTimer",
    "lionfish": "spineTimer",
    "lanternfish": "lureTimer",
}

# Direct port of src/enemies/EnemySprites.js. There are three regular
# campaign levels per world; Echo bonus stages use their authored world index.
WORLD_FILTERS = (
    (0.0, 1.0),
    (45.0, 1.0),
    (165.0, 1.0),
    (-35.0, 0.9),
    (205.0, 1.0),
    (95.0, 1.1),
    (-65.0, 1.0),
)
HARD_SATURATION = 1.35
HARD_CONTRAST = 1.1


def enemy_filter_parameters(level: int, difficulty: str) -> tuple[float, float, float]:
    """Return source-equivalent (hue degrees, saturation, contrast) filters."""
    world_index = max(0, math.floor((int(level or 1) - 1) / 3))
    hue, saturation = WORLD_FILTERS[min(world_index, len(WORLD_FILTERS) - 1)]
    if difficulty == "hard":
        saturation *= HARD_SATURATION
        return hue, saturation, HARD_CONTRAST
    return hue, saturation, 1.0


def _hue_rotate(r: float, g: float, b: float, degrees: float) -> tuple[float, float, float]:
    """Apply the CSS hue-rotate matrix used by the JavaScript canvas renderer."""
    angle = math.radians(degrees)
    cosine, sine = math.cos(angle), math.sin(angle)
    return (
        (.213 + .787*cosine - .213*sine)*r + (.715 - .715*cosine - .715*sine)*g + (.072 - .072*cosine + .928*sine)*b,
        (.213 - .213*cosine + .143*sine)*r + (.715 + .285*cosine + .140*sine)*g + (.072 - .072*cosine - .283*sine)*b,
        (.213 - .213*cosine - .787*sine)*r + (.715 - .715*cosine + .715*sine)*g + (.072 + .928*cosine + .072*sine)*b,
    )


def _saturate(r: float, g: float, b: float, amount: float) -> tuple[float, float, float]:
    """Apply the CSS saturate() color matrix."""
    return (
        (.213 + .787*amount)*r + (.715 - .715*amount)*g + (.072 - .072*amount)*b,
        (.213 - .213*amount)*r + (.715 + .285*amount)*g + (.072 - .072*amount)*b,
        (.213 - .213*amount)*r + (.715 - .715*amount)*g + (.072 + .928*amount)*b,
    )


def apply_enemy_colour_filter(surface: pygame.Surface, level: int, difficulty: str) -> pygame.Surface:
    """Return a filtered copy, preserving alpha; callers cache the result."""
    hue, saturation, contrast = enemy_filter_parameters(level, difficulty)
    if hue == 0 and saturation == 1 and contrast == 1:
        return surface
    result = surface.copy()
    result.lock()
    try:
        for y in range(result.get_height()):
            for x in range(result.get_width()):
                red, green, blue, alpha = result.get_at((x, y))
                r, g, b = float(red), float(green), float(blue)
                if hue:
                    r, g, b = _hue_rotate(r, g, b, hue)
                if saturation != 1:
                    r, g, b = _saturate(r, g, b, saturation)
                if contrast != 1:
                    r, g, b = ((channel - 128.0) * contrast + 128.0 for channel in (r, g, b))
                result.set_at((x, y), (
                    max(0, min(255, round(r))),
                    max(0, min(255, round(g))),
                    max(0, min(255, round(b))),
                    alpha,
                ))
    finally:
        result.unlock()
    return result


def choose_enemy_state(enemy: object) -> str:
    """Map enemy behaviour state to its authored five-row sprite sheet."""
    if float(getattr(enemy, "hit_flash", getattr(enemy, "hitFlash", 0.0))) > 0:
        return "hurt"

    enemy_type = getattr(enemy, "type", "walker")
    phase = PHASES.get(enemy_type)
    if phase:
        field, telegraph, attack = phase
        current = getattr(enemy, field, None)
        if current == attack:
            return "attack"
        if telegraph is not None and current == telegraph:
            return "telegraph"
        return "move"

    if enemy_type == "razorfin":
        if getattr(enemy, "dashing", False):
            return "attack"
        return "telegraph" if getattr(enemy, "dashTimer", 1.0) < 0.3 else "move"

    timer = SHOOTERS.get(enemy_type)
    if timer:
        remaining = getattr(enemy, timer, None)
        if remaining is not None and 0 < remaining < 0.4:
            return "telegraph"
        return "idle"

    if enemy_type == "bubbleMine":
        return "attack" if getattr(enemy, "burstTimer", 0.0) > 0 else "idle"

    if enemy_type in ("walker", "flyer", "clownfish", "angelfish"):
        return "move"
    return "idle"


class EnemySpriteSheets:
    """Lazily load, cache and draw source-authored enemy frames."""

    def __init__(self, asset_root: Path | None = None) -> None:
        self.asset_root = asset_root or (
            Path(__file__).resolve().parents[1] / "assets" / "enemies"
        )
        self._frames: dict[str, tuple[tuple[pygame.Surface, ...], ...]] = {}
        self.errors: dict[str, str] = {}
        self._scaled: dict[tuple[str, int, int, int, bool, int, str], pygame.Surface] = {}

    def _load(self, enemy_type: str) -> bool:
        if enemy_type in self._frames:
            return True
        if enemy_type in self.errors:
            return False
        if enemy_type not in ENEMY_TYPES:
            self.errors[enemy_type] = f"No original enemy sprite manifest for {enemy_type}"
            return False

        path = self.asset_root / enemy_type / "sheet.svg"
        if not path.is_file():
            self.errors[enemy_type] = f"Missing original enemy sprite sheet: {path}"
            return False

        try:
            frames = load_svg_sprite_frames(
                path,
                columns=COLUMNS,
                rows=ROWS,
                frame_size=(FRAME_SIZE, FRAME_SIZE),
            )
            self._frames[enemy_type] = tuple(
                tuple(
                    frames[row * COLUMNS + column]
                    for column in range(COLUMNS)
                )
                for row in range(ROWS)
            )
            return True
        except (OSError, pygame.error) as error:
            self.errors[enemy_type] = f"Could not load {enemy_type} sprites from {path}: {error}"
            return False

    def ready(self, enemy_type: str) -> bool:
        return self._load(enemy_type)

    def error_for(self, enemy_type: str) -> str | None:
        self._load(enemy_type)
        return self.errors.get(enemy_type)

    def preview(self, enemy_type: str, size: int = 40) -> pygame.Surface | None:
        """Return the authored idle frame for editor palette previews."""
        if not self._load(enemy_type): return None
        return pygame.transform.smoothscale(self._frames[enemy_type][0][0], (size, size))

    def draw(
        self,
        target: pygame.Surface,
        enemy: object,
        camera_x: float = 0.0,
        camera_y: float = 0.0,
    ) -> bool:
        if getattr(enemy, "dead", False):
            return False

        enemy_type = getattr(enemy, "type", "walker")
        if not self._load(enemy_type):
            return False

        state = choose_enemy_state(enemy)
        row = ENEMY_STATES[state]
        animation_time = float(getattr(enemy, "t", getattr(enemy, "elapsed", 0.0)))
        fps = FPS.get(state, FPS["default"])
        column = int(max(0.0, animation_time) * fps) % COLUMNS

        width = float(getattr(enemy, "w", getattr(enemy, "width", 0.0)))
        height = float(getattr(enemy, "h", getattr(enemy, "height", 0.0)))
        size = max(1, round(max(width, height) * DRAW_SCALE))
        direction = int(getattr(enemy, "dir", getattr(enemy, "direction", 1)))
        flipped = direction < 0
        level = int(getattr(enemy, "level", 1))
        difficulty = str(getattr(enemy, "difficulty_key", "easy"))
        key = (enemy_type, row, column, size, flipped, level, difficulty)

        frame = self._scaled.get(key)
        if frame is None:
            frame = pygame.transform.smoothscale(
                self._frames[enemy_type][row][column], (size, size)
            )
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
            frame = apply_enemy_colour_filter(frame, level, difficulty)
            self._scaled[key] = frame

        x = float(getattr(enemy, "x", 0.0))
        y = float(getattr(enemy, "y", 0.0))
        centre_x = x + width / 2 - camera_x
        centre_y = y + height / 2 - camera_y
        target.blit(
            frame,
            (round(centre_x - size / 2), round(centre_y - size / 2)),
        )
        return True


# The original first-slice name remains an alias for callers that only use walkers.
WalkerSpriteSheet = EnemySpriteSheets
