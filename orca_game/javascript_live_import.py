"""Convert compatible JavaScript SaveManager live snapshots to Pygame resume DTOs.

The source and target runtimes have different entity implementations. This
bridge maps state by authored IDs, validates each target resume DTO, and falls
back to profile/progression-only import whenever a live state is ambiguous or
has no one-to-one Pygame adapter. It never writes resume data itself.


Requirements: OG-PERSIST-005.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from copy import deepcopy
from dataclasses import fields
from typing import Any

from .bonus_runtime import BonusProjectile, EchoEncounter
from .bosses import BOSS_DEFINITIONS, Boss, BossProjectile
from .enemies import ENEMY_PALETTES, Walker
from .game import Game
from .models import Projectile
from .level_nineteen import NornsShadeSystem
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



def _rgb_colour(value: Any, label: str) -> tuple[int, int, int]:
    if not isinstance(value, str) or len(value) != 7 or value[0] != "#":
        raise ValueError(f"JavaScript live save has an invalid {label} colour.")
    try:
        return tuple(bytes.fromhex(value[1:]))  # type: ignore[return-value]
    except ValueError as error:
        raise ValueError(f"JavaScript live save has an invalid {label} colour.") from error


def _lists(value: Any) -> Any:
    if isinstance(value, tuple):
        return [_lists(item) for item in value]
    if isinstance(value, list):
        return [_lists(item) for item in value]
    return value


def _derived_rng_state(source: Any) -> tuple[Any, ...]:
    """The JS save format does not persist Math.random state; derive a stable Pygame stream."""
    try:
        encoded = json.dumps(source, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, RecursionError) as error:
        raise ValueError("JavaScript encounter state cannot be fingerprinted safely.") from error
    seed = int.from_bytes(hashlib.sha256(encoded).digest()[:8], "big")
    return random.Random(seed).getstate()


def _restore_actor(player: Any, source: Any, fallback_character: Any, label: str) -> None:
    if not isinstance(source, dict):
        raise ValueError(f"JavaScript live save has no {label} state.")
    player.x = _finite_number(source.get("x"), f"{label} x")
    player.y = _finite_number(source.get("y"), f"{label} y")
    player.vx = _finite_number(source.get("vx", 0), f"{label} horizontal velocity")
    player.vy = _finite_number(source.get("vy", 0), f"{label} vertical velocity")
    grounded = source.get("grounded", False)
    if type(grounded) is not bool:
        raise ValueError(f"JavaScript live save has an invalid {label} grounded flag.")
    player.grounded = grounded
    facing = source.get("facing", "right")
    if facing not in ("left", "right"):
        raise ValueError(f"JavaScript live save has an invalid {label} facing.")
    player.facing = -1 if facing == "left" else 1

    character = source.get("characterType", fallback_character)
    if character not in {"orca", "raccoon", "octopus", "fox"}:
        raise ValueError(f"JavaScript live save has an unsupported {label} character.")
    player.character_type = character

    numeric = {
        "sizeScale": "size_scale",
        "jumpScale": "jump_scale",
        "currentFlowX": "current_flow_x",
        "currentFlowY": "current_flow_y",
        "currentSurfMultiplier": "current_surf_multiplier",
        "animationTime": "animation_time",
    }
    for source_key, target_key in numeric.items():
        if source_key in source:
            setattr(player, target_key, _finite_number(source[source_key], f"{label} {source_key}"))
    boolean = {
        "isSurfingCurrent": "is_surfing_current",
        "doubleShot": "double_shot",
        "kelpAnchorLaunchImpulse": "kelp_anchor_launch_impulse",
    }
    for source_key, target_key in boolean.items():
        if source_key in source:
            value = source[source_key]
            if type(value) is not bool:
                raise ValueError(f"JavaScript live save has an invalid {label} {source_key}.")
            setattr(player, target_key, value)
    if "kelpAnchorId" in source:
        anchor = source["kelpAnchorId"]
        if anchor is not None and not isinstance(anchor, str):
            raise ValueError(f"JavaScript live save has an invalid {label} kelp anchor.")
        player.kelp_anchor_id = anchor
    if "invulnerabilityMs" in source:
        player.invulnerability_seconds = _finite_number(
            source["invulnerabilityMs"], f"{label} invulnerability", minimum=0
        ) / 1000.0
    else:
        player.invulnerability_seconds = 0.0
    if "protectionHits" in source:
        value = source["protectionHits"]
        if type(value) is not int or value < 0:
            raise ValueError(f"JavaScript live save has invalid {label} protection state.")
        player.protection_hits = value
    if "activePowerUp" in source:
        value = source["activePowerUp"]
        if value is not None and value not in POWER_UPS:
            raise ValueError(f"JavaScript live save has an unsupported {label} power-up.")
        player.active_power_up = value
    animation = source.get("animationState", "idle")
    if not isinstance(animation, str):
        raise ValueError(f"JavaScript live save has an invalid {label} animation state.")
    player.animation_state = animation


def _position_mappings(game: Game) -> list[dict[str, Any]]:
    """Find Pygame's authored, ID-keyed movable-object position maps."""
    candidates: list[dict[str, Any]] = []
    puzzle = game.puzzle
    raw_candidates = [
        getattr(puzzle, "object_positions", None),
        getattr(puzzle, "shell_positions", None),
        getattr(puzzle, "floe_motion", None),
        getattr(puzzle, "movable_objects", None),
        getattr(game, "movable_objects", None),
    ]
    nested = getattr(puzzle, "objects", None)
    if isinstance(getattr(nested, "positions", None), dict):
        raw_candidates.append(nested.positions)
    for candidate in raw_candidates:
        if isinstance(getattr(candidate, "positions", None), dict):
            candidate = candidate.positions
        if isinstance(candidate, dict) and all(id(candidate) != id(item) for item in candidates):
            candidates.append(candidate)
    return candidates


