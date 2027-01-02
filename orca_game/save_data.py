"""Validated, versioned local progression saves for the Pygame port.

The desktop port stores a small JSON progression/profile document, not a live
mid-level simulation snapshot. Writes are atomic and malformed/unknown saves
are rejected without overwriting the user's file.


Requirements: OG-PERSIST-001.
"""
from __future__ import annotations

import json
from datetime import date
import math
import os
import re
import tempfile
from pathlib import Path
from typing import Any

SAVE_VERSION = 15
BOSS_MODE_IDS = {
    "coral-warden", "coral-warden-ascendant", "ruin-colossus", "ruin-colossus-echo",
    "abyss-emperor", "abyss-emperor-void", "kelp-guardian", "kelp-guardian-thorn",
    "ice-leviathan", "ice-leviathan-whiteout", "hadal-sovereign", "hadal-sovereign-pressure",
    "frost-jotunn", "frost-jotunn-ragnarok", "primordial-convergence",
}
BROWSER_PROGRESS_KEY = "orca-adventure:pygame:progress:v15"
LEGACY_BROWSER_PROGRESS_KEYS = (
    "orca-adventure:pygame:progress:v14",
    "orca-adventure:pygame:progress:v13",
    "orca-adventure:pygame:progress:v12",
    "orca-adventure:pygame:progress:v11",
    "orca-adventure:pygame:progress:v10",
    "orca-adventure:pygame:progress:v9",
    "orca-adventure:pygame:progress:v8",
    "orca-adventure:pygame:progress:v7",
    "orca-adventure:pygame:progress:v6",
    "orca-adventure:pygame:progress:v5",
    "orca-adventure:pygame:progress:v4",
    "orca-adventure:pygame:progress:v3",
    "orca-adventure:pygame:progress:v2",
)
DEFAULT_OPTIONS = {
    "high_contrast": False,
    "large_text": False,
    "reduced_motion": False,
    "touch_controls": False,
    "sonar_hints": True,
    "local_coop": False,
    "music_enabled": True,
    "sound_enabled": True,
    "sound_radar_enabled": True,
    "sonar_captions_enabled": True,
    "screen_reader": False,
}
CHARACTERS = {"orca", "raccoon", "octopus", "fox"}
PROFILE_TITLES = {"Ocean Explorer", "Reef Guardian", "Current Keeper", "Echo Seeker", "Tide Champion", "Wayfinder", "Tidecaller", "Abyss Champion"}
PROFILE_PALETTES = {"classic", "arctic", "coral", "kelp", "twilight"}
TRAIL_STYLES = {"none", "bubbles", "stardust", "coral"}
VICTORY_EFFECTS = {"aurora", "burst", "bubbles"}
PALETTE_IDS = {"ocean", "twilight", "abyss", "sunrise"}
DEFAULT_CONTROL_BINDINGS = {
    "player1": {"left": "a", "right": "d", "up": "w", "down": "s", "shoot": "x", "interact": "e", "sonar": "q", "call_whistle": "c", "call_pulse": "v", "call_contact": "b", "shade_record": "r", "shade_play": "t"},
    "player2": {"left": "left", "right": "right", "up": "up", "down": "down", "shoot": "enter", "interact": "keypad 0", "sonar": "keypad decimal", "call_whistle": "keypad multiply", "call_pulse": "keypad add", "call_contact": "keypad subtract", "shade_record": "keypad divide", "shade_play": "keypad 5"},
}
LEGACY_DEFAULT_PLAYER2_BINDINGS = {
    "left": "left", "right": "right", "up": "up", "down": "down",
    "shoot": "right ctrl", "interact": "right shift", "sonar": "right alt",
    "call_whistle": "1", "call_pulse": "2", "call_contact": "3",
}
DEFAULT_TOUCH_LAYOUT = {"left": [0.09, 0.88], "right": [0.21, 0.88], "down": [0.66, 0.88], "up": [0.78, 0.88], "shoot": [0.90, 0.88], "interact": [0.84, 0.74], "sonar": [0.34, 0.88]}
DEFAULT_TOUCH_LAYOUT_PLAYER2 = {"left": [0.91, 0.66], "right": [0.79, 0.66], "down": [0.34, 0.66], "up": [0.22, 0.66], "shoot": [0.10, 0.66], "interact": [0.16, 0.52], "sonar": [0.66, 0.66]}


