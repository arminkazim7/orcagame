"""Shared loader for all 15 original enemy SVG sprite sheets."""

from __future__ import annotations

from pathlib import Path
import math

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

# Kept in exact campaign order from src/enemies/EnemySprites.js. Each entry
# is (hue rotation in degrees, optional world-specific saturation).
WORLD_FILTERS = (
    (0.0, None),
    (45.0, None),
    (165.0, None),
    (-35.0, 0.9),
    (205.0, None),
    (95.0, 1.1),
    (-65.0, None),
)
HARD_SATURATION = 1.35
HARD_CONTRAST = 1.1


def enemy_filter(level: int, difficulty_key: str = "easy") -> tuple[int, float, float]:
    """Return (world index, extra saturation, contrast) for a campaign enemy."""
    world_index = max(0, (int(level) - 1) // 3)
    if world_index >= len(WORLD_FILTERS):
        return world_index, 1.0, 1.0
    _, world_saturation = WORLD_FILTERS[world_index]
    saturation = world_saturation if world_saturation is not None else 1.0
    contrast = 1.0
    if difficulty_key == "hard":
        saturation *= HARD_SATURATION
        contrast = HARD_CONTRAST
    return world_index, saturation, contrast


def _hue_rotate_rgb(red: int, green: int, blue: int, degrees: float) -> tuple[int, int, int]:
    """Apply the CSS hue-rotate() RGB matrix used by the JavaScript renderer."""
    angle = math.radians(degrees)
    cosine, sine = math.cos(angle), math.sin(angle)
    r = (0.213 + 0.787 * cosine - 0.213 * sine) * red + (0.715 - 0.715 * cosine - 0.715 * sine) * green + (0.072 - 0.072 * cosine + 0.928 * sine) * blue
    g = (0.213 - 0.213 * cosine + 0.143 * sine) * red + (0.715 + 0.285 * cosine + 0.140 * sine) * green + (0.072 - 0.072 * cosine - 0.283 * sine) * blue
    b = (0.213 - 0.213 * cosine - 0.787 * sine) * red + (0.715 - 0.715 * cosine + 0.715 * sine) * green + (0.072 + 0.928 * cosine + 0.072 * sine) * blue
    return tuple(max(0, min(255, round(value))) for value in (r, g, b))


def _saturate_rgb(red: int, green: int, blue: int, amount: float) -> tuple[int, int, int]:
    """Apply the CSS saturate() color matrix."""
    r = (0.213 + 0.787 * amount) * red + (0.715 - 0.715 * amount) * green + (0.072 - 0.072 * amount) * blue
    g = (0.213 - 0.213 * amount) * red + (0.715 + 0.285 * amount) * green + (0.072 - 0.072 * amount) * blue
    b = (0.213 - 0.213 * amount) * red + (0.715 - 0.715 * amount) * green + (0.072 + 0.928 * amount) * blue
    return tuple(max(0, min(255, round(value))) for value in (r, g, b))


def _filter_enemy_surface(
    source: pygame.Surface,
    world_index: int,
    saturation: float,
    contrast: float,
) -> pygame.Surface:
    """Apply cached CSS-equivalent world and hard-mode color filters."""
    hue = WORLD_FILTERS[world_index][0] if world_index < len(WORLD_FILTERS) else 0.0
    if hue == 0.0 and saturation == 1.0 and contrast == 1.0:
        return source

    result = source.copy()
    pixels = pygame.PixelArray(result)
    colour_cache: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    try:
        for x in range(result.get_width()):
            for y in range(result.get_height()):
                colour = result.unmap_rgb(pixels[x, y])
                rgb = (colour.r, colour.g, colour.b)
                transformed = colour_cache.get(rgb)
                if transformed is None:
                    transformed = _hue_rotate_rgb(*rgb, hue)
                    if saturation != 1.0:
                        transformed = _saturate_rgb(*transformed, saturation)
                    if contrast != 1.0:
                        transformed = tuple(
                            max(0, min(255, round((channel - 127.5) * contrast + 127.5)))
                            for channel in transformed
                        )
                    colour_cache[rgb] = transformed
                pixels[x, y] = result.map_rgb((*transformed, colour.a))
    finally:
        del pixels
    return result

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
        self._scaled: dict[tuple[str, int, int, int, bool, int, float, float], pygame.Surface] = {}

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
        difficulty_key = getattr(enemy, "difficulty_key", getattr(enemy, "difficultyKey", "easy"))
        world_index, saturation, contrast = enemy_filter(level, difficulty_key)
        key = (enemy_type, row, column, size, flipped, world_index, saturation, contrast)

        frame = self._scaled.get(key)
        if frame is None:
            frame = pygame.transform.smoothscale(
                self._frames[enemy_type][row][column], (size, size)
            )
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
            frame = _filter_enemy_surface(frame, world_index, saturation, contrast)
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


