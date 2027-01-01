"""Load and animate the seven original campaign guardian sprite sheets.

Requirements: OG-SPRITE-001, OG-SPRITE-002, OG-SPRITE-003, OG-SPRITE-004, OG-SPRITE-005.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from .bosses import BOSS_DEFEAT_DURATION, BOSS_DEFINITIONS, Boss
from .svg_spritesheet import load_svg_sprite_frames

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
# These Echo PNG atlases are 6×6 exports; other uploaded PNG atlases use 4×6.
PNG_COLUMNS = {"coral-warden-ascendant": 6, "ruin-colossus-echo": 6}
STATE_ROWS = {
    "idle": 0,
    "move": 1,
    "telegraph": 2,
    "attack": 3,
    "hurt": 4,
    "defeat": 5,
}


def _fit_frame(frame: pygame.Surface, max_size: int) -> tuple[int, int]:
    """Return dimensions that fit within a square without distorting the artwork."""
    width, height = frame.get_size()
    scale = max_size / max(width, height)
    return max(1, round(width * scale)), max(1, round(height * scale))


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
        self._scaled: dict[tuple[str, int, int, int, int, bool], pygame.Surface] = {}
        self._columns: dict[str, int] = {}

    def _load(self, boss_id: str) -> bool:
        if boss_id in self._frames:
            return True
        if boss_id in self.errors:
            return False
        if boss_id not in BOSS_SPRITE_IDS:
            self.errors[boss_id] = f"No original guardian sprite sheet for {boss_id}"
            return False

        boss_dir = self.asset_root / boss_id
        png_path = boss_dir / "sheet.png"
        # Uploaded atlases often retain descriptive export names. Prefer the
        # canonical sheet.png, then discover a PNG in the boss folder before
        # falling back to the legacy SVG atlas.
        png_candidates = sorted(boss_dir.glob("*.png"))
        if png_path.is_file():
            path = png_path
        elif len(png_candidates) == 1:
            path = png_candidates[0]
        elif len(png_candidates) > 1:
            candidates = ", ".join(candidate.name for candidate in png_candidates)
            self.errors[boss_id] = (
                f"Ambiguous boss PNG sprite sheets in {boss_dir}: {candidates}; "
                "rename the intended atlas to sheet.png"
            )
            return False
        else:
            path = boss_dir / "sheet.svg"
        if not path.is_file():
            self.errors[boss_id] = f"Missing boss sprite sheet (expected a PNG in {boss_dir} or {boss_dir / 'sheet.svg'})"
            return False

        try:
            if path.suffix.lower() == ".png":
                sheet = pygame.image.load(str(path))
                # convert_alpha() requires an active display mode. Keep the
                # source surface's per-pixel alpha when loading in headless
                # tools/tests, and convert only when a display is available.
                if pygame.display.get_init() and pygame.display.get_surface() is not None:
                    sheet = sheet.convert_alpha()
                sheet_width, sheet_height = sheet.get_size()
                columns = PNG_COLUMNS.get(boss_id, COLUMNS)
                if sheet_width < columns or sheet_height < ROWS:
                    raise ValueError(
                        f"PNG dimensions {sheet_width}x{sheet_height} are too small "
                        f"for the {columns}x{ROWS} animation grid"
                    )
                # Use proportional cell boundaries so grids such as this
                # 2048px-wide, six-column atlas (341/342px cells) retain every
                # pixel instead of forcing an incorrect four-column crop.
                frames = [
                    sheet.subsurface(
                        (
                            column * sheet_width // columns,
                            row * sheet_height // ROWS,
                            (column + 1) * sheet_width // columns - column * sheet_width // columns,
                            (row + 1) * sheet_height // ROWS - row * sheet_height // ROWS,
                        )
                    ).copy()
                    for row in range(ROWS)
                    for column in range(columns)
                ]
            else:
                frames = load_svg_sprite_frames(
                    path,
                    columns=COLUMNS,
                    rows=ROWS,
                    frame_size=(FRAME_SIZE, FRAME_SIZE),
                )
            columns = PNG_COLUMNS.get(boss_id, COLUMNS) if path.suffix.lower() == ".png" else COLUMNS
            self._frames[boss_id] = tuple(
                tuple(
                    frames[row * columns + column]
                    for column in range(columns)
                )
                for row in range(ROWS)
            )
            self._columns[boss_id] = columns
            return True
        except (OSError, pygame.error, ValueError) as error:
            self.errors[boss_id] = f"Could not load {boss_id} sprites from {path}: {error}"
            return False

    def ready(self, boss_id: str) -> bool:
        return self._load(boss_id)

    def error_for(self, boss_id: str) -> str | None:
        self._load(boss_id)
        return self.errors.get(boss_id)

    def preview(self, boss_id: str, size: int = 40) -> pygame.Surface | None:
        """Return the authored idle frame for the editor palette."""
        if not self._load(boss_id):
            return None
        frame = self._frames[boss_id][0][0]
        return pygame.transform.smoothscale(frame, _fit_frame(frame, size))

    def draw(self, target: pygame.Surface, boss: Boss, camera_x: float, camera_y: float) -> bool:
        if not self._load(boss.id):
            return False

        state, state_time = choose_boss_animation(boss)
        row = STATE_ROWS[state]
        fps = {"idle": 6, "move": 7, "telegraph": 8, "attack": 10, "hurt": 24, "defeat": 3}[state]
        column = int(max(0.0, state_time) * fps) % self._columns[boss.id]
        size = max(1, round(max(boss.w, boss.h) * 1.6))
        source_frame = self._frames[boss.id][row][column]
        frame_width, frame_height = _fit_frame(source_frame, size)
        flipped = (boss.direction if hasattr(boss, "direction") else boss.dir) < 0
        key = (boss.id, row, column, frame_width, frame_height, flipped)

        frame = self._scaled.get(key)
        if frame is None:
            frame = pygame.transform.smoothscale(source_frame, (frame_width, frame_height))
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
        target.blit(
            frame_to_draw,
            (round(centre_x - frame_width / 2), round(centre_y - frame_height / 2)),
        )
        return True