def default_save() -> dict[str, Any]:
    return {
        "version": SAVE_VERSION,
        "profile_name": "Ocean Explorer",
        "profile_title": "Ocean Explorer",
        "profile_palette": "classic",
        "trail_style": "bubbles",
        "victory_effect": "aurora",
        "palette": "ocean",
        "tide_records": {},
        "character": "orca",
        "difficulty": "easy",
        "options": dict(DEFAULT_OPTIONS),
        "control_bindings": json.loads(json.dumps(DEFAULT_CONTROL_BINDINGS)),
        "touch_layout": json.loads(json.dumps(DEFAULT_TOUCH_LAYOUT)),
        "touch_layout_player2": json.loads(json.dumps(DEFAULT_TOUCH_LAYOUT_PLAYER2)),
        "completed_levels": [],
        "easy_completed_levels": [],
        "hard_completed_levels": [],
        "explorer_completed_levels": [],
        "orcalord_unlocked": False,
        "cheat_unlocked": False,
        "badges": [],
        "journal_species": [],
        "echo_cleared": [],
        "defeated_bosses": [],
        "convergence_complete": False,
        "records": {},
    }



def _valid_tide_record_date(key: str) -> bool:
    """Reject syntactically valid but impossible calendar dates in daily records."""
    try:
        date.fromisoformat(key.split(":", 1)[0])
    except ValueError:
        return False
    return True


