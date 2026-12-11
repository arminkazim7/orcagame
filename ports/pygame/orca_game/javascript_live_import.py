"""Convert compatible JavaScript SaveManager live snapshots to Pygame resume DTOs.

The runtimes have different entity and puzzle implementations. This bridge
restores only shared player/world fields when the source explicitly identifies
a solo run and all unsupported simulation systems are pristine. Otherwise it
imports profile/progression only rather than silently losing gameplay state.
"""
from __future__ import annotations

import json
import math
from typing import Any

from .game import Game
from .resume_data import snapshot_game, validate_resume

MAX_GAMEPLAY_BYTES = 1_000_000
MAX_COORDINATE = 1e7
POWER_UPS = {"sea-berry", "golden-krill", "bubble-shell", "double-shot"}
CAMPAIGN_PUZZLE_IDS = {
    1: "living-reef", 2: "anemone-gardens", 3: "heart-of-the-reef",
    4: "forgotten-entrance", 5: "flooded-archives", 6: "colossus-sanctuary",
    7: "echo-caverns", 8: "vent-labyrinth", 9: "rift-below",
    10: "tangled-forest", 11: "spore-gardens", 12: "kelp-cathedral",
    13: "frozen-labyrinth", 14: "drifting-ice-fields", 15: "aurora-vault",
    16: "pressure-stations", 17: "black-smoker-fields", 18: "abyssal-engine",
    19: "rune-fjords", 20: "roots-of-yggdrasil", 21: "ragnarok-sanctum",
}
ECHO_PUZZLE_IDS = {
    1: "echo-tidal-chorus", 2: "echo-colossus-foundry",
    3: "echo-void-hunt", 4: "echo-thorn-circuit",
    5: "echo-whiteout-prisms", 6: "echo-pressure-cycle",
    7: "echo-ragnarok-seal",
}
FINAL_PUZZLE_ID = "final-convergence-heart"


def _finite_number(value: Any, label: str, *, minimum: float | None = None) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > MAX_COORDINATE:
        raise ValueError(f"JavaScript live save has an invalid {label}.")
    if minimum is not None and value < minimum:
        raise ValueError(f"JavaScript live save has an invalid {label}.")
    return float(value)


