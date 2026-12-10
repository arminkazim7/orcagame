"""Compact icon-chip gameplay HUD matching the browser UI."""

from __future__ import annotations

WORLD_GLYPHS = ("✿", "❧", "❄", "⌘", "◉", "✧", "ᚱ")


def build_hud_chips(game: object) -> tuple[tuple[str, str, str], ...]:
    """Return (icon, short value, semantic label) chips for the current run."""
    if getattr(game, "is_tide_trial", False):
        level_icon, level_value, level_label = "◈", "TRIAL", "Tide Trial"
    elif getattr(game, "is_bonus", False):
        level_icon, level_value, level_label = "✦", f"E{game.bonus_stage}", game.world.world_name
    else:
        level = int(game.world.number)
        world_index = max(0, min(len(WORLD_GLYPHS) - 1, (level - 1) // 3))
        level_icon, level_value, level_label = WORLD_GLYPHS[world_index], f"L{level:02d}", game.world.world_name

    difficulty = str(getattr(game, "difficulty", "easy")).lower()
    player_name = str(getattr(game, "profile_name", "") or game.player.character_type.title())
    chips: list[tuple[str, str, str]] = [
        ("◉", player_name, "Player"),
        (level_icon, level_value, level_label),
        ("⚔" if difficulty == "hard" else "☺", "HARD" if difficulty == "hard" else "EASY", "Difficulty"),
        ("♥", str(int(game.lives)), "Lives"),
        ("★", f"{int(game.score):,}", "Score"),
        ("☠", str(int(getattr(game, "deaths", 0))), "Deaths"),
    ]

    active_power = getattr(game.player, "active_power_up", None)
    if active_power:
        power_name = str(active_power).replace("-", " ").replace("_", " ").title()
        chips.append(("⚡", power_name, "Power-up"))

    solved, total = game.puzzle.progress
    if total:
        chips.append(("◆", f"{solved}/{total}", "Objectives"))

    if not getattr(game, "is_bonus", False) and not getattr(game, "is_tide_trial", False):
        chips.append(("✪", f"{len(getattr(game, 'badges', ()))}/21", "Badges"))

    if game.world.number == 13 and hasattr(game.puzzle, "air"):
        chips.append(("◉", f"{round(game.puzzle.air)}%", "Air"))
        if game.partner is not None and game.breath_system is not None:
            chips.append(("◉", f"P2 {round(game.breath_system.state_for(1).air)}%", "Partner air"))

    if game.pressure_depth is not None:
        chips.append(("⬇", f"{round(game.pressure_depth.exposure)}%", "Pressure"))
        if game.pressure_depth_partner is not None:
            chips.append(("⬇", f"P2 {round(game.pressure_depth_partner.exposure)}%", "Partner pressure"))

    if game.shade is not None:
        chips.append(("◌", str(game.shade.mode).upper(), "Shade"))

    boss = (
        game.bonus_encounter.boss
        if getattr(game, "is_bonus", False) and getattr(game, "bonus_encounter", None) is not None
        else getattr(game.bosses, "boss", None)
    )
    if boss is not None and getattr(boss, "max_health", 0):
        percent = max(0, min(100, round(boss.health / boss.max_health * 100)))
        chips.append(("♛", f"{percent}%", "Guardian"))

    return tuple(chips)