def validate_save(data: Any) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return False, ["Save root must be a JSON object."]
    if type(data.get("version")) is not int or data.get("version") != SAVE_VERSION:
        errors.append(f"Unsupported save version: {data.get('version')!r}.")
    name = data.get("profile_name")
    if not isinstance(name, str) or not name.strip() or len(name) > 24:
        errors.append("profile_name must contain 1–24 characters.")
    if data.get("profile_title") not in PROFILE_TITLES:
        errors.append("profile_title is not supported.")
    if data.get("palette") not in PALETTE_IDS:
        errors.append("palette is not supported.")
    if data.get("profile_palette") not in PROFILE_PALETTES:
        errors.append("profile_palette is not supported.")
    if data.get("trail_style") not in TRAIL_STYLES:
        errors.append("trail_style is not supported.")
    if data.get("victory_effect") not in VICTORY_EFFECTS:
        errors.append("victory_effect is not supported.")
    if not isinstance(data.get("tide_records"), dict) or any(
        not isinstance(key, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}:(easy|medium|hard)", key)
        or not _valid_tide_record_date(key)
        or not isinstance(value, dict)
        or type(value.get("best_time_ms")) is not int or value["best_time_ms"] < 1
        or type(value.get("clears")) is not int or value["clears"] < 1
        for key, value in data["tide_records"].items()
    ):
        errors.append("tide_records must contain valid daily tier records.")
    if data.get("character") not in CHARACTERS:
        errors.append("character is not supported.")
    if data.get("difficulty") not in {"easy", "hard", "explorer"}:
        errors.append("difficulty must be easy, hard or explorer.")
    options = data.get("options")
    if not isinstance(options, dict) or set(options) != set(DEFAULT_OPTIONS) or any(type(options[k]) is not bool for k in DEFAULT_OPTIONS):
        errors.append("options must contain the known boolean settings.")
    bindings = data.get("control_bindings")
    actions = set(DEFAULT_CONTROL_BINDINGS["player1"])
    if (not isinstance(bindings, dict) or set(bindings) != {"player1", "player2"}
            or any(not isinstance(bindings.get(player), dict) or set(bindings[player]) != actions
                   or any(not isinstance(key, str) or not key or len(key) > 24 for key in bindings[player].values())
                   or len({key.lower() for key in bindings[player].values()}) != len(actions) for player in ("player1", "player2"))):
        errors.append("control_bindings must map every action to a unique key for both players.")
    elif {key.lower() for key in bindings["player1"].values()} & {key.lower() for key in bindings["player2"].values()}:
        errors.append("Player 1 and Player 2 keyboard bindings must not overlap.")
    touch = data.get("touch_layout")
    if (not isinstance(touch, dict) or set(touch) != set(DEFAULT_TOUCH_LAYOUT)
            or any(not isinstance(point, list) or len(point) != 2
                   or any(type(value) not in (int, float) or not 0.04 <= value <= 0.96 for value in point)
                   for point in touch.values())):
        errors.append("touch_layout must contain normalized screen positions for all seven controls.")
    touch2 = data.get("touch_layout_player2")
    if (not isinstance(touch2, dict) or set(touch2) != set(DEFAULT_TOUCH_LAYOUT_PLAYER2)
            or any(not isinstance(point, list) or len(point) != 2
                   or any(type(value) not in (int, float) or not 0.04 <= value <= 0.96 for value in point)
                   for point in touch2.values())):
        errors.append("touch_layout_player2 must contain normalized screen positions for all seven controls.")
    for field in ("easy_completed_levels", "hard_completed_levels", "explorer_completed_levels"):
        values = data.get(field)
        if (not isinstance(values, list) or len(values) > 21
                or any(type(value) is not int or not 1 <= value <= 21 for value in values)
                or len(set(values)) != len(values)):
            errors.append(f"{field} must contain unique campaign level IDs from 1–21.")
    hard_completed = data.get("hard_completed_levels")
    if (not isinstance(hard_completed, list) or len(hard_completed) > 21
            or any(type(value) is not int or not 1 <= value <= 21 for value in hard_completed)
            or len(set(hard_completed)) != len(hard_completed)):
        errors.append("hard_completed_levels must contain unique campaign level IDs from 1–21.")
    if type(data.get("orcalord_unlocked")) is not bool:
        errors.append("orcalord_unlocked must be boolean.")
    elif isinstance(hard_completed, list) and set(hard_completed) == set(range(1, 22)) and not data["orcalord_unlocked"]:
        errors.append("orcalord_unlocked must be true after all 21 hard completions.")
    if type(data.get("cheat_unlocked")) is not bool:
        errors.append("cheat_unlocked must be boolean.")
    badges = data.get("badges")
    if (not isinstance(badges, list) or len(badges) > 21
            or any(type(value) is not int or not 1 <= value <= 21 for value in badges)
            or len(set(badges)) != len(badges)):
        errors.append("badges must contain unique campaign badge IDs from 1–21.")
    from .journal import sanitize_species_ids, SPECIES_IDS
    journal_species = data.get("journal_species")
    if (not isinstance(journal_species, list) or len(journal_species) > len(SPECIES_IDS)
            or sanitize_species_ids(journal_species) != journal_species):
        errors.append("journal_species must contain unique known Expedition Journal IDs.")
    for field, maximum in (("completed_levels", 21), ("echo_cleared", 7)):
        values = data.get(field)
        if (not isinstance(values, list) or len(values) > maximum
                or any(type(v) is not int or v < 1 or v > maximum for v in values)
                or len(set(values)) != len(values)):
            errors.append(f"{field} must contain unique stage numbers in range.")
    defeated_bosses = data.get("defeated_bosses")
    if (not isinstance(defeated_bosses, list) or len(defeated_bosses) > len(BOSS_MODE_IDS)
            or any(not isinstance(value, str) or value not in BOSS_MODE_IDS for value in defeated_bosses)
            or len(set(defeated_bosses)) != len(defeated_bosses)):
        errors.append("defeated_bosses must contain unique known Boss Mode IDs.")
    if type(data.get("convergence_complete")) is not bool:
        errors.append("convergence_complete must be boolean.")
    records = data.get("records")
    if not isinstance(records, dict) or any(
        not isinstance(key, str) or not key.isdigit() or not 1 <= int(key) <= 21
        or not isinstance(value, dict)
        or type(value.get("best_score")) is not int or not 0 <= value["best_score"] <= 2_000_000_000
        or type(value.get("completions")) is not int or not 1 <= value["completions"] <= 2_000_000_000
        or ("best_time" in value and value["best_time"] is not None and (
            type(value["best_time"]) not in (int, float)
            or value["best_time"] < 0
            or (type(value["best_time"]) is float and not math.isfinite(value["best_time"]))
        ))
        for key, value in records.items()
    ):
        errors.append("records must map campaign levels 1–21 to valid score/completion records.")
    if isinstance(records, dict) and isinstance(data.get("completed_levels"), list):
        if any(
            not isinstance(level, str) or not level.isdigit()
            or int(level) not in data["completed_levels"]
            for level in records
        ):
            errors.append("records may only exist for completed campaign levels.")
    echoes = data.get("echo_cleared")
    if (data.get("convergence_complete") is True
            and isinstance(echoes, list)
            and all(type(value) is int for value in echoes)
            and set(echoes) != set(range(1, 8))):
        errors.append("convergence_complete requires all seven Echo stages to be completed.")
    return not errors, errors


