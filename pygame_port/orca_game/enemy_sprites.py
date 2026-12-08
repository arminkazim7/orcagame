"""Shared loader for all 15 original enemy SVG sprite sheets."""

from __future__ import annotations

from pathlib import Path

import pygame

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
        self._scaled: dict[tuple[str, int, int, int, bool], pygame.Surface] = {}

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

            self._frames[enemy_type] = tuple(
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
        key = (enemy_type, row, column, size, flipped)

        frame = self._scaled.get(key)
        if frame is None:
            frame = pygame.transform.smoothscale(
                self._frames[enemy_type][row][column], (size, size)
            )
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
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


class FlyerSpriteSheet(WalkerSpriteSheet):
    """Same original five-row enemy sprite template, using the authored flyer sheet."""

    def __init__(self, path: Path = FLYER_SPRITE_PATH) -> None:
        super().__init__(path=path)
