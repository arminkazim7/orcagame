"""Load and animate the seven original campaign guardian sprite sheets."""

from __future__ import annotations

from pathlib import Path

import pygame

from .bosses import BOSS_DEFEAT_DURATION, BOSS_DEFINITIONS, Boss

BOSS_IDS = tuple(BOSS_DEFINITIONS)
ECHO_BOSS_IDS = (
    "coral-warden-ascendant",
    "ruin-colossus-echo",
    "abyss-emperor-void",
    "kelp-guardian-thorn",
    "ice-leviathan-whiteout",
    "hadal-sovereign-pressure",
    "frost-jotunn-ragnarok",
)
CONVERGENCE_BOSS_ID = "primordial-convergence"
BOSS_SPRITE_IDS = BOSS_IDS + ECHO_BOSS_IDS + (CONVERGENCE_BOSS_ID,)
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


def choose_boss_animation(boss: Boss) -> tuple[str, float]:
    """Return the source animation row and its state-local animation time."""
    if boss.defeated:
        return "defeat", BOSS_DEFEAT_DURATION - max(0.0, boss.defeat_timer)
    if boss.hit_flash > 0:
        return "hurt", max(0.0, 0.12 - boss.hit_flash)

    interval = max(
        0.25,
        (boss.definition.attack_interval if hasattr(boss, "definition") else boss.defn.get("attackInterval", 2.0))
        * (0.65 if boss.phase == 2 else 1.0),
    )
    dash_phase = boss.dash_state.get("phase") if boss.dash_state else None
    if dash_phase == "dashing":
        return "attack", getattr(boss, "animation_time", 0.0)
    if dash_phase == "telegraph":
        return "telegraph", getattr(boss, "animation_time", 0.0)

    since_shot = interval - boss.attack_timer
    if 0 <= since_shot < 0.35:
        return "attack", since_shot
    if boss.attack_timer / interval < 0.25:
        return "telegraph", getattr(boss, "animation_time", 0.0)
    return (
        "move" if (boss.definition.walk_speed if hasattr(boss, "definition") else boss.defn.get("walkSpeed", 0)) > 0 else "idle",
        getattr(boss, "animation_time", 0.0),
    )


def choose_boss_state(boss: Boss) -> str:
    """Return only the animation name for callers that do not need local time."""
    return choose_boss_animation(boss)[0]

class BossSpriteSheets:
    """Lazy-loaded original boss art with cached frame scaling and direction flips."""

    def __init__(self, asset_root: Path | None = None) -> None:
        self.asset_root = asset_root or Path(__file__).resolve().parents[1] / "assets" / "bosses"
        self._frames: dict[str, tuple[tuple[pygame.Surface, ...], ...]] = {}
        self.errors: dict[str, str] = {}
        self._scaled: dict[tuple[str, int, int, int, bool], pygame.Surface] = {}

    def _load(self, boss_id: str) -> bool:
        if boss_id in self._frames:
            return True
        if boss_id in self.errors:
            return False
        if boss_id not in BOSS_SPRITE_IDS:
            self.errors[boss_id] = f"No original guardian sprite sheet for {boss_id}"
            return False

        path = self.asset_root / boss_id / "sheet.svg"
        if not path.is_file():
            self.errors[boss_id] = f"Missing original boss sprite sheet: {path}"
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

            self._frames[boss_id] = tuple(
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
            self.errors[boss_id] = f"Could not load {boss_id} sprites from {path}: {error}"
            return False

    def ready(self, boss_id: str) -> bool:
        return self._load(boss_id)

    def error_for(self, boss_id: str) -> str | None:
        self._load(boss_id)
        return self.errors.get(boss_id)

    def draw(self, target: pygame.Surface, boss: Boss, camera_x: float, camera_y: float) -> bool:
        if not self._load(boss.id):
            return False

        state, state_time = choose_boss_animation(boss)
        row = STATE_ROWS[state]
        fps = {"idle": 6, "move": 7, "telegraph": 8, "attack": 10, "hurt": 24, "defeat": 3}[state]
        column = int(max(0.0, state_time) * fps) % COLUMNS
        size = max(1, round(max(boss.w, boss.h) * 1.6))
        flipped = (boss.direction if hasattr(boss, "direction") else boss.dir) < 0
        key = (boss.id, row, column, size, flipped)

        frame = self._scaled.get(key)
        if frame is None:
            frame = pygame.transform.smoothscale(self._frames[boss.id][row][column], (size, size))
            if flipped:
                frame = pygame.transform.flip(frame, True, False)
            self._scaled[key] = frame

        centre_x = (boss.center_x if hasattr(boss, "center_x") else boss.x + boss.w / 2) - camera_x
        centre_y = (boss.center_y if hasattr(boss, "center_y") else boss.y + boss.h / 2) - camera_y
        alpha = float(boss.bonus.get("alpha", 1.0)) if getattr(boss, "bonus", None) and boss.id == "abyss-emperor-void" else 1.0
        if alpha < 0.999:
            visible_frame = frame.copy()
            visible_frame.set_alpha(max(12, min(255, round(255 * alpha))))
            frame_to_draw = visible_frame
        else:
            frame_to_draw = frame
        target.blit(frame_to_draw, (round(centre_x - size / 2), round(centre_y - size / 2)))
        return True