def _is_javascript_save(data: Any) -> bool:
    return (
        isinstance(data, dict)
        and isinstance(data.get("progression"), dict)
        and isinstance(data.get("player"), dict)
        and isinstance(data["player"].get("name"), str)
        and type(data.get("version")) is int
        and data.get("version") in (1, 2, 3)
    )


def migrate_javascript_save(data: Any) -> dict[str, Any]:
    """Import the JavaScript SaveManager v1-v3 document into Pygame progress.

    This function migrates the profile/progression document only. The separate
    javascript_live_import module converts a strict, validated subset of
    gameplayState into a Pygame resume snapshot; unsupported live systems are
    rejected instead of being silently reset.
    """
    if not _is_javascript_save(data):
        raise ValueError("This is not a supported JavaScript Orca Adventure save.")
    progression = data["progression"]
    player = data["player"]
    result = default_save()
    name = player.get("name", result["profile_name"])
    result["profile_name"] = name.strip()[:24] if isinstance(name, str) and name.strip() else result["profile_name"]
    character = player.get("characterType", "orca")
    result["character"] = character if isinstance(character, str) and character in CHARACTERS else "orca"
    difficulty = data.get("difficulty", "easy")
    result["difficulty"] = difficulty if difficulty in ("easy", "hard", "explorer") else "easy"

    completed = progression.get("completedLevels", {})
    completed_ids: set[int] = set()
    if isinstance(completed, dict):
        for level_id, modes in completed.items():
            try:
                level = int(level_id)
            except (TypeError, ValueError):
                continue
            if 1 <= level <= 21 and isinstance(modes, dict) and any(
                modes.get(mode) is True for mode in ("easy", "hard", "explorer")
            ):
                completed_ids.add(level)
    elif isinstance(completed, list):
        completed_ids.update(v for v in completed if type(v) is int and 1 <= v <= 21)
    result["completed_levels"] = sorted(completed_ids)
    hard_completed_ids = (
        {int(level_id) for level_id, modes in completed.items()
         if str(level_id).isdigit() and 1 <= int(level_id) <= 21
         and isinstance(modes, dict) and modes.get("hard") is True}
        if isinstance(completed, dict) else set()
    )
    result["hard_completed_levels"] = sorted(hard_completed_ids)
    result["easy_completed_levels"] = sorted(
        int(level_id) for level_id, modes in completed.items()
        if str(level_id).isdigit() and 1 <= int(level_id) <= 21
        and isinstance(modes, dict) and modes.get("easy") is True
    ) if isinstance(completed, dict) else sorted(completed_ids - hard_completed_ids)
    result["explorer_completed_levels"] = sorted(
        int(level_id) for level_id, modes in completed.items()
        if str(level_id).isdigit() and 1 <= int(level_id) <= 21
        and isinstance(modes, dict) and modes.get("explorer") is True
    ) if isinstance(completed, dict) else []
    result["orcalord_unlocked"] = (
        progression.get("orcalordUnlocked") is True
        or hard_completed_ids == set(range(1, 22))
    )
    raw_cheat_unlocked = data.get("cheatUnlocked", False)
    if type(raw_cheat_unlocked) is not bool:
        raise ValueError("Invalid JavaScript save: cheatUnlocked must be boolean.")
    result["cheat_unlocked"] = raw_cheat_unlocked
    raw_badges = player.get("badges", [])
    if isinstance(raw_badges, list):
        result["badges"] = sorted({value for value in raw_badges if type(value) is int and 1 <= value <= 21})
    from .journal import sanitize_species_ids
    raw_journal = progression.get("journalSpecies", player.get("journalSpecies", []))
    result["journal_species"] = sanitize_species_ids(raw_journal)

    bonus = progression.get("completedBonusLevels", progression.get("completed_bonus_levels", []))
    if isinstance(bonus, list):
        result["echo_cleared"] = sorted({v for v in bonus if type(v) is int and 1 <= v <= 7})
    result["convergence_complete"] = (
        progression.get("finalStageCompleted", progression.get("convergenceComplete", False)) is True
    )

    raw_records = progression.get("records", {})
    merged_records: dict[str, dict[str, int | float | None]] = {}
    if isinstance(raw_records, dict):
        for level in sorted(completed_ids):
            score_values: list[int] = []
            completion_values: list[int] = []
            best_time_values: list[int | float] = []
            for mode in ("easy", "hard"):
                table = raw_records.get(mode, {})
                record = table.get(str(level), table.get(level)) if isinstance(table, dict) else None
                if isinstance(record, dict):
                    best = record.get("bestScore", record.get("best_score"))
                    count = record.get("completions", 0)
                    best_time = record.get("bestTime", record.get("best_time"))
                    if type(best) is int and 0 <= best <= 2_000_000_000:
                        score_values.append(best)
                    if type(count) is int and 0 <= count <= 2_000_000_000:
                        completion_values.append(count)
                    if (type(best_time) in (int, float) and best_time >= 0
                            and (type(best_time) is int or math.isfinite(best_time))):
                        best_time_values.append(best_time)
            if score_values or completion_values or best_time_values:
                merged_records[str(level)] = {
                    "best_score": max(score_values, default=0),
                    "completions": max(1, sum(completion_values)),
                    "best_time": min(best_time_values) if best_time_values else None,
                }
    result["records"] = merged_records

    settings = data.get("settings", {})
    if isinstance(settings, dict):
        # Pygame has one sonar-hints toggle, closest to JavaScript captions.
        # The independent sound-radar preference has no Pygame equivalent.
        result["options"]["sonar_hints"] = settings.get("sonarCaptionsEnabled", True) is not False
        for source_key, target_key in (
            ("musicEnabled", "music_enabled"),
            ("soundEnabled", "sound_enabled"),
        ):
            if type(settings.get(source_key)) is bool:
                result["options"][target_key] = settings[source_key]
    valid, errors = validate_save(result)
    if not valid:
        raise ValueError("Invalid JavaScript save after migration: " + " ".join(errors))
    return result


