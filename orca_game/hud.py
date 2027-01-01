"""Compact icon-chip gameplay HUD matching the browser UI.

Requirements: OG-HUD-001.
"""

from __future__ import annotations

from .game import SCORE_LIFE_THRESHOLD

WORLD_ICON_KEYS = ("coral", "leaf", "snowflake", "shell", "wave", "spark", "rune")


def score_life_meter(score: int) -> tuple[int, float]:
    """Return points remaining and fractional progress to the next extra life."""
    points = max(0, int(score))
    progress = points % SCORE_LIFE_THRESHOLD
    remaining = SCORE_LIFE_THRESHOLD - progress
    fraction = max(0.0, min(1.0, progress / SCORE_LIFE_THRESHOLD))
    return remaining, fraction



def level_six_boss_status(game: object) -> tuple[str, bool, float] | None:
    """Describe the Level 6 Colossus weak-point state for visual HUD cues."""
    if int(getattr(getattr(game, "world", None), "number", 0)) != 6:
        return None
    if not getattr(game, "boss_started", False):
        return None
    puzzle = getattr(game, "puzzle", None)
    if puzzle is None or not getattr(puzzle, "completed", False):
        return "SANCTUARY LOCKED · RESTORE ALL 11 SYSTEMS", False, 0.0
    remaining = max(0.0, float(getattr(puzzle, "boss_window_seconds", 0.0)))
    if remaining > 0.0:
        return f"CORE EXPOSED · FIRE NOW · {remaining:.1f}s", True, remaining
    return "CORE SHIELDED · PRESS Q TO EXPOSE", False, 0.0


def build_hud_chips(game: object) -> tuple[tuple[str, str, str], ...]:
    """Return (icon, short value, semantic label) chips for the current run."""
    if getattr(game, "is_tide_trial", False):
        level_icon, level_value, level_label = "trial", "TRIAL", "Tide Trial"
    elif getattr(game, "is_bonus", False):
        level_icon, level_value, level_label = "echo", f"E{game.bonus_stage}", game.world.world_name
    else:
        level = int(game.world.number)
        world_index = max(0, min(len(WORLD_ICON_KEYS) - 1, (level - 1) // 3))
        level_icon, level_value, level_label = WORLD_ICON_KEYS[world_index], f"L{level:02d}", game.world.world_name

    difficulty = str(getattr(game, "difficulty", "easy")).lower()
    player_name = str(getattr(game, "profile_name", "") or game.player.character_type.title())
    remaining, _fraction = score_life_meter(game.score)
    score_label = f"SCORE: {int(game.score):,} · NEXT LIFE: {remaining:,} pts"
    chips: list[tuple[str, str, str]] = [
        ("player", player_name, "Player"),
        (level_icon, level_value, level_label),
        ("hard" if difficulty == "hard" else "easy", "HARD" if difficulty == "hard" else "EASY", "Difficulty"),
        ("heart", str(int(game.lives)), "Lives"),
        ("star", f"{int(game.score):,}", score_label),
        ("skull", str(int(getattr(game, "deaths", 0))), "Deaths"),
    ]

    active_power = getattr(game.player, "active_power_up", None)
    if active_power:
        power_name = str(active_power).replace("-", " ").replace("_", " ").title()
        chips.append(("lightning", power_name, "Power-up"))

    solved, total = game.puzzle.progress
    if total:
        chips.append(("objective", f"{solved}/{total}", "Objectives"))

    if not getattr(game, "is_bonus", False) and not getattr(game, "is_tide_trial", False):
        chips.append(("✪", f"{len(getattr(game, 'badges', ()))}/21", "Badges"))

    if game.world.number == 13 and game.breath_system is not None:
        chips.append(("air", f"{round(game.breath_system.state_for(0).air)}%", "Air"))
        if game.partner is not None:
            chips.append(("air", f"P2 {round(game.breath_system.state_for(1).air)}%", "Partner air"))

    if game.pressure_depth is not None:
        chips.append(("pressure", f"{round(game.pressure_depth.exposure)}%", "Pressure"))
        if game.pressure_depth_partner is not None:
            chips.append(("pressure", f"P2 {round(game.pressure_depth_partner.exposure)}%", "Partner pressure"))

    if game.shade is not None:
        chips.append(("shade", str(game.shade.mode).upper(), "Shade"))

    boss = (
        game.bonus_encounter.boss
        if getattr(game, "is_bonus", False) and getattr(game, "bonus_encounter", None) is not None
        else getattr(game.bosses, "boss", None)
    )
    if boss is not None and getattr(boss, "max_health", 0):
        percent = max(0, min(100, round(boss.health / boss.max_health * 100)))
        chips.append(("guardian", f"{percent}%", "Guardian"))

    return tuple(chips)
