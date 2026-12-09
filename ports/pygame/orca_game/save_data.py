"""Validated, versioned local progression saves for the Pygame port.

The desktop port stores a small JSON progression/profile document, not a live
mid-level simulation snapshot. Writes are atomic and malformed/unknown saves
are rejected without overwriting the user's file.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

SAVE_VERSION = 2
DEFAULT_OPTIONS = {
    "high_contrast": False,
    "large_text": False,
    "reduced_motion": False,
    "touch_controls": False,
    "sonar_hints": True,
    "local_coop": False,
}
CHARACTERS = {"orca", "raccoon", "octopus", "fox"}


def default_save() -> dict[str, Any]:
    return {
        "version": SAVE_VERSION,
        "profile_name": "Ocean Explorer",
        "character": "orca",
        "difficulty": "easy",
        "options": dict(DEFAULT_OPTIONS),
        "completed_levels": [],
        "echo_cleared": [],
        "convergence_complete": False,
        "records": {},
        "active_run": None,
    }


def validate_save(data: Any) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return False, ["Save root must be a JSON object."]
    if data.get("version") != SAVE_VERSION:
        errors.append(f"Unsupported save version: {data.get('version')!r}.")
    active = data.get("active_run")
    if active is not None:
        if (not isinstance(active, dict) or set(active) != {"kind", "stage"}
                or not isinstance(active.get("kind"), str)
                or active.get("kind") not in {"campaign", "echo"}
                or type(active.get("stage")) is not int
                or (active.get("kind") == "campaign" and not 1 <= active["stage"] <= 21)
                or (active.get("kind") == "echo" and not 1 <= active["stage"] <= 8)):
            errors.append("active_run must be null or a valid campaign/Echo stage descriptor.")
    name = data.get("profile_name")
    if not isinstance(name, str) or not name.strip() or len(name) > 24:
        errors.append("profile_name must contain 1–24 characters.")
    if data.get("character") not in CHARACTERS:
        errors.append("character is not supported.")
    if data.get("difficulty") not in {"easy", "hard"}:
        errors.append("difficulty must be easy or hard.")
    options = data.get("options")
    if not isinstance(options, dict) or set(options) != set(DEFAULT_OPTIONS) or any(type(options[k]) is not bool for k in DEFAULT_OPTIONS):
        errors.append("options must contain the six known boolean settings.")
    for field, maximum in (("completed_levels", 21), ("echo_cleared", 7)):
        values = data.get(field)
        if (not isinstance(values, list) or len(values) > maximum
                or any(type(v) is not int or v < 1 or v > maximum for v in values)
                or len(set(values)) != len(values)):
            errors.append(f"{field} must contain unique stage numbers in range.")
    if type(data.get("convergence_complete")) is not bool:
        errors.append("convergence_complete must be boolean.")
    records = data.get("records")
    if not isinstance(records, dict) or any(
        not isinstance(key, str) or not key.isdigit() or not 1 <= int(key) <= 21
        or not isinstance(value, dict)
        or type(value.get("best_score")) is not int or not 0 <= value["best_score"] <= 2_000_000_000
        or type(value.get("completions")) is not int or not 1 <= value["completions"] <= 2_000_000_000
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


def migrate_save(data: Any) -> dict[str, Any]:
    """Migrate unversioned and v1 progression saves to the current schema."""
    if not isinstance(data, dict):
        raise ValueError("Save root must be a JSON object.")
    if data.get("version") == SAVE_VERSION:
        migrated = json.loads(json.dumps(data))
    elif data.get("version") == 1 or "version" not in data:
        migrated = default_save()
        migrated["profile_name"] = data.get("profile_name", migrated["profile_name"])
        migrated["character"] = data.get("character", migrated["character"])
        migrated["difficulty"] = data.get("difficulty", migrated["difficulty"])
        migrated["completed_levels"] = data.get("completed_levels", [])
        migrated["echo_cleared"] = data.get("echo_cleared", [])
        migrated["convergence_complete"] = data.get("convergence_complete", False)
        migrated["options"].update(data.get("options", {}) if isinstance(data.get("options"), dict) else {})
        migrated["records"] = data.get("records", {})
        # v1 stored progression only, so there is no interrupted run to restore.
        migrated["active_run"] = data.get("active_run") if data.get("version") == 1 else None
    else:
        raise ValueError(f"Unsupported save version: {data.get('version')!r}.")
    valid, errors = validate_save(migrated)
    if not valid:
        raise ValueError("Invalid save: " + " ".join(errors))
    return migrated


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

    def __init__(self, path: str | Path | None = None) -> None:
        import sys
        self.enabled = sys.platform != "emscripten"
        self.path = Path(path) if path is not None else default_save_path()
        self.last_error: str | None = None
        self._last_written: str | None = None
        self._blocked = False

    def load(self) -> dict[str, Any]:
        if not self.enabled:
            return default_save()
        if not self.path.exists():
            return default_save()
        try:
            raw = self.path.read_text(encoding="utf-8")
            if len(raw.encode("utf-8")) > 256_000:
                raise ValueError("Save file exceeds the 256 KB limit.")
            result = migrate_save(json.loads(raw))
            self._last_written = self._canonical(result)
            self.last_error = None
            self._blocked = False
            return result
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
            self.last_error = str(error)
            self._blocked = True
            return default_save()

    def save(self, data: dict[str, Any]) -> None:
        migrated = migrate_save(data)
        serialized = json.dumps(migrated, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        if len(serialized.encode("utf-8")) > 256_000:
            raise ValueError("Save file exceeds the 256 KB limit.")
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
        if not self.enabled or self._blocked:
            return False
        migrated = migrate_save(data)
        canonical = self._canonical(migrated)
        if canonical == self._last_written:
            return False
        try:
            self.save(migrated)
        except OSError as error:
            self.last_error = str(error)
            self._blocked = True
            return False
        return True

    @staticmethod
    def _canonical(data: dict[str, Any]) -> str:
        return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