def migrate_save(data: Any) -> dict[str, Any]:
    """Migrate JavaScript v1-v3 and legacy/current Pygame saves; never mutate input."""
    if not isinstance(data, dict):
        raise ValueError("Save root must be a JSON object.")
    if _is_javascript_save(data):
        return migrate_javascript_save(data)
    if type(data.get("version")) is int and data.get("version") == SAVE_VERSION:
        migrated = json.loads(json.dumps(data))
        migrated.setdefault("defeated_bosses", [])
    elif type(data.get("version")) is int and data.get("version") in (13, 14):
        migrated = default_save()
        migrated.update({key: json.loads(json.dumps(value)) for key, value in data.items() if key in migrated and key != "version"})
        migrated["easy_completed_levels"] = sorted(set(migrated.get("completed_levels", [])) - set(migrated.get("hard_completed_levels", [])))
        if data.get("version") == 13:
            migrated["explorer_completed_levels"] = []
        old_bindings = data.get("control_bindings")
        if isinstance(old_bindings, dict):
            for player, defaults in DEFAULT_CONTROL_BINDINGS.items():
                player_bindings = migrated["control_bindings"].get(player)
                if isinstance(player_bindings, dict):
                    for action in ("shade_record", "shade_play"):
                        player_bindings.setdefault(action, defaults[action])
    elif type(data.get("version")) is int and data.get("version") in range(1, 13) and "profile_name" in data and "progression" not in data:
        migrated = default_save()
        for key in (
            "profile_name", "profile_title", "profile_palette", "trail_style", "victory_effect", "palette", "tide_records", "character", "difficulty", "completed_levels",
            "echo_cleared", "convergence_complete", "records", "badges", "journal_species", "control_bindings", "touch_layout", "touch_layout_player2",
            "easy_completed_levels", "hard_completed_levels", "explorer_completed_levels", "orcalord_unlocked", "cheat_unlocked",
        ):
            if key in data:
                migrated[key] = json.loads(json.dumps(data[key]))
        if isinstance(data.get("control_bindings"), dict):
            old_player2 = data["control_bindings"].get("player2")
            if old_player2 == LEGACY_DEFAULT_PLAYER2_BINDINGS:
                migrated["control_bindings"]["player2"] = json.loads(json.dumps(DEFAULT_CONTROL_BINDINGS["player2"]))
        if isinstance(data.get("options"), dict):
            migrated["options"].update(data["options"])
        migrated["easy_completed_levels"] = sorted(
            set(migrated.get("completed_levels", [])) - set(migrated.get("hard_completed_levels", []))
        )
        migrated["explorer_completed_levels"] = data.get("explorer_completed_levels", [])
        migrated["orcalord_unlocked"] = (
            migrated.get("orcalord_unlocked") is True
            or set(migrated.get("hard_completed_levels", [])) == set(range(1, 22))
        )
    elif "version" not in data:
        migrated = default_save()
        migrated["profile_name"] = data.get("profile_name", migrated["profile_name"])
        migrated["profile_title"] = data.get("profile_title", migrated["profile_title"])
        migrated["profile_palette"] = data.get("profile_palette", migrated["profile_palette"])
        migrated["trail_style"] = data.get("trail_style", migrated["trail_style"])
        migrated["victory_effect"] = data.get("victory_effect", migrated["victory_effect"])
        migrated["palette"] = data.get("palette", migrated["palette"])
        migrated["tide_records"] = data.get("tide_records", {})
        migrated["character"] = data.get("character", migrated["character"])
        migrated["difficulty"] = data.get("difficulty", migrated["difficulty"])
        migrated["completed_levels"] = data.get("completed_levels", [])
        migrated["hard_completed_levels"] = data.get("hard_completed_levels", [])
        migrated["easy_completed_levels"] = data.get("easy_completed_levels", sorted(set(migrated["completed_levels"]) - set(migrated["hard_completed_levels"])))
        migrated["explorer_completed_levels"] = data.get("explorer_completed_levels", [])
        migrated["orcalord_unlocked"] = (
            data.get("orcalord_unlocked") is True
            or set(migrated["hard_completed_levels"]) == set(range(1, 22))
        )
        migrated["cheat_unlocked"] = data.get("cheat_unlocked") is True
        migrated["badges"] = data.get("badges", [])
        migrated["echo_cleared"] = data.get("echo_cleared", [])
        from .journal import sanitize_species_ids
        migrated["journal_species"] = sanitize_species_ids(data.get("journal_species", []))
        migrated["convergence_complete"] = data.get("convergence_complete", False)
        migrated["options"].update(data.get("options", {}) if isinstance(data.get("options"), dict) else {})
        migrated["records"] = data.get("records", {})
    else:
        raise ValueError(f"Unsupported save version: {data.get('version')!r}.")
    valid, errors = validate_save(migrated)
    if not valid:
        raise ValueError("Invalid save: " + " ".join(errors))
    return migrated