def convert_javascript_live_save(source: str | dict[str, Any], progress: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
    """Return a validated Pygame resume snapshot and a user-facing conversion note.

    Profile-only or unsupported active JavaScript saves return (None, reason)
    so the caller can still import profile/progression. Malformed snapshots raise
    ValueError before persistent state is changed.
    """
    if isinstance(source, str):
        if len(source.encode("utf-8")) > MAX_GAMEPLAY_BYTES:
            raise ValueError("JavaScript save exceeds the 1 MB import limit.")
        try:
            data = json.loads(source)
        except json.JSONDecodeError as error:
            raise ValueError("Malformed JavaScript save JSON.") from error
    else:
        data = source
    if not isinstance(data, dict) or type(data.get("version")) is not int or data.get("version") not in (1, 2, 3):
        raise ValueError("Not a supported JavaScript SaveManager v1-v3 document.")
    gameplay = data.get("gameplayState")
    world = gameplay.get("world") if isinstance(gameplay, dict) else None
    if not isinstance(world, dict):
        return None, "No active JavaScript gameplay snapshot was present; profile and progression imported."
    if world.get("completed") is not False:
        return None, "The JavaScript snapshot is at a completed stage; profile and progression imported without resuming it."

    # New JavaScript exports record playerCount; legacy exports do not.
    # Absence of a partner is therefore not proof of solo.
    settings = data.get("settings") if isinstance(data.get("settings"), dict) else {}
    player_count = gameplay.get("playerCount", world.get("playerCount", data.get("playerCount")))
    explicit_solo = (
        (type(player_count) is int and player_count == 1)
        or gameplay.get("coop") is False
        or gameplay.get("coopActive") is False
        or (isinstance(gameplay.get("players"), list) and len(gameplay["players"]) == 1)
    )
    explicit_coop = (
        (type(player_count) is int and player_count == 2)
        or gameplay.get("coop") is True
        or gameplay.get("coopActive") is True
        or data.get("coop") is True
        or settings.get("localCoopEnabled") is True
        or settings.get("coopEnabled") is True
        or gameplay.get("partner") is not None
        or gameplay.get("player2") is not None
        or (isinstance(gameplay.get("players"), list) and len(gameplay["players"]) > 1)
    )
    if explicit_coop:
        return None, "Local co-op live state has no validated partner adapter; profile/progression imported only."
    if not explicit_solo:
        return None, (
            "The JavaScript save does not record whether this run was solo or local co-op; "
            "active gameplay was not resumed. Profile/progression imported only."
        )

    level = world.get("level")
    bonus_index = world.get("bonusIndex")
    final_stage = world.get("finalStage") is True
    source_progression = data.get("progression") if isinstance(data.get("progression"), dict) else {}
    all_badges = set(progress.get("badges", [])) == set(range(1, 22))
    all_echoes = set(progress.get("echo_cleared", [])) == set(range(1, 8))
    if final_stage:
        if (bonus_index is not None or level != 21 or not all_badges or not all_echoes
                or source_progression.get("bonusCampaignUnlocked") is not True):
            raise ValueError("The JavaScript finale snapshot is inconsistent with its imported unlock progress.")
        game = Game(bonus_stage=8, difficulty=data.get("difficulty", "easy"))
    elif bonus_index is not None:
        if type(bonus_index) is not int or bonus_index not in range(1, 8) or level != bonus_index * 3:
            raise ValueError("The JavaScript Echo snapshot has an invalid stage identifier.")
        if not all_badges or source_progression.get("bonusCampaignUnlocked") is not True:
            raise ValueError("The JavaScript Echo snapshot has no imported bonus-campaign unlock evidence.")
        game = Game(bonus_stage=bonus_index, difficulty=data.get("difficulty", "easy"))
    else:
        if type(level) is not int or level not in range(1, 22):
            raise ValueError("The JavaScript active snapshot has an unsupported campaign level.")
        unlocked_levels = source_progression.get("unlockedLevels")
        if not isinstance(unlocked_levels, list) or level not in unlocked_levels:
            return None, "JavaScript campaign stage is not present in the unlocked-level list; profile/progression imported only."
        game = Game(level_number=level, difficulty=data.get("difficulty", "easy"))

    try:
        elapsed = _finite_number(world.get("elapsed"), "elapsed time", minimum=0)
        # Pygame derives camera position from the restored diver rather than
        # reusing the JavaScript viewport offset.
        _finite_number(world.get("cameraX"), "camera position", minimum=0)

        player_state = gameplay.get("player")
        if not isinstance(player_state, dict):
            raise ValueError("The JavaScript live snapshot has no player state.")
        player = game.player
        player.x = _finite_number(player_state.get("x"), "player x")
        player.y = _finite_number(player_state.get("y"), "player y")
        player.vx = _finite_number(player_state.get("vx", 0), "player horizontal velocity")
        player.vy = _finite_number(player_state.get("vy", 0), "player vertical velocity")
        if type(player_state.get("grounded", False)) is not bool:
            raise ValueError("JavaScript live save has an invalid player grounded flag.")
        player.grounded = player_state.get("grounded", False)
        facing = player_state.get("facing", "right")
        if facing not in ("left", "right"):
            raise ValueError("JavaScript live save has an invalid player facing.")
        player.facing = -1 if facing == "left" else 1
        character = player_state.get("characterType", data.get("player", {}).get("characterType", progress.get("character", "orca")))
        if character not in {"orca", "raccoon", "octopus", "fox"}:
            raise ValueError("JavaScript live save has an unsupported player character.")
        player.character_type = character
        player.animation_state = player_state.get("animationState", "idle") if isinstance(player_state.get("animationState", "idle"), str) else "idle"
        player.invulnerability_seconds = 0.0

        lives = data.get("lives", 3)
        score = data.get("score", 0)
        deaths = data.get("deathCount", 0)
        if type(lives) is not int or not 0 <= lives <= 99:
            raise ValueError("JavaScript live save has invalid lives.")
        if type(score) is not int or not 0 <= score <= 2_000_000_000:
            raise ValueError("JavaScript live save has an invalid score.")
        if type(deaths) is not int or not 0 <= deaths <= 2_000_000_000:
            raise ValueError("JavaScript live save has an invalid death count.")
        game.lives, game.score, game.deaths = lives, score, deaths
        game.elapsed_seconds = elapsed
        game.badges = set(progress.get("badges", []))

        checkpoint = data.get("checkpoint")
        if checkpoint is not None:
            if not isinstance(checkpoint, dict):
                raise ValueError("JavaScript live save has an invalid checkpoint.")
            checkpoint_level = checkpoint.get("level")
            if checkpoint_level is not None and checkpoint_level != level:
                return None, "JavaScript checkpoint belongs to a different stage; profile/progression imported only."
            checkpoint_x = _finite_number(checkpoint.get("x"), "checkpoint x")
            checkpoint_y = _finite_number(checkpoint.get("y"), "checkpoint y")
            if not (0 <= checkpoint_x <= game.world.width and 0 <= checkpoint_y <= game.world.height):
                return None, "JavaScript checkpoint is outside the target stage; profile/progression imported only."
            game.checkpoint = (checkpoint_x, checkpoint_y)

        power_up = data.get("activePowerUp")
        if power_up is not None and power_up not in POWER_UPS:
            raise ValueError("JavaScript live save has an unsupported power-up.")
        protection_hits = data.get("powerUpProtectionHits", 0)
        if type(protection_hits) is not int or protection_hits not in (0, 1):
            raise ValueError("JavaScript live save has invalid power-up protection state.")
        player.active_power_up = power_up
        player.protection_hits = protection_hits
        player.double_shot = power_up == "double-shot"

        encounter = world.get("encounter")
        if (not isinstance(encounter, dict)
                or any(not isinstance(encounter.get(key), list) for key in ("enemies", "projectiles", "particles", "bosses"))
                or len(encounter["enemies"]) > 250 or len(encounter["projectiles"]) > 500
                or len(encounter["particles"]) > 1000 or len(encounter["bosses"]) > 1):
            raise ValueError("JavaScript live save has invalid encounter state.")
        if encounter.get("schemaVersion") != 3:
            raise ValueError("JavaScript live save has an unsupported encounter schema.")
        if encounter["enemies"] or encounter["projectiles"] or encounter["bosses"]:
            return None, (
                "This JavaScript run has active enemies, projectiles, or a boss with no safe Pygame mapping; "
                "profile/progression imported only."
            )
        if encounter.get("activeBossId") is not None:
            return None, "JavaScript encounter has an active boss identity without a supported actor mapping; profile/progression imported only."
        puzzle = world.get("puzzle")
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if final_stage
            else ECHO_PUZZLE_IDS[bonus_index] if bonus_index is not None
            else CAMPAIGN_PUZZLE_IDS[level]
        )
        if puzzle is None:
            return None, "JavaScript stage puzzle snapshot is missing; profile/progression imported only."
        required_puzzle_fields = {
            "id", "states", "objects", "iceFloeAngles", "waterLevels", "kelpGrowth",
            "shootableTimers", "phases", "plateHoldTimes", "schools", "companions",
            "sequenceProgress", "completed",
        }
        if not isinstance(puzzle, dict) or not required_puzzle_fields.issubset(puzzle):
            return None, "JavaScript puzzle snapshot is incomplete; profile/progression imported only."
        if (not isinstance(puzzle.get("id"), str)
                or not isinstance(puzzle.get("states"), dict) or len(puzzle["states"]) > 200
                or any(not isinstance(puzzle.get(field), dict) for field in (
                    "objects", "iceFloeAngles", "waterLevels", "kelpGrowth",
                    "shootableTimers", "phases", "plateHoldTimes", "companions",
                ))
                or not isinstance(puzzle.get("schools"), list)
                or type(puzzle.get("sequenceProgress")) is not int
                or type(puzzle.get("completed")) is not bool):
            raise ValueError("JavaScript live save has invalid puzzle identity or state.")
        if puzzle["id"] != expected_puzzle_id:
            return None, (
                f"JavaScript puzzle ID does not match stage {level}; "
                "profile/progression imported only."
            )
        # Do not infer semantic equivalence from matching IDs or Python types.
        # Until each puzzle has a reviewed adapter, accept only pristine state.
        for field in ("objects", "iceFloeAngles", "waterLevels", "kelpGrowth",
                      "shootableTimers", "phases", "plateHoldTimes", "schools", "companions"):
            value = puzzle.get(field, {})
            if value not in ({}, [], None):
                return None, (
                    f"JavaScript puzzle field '{field}' has live state with no Pygame adapter; "
                    "profile/progression imported only."
                )
        if puzzle.get("sequenceProgress", 0) != 0 or puzzle.get("completed", False) is not False:
            return None, "JavaScript puzzle progress has no safe Pygame mapping; profile/progression imported only."
        if any(value not in (False, 0, None) for value in puzzle["states"].values()):
            return None, "JavaScript puzzle devices have progressed without a per-level adapter; profile/progression imported only."
        required_environment = (
            (
                ("breath",) if level == 13
                else ("pressureDepth",) if level in (16, 17, 18)
                else ("shadeTraces",) if level == 19
                else ()
            ) if bonus_index is None else ()
        )
        for field in required_environment:
            if field not in world:
                return None, (
                    f"JavaScript stage {level} is missing its {field} snapshot; "
                    "profile/progression imported only."
                )
        for field in ("breath", "pressureDepth"):
            value = world.get(field)
            if value not in (None, {}, []):
                return None, (
                    f"JavaScript {field} state has no Pygame import adapter yet; profile/progression imported only."
                )
        if "shadeTraces" in world:
            traces = world["shadeTraces"]
            if not isinstance(traces, list) or len(traces) != 2 or any(trace is not None for trace in traces):
                return None, (
                    "JavaScript Norn shade traces have live state with no Pygame import adapter; "
                    "profile/progression imported only."
                )
        collectibles = world.get("collectibles")
        if not isinstance(collectibles, list) or len(collectibles) > 100:
            raise ValueError("JavaScript live save has invalid collectible state.")
        source_collected = set()
        source_ids = set()
        for item in collectibles:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or type(item.get("collected")) is not bool:
                raise ValueError("JavaScript live save has a malformed collectible entry.")
            if item["id"] in source_ids:
                raise ValueError("JavaScript live save contains duplicate collectible IDs.")
            source_ids.add(item["id"])
            if item["collected"]:
                source_collected.add(item["id"])
        target_ids = {item.id for item in game.world.collectibles}
        if source_ids - target_ids:
            return None, (
                "JavaScript save contains collectible IDs not authored for this Pygame stage; "
                "profile/progression imported only."
            )
        game.collected_ids = source_collected

        # Puzzle state was accepted above only when pristine. Never copy a
        # same-named device value without a per-level semantic adapter.

        snapshot = snapshot_game(game)
        snapshot["elapsed_seconds"] = elapsed
        snapshot["badges"] = sorted(game.badges)
        snapshot["collected_ids"] = sorted(game.collected_ids)
        snapshot["checkpoint"] = list(game.checkpoint) if game.checkpoint else None
        # Camera is derived from player position in Pygame; clamp it to the
        # active viewport and let restore_game rebuild its follow target.
        snapshot["player"]["x"] = player.x
        valid, reason = validate_resume(snapshot)
        if not valid:
            raise ValueError("Converted JavaScript live state is not a valid Pygame resume: " + reason)
        note = (
            f"Solo stage {level} imported at its current player position with counters and "
            "validated collectible IDs. The source puzzle must be pristine; active encounters, "
            "co-op, unknown player-count metadata, environmental timers and progressed puzzle state are rejected."
        )
        return snapshot, note
    except Exception:
        raise