def _map_keyed_numeric(
    source: Any,
    target: Any,
    label: str,
    *,
    scale: float = 1.0,
    minimum: float | None = None,
    maximum: float | None = None,
) -> str | None:
    if not isinstance(source, dict):
        return f"JavaScript puzzle field '{label}' is malformed; profile/progression imported only."
    if not source:
        return None
    if not isinstance(target, dict) or set(source) - set(target):
        return f"JavaScript puzzle field '{label}' has unknown authored IDs; profile/progression imported only."
    converted: dict[str, float] = {}
    for key, raw in source.items():
        value = _finite_number(raw, f"puzzle {label}.{key}") * scale
        if (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
            return f"JavaScript puzzle field '{label}' contains an out-of-range value; profile/progression imported only."
        converted[key] = value
    target.update(converted)
    return None


def _map_school_runtime(game: Game, schools: Any) -> str | None:
    """Map the authored Level 2 school anchor where the runtimes overlap."""
    if not isinstance(schools, list) or len(schools) > 32:
        raise ValueError("JavaScript school snapshots are malformed.")
    anchor_runtime = getattr(game.puzzle, "school_actor", None)
    if anchor_runtime is not None:
        if len(schools) != 1:
            return "JavaScript school snapshot does not match the authored Pygame school actor; profile/progression imported only."
        source = schools[0]
        required = {"id", "x", "y", "lureSatisfied"}
        if not isinstance(source, dict) or not required.issubset(source):
            return "JavaScript school snapshot is incomplete; profile/progression imported only."
        if source["id"] != anchor_runtime.school_id:
            return "JavaScript school identity has no matching Pygame adapter; profile/progression imported only."
        if type(source["lureSatisfied"]) is not bool:
            raise ValueError("JavaScript authored-school lure flag is malformed.")
        if source["lureSatisfied"]:
            return "JavaScript authored school has a latched lure state without a matching Pygame rule; profile/progression imported only."
        if (source.get("members") is not None
                or source.get("scatterState") not in (None, "schooling")
                or source.get("scatterDestinations") not in (None, [])):
            return "JavaScript authored school member/scatter state has no matching Pygame adapter; profile/progression imported only."
        x = _finite_number(source["x"], "authored school x")
        y = _finite_number(source["y"], "authored school y")
        probe = deepcopy(anchor_runtime)
        try:
            probe.restore_source_anchor(x, y)
        except (TypeError, ValueError, KeyError):
            return "JavaScript authored school position is outside Pygame bounds; profile/progression imported only."
        anchor_runtime.restore_resume_state(probe.resume_state())
        return None

    runtime = getattr(game.puzzle, "school_runtime", None)
    if runtime is None:
        if not schools:
            return None
        if game.world.number == 11 and len(schools) == 1:
            source = schools[0]
            if (not isinstance(source, dict)
                    or not {"id", "x", "y", "lureSatisfied"}.issubset(source)
                    or source["id"] != "spore-glowfish"):
                return "JavaScript Level 11 school identity has no matching Pygame adapter; profile/progression imported only."
            if (source.get("members") is not None
                    or source.get("scatterState") not in (None, "schooling")
                    or source.get("scatterDestinations") not in (None, [])):
                return "JavaScript Level 11 school member/scatter state has no matching Pygame adapter; profile/progression imported only."
            if type(source["lureSatisfied"]) is not bool:
                raise ValueError("JavaScript Level 11 school lure state is malformed.")
            x = _finite_number(source["x"], "Level 11 school x")
            y = _finite_number(source["y"], "Level 11 school y")
            min_x, max_x, min_y, max_y = game.puzzle.school_bounds
            if not (min_x <= x <= max_x and min_y <= y <= max_y):
                return "JavaScript Level 11 school position is outside Pygame bounds; profile/progression imported only."
            if source["lureSatisfied"] and game.puzzle.states.get("glowfish-lure") is not True:
                return "JavaScript Level 11 school lure flag conflicts with its device state; profile/progression imported only."
            game.puzzle.school_x, game.puzzle.school_y = x, y
            game.puzzle.school_lure_satisfied = source["lureSatisfied"]
            return None
        return "JavaScript school state has no matching Pygame adapter; profile/progression imported only."
    if len(schools) != 1:
        return "JavaScript school roster does not match the Pygame Level 2 school; profile/progression imported only."
    source = schools[0]
    required = {"id", "x", "y", "lureSatisfied"}
    if not isinstance(source, dict) or not required.issubset(source):
        return "JavaScript school snapshot is incomplete; profile/progression imported only."
    # The source campaign calls this 'glowfish-school'; the Pygame Level 2
    # runtime has a separate internal ID for the same authored school.
    if source["id"] != "glowfish-school" or runtime.school_id != "level-two-glowfish":
        return "JavaScript school identity has no matching Pygame adapter; profile/progression imported only."
    if type(source["lureSatisfied"]) is not bool:
        raise ValueError("JavaScript school lure state is malformed.")
    # Pygame does not currently model the source runtime's latched lure arrival.
    if source["lureSatisfied"]:
        return "JavaScript school lure-arrival state has no Pygame adapter; profile/progression imported only."
    if source.get("members") is not None or source.get("scatterState") not in (None, "schooling"):
        return "JavaScript school member/scatter state has no matching Pygame source roster; profile/progression imported only."
    if source.get("scatterDestinations") not in (None, []):
        return "JavaScript school scatter destinations have no matching Pygame adapter; profile/progression imported only."
    x = _finite_number(source["x"], "school x")
    y = _finite_number(source["y"], "school y")
    # JavaScript's authored campaign school has no persisted member roster.
    # Preserve the Pygame roster's relative formation while translating its
    # anchor to the source position; do not fabricate scatter destinations.
    dx, dy = x - runtime.anchor["x"], y - runtime.anchor["y"]
    school_state = runtime.snapshot()
    school_state["anchor"] = {"x": x, "y": y}
    for member in school_state["members"]:
        member["x"] += dx
        member["y"] += dy
    try:
        probe = deepcopy(runtime)
        probe.restore(school_state)
    except (TypeError, ValueError, KeyError):
        return "JavaScript school position is outside the Pygame school bounds; profile/progression imported only."
    game._imported_school_state = probe.snapshot()
    return None



_COMPANION_RUNTIME_BY_LEVEL = {
    10: ("kelp-sprite", "heart-root-gate"),
    11: ("spore-sprite", "central-bloom"),
    12: ("cathedral-sprite", "root-current-switch"),
}


def _map_companion_runtime(game: Game, companions: Any) -> str | None:
    """Map the JS companion checkpoint into the matching authored Pygame actor."""
    if not isinstance(companions, dict) or len(companions) > 4:
        raise ValueError("JavaScript companion snapshots are malformed.")
    expected = _COMPANION_RUNTIME_BY_LEVEL.get(game.world.number)
    if not companions:
        if expected is not None:
            return "JavaScript companion checkpoint is missing for the active campaign actor; profile/progression imported only."
        return None
    if expected is None:
        return "JavaScript companion actors have no matching Pygame campaign runtime; profile/progression imported only."
    companion_id, task_device = expected
    if set(companions) != {companion_id}:
        return "JavaScript companion IDs do not match the active Pygame campaign actor; profile/progression imported only."
    puzzle = game.puzzle
    required_attrs = (
        "companion_x", "companion_y", "companion_mode",
        "companion_wait_position", "companion_owner",
    )
    if any(not hasattr(puzzle, name) for name in required_attrs):
        return "The active Pygame level has no compatible companion runtime; profile/progression imported only."
    saved = companions[companion_id]
    required = {"x", "y", "mode", "taskIndex", "ownerIndex", "waitX", "waitY"}
    if not isinstance(saved, dict) or set(saved) != required:
        return "JavaScript companion checkpoint is incomplete or contains unsupported state; profile/progression imported only."
    if saved["mode"] not in ("follow", "wait", "assist"):
        return "JavaScript companion mode is unsupported by Pygame; profile/progression imported only."
    if type(saved["taskIndex"]) is not int or saved["taskIndex"] not in (0, 1):
        raise ValueError("JavaScript companion task index is invalid.")
    if type(saved["ownerIndex"]) is not int or saved["ownerIndex"] not in (0, 1):
        raise ValueError("JavaScript companion owner index is invalid.")
    if saved["ownerIndex"] == 1 and game.partner is None:
        return "JavaScript companion is assigned to Player 2 but the active run is solo; profile/progression imported only."
    min_x, max_x, min_y, max_y = puzzle.companion_bounds
    x = _finite_number(saved["x"], "companion x")
    y = _finite_number(saved["y"], "companion y")
    wait_x = _finite_number(saved["waitX"], "companion wait x")
    wait_y = _finite_number(saved["waitY"], "companion wait y")
    if not (min_x <= x <= max_x and min_y <= y <= max_y
            and min_x <= wait_x <= max_x and min_y <= wait_y <= max_y):
        return "JavaScript companion position is outside the Pygame authored bounds; profile/progression imported only."
    if saved["taskIndex"] == 1 and puzzle.states.get(task_device) is not True:
        return "JavaScript companion task progress conflicts with the mapped device state; profile/progression imported only."
    puzzle.companion_x, puzzle.companion_y = x, y
    puzzle.companion_mode = saved["mode"]
    puzzle.companion_wait_position = (wait_x, wait_y)
    puzzle.companion_owner = game.partner if saved["ownerIndex"] == 1 else game.player
    puzzle.companion_task_index = saved["taskIndex"]
    if hasattr(puzzle, "companion_task_complete"):
        puzzle.companion_task_complete = saved["taskIndex"] == 1
    return None


def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
    expected_puzzle_id = (
        FINAL_PUZZLE_ID if game.bonus_stage == 8
        else ECHO_PUZZLE_IDS[game.bonus_stage] if game.bonus_stage is not None
        else CAMPAIGN_PUZZLE_IDS[game.world.number]
    )
    if not isinstance(puzzle, dict):
        return "JavaScript stage puzzle snapshot is missing; profile/progression imported only."
    required = {
        "id", "states", "objects", "iceFloeAngles", "waterLevels", "kelpGrowth",
        "shootableTimers", "phases", "plateHoldTimes", "schools", "companions",
        "sequenceProgress", "completed",
    }
    if not required.issubset(puzzle):
        return "JavaScript puzzle snapshot is incomplete; profile/progression imported only."
    if (puzzle.get("id") != expected_puzzle_id
            or not isinstance(puzzle.get("states"), dict) or len(puzzle["states"]) > 200
            or type(puzzle.get("sequenceProgress")) is not int
            or not 0 <= puzzle["sequenceProgress"] <= 200
            or type(puzzle.get("completed")) is not bool):
        return (
            f"JavaScript puzzle identity or state does not match stage {game.world.number}; "
            "profile/progression imported only."
        )

    target_states = getattr(game.puzzle, "states", None)
    if not isinstance(target_states, dict):
        return "The target Pygame puzzle has no ID-keyed state adapter; profile/progression imported only."
    unknown = set(puzzle["states"]) - set(target_states)
    if unknown:
        return (
            "JavaScript puzzle has device IDs without a Pygame adapter: "
            + ", ".join(sorted(unknown)[:6])
            + "; profile/progression imported only."
        )
    for device_id, value in puzzle["states"].items():
        if type(value) not in (bool, int, float) or (
            type(value) in (int, float) and not math.isfinite(value)
        ):
            raise ValueError(f"JavaScript puzzle has an invalid state for device {device_id!r}.")
        if type(value) is not type(target_states[device_id]):
            return (
                f"JavaScript device '{device_id}' has a state type the Pygame adapter does not support; "
                "profile/progression imported only."
            )
    target_states.update(puzzle["states"])

    # Sequence progress is transferable only when the corresponding Pygame
    # puzzle exposes its own sequence cursor. Device states remain authoritative.
    sequence_progress = puzzle["sequenceProgress"]
    if sequence_progress:
        target_attr = next(
            (name for name in ("sequence_index", "sequence_progress")
             if type(getattr(game.puzzle, name, None)) is int),
            None,
        )
        if target_attr is None:
            return "JavaScript puzzle sequence progress has no Pygame sequence adapter; profile/progression imported only."
        sequence_values = (
            getattr(game.puzzle, "sequence", None)
            or getattr(game.puzzle, "sequence_steps", None)
        )
        if isinstance(sequence_values, (list, tuple)) and sequence_progress > len(sequence_values):
            return "JavaScript puzzle sequence progress exceeds the Pygame authored sequence; profile/progression imported only."
        if game.world.number == 2 and sequence_progress > 3:
            return "JavaScript puzzle sequence progress exceeds the Level 2 sequence; profile/progression imported only."
        if game.world.number == 10 and sequence_progress > 2:
            return "JavaScript puzzle sequence progress exceeds the Level 10 sequence; profile/progression imported only."
        setattr(game.puzzle, target_attr, sequence_progress)

    # Move objects by stable authored IDs. Every source ID must resolve to
    # exactly one Pygame position map; never match by list position.
    object_states = puzzle["objects"]
    if not isinstance(object_states, dict):
        raise ValueError("JavaScript puzzle object positions are malformed.")
    position_maps = _position_mappings(game)
    for object_id, position in object_states.items():
        if not isinstance(position, dict) or set(position) != {"x", "y"}:
            raise ValueError(f"JavaScript movable object {object_id!r} has malformed coordinates.")
        x = _finite_number(position["x"], f"object {object_id} x")
        y = _finite_number(position["y"], f"object {object_id} y")
        matches = [
            mapping for mapping in position_maps
            if object_id in mapping and isinstance(mapping[object_id], dict)
            and "x" in mapping[object_id] and "y" in mapping[object_id]
        ]
        if len(matches) != 1:
            return (
                f"JavaScript puzzle objects entry '{object_id}' does not resolve to exactly one Pygame object; "
                "profile/progression imported only."
            )
        if not (0 <= x <= game.world.width and 0 <= y <= game.world.height):
            return f"JavaScript movable object '{object_id}' is outside the Pygame level; profile/progression imported only."
        matches[0][object_id]["x"] = x
        matches[0][object_id]["y"] = y

    floe_angles = puzzle["iceFloeAngles"]
    floe_motion = getattr(game.puzzle, "floe_motion", None)
    if not isinstance(floe_angles, dict):
        raise ValueError("JavaScript ice-floe angles are malformed.")
    if floe_angles:
        if not isinstance(floe_motion, dict) or set(floe_angles) - set(floe_motion):
            return "JavaScript ice-floe angles have unknown Pygame floe IDs; profile/progression imported only."
        for floe_id, raw in floe_angles.items():
            angle = _finite_number(raw, f"ice floe {floe_id} angle", minimum=0)
            if angle >= math.tau:
                raise ValueError(f"JavaScript ice floe {floe_id!r} angle is outside the valid range.")
            floe_motion[floe_id]["angle"] = angle

    error = _map_keyed_numeric(
        puzzle["waterLevels"], getattr(game.puzzle, "water_surface_levels", None),
        "waterLevels", minimum=0, maximum=game.world.height,
    )
    if error:
        return error
    error = _map_keyed_numeric(
        puzzle["kelpGrowth"], getattr(game.puzzle, "fields", None),
        "kelpGrowth", minimum=0, maximum=1,
    )
    if error:
        return error
    error = _map_keyed_numeric(
        puzzle["plateHoldTimes"], getattr(game.puzzle, "diver_plate_dwell_elapsed", None),
        "plateHoldTimes", scale=0.001, minimum=0,
    )
    if error:
        return error

    timers = puzzle["shootableTimers"]
    if not isinstance(timers, dict):
        raise ValueError("JavaScript shootable timers are malformed.")
    if timers:
        if len(timers) != 1 or not hasattr(game.puzzle, "shootable_remaining"):
            return "JavaScript temporary-device timers have no matching Pygame adapter; profile/progression imported only."
        device_id, raw_timer = next(iter(timers.items()))
        if device_id not in target_states or target_states[device_id] is not True:
            return f"JavaScript temporary device '{device_id}' is not active in Pygame; profile/progression imported only."
        timer_ms = _finite_number(raw_timer, f"shootable timer {device_id}", minimum=0)
        if timer_ms <= 0 or timer_ms > 60000:
            raise ValueError(f"JavaScript shootable timer {device_id!r} is outside the valid range.")
        game.puzzle.shootable_remaining = timer_ms / 1000.0

    phases = puzzle["phases"]
    if not isinstance(phases, dict):
        raise ValueError("JavaScript puzzle phases are malformed.")
    if phases:
        if game.world.number == 17:
            if set(phases) != {"smoker-pulse"}:
                return "JavaScript Level 17 phase IDs do not match the Pygame smoker cycle; profile/progression imported only."
            phase_ms = _finite_number(phases["smoker-pulse"], "smoker pulse phase", minimum=0)
            period_ms = game.puzzle.phase_period_seconds * 1000.0
            if phase_ms >= period_ms:
                raise ValueError("JavaScript smoker pulse phase is outside its authored period.")
            game.puzzle.elapsed_phase_seconds = phase_ms / 1000.0
            game.puzzle.phase_active = (
                game.puzzle.elapsed_phase_seconds < game.puzzle.phase_active_seconds
            )
        elif game.is_bonus and game.bonus_stage in (3, 6):
            expected_phase = {3: "void-tide", 6: "deep-pressure-pulse"}[game.bonus_stage]
            definitions = getattr(game.puzzle, "definition", {}).get("phases", ())
            if len(definitions) != 1 or definitions[0].get("id") != expected_phase or set(phases) != {expected_phase}:
                return (
                    f"JavaScript Echo {game.bonus_stage} phase IDs do not match the authored Pygame cycle; "
                    "profile/progression imported only."
                )
            phase = definitions[0]
            phase_ms = _finite_number(phases[expected_phase], f"Echo {game.bonus_stage} phase", minimum=0)
            period_ms = _finite_number(phase.get("periodMs"), "Echo phase period", minimum=1)
            active_ms = _finite_number(phase.get("activeMs"), "Echo phase active window", minimum=0)
            offset_ms = _finite_number(phase.get("offsetMs", 0), "Echo phase offset")
            if active_ms > period_ms or phase_ms >= period_ms:
                raise ValueError(f"JavaScript Echo {game.bonus_stage} phase is outside its authored period.")
            # EchoPuzzle advances a local elapsed clock and derives the phase
            # from (elapsed + offset) modulo period. The JS snapshot stores the
            # already-offset phase cursor, so invert the authored offset here.
            game.puzzle.elapsed = ((phase_ms - offset_ms) % period_ms) / 1000.0
            game.puzzle.phase_active = phase_ms < active_ms
        else:
            target_phases = getattr(game.puzzle, "phase_times", None)
            error = _map_keyed_numeric(phases, target_phases, "phases", minimum=0)
            if error:
                return error

    school_error = _map_school_runtime(game, puzzle["schools"])
    if school_error:
        return school_error
    companion_error = _map_companion_runtime(game, puzzle["companions"])
    if companion_error:
        return companion_error
    predator_prey_state = puzzle.get("predatorPrey")
    hunts = puzzle.get("processedHuntEventIds", [])
    if not isinstance(hunts, list) or len(hunts) > 512 or any(
        not isinstance(item, str) or not item.strip() or len(item) > 128 for item in hunts
    ) or len(set(hunts)) != len(hunts):
        raise ValueError("JavaScript hunt-event history is malformed.")
    predator_runtime = getattr(game.puzzle, "predator_prey_runtime", None)
    if predator_prey_state not in (None, {}):
        if predator_runtime is None:
            return "JavaScript predator-prey state has no matching authored Pygame runtime; profile/progression imported only."
        if not isinstance(predator_prey_state, dict) or set(predator_prey_state) != {
            "roster", "assignments", "huntStates", "tickId"
        }:
            raise ValueError("JavaScript predator-prey checkpoint is malformed.")
        checkpoint = {
            "schema_version": 1,
            "roster": predator_prey_state["roster"],
            "assignments": predator_prey_state["assignments"],
            "hunt_states": predator_prey_state["huntStates"],
            "processed_event_ids": hunts,
            "tick_id": predator_prey_state["tickId"],
        }
        try:
            probe = deepcopy(predator_runtime)
            probe.restore_state(checkpoint)
        except (TypeError, ValueError, KeyError) as error:
            return (
                "JavaScript predator-prey checkpoint does not match the authored Pygame ecosystem: "
                f"{error}; profile/progression imported only."
            )
        game.puzzle._imported_predator_prey_state = probe.snapshot_state()
    elif hunts:
        return "JavaScript hunt-event history has no matching Pygame predator-prey runtime; profile/progression imported only."

    target_completed = getattr(game.puzzle, "completed", None)
    if type(target_completed) is bool and target_completed != puzzle["completed"]:
        return (
            "JavaScript puzzle completion does not agree with the mapped Pygame device states; "
            "profile/progression imported only."
        )
    if type(target_completed) is not bool and puzzle["completed"]:
        return "The Pygame puzzle does not expose a compatible completion state; profile/progression imported only."
    return None


def _map_js_enemy(game: Game, source: Any) -> Walker:
    if not isinstance(source, dict):
        raise ValueError("JavaScript live save contains a malformed enemy.")
    required = {
        "id", "type", "x", "y", "vx", "vy", "dead", "hitFlash", "touchCooldown",
        "t", "difficultyKey", "palette", "w", "h", "hp", "speed", "dir",
        "patrolMin", "patrolMax",
    }
    if not required.issubset(source):
        raise ValueError("JavaScript live save has an incomplete enemy state.")
    if type(source["id"]) is not int or source["id"] < 1:
        raise ValueError("JavaScript live save has an invalid enemy ID.")
    if source["type"] not in ENEMY_PALETTES:
        raise ValueError("JavaScript live save has an unsupported enemy type.")
    if source["difficultyKey"] != game.difficulty:
        raise ValueError("JavaScript enemy difficulty does not match the active stage.")
    type_requirements = {
        "flyer": {"hoverAmp", "hoverFreq"},
        "shooter": {"fireCooldown", "fireTimer", "range"},
        "razorfin": {"hoverAmp", "hoverFreq", "dashTimer"},
        "electricRay": {"hoverAmp", "hoverFreq", "fireCooldown", "fireTimer", "range"},
        "undertowEel": {"hoverAmp", "hoverFreq", "lungeCooldown", "lungeTimer", "lungeVx", "lungeVy", "lungeRange", "lungeState"},
        "bubbleMine": {"hoverAmp", "hoverFreq", "burstCooldown", "burstRange"},
        "frostWisp": {"hoverAmp", "hoverFreq", "blinkCooldown", "blinkRange", "blinkState"},
        "angelfish": {"hoverAmp", "hoverFreq"},
        "clownfish": {"hoverAmp", "hoverFreq", "zigzagTimer"},
        "piranha": {"hoverAmp", "hoverFreq", "biteCooldown", "biteTimer", "biteVx", "biteVy", "biteState"},
        "swordfish": {"hoverAmp", "hoverFreq", "chargeCooldown", "chargeTimer", "chargeVx", "chargeVy", "chargeRange", "chargeState"},
        "lionfish": {"hoverAmp", "hoverFreq", "spineCooldown", "spineTimer", "spineRange"},
        "lanternfish": {"hoverAmp", "hoverFreq", "lureCooldown", "lureTimer", "lureRange"},
        "barracuda": {"hoverAmp", "hoverFreq", "chaseCooldown", "chaseTimer", "chaseVx", "chaseVy", "chaseRange", "chaseState"},
    }
    missing_type_state = type_requirements.get(source["type"], set()) - set(source)
    if missing_type_state:
        raise ValueError(
            f"JavaScript {source['type']} snapshot is missing required AI state: "
            + ", ".join(sorted(missing_type_state))
        )
    state_vocabularies = {
        "lungeState": {"cruise", "windup", "lunge"},
        "blinkState": {"drift", "vanish"},
        "biteState": {"patrol", "bite"},
        "chargeState": {"cruise", "windup", "charge"},
        "chaseState": {"patrol", "windup", "dash"},
    }
    for key, values in state_vocabularies.items():
        if key in source and source[key] not in values:
            raise ValueError(f"JavaScript enemy {source['type']} has an invalid {key}.")
    aliases = {
        "dir": "direction", "w": "width", "h": "height",
        "patrolMin": "patrol_min", "patrolMax": "patrol_max",
        "difficultyKey": "difficulty_key", "t": "elapsed",
        "hitFlash": "hit_flash", "touchCooldown": "touch_cooldown",
    }
    known = {item.name for item in fields(Walker)}
    unknown_fields = {
        source_key for source_key in source
        if aliases.get(source_key, source_key) not in known
    }
    if unknown_fields:
        raise ValueError(
            "JavaScript live save has enemy fields without a Pygame adapter: "
            + ", ".join(sorted(unknown_fields))
        )
    kwargs: dict[str, Any] = {
        "id": source["id"], "type": source["type"],
        "x": _finite_number(source["x"], "enemy x"),
        "y": _finite_number(source["y"], "enemy y"),
        "level": game.walkers.level.number, "difficulty_key": game.difficulty,
        "palette": _rgb_colour(source["palette"], "enemy"),
    }
    for source_key, value in source.items():
        target_key = aliases.get(source_key, source_key)
        if target_key not in known or target_key in {"id", "type", "x", "y", "level", "palette"}:
            continue
        if target_key in {"dead", "dashing"}:
            if type(value) is not bool:
                raise ValueError(f"JavaScript enemy field {source_key!r} is invalid.")
        elif target_key in {"biteState", "chargeState", "lungeState", "blinkState", "chaseState", "difficulty_key"}:
            if not isinstance(value, str):
                raise ValueError(f"JavaScript enemy field {source_key!r} is invalid.")
        elif target_key == "shardTimer":
            if value is not None:
                _finite_number(value, f"enemy {source_key}")
        elif target_key in {"id", "hp", "direction", "level"}:
            if type(value) is not int:
                raise ValueError(f"JavaScript enemy field {source_key!r} is invalid.")
        else:
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError(f"JavaScript enemy field {source_key!r} is invalid.")
        kwargs[target_key] = value
    return Walker(**kwargs)


def _map_js_projectile(source: Any, label: str) -> tuple[dict[str, Any], str, int | str | None]:
    if not isinstance(source, dict):
        raise ValueError(f"JavaScript live save contains a malformed {label} projectile.")
    required = {"id", "x", "y", "vx", "vy", "owner", "damage", "radius", "gravity", "color", "ttl"}
    if not required.issubset(source):
        raise ValueError(f"JavaScript live save has an incomplete {label} projectile.")
    if source["owner"] not in {"player", "enemy"}:
        raise ValueError("JavaScript live save has an unsupported projectile owner.")
    owner_id = source.get("ownerId")
    if "ownerId" in source and (
        source["owner"] != "enemy"
        or not (
            (type(owner_id) is int and owner_id >= 0)
            or (isinstance(owner_id, str) and 0 < len(owner_id) <= 128)
        )
    ):
        raise ValueError("JavaScript live save has an invalid projectile owner identity.")
    if type(source["id"]) is not int or source["id"] < 0:
        raise ValueError("JavaScript live save has an invalid projectile ID.")
    if set(source) - (required | {"ownerId"}):
        raise ValueError("JavaScript live save has unknown encounter projectile fields.")
    values = {
        key: _finite_number(source[key], f"{label} projectile {key}")
        for key in ("x", "y", "vx", "vy", "radius", "gravity", "ttl")
    }
    if values["radius"] <= 0 or values["ttl"] < 0:
        raise ValueError(f"JavaScript live save has invalid {label} projectile bounds.")
    damage = source["damage"]
    if type(damage) is not int or not 0 <= damage <= 99:
        raise ValueError(f"JavaScript live save has invalid {label} projectile damage.")
    colour = _rgb_colour(source["color"], f"{label} projectile")
    return {
        **values, "damage": damage, "colour": colour, "alive": True,
    }, source["owner"], owner_id


def _boss_arena_matches(game: Game, source: Any) -> tuple[float, float, float, float] | None:
    if not isinstance(source, dict) or set(("x", "y", "w", "h")) - set(source):
        return None
    arena = tuple(
        _finite_number(source[key], f"boss arena {key}")
        for key in ("x", "y", "w", "h")
    )
    if game.boss_arena is None or any(
        abs(arena[index] - float(game.boss_arena[index])) > 0.01
        for index in range(4)
    ):
        return None
    return arena  # type: ignore[return-value]


def _restore_regular_boss(game: Game, source: Any, projectiles: list[dict[str, Any]], rng_state: Any) -> str | None:
    if not isinstance(source, dict):
        return "JavaScript boss state is malformed; profile/progression imported only."
    required = {
        "id", "world", "arena", "x", "y", "vx", "vy", "dir", "w", "h",
        "health", "maxHealth", "attackTimer", "dashState", "teleportCooldown",
        "minionsSpawned", "phase", "defeated", "defeatTimer", "hitFlash",
        "difficultyKey",
    }
    if not required.issubset(source):
        return "JavaScript boss snapshot is incomplete; profile/progression imported only."
    boss_id = source["id"]
    if (not isinstance(boss_id, str) or boss_id not in BOSS_DEFINITIONS
            or boss_id != game.world.boss_id or source["world"] != BOSS_DEFINITIONS[boss_id].world
            or source["difficultyKey"] != game.difficulty):
        return "JavaScript guardian identity does not match the active Pygame campaign level; profile/progression imported only."
    arena = _boss_arena_matches(game, source["arena"])
    if arena is None:
        return "JavaScript guardian arena does not match the Pygame campaign arena; profile/progression imported only."
    if source.get("bonus") is not None:
        return "JavaScript campaign guardian contains bonus-rule state without a Pygame campaign adapter; profile/progression imported only."
    teleport_cooldown = _finite_number(source["teleportCooldown"], "boss teleport cooldown", minimum=0)
    if teleport_cooldown > 0:
        return "JavaScript guardian has a teleport cooldown not represented by the Pygame boss adapter; profile/progression imported only."
    if source["difficultyKey"] not in ("easy", "hard"):
        raise ValueError("JavaScript live save has an invalid boss difficulty.")
    integer_fields = ("world", "health", "maxHealth", "dir", "minionsSpawned", "phase")
    if any(type(source[key]) is not int for key in integer_fields):
        raise ValueError("JavaScript live save has invalid guardian counters.")
    attack_count = source.get("attackCount", 0)
    if type(attack_count) is not int or attack_count < 0:
        raise ValueError("JavaScript live save has invalid guardian counters.")
    defeat_event_sent = source.get("defeatEventSent", False)
    if type(source["defeated"]) is not bool or type(defeat_event_sent) is not bool:
        raise ValueError("JavaScript live save has invalid guardian flags.")
    numeric_fields = ("x", "y", "vx", "vy", "w", "h", "attackTimer", "defeatTimer", "hitFlash")
    numeric = {key: _finite_number(source[key], f"boss {key}") for key in numeric_fields}
    if numeric["vy"] != 0:
        return "JavaScript guardian has vertical motion not represented by the Pygame campaign boss adapter; profile/progression imported only."
    dash = source["dashState"]
    if dash is not None and (
        not isinstance(dash, dict) or not isinstance(dash.get("phase"), str)
        or type(dash.get("timer")) not in (int, float) or not math.isfinite(dash["timer"])
        or set(dash) - {"phase", "timer", "auto"}
    ):
        raise ValueError("JavaScript live save has invalid guardian dash state.")
    if isinstance(dash, dict) and "auto" in dash and type(dash["auto"]) is not bool:
        raise ValueError("JavaScript live save has invalid guardian dash state.")
    expected = BOSS_DEFINITIONS[boss_id]
    if numeric["w"] != expected.width or numeric["h"] != expected.height:
        return "JavaScript guardian dimensions do not match the Pygame guardian; profile/progression imported only."
    boss = Boss(
        definition=expected, arena=arena, difficulty=game.difficulty,
        x=numeric["x"], y=numeric["y"], health=source["health"],
        max_health=source["maxHealth"], attack_timer=numeric["attackTimer"],
    )
    boss.vx = numeric["vx"]
    boss.direction = source["dir"]
    boss.phase = source["phase"]
    boss.attack_count = attack_count
    boss.dash_state = deepcopy(dash)
    boss.hit_flash = numeric["hitFlash"]
    boss.animation_time = 0.0
    boss.defeated = source["defeated"]
    boss.defeat_timer = numeric["defeatTimer"]
    boss.defeat_event_sent = defeat_event_sent
    boss.minions_spawned = source["minionsSpawned"]

    boss_projectiles = [
        BossProjectile(
            item["x"], item["y"], item["vx"], item["vy"], item["damage"],
            item["gravity"], item["colour"], ttl=item["ttl"], radius=item["radius"],
            alive=item["alive"],
        )
        for item in projectiles
    ]
    state = {
        "version": 1,
        "boss": {
            "id": boss.id, "arena": arena, "difficulty": game.difficulty,
            "x": boss.x, "y": boss.y, "health": boss.health,
            "max_health": boss.max_health, "attack_timer": boss.attack_timer,
            "direction": boss.direction, "vx": boss.vx, "phase": boss.phase,
            "attack_count": boss.attack_count, "dash_state": boss.dash_state,
            "hit_flash": boss.hit_flash, "animation_time": boss.animation_time,
            "defeated": boss.defeated, "defeat_timer": boss.defeat_timer,
            "defeat_event_sent": boss.defeat_event_sent,
            "minions_spawned": boss.minions_spawned,
        },
        "projectiles": [
            {
                "x": item.x, "y": item.y, "vx": item.vx, "vy": item.vy,
                "damage": item.damage, "gravity": item.gravity,
                "colour": item.colour, "radius": item.radius, "ttl": item.ttl,
                "alive": item.alive,
            }
            for item in boss_projectiles
        ],
        "last_defeated_id": boss.id if boss.defeated else None,
        "rng_state": rng_state,
    }
    try:
        game.bosses.restore_resume_state(state)
    except (TypeError, ValueError, KeyError) as error:
        return "JavaScript guardian state is not valid for the Pygame boss system: " + str(error)
    game.boss_started = True
    return None


def _restore_echo_boss(game: Game, stage: int, source: Any, projectiles: list[dict[str, Any]], rng_state: Any) -> str | None:
    if not isinstance(source, dict):
        return "JavaScript Echo guardian state is malformed; profile/progression imported only."
    required = {
        "id", "world", "arena", "x", "y", "vx", "vy", "dir", "w", "h",
        "health", "maxHealth", "attackTimer", "dashState", "phase", "defeated",
        "defeatTimer", "hitFlash", "bonus",
    }
    if not required.issubset(source):
        return "JavaScript Echo guardian snapshot is incomplete; profile/progression imported only."
    arena = _boss_arena_matches(game, source["arena"])
    if arena is None:
        return "JavaScript Echo guardian arena does not match the Pygame stage; profile/progression imported only."
    echo = EchoEncounter(stage, game.boss_arena, game.difficulty)
    if source["id"] != echo.boss.id or source["world"] != echo.boss.world:
        return "JavaScript Echo guardian identity does not match the Pygame stage; profile/progression imported only."
    if (type(source["world"]) is not int or type(source["dir"]) is not int
            or source["dir"] not in (-1, 1) or type(source["phase"]) is not int
            or source["phase"] not in (1, 2) or type(source["defeated"]) is not bool):
        raise ValueError("JavaScript live save has invalid Echo guardian flags.")
    numeric = {
        key: _finite_number(source[key], f"Echo boss {key}")
        for key in ("x", "y", "vx", "vy", "w", "h", "health", "maxHealth",
                    "attackTimer", "defeatTimer", "hitFlash")
    }
    dash = source["dashState"]
    if dash is not None and (
        not isinstance(dash, dict) or set(dash) != {"phase", "timer"}
        or dash.get("phase") not in ("telegraph", "dashing")
        or type(dash.get("timer")) not in (int, float)
        or not math.isfinite(dash["timer"]) or dash["timer"] < 0
    ):
        raise ValueError("JavaScript live save has invalid Echo guardian dash state.")
    if source["bonus"] is not None and not isinstance(source["bonus"], dict):
        raise ValueError("JavaScript live save has invalid Echo guardian rule state.")
    if not isinstance(source["bonus"], dict):
        return "JavaScript Echo guardian is missing its stage-specific rule state; profile/progression imported only."
    bonus_state = deepcopy(source["bonus"])
    boss_state = {
        "id": source["id"], "x": numeric["x"], "y": numeric["y"],
        "w": numeric["w"], "h": numeric["h"], "health": numeric["health"],
        "max_health": numeric["maxHealth"], "world": source["world"],
        "vx": numeric["vx"], "vy": numeric["vy"], "dir": source["dir"],
        "attack_timer": numeric["attackTimer"], "dash_state": deepcopy(dash),
        "phase": source["phase"], "defeated": source["defeated"],
        "defeat_timer": numeric["defeatTimer"], "hit_flash": numeric["hitFlash"],
        "bonus": bonus_state,
    }
    echo_projectiles = [
        BonusProjectile(
            item["x"], item["y"], item["vx"], item["vy"], item["damage"],
            item["gravity"], item["colour"], item["radius"], item["ttl"], item["alive"],
        )
        for item in projectiles
    ]
    state = {
        "stage": stage, "boss": boss_state,
        "projectiles": [
            {
                "x": item.x, "y": item.y, "vx": item.vx, "vy": item.vy,
                "damage": item.damage, "gravity": item.gravity,
                "colour": list(item.colour), "radius": item.radius,
                "ttl": item.ttl, "alive": item.alive,
            }
            for item in echo_projectiles
        ],
        "rng_state": _lists(rng_state),
    }
    if not EchoEncounter.validate_stage_snapshot(stage, game.difficulty, state):
        return "JavaScript Echo guardian state is not compatible with the Pygame encounter adapter; profile/progression imported only."
    echo.restore_resume_state(state)
    game.bonus_encounter = echo
    game.boss_started = True
    return None



_LEGACY_ENCOUNTER_FIELDS: dict[str, tuple[str, ...]] = {
    "enemies": (
        "id", "type", "x", "y", "vx", "vy", "dead", "hitFlash", "touchCooldown",
        "t", "difficultyKey", "palette", "w", "h", "hp", "speed", "dir",
        "patrolMin", "patrolMax", "hoverAmp", "hoverFreq", "fireCooldown", "fireTimer",
        "range", "dashTimer", "dashing", "dashDuration", "lungeCooldown", "lungeTimer",
        "lungeState", "lungeVx", "lungeVy", "lungeRange", "lungeTargetX", "lungeTargetY",
        "burstCooldown", "burstTimer", "burstRange", "blinkCooldown", "blinkTimer",
        "blinkState", "blinkRange", "shardTimer", "zigzagTimer", "biteCooldown", "biteState",
        "biteTimer", "biteVx", "biteVy", "chargeCooldown", "chargeState", "chargeTimer",
        "chargeVx", "chargeVy", "chargeRange", "chargeTargetX", "chargeTargetY",
        "spineCooldown", "spineTimer", "spineRange", "lureCooldown", "lureTimer",
        "lureRange", "chaseCooldown", "chaseState", "chaseTimer", "chaseVx", "chaseVy",
        "chaseRange", "chaseTargetX", "chaseTargetY",
    ),
    "projectiles": (
        "id", "x", "y", "vx", "vy", "owner", "damage", "radius", "gravity", "color", "ttl",
    ),
    "particles": ("x", "y", "vx", "vy", "life", "maxLife", "size", "color"),
    "bosses": (
        "id", "world", "arena", "x", "y", "vx", "vy", "dir", "w", "h", "health",
        "maxHealth", "attackTimer", "dashState", "teleportCooldown", "minionsSpawned",
        "phase", "defeated", "defeatTimer", "hitFlash", "difficultyKey",
        "defeatEventSent", "attackCount",
    ),
}
_LEGACY_BOSS_IDS = {
    f"boss-w{index}": boss_id for index, boss_id in enumerate(
        ("coral-warden", "ruin-colossus", "abyss-emperor", "kelp-guardian", "ice-leviathan"),
        start=1,
    )
}


def _normalize_legacy_encounter(source: Any) -> tuple[dict[str, Any] | None, str | None]:
    """Mirror SaveManager's v1/v2 encounter projection without mutating its input."""
    if not isinstance(source, dict):
        return None, "JavaScript live save has no encounter snapshot; profile/progression imported only."
    schema_version = source.get("schemaVersion")
    if type(schema_version) is int and schema_version == 3:
        return source, None
    if schema_version is not None and (
        type(schema_version) is not int or schema_version not in (1, 2)
    ):
        return None, "JavaScript encounter schema is unsupported; profile/progression imported only."
    normalized = deepcopy(source)
    for field, allowed in _LEGACY_ENCOUNTER_FIELDS.items():
        raw_items = normalized.get(field)
        if not isinstance(raw_items, list):
            return None, f"Legacy JavaScript encounter field '{field}' is malformed; profile/progression imported only."
        if len(raw_items) > {"enemies": 250, "projectiles": 500, "particles": 1000, "bosses": 1}[field]:
            return None, f"Legacy JavaScript encounter field '{field}' exceeds its entity limit; profile/progression imported only."
        projected: list[dict[str, Any]] = []
        for raw in raw_items:
            if not isinstance(raw, dict):
                raise ValueError(f"Legacy JavaScript encounter contains a malformed {field[:-1]} record.")
            item = {key: raw[key] for key in allowed if key in raw}
            if field == "bosses":
                boss_id = item.get("id")
                if boss_id is None and type(item.get("world")) is int:
                    boss_id = f"boss-w{item['world']}"
                if isinstance(boss_id, str):
                    item["id"] = _LEGACY_BOSS_IDS.get(boss_id, boss_id)
                elif boss_id is not None:
                    item["id"] = boss_id
                if "attackCount" not in item:
                    item["attackCount"] = 0
                if "defeatEventSent" not in item:
                    item["defeatEventSent"] = False
            projected.append(item)
        normalized[field] = projected
    active_boss_id = normalized.get("activeBossId")
    if active_boss_id is None and type(normalized.get("activeBossWorld")) is int:
        active_boss_id = f"boss-w{normalized['activeBossWorld']}"
    if isinstance(active_boss_id, str):
        normalized["activeBossId"] = _LEGACY_BOSS_IDS.get(active_boss_id, active_boss_id)
    elif active_boss_id is None:
        normalized["activeBossId"] = None
    else:
        raise ValueError("Legacy JavaScript encounter has an invalid active guardian reference.")
    normalized.pop("activeBossWorld", None)
    normalized["schemaVersion"] = 3
    return normalized, None

def _restore_encounters(game: Game, encounter: Any) -> str | None:
    if not isinstance(encounter, dict):
        raise ValueError("JavaScript live save has invalid encounter state.")
    if (encounter.get("schemaVersion") != 3
            or any(not isinstance(encounter.get(key), list)
                   for key in ("enemies", "projectiles", "particles", "bosses"))
            or len(encounter["enemies"]) > 250 or len(encounter["projectiles"]) > 500
            or len(encounter["particles"]) > 1000 or len(encounter["bosses"]) > 1):
        raise ValueError("JavaScript live save has invalid encounter state.")
    active_boss_id = encounter.get("activeBossId")
    if active_boss_id is not None and not isinstance(active_boss_id, str):
        raise ValueError("JavaScript live save has an invalid active guardian reference.")

    rng_state = _derived_rng_state(encounter)
    mapped_enemies = [_map_js_enemy(game, item) for item in encounter["enemies"]]
    player_projectiles: list[Projectile] = []
    hostile_source: list[dict[str, Any]] = []
    hostile_enemy_source: list[dict[str, Any]] = []
    hostile_boss_source: list[dict[str, Any]] = []
    source_entity_ids = {enemy.id for enemy in mapped_enemies}
    discarded_unknown_projectiles = 0
    for raw in encounter["projectiles"]:
        mapped, owner, owner_id = _map_js_projectile(raw, "encounter")
        source_id = raw["id"]
        if source_id in source_entity_ids:
            raise ValueError("JavaScript encounter entity IDs are not unique.")
        source_entity_ids.add(source_id)
        if owner == "player":
            player_projectiles.append(Projectile(
                mapped["x"], mapped["y"], mapped["vx"], mapped["vy"],
                mapped["radius"], mapped["alive"], mapped["damage"],
            ))
        elif owner_id is None:
            hostile_source.append(mapped)
        elif type(owner_id) is int:
            # Enemy shots may outlive their source actor; numeric owner IDs
            # still identify the regular-enemy projectile runtime.
            hostile_enemy_source.append(mapped)
        elif isinstance(owner_id, str) and any(
            isinstance(boss, dict) and boss.get("id") == owner_id for boss in encounter["bosses"]
        ):
            hostile_boss_source.append(mapped)
        else:
            # A projectile can outlive a guardian/enemy that has already been
            # removed from the live encounter roster. Keep the rest of the
            # snapshot resumable and discard only this unresolvable projectile.
            discarded_unknown_projectiles += 1
            continue
    if discarded_unknown_projectiles:
        game._import_notes = getattr(game, "_import_notes", [])
        game._import_notes.append(
            f"Discarded {discarded_unknown_projectiles} projectile(s) with an unknown firing entity."
        )
    for particle in encounter["particles"]:
        if not isinstance(particle, dict) or set(particle) != {
            "x", "y", "vx", "vy", "life", "maxLife", "size", "color"
        }:
            raise ValueError("JavaScript live save contains a malformed encounter particle.")
        for key in ("x", "y", "vx", "vy", "life", "maxLife", "size"):
            _finite_number(particle.get(key), f"encounter particle {key}")
        _rgb_colour(particle.get("color"), "encounter particle")
    game.projectiles = player_projectiles

    bosses = encounter["bosses"]
    if any(not isinstance(item, dict) for item in bosses):
        raise ValueError("JavaScript live save contains a malformed guardian record.")
    if active_boss_id is not None and not bosses:
        return "JavaScript encounter references an active guardian but contains no guardian state; profile/progression imported only."
    if bosses and active_boss_id != bosses[0].get("id"):
        return "JavaScript encounter guardian reference is ambiguous; profile/progression imported only."

    def restore_walker_runtime(enemy_projectiles: list[dict[str, Any]]) -> str | None:
        walker_state = {
            "version": 1,
            "level": game.walkers.level.number,
            "difficulty": game.difficulty,
            "enemies": [
                {
                    **{
                        item.name: getattr(enemy, item.name)
                        for item in fields(Walker)
                    },
                    "palette": list(enemy.palette),
                }
                for enemy in mapped_enemies
            ],
            "projectiles": enemy_projectiles,
            "rng_state": rng_state,
        }
        try:
            game.walkers.restore_resume_state(walker_state)
        except (TypeError, ValueError, KeyError) as error:
            return "JavaScript enemy state is not compatible with the Pygame walker adapter: " + str(error)
        return None

    if game.is_bonus:
        # Echo and Convergence reuse the campaign enemy runtime. Their stage
        # numbers are presentation IDs; walker levels follow the source
        # campaign level from which each Echo was authored (3, 6, ..., 21).
        error = restore_walker_runtime(hostile_enemy_source)
        if error:
            return error
        if hostile_source and mapped_enemies and any(
            enemy.type in {"shooter", "electricRay", "lionfish", "lanternfish", "bubbleMine", "frostWisp"}
            for enemy in mapped_enemies
        ):
            return (
                "JavaScript Echo hostile projectiles do not identify whether they belong "
                "to the active guardian or a firing enemy; profile/progression imported only."
            )
        hostile_source.extend(hostile_boss_source)
        if bosses:
            if active_boss_id is None:
                return "JavaScript Echo guardian state has no active guardian reference; profile/progression imported only."
            error = _restore_echo_boss(game, int(game.bonus_stage), bosses[0], hostile_source, rng_state)
            if error:
                return error
        elif hostile_source:
            return "JavaScript Echo projectiles have no active guardian to own them; profile/progression imported only."
        return None

    boss_active = bool(bosses)
    if hostile_boss_source and not boss_active:
        return "JavaScript hostile projectile references a guardian that is not active; profile/progression imported only."
    if boss_active:
        if hostile_source and mapped_enemies and any(
            enemy.type in {"shooter", "electricRay", "lionfish", "lanternfish", "bubbleMine", "frostWisp"}
            for enemy in mapped_enemies
        ):
            return (
                "JavaScript hostile projectiles do not identify whether they belong to the active guardian "
                "or a firing enemy; profile/progression imported only."
            )
        boss_projectiles = [*hostile_source, *hostile_boss_source]
        enemy_projectiles: list[dict[str, Any]] = [*hostile_enemy_source]
    else:
        boss_projectiles = []
        enemy_projectiles = [*hostile_source, *hostile_enemy_source]

    error = restore_walker_runtime(enemy_projectiles)
    if error:
        return error

    if boss_active:
        error = _restore_regular_boss(game, bosses[0], boss_projectiles, rng_state)
        if error:
            return error
    elif active_boss_id is not None:
        return "JavaScript encounter has an unsupported active guardian reference; profile/progression imported only."
    else:
        try:
            # Even without a guardian, keep the Pygame boss RNG independent and
            # deterministic after the imported source snapshot.
            game.bosses.rng.setstate(rng_state)
        except (AttributeError, TypeError, ValueError):
            return "Pygame guardian random state could not be initialized; profile/progression imported only."
    return None


def _map_survival_state(game: Game, world: dict[str, Any], level: int) -> str | None:
    """Translate JS per-diver survival timers into validated Pygame resume DTOs."""
    if level == 13 and "breath" in world:
        source = world["breath"]
        target = getattr(game, "breath_system", None)
        if not isinstance(source, dict) or set(source) != {"version", "players"}:
            return "JavaScript breath snapshot is malformed; profile/progression imported only."
        players = source.get("players")
        if type(source.get("version")) is not int or source["version"] != 1 or not isinstance(players, list):
            return "JavaScript breath snapshot is unsupported; profile/progression imported only."
        if target is None:
            return "This Pygame stage has no breath survival adapter; profile/progression imported only."
        states: dict[str, dict[str, Any]] = {}
        for saved in players:
            if not isinstance(saved, dict) or set(saved) != {
                "playerIndex", "air", "graceRemainingMs", "damageCooldownMs", "warning"
            }:
                return "JavaScript breath player state is malformed; profile/progression imported only."
            index = saved["playerIndex"]
            if type(index) is not int or index not in (0, 1) or str(index) in states:
                return "JavaScript breath player index is invalid; profile/progression imported only."
            air = _finite_number(saved["air"], "breath air", minimum=0)
            grace_ms = _finite_number(saved["graceRemainingMs"], "breath grace", minimum=0)
            damage_ms = _finite_number(saved["damageCooldownMs"], "breath damage cooldown", minimum=0)
            warning = saved["warning"]
            if type(warning) is not bool:
                return "JavaScript breath warning flag is invalid; profile/progression imported only."
            states[str(index)] = {
                "air": air,
                "grace_remaining": grace_ms / 1000.0,
                "damage_remaining": damage_ms / 1000.0,
                # The Pygame field is a one-shot warning latch; JS stores the
                # equivalent active low-air condition.
                "warning_shown": warning,
            }
        mapped = {"version": 1, "states": states}
        if not target.validate_resume_state(mapped, coop=game.partner is not None):
            return "JavaScript breath state is outside Pygame survival limits; profile/progression imported only."
        target.restore_resume_state(mapped, coop=game.partner is not None)

    if "pressureDepth" in world:
        source = world["pressureDepth"]
        target = getattr(game, "pressure_depth", None)
        partner_target = getattr(game, "pressure_depth_partner", None)
        if not isinstance(source, dict) or set(source) != {"version", "players"}:
            return "JavaScript pressure-depth snapshot is malformed; profile/progression imported only."
        players = source.get("players")
        if type(source.get("version")) is not int or source["version"] != 1 or not isinstance(players, list) or len(players) > 2:
            return "JavaScript pressure-depth snapshot is unsupported; profile/progression imported only."
        mapped: dict[str, dict[str, Any]] = {}
        for saved in players:
            if not isinstance(saved, dict) or set(saved) != {
                "playerIndex", "exposure", "graceRemainingMs", "damageCooldownMs", "warning"
            }:
                return "JavaScript pressure-depth player state is malformed; profile/progression imported only."
            index = saved["playerIndex"]
            if type(index) is not int or index not in (0, 1) or str(index) in mapped:
                return "JavaScript pressure-depth player index is invalid; profile/progression imported only."
            exposure = _finite_number(saved["exposure"], "pressure exposure", minimum=0)
            grace = _finite_number(saved["graceRemainingMs"], "pressure grace", minimum=0) / 1000.0
            cooldown = _finite_number(saved["damageCooldownMs"], "pressure damage cooldown", minimum=0) / 1000.0
            warning = saved["warning"]
            if type(warning) is not bool:
                return "JavaScript pressure warning flag is invalid; profile/progression imported only."
            system = target if index == 0 else partner_target
            if system is None:
                return "This Pygame stage has no matching pressure-depth diver adapter; profile/progression imported only."
            if (exposure > float(system.max_exposure)
                    or grace > float(system.grace_seconds)
                    or cooldown > float(system.damage_interval_seconds)
                    or warning != (exposure >= float(system.warning_at))
                    or (exposure < float(system.max_exposure) and (grace > 0 or cooldown > 0))
                    or (grace > 0 and cooldown > 0)
                    or (exposure >= float(system.max_exposure) and grace == 0 and cooldown == 0)):
                return "JavaScript pressure-depth state is outside Pygame survival limits; profile/progression imported only."
            mapped[str(index)] = {
                "exposure": exposure, "grace_remaining": grace,
                "damage_cooldown": cooldown, "warning": warning,
            }
        if mapped:
            game._imported_pressure_state = {
                "player": mapped.get("0"), "partner": mapped.get("1"),
            }

    if level == 19 and "shadeTraces" in world:
        source_traces = world["shadeTraces"]
        shades = getattr(game, "shades", None)
        if not isinstance(source_traces, list) or len(source_traces) != 2 or not isinstance(shades, list) or len(shades) != 2:
            return "JavaScript Norn shade trace roster is unsupported; profile/progression imported only."
        mapped_traces = []
        for trace in source_traces:
            if trace is None:
                mapped_traces.append(None)
                continue
            if not isinstance(trace, dict) or not NornsShadeSystem.validate_resume_state(trace):
                return "JavaScript Norn shade trace is invalid; profile/progression imported only."
            mapped_traces.append(trace)
        if not game.partner and mapped_traces[1] is not None:
            return "A solo JavaScript run cannot import a Player 2 Norn shade trace; profile/progression imported only."
        for shade, trace in zip(shades, mapped_traces):
            if trace is not None:
                shade.restore_resume_state(trace)
    return None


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

    # Player-count metadata describes the live run, not the user's saved preference.
    player_count = gameplay.get("playerCount", world.get("playerCount", data.get("playerCount")))
    if player_count is not None and (type(player_count) is not int or player_count not in (1, 2)):
        raise ValueError("JavaScript live save has an invalid player count.")
    for key in ("coop", "coopActive"):
        if key in gameplay and type(gameplay[key]) is not bool:
            raise ValueError(f"JavaScript live save has an invalid {key} flag.")
    if "coop" in data and type(data["coop"]) is not bool:
        raise ValueError("JavaScript live save has an invalid co-op flag.")
    raw_players = gameplay.get("players")
    if raw_players is not None and (
        not isinstance(raw_players, list) or len(raw_players) not in (1, 2)
        or any(not isinstance(item, dict) for item in raw_players)
    ):
        raise ValueError("JavaScript live save has an invalid player list.")
    candidates = [
        value for value in (gameplay.get("partner"), gameplay.get("player2"))
        if value is not None
    ]
    if raw_players is not None and len(raw_players) == 2:
        candidates.append(raw_players[1])
    if candidates and any(candidate != candidates[0] for candidate in candidates[1:]):
        return None, "JavaScript co-op data contains conflicting partner snapshots; profile/progression imported only."
    partner_state = candidates[0] if candidates else None
    explicit_coop = (
        player_count == 2
        or gameplay.get("coop") is True
        or gameplay.get("coopActive") is True
        or data.get("coop") is True
        or (raw_players is not None and len(raw_players) == 2)
        or partner_state is not None
    )
    explicit_solo = (
        player_count == 1
        or gameplay.get("coop") is False
        or gameplay.get("coopActive") is False
        or (raw_players is not None and len(raw_players) == 1)
        or ("partner" in gameplay and gameplay.get("partner") is None
            and "player2" not in gameplay)
    )
    if explicit_coop and explicit_solo:
        return None, "JavaScript save has conflicting solo/co-op metadata; profile/progression imported only."
    # SaveManager intentionally persists playerCount, not Player 2. The
    # source restore creates the partner again and aligns them beside Player 1.
    # An explicit partner extension, when present, is still restored exactly.
    if explicit_solo and partner_state is not None:
        return None, "JavaScript solo metadata conflicts with a saved partner; profile/progression imported only."
    if not explicit_coop and not explicit_solo:
        return None, (
            "The JavaScript save does not record whether this run was solo or local co-op; "
            "active gameplay was not resumed. Profile/progression imported only."
        )
    coop = explicit_coop
    player_state = gameplay.get("player")
    if raw_players is not None:
        first_player = raw_players[0]
        if player_state is not None and player_state != first_player:
            return None, "JavaScript primary-player snapshots conflict; profile/progression imported only."
        player_state = first_player

    if data.get("difficulty") not in ("easy", "hard"):
        raise ValueError("JavaScript live save has an invalid difficulty.")
    level = world.get("level")
    bonus_index = world.get("bonusIndex")
    final_stage = world.get("finalStage") is True
    source_progression = data.get("progression") if isinstance(data.get("progression"), dict) else {}
    source_player = data.get("player") if isinstance(data.get("player"), dict) else {}
    imported_badges = set(progress.get("badges", [])) | set(source_player.get("badges", []))
    all_badges = imported_badges == set(range(1, 22))
    all_echoes = set(progress.get("echo_cleared", [])) == set(range(1, 8))
    if final_stage:
        if (bonus_index is not None or level != 21 or not all_badges or not all_echoes
                or source_progression.get("bonusCampaignUnlocked") is not True):
            raise ValueError("The JavaScript finale snapshot is inconsistent with its imported unlock progress.")
        game = Game(bonus_stage=8, difficulty=data.get("difficulty", "easy"), coop=coop)
    elif bonus_index is not None:
        if type(bonus_index) is not int or bonus_index not in range(1, 8) or level != bonus_index * 3:
            raise ValueError("The JavaScript Echo snapshot has an invalid stage identifier.")
        if not all_badges or source_progression.get("bonusCampaignUnlocked") is not True:
            raise ValueError("The JavaScript Echo snapshot has no imported bonus-campaign unlock evidence.")
        game = Game(bonus_stage=bonus_index, difficulty=data.get("difficulty", "easy"), coop=coop)
    else:
        if type(level) is not int or level not in range(1, 22):
            raise ValueError("The JavaScript active snapshot has an unsupported campaign level.")
        unlocked_levels = source_progression.get("unlockedLevels")
        if not isinstance(unlocked_levels, list) or level not in unlocked_levels:
            return None, "JavaScript campaign stage is not present in the unlocked-level list; profile/progression imported only."
        game = Game(level_number=level, difficulty=data.get("difficulty", "easy"), coop=coop)

    player = game.player
    try:
        elapsed = _finite_number(world.get("elapsed"), "elapsed time", minimum=0)
        # Pygame derives camera position from the restored diver rather than
        # reusing the JavaScript viewport offset.
        _finite_number(world.get("cameraX"), "camera position", minimum=0)

        if not isinstance(player_state, dict):
            raise ValueError("The JavaScript live snapshot has no player state.")
        profile = data.get("player") if isinstance(data.get("player"), dict) else {}
        fallback_character = profile.get(
            "characterType", progress.get("character", "orca")
        )
        _restore_actor(game.player, player_state, fallback_character, "player")
        if coop:
            if game.partner is None:
                return None, "The Pygame co-op partner could not be created; profile/progression imported only."
            if isinstance(partner_state, dict):
                _restore_actor(
                    game.partner, partner_state,
                    partner_state.get("characterType", fallback_character),
                    "co-op partner",
                )
            else:
                # Match JS WorldSystem.alignCoop(): Player 2 is recreated,
                # not deserialized, and stands beside the restored Player 1.
                game.partner.x = max(
                    0.0, min(game.world.width - game.partner.width, game.player.x + 82.0)
                )
                game.partner.y = game.player.y
                game.partner.vx = game.partner.vy = 0.0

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

        normalized_encounter, normalization_error = _normalize_legacy_encounter(
            world.get("encounter")
        )
        if normalization_error:
            return None, normalization_error
        encounter_error = _restore_encounters(game, normalized_encounter)
        if encounter_error:
            return None, encounter_error
        puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
        if puzzle_error:
            return None, puzzle_error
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
        survival_error = _map_survival_state(game, world, level)
        if survival_error:
            return None, survival_error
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

        snapshot = snapshot_game(game)
        imported_school = getattr(game, "_imported_school_state", None)
        if imported_school is not None and "ecosystem_resume" in snapshot:
            snapshot["ecosystem_resume"]["school"] = imported_school
        imported_predator_prey = getattr(game.puzzle, "_imported_predator_prey_state", None)
        if imported_predator_prey is not None and "ecosystem_resume" in snapshot:
            snapshot["ecosystem_resume"]["predator_prey"] = imported_predator_prey
        if getattr(game, "_imported_pressure_state", None) is not None:
            snapshot["pressure_state"] = game._imported_pressure_state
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
            f"{'Co-op' if coop else 'Solo'} stage {level} imported with all saved actor states, "
            "ID-mapped puzzle progress, validated encounter entities, counters and collectible IDs. "
            "The source does not persist Math.random state, so Pygame encounter RNG continues from "
            "a deterministic snapshot-derived seed rather than the original JavaScript RNG stream. "
            "Transient visual particles are discarded."
        )
        import_notes = getattr(game, "_import_notes", ())
        if import_notes:
            note += " " + " ".join(import_notes)
        return snapshot, note
    except Exception:
        raise