PORTABLE_FORMAT = "orca-adventure-pygame"
PORTABLE_FORMAT_VERSION = 1
PORTABLE_SAVE_MAX_BYTES = 1_000_000


def create_portable_save(progress: dict[str, Any], resume: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build the Pygame transfer envelope, optionally including a live run."""
    migrated = migrate_save(progress)
    if resume is not None:
        from .resume_data import validate_resume
        valid, reason = validate_resume(resume)
        if not valid:
            raise ValueError("Cannot export invalid resume state: " + reason)
    return {
        "format": PORTABLE_FORMAT,
        "format_version": PORTABLE_FORMAT_VERSION,
        "progress": migrated,
        "resume": resume,
    }


def parse_portable_save(source: str | bytes | dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any] | None, str]:
    """Parse Pygame export envelopes or import JavaScript/Pygame save JSON."""
    if isinstance(source, bytes):
        try:
            source = source.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ValueError("Save file must be UTF-8 JSON.") from error
    if isinstance(source, str):
        if len(source.encode("utf-8")) > PORTABLE_SAVE_MAX_BYTES:
            raise ValueError("Save file exceeds the 1 MB transfer limit.")
        try:
            data = json.loads(source)
        except json.JSONDecodeError as error:
            raise ValueError("Malformed JSON: unable to parse save file.") from error
    else:
        data = source
    if not isinstance(data, dict):
        raise ValueError("Save root must be a JSON object.")
    if data.get("format") == PORTABLE_FORMAT:
        if type(data.get("format_version")) is not int or data.get("format_version") != PORTABLE_FORMAT_VERSION or set(data) != {
            "format", "format_version", "progress", "resume"
        }:
            raise ValueError("Unsupported or malformed Pygame transfer document.")
        progress = migrate_save(data["progress"])
        resume = data["resume"]
        if resume is not None:
            from .resume_data import validate_resume
            valid, reason = validate_resume(resume)
            if not valid:
                raise ValueError("Invalid resume snapshot in transfer file: " + reason)
        return progress, resume, "Pygame transfer"
    if _is_javascript_save(data):
        return migrate_save(data), None, "JavaScript save (progress/profile only)"
    return migrate_save(data), None, "Pygame progress save"


def default_save_path() -> Path:
    override = os.environ.get("ORCA_ADVENTURE_SAVE")
    if override:
        return Path(override).expanduser()
    if os.name == "nt":
        root = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys_platform_is_macos():
        root = Path.home() / "Library" / "Application Support"
    else:
        root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / "orca-adventure" / "progress.json"


def sys_platform_is_macos() -> bool:
    import sys
    return sys.platform == "darwin"


class SaveDataStore:
    """Atomic JSON persistence with a small API suitable for desktop and tests."""

    def __init__(self, path: str | Path | None = None, *, browser_storage=None) -> None:
        import sys
        self._storage = browser_storage
        self._browser = browser_storage is not None or (sys.platform == "emscripten" and path is None)
        self.enabled = True
        self.path = Path(path) if path is not None else (Path("progress.json") if self._browser else default_save_path())
        self.last_error: str | None = None
        self._last_written: str | None = None
        self._blocked = False

    def _local_storage(self):
        if self._storage is not None:
            return self._storage
        from platform import window
        return window.localStorage

    def load(self) -> dict[str, Any]:
        try:
            if self._browser:
                storage = self._local_storage()
                raw = storage.getItem(BROWSER_PROGRESS_KEY)
                legacy_key = None
                if raw is None:
                    for key in LEGACY_BROWSER_PROGRESS_KEYS:
                        raw = storage.getItem(key)
                        if raw is not None:
                            legacy_key = key
                            break
                if raw is None:
                    self._last_written = None
                    self.last_error = None
                    self._blocked = False
                    return default_save()
            else:
                if not self.path.exists():
                    self._last_written = None
                    self.last_error = None
                    self._blocked = False
                    return default_save()
                raw = self.path.read_text(encoding="utf-8")
            if len(raw.encode("utf-8")) > 1_000_000:
                raise ValueError("Save file exceeds the 1 MB limit.")
            result = migrate_save(json.loads(raw))
            if self._browser and legacy_key is not None:
                self.save(result)
            else:
                self._last_written = self._canonical(result)
            self.last_error = None
            self._blocked = False
            return result
        except Exception as error:
            self.last_error = str(error)
            self._blocked = True
            return default_save()

    def save(self, data: dict[str, Any]) -> None:
        migrated = migrate_save(data)
        serialized = json.dumps(migrated, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        if len(serialized.encode("utf-8")) > 256_000:
            raise ValueError("Save file exceeds the 256 KB limit.")
        if self._browser:
            self._local_storage().setItem(BROWSER_PROGRESS_KEY, serialized)
        else:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, temporary = tempfile.mkstemp(prefix=self.path.name + ".", suffix=".tmp", dir=self.path.parent)
            try:
                with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                    stream.write(serialized)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temporary, self.path)
            except Exception:
                try:
                    os.unlink(temporary)
                except OSError:
                    pass
                raise
        self._last_written = self._canonical(migrated)
        self.last_error = None
        self._blocked = False

    def save_if_changed(self, data: dict[str, Any]) -> bool:
        if self._blocked:
            return False
        migrated = migrate_save(data)
        canonical = self._canonical(migrated)
        if canonical == self._last_written:
            return False
        try:
            self.save(migrated)
        except Exception as error:
            self.last_error = str(error)
            self._blocked = True
            return False
        return True

    @staticmethod
    def _canonical(data: dict[str, Any]) -> str:
        return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
