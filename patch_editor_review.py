#!/usr/bin/env python3
"""Fixes for the issues found in the 2026-12-13 level-editor review (see LEVEL_EDITOR_AGENT_BRIEF.md, section 17).

Usage:
  python patch_editor_review.py [path/to/ports/pygame] [--dry-run]

Code fixes
  R-01  custom_level.py  importer wrote device requirements as [id, state] pairs, but the validator and
                         runtime need {"id", "state"} objects. Importing campaign levels 1, 3 and 18 failed.
  R-02  editor/model.py  new_document() lacked optional keys that load_level() adds, so a fresh document
                         never equalled its own save/reload (echo_surfaces, current_zones, ecosystem_fields).
  R-03  custom_level.py  deeply nested JSON relied on RecursionError, which depends on the Python version.
                         Add an explicit, deterministic nesting limit.
  R-04  editor/app.py    Tab in the level-text dialog discarded the field you had just typed.
  R-05  editor/app.py    pressing D in the delete-references dialog deleted but left the dialog open.
  R-07  editor/app.py    ANY validation error replaced the editor with a 'needs repair' screen and ignored all input
                         (incl. undo). Only malformed documents are blocking now; design errors go to the panel.
  R-08  custom_puzzle.py timed device transitions / sequence timeout compared a float with == 0, so timers
                         could miss their tick (2.0 - 1.9 - 0.1 leaves 8e-17). Use a small epsilon.
  R-06  editor/app.py    added the missing Editor.convert_authored_device() (+ context-menu entry) that the
                         tests and WP-2 call for: copies an authored (read-only) device into editable devices.
Test fixes (tests were wrong, code was right)
  T-01  test_wp7_engine_hardening.py  fake presentation had empty key bindings; branch audit list was incomplete
  T-02  test_editor_smoke.py          error-log test compared against a literal backslash-n
  T-03  test_custom_level.py          Editor.__new__ fixtures broke after the WP-6 model refactor

Every edit is an exact-string replacement that must match exactly once, or already be applied.
If any file does not match, NOTHING is written. No .bak files are created (use git for history).
"""
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY = "--dry-run" in sys.argv[1:]


def find_root() -> Path:
    start = Path(args[0]) if args else Path(".")
    here = Path(__file__).resolve().parent
    for c in (start, start / "ports" / "pygame", here, here / "ports" / "pygame"):
        if (c / "orca_game" / "editor" / "app.py").exists():
            return c
    sys.exit("Could not find ports/pygame (with orca_game/editor/app.py). Run from ports/pygame, or pass its path.\n"
             "If the editor package is missing, run 'git pull' first.")


# --------------------------------------------------------------------------------------------------
# Edits: file -> list of (label, old, new).  old == None means "replace every occurrence of `old_all`".
# --------------------------------------------------------------------------------------------------
E = {}

E["orca_game/custom_level.py"] = [
    ("R-01 importer: requirement pairs -> objects",
     '            "requires": _json_snapshot_value(getattr(device, "requires", ())) or [],\n        }\n        devices.append(record)',
     '            "requires": _requirement_records(getattr(device, "requires", ())),\n        }\n        devices.append(record)'),
    ("R-01 helper _requirement_records",
     'def _json_snapshot_value(value: Any, depth: int = 0) -> Any:',
     'def _requirement_records(raw: Any) -> list[dict[str, Any]]:\n'
     '    """Convert authored (device_id, state) pairs to the document\'s {"id", "state"} objects."""\n'
     '    records: list[dict[str, Any]] = []\n'
     '    for item in raw or ():\n'
     '        if isinstance(item, Mapping):\n'
     '            record = _json_snapshot_value(dict(item))\n'
     '            if isinstance(record, dict) and isinstance(record.get("id"), str):\n'
     '                records.append(record)\n'
     '        elif isinstance(item, (tuple, list)) and len(item) == 2 and isinstance(item[0], str):\n'
     '            records.append({"id": item[0], "state": _json_snapshot_value(item[1])})\n'
     '    return records\n\n\n'
     'def _json_snapshot_value(value: Any, depth: int = 0) -> Any:'),
    ("R-03 nesting limit constant + helper",
     'def loads_level(text: str) -> dict[str, Any]:',
     'MAX_JSON_NESTING = 100\n'
     '_JSON_STRING = re.compile(r\'"(?:[^"\\\\]|\\\\.)*"\')\n'
     '_JSON_BRACKET = re.compile(r"[\\[\\]{}]")\n\n\n'
     'def _json_nesting_exceeds(text: str, limit: int = MAX_JSON_NESTING) -> bool:\n'
     '    """True when brackets nest deeper than `limit` (independent of the Python version\'s recursion limit)."""\n'
     '    depth = 0\n'
     '    for match in _JSON_BRACKET.finditer(_JSON_STRING.sub(\'""\', text)):\n'
     '        if match.group() in "[{":\n'
     '            depth += 1\n'
     '            if depth > limit:\n'
     '                return True\n'
     '        else:\n'
     '            depth -= 1\n'
     '    return False\n\n\n'
     'def loads_level(text: str) -> dict[str, Any]:'),
    ("R-03 apply nesting limit",
     '    try:\n        data = json.loads(text)\n    except json.JSONDecodeError as exc:\n        raise LevelFileError(f"Invalid level JSON: {exc}") from exc',
     '    if _json_nesting_exceeds(text):\n        raise LevelFileError("Invalid level JSON: nesting is too deep")\n'
     '    try:\n        data = json.loads(text)\n    except json.JSONDecodeError as exc:\n        raise LevelFileError(f"Invalid level JSON: {exc}") from exc'),
]

E["orca_game/editor/model.py"] = [
    ("R-02 import normalize_document",
     'from ..custom_level import FORMAT, VERSION',
     'from ..custom_level import FORMAT, VERSION, normalize_document'),
    ("R-02 new_document is complete",
     '    return {\n        "format": FORMAT, "version": VERSION, "name": "Untitled Reef",',
     '    return normalize_document({\n        "format": FORMAT, "version": VERSION, "name": "Untitled Reef",'),
    ("R-02 close new_document call",
     '        "movable_objects": [], "movable_fields": [],\n    }\n',
     '        "movable_objects": [], "movable_fields": [],\n    })\n'),
]

E["orca_game/editor/app.py"] = [
    ("R-04 Tab commits the field being edited",
     '            index = (fields.index(self.dialog_field) + (-1 if shift else 1)) % len(fields)\n'
     '            self.dialog_field = fields[index]',
     '            if self.dialog_field in fields and self.dialog_text != str(self.doc.get(self.dialog_field, "")):\n'
     '                self.snapshot()\n'
     '                self.doc[self.dialog_field] = self.dialog_text\n'
     '                self.message = f"Updated level {self.dialog_field}"\n'
     '            index = (fields.index(self.dialog_field) + (-1 if shift else 1)) % len(fields)\n'
     '            self.dialog_field = fields[index]'),
    ("R-05 detach-and-delete closes the dialog",
     '                if event.key == pygame.K_d:\n                    self._delete_selection_now(self.pending_delete_targets, detach=True)\n',
     '                if event.key == pygame.K_d:\n'
     '                    targets = set(self.pending_delete_targets)\n'
     '                    self.pending_delete_targets.clear()\n'
     '                    self.pending_delete_dependents.clear()\n'
     '                    self.dialog = ""\n'
     '                    self._delete_selection_now(targets, detach=True)\n'),
    ("R-06 context-menu entry for authored devices",
     '    def _context_actions(self) -> tuple[tuple[str, str], ...]:\n        return (\n'
     '            ("Duplicate", "duplicate"), ("Delete", "delete"),\n'
     '            ("Bring to front", "front"), ("Send to back", "back"),\n'
     '            ("Move forward", "forward"), ("Move backward", "backward"),\n'
     '            ("Properties…", "properties"),\n        )\n',
     '    def _context_actions(self) -> tuple[tuple[str, str], ...]:\n        actions = (\n'
     '            ("Duplicate", "duplicate"), ("Delete", "delete"),\n'
     '            ("Bring to front", "front"), ("Send to back", "back"),\n'
     '            ("Move forward", "forward"), ("Move backward", "backward"),\n'
     '            ("Properties…", "properties"),\n        )\n'
     '        if self.selected and self.selected[0] == "authored_puzzle_devices":\n'
     '            actions += (("Convert to editable device", "convert-device"),)\n'
     '        return actions\n\n'
     '    def convert_authored_device(self) -> bool:\n'
     '        """Copy the selected read-only authored device into editable puzzle_devices (original is kept)."""\n'
     '        if not self.selected or self.selected[0] != "authored_puzzle_devices":\n'
     '            self.message = "Select an authored (read-only) puzzle device first"\n'
     '            return False\n'
     '        authored = self.doc.get("authored_puzzle", {})\n'
     '        devices = authored.get("devices", []) if isinstance(authored, dict) else []\n'
     '        index = self.selected[1]\n'
     '        if not 0 <= index < len(devices) or not isinstance(devices[index], dict):\n'
     '            self.message = "That authored device no longer exists"\n'
     '            return False\n'
     '        source = devices[index]\n'
     '        source_id = str(source.get("id", "")).strip()\n'
     '        editable = self.doc.setdefault("puzzle_devices", [])\n'
     '        for existing_index, existing in enumerate(editable):\n'
     '            if isinstance(existing, dict) and existing.get("id") == source_id:\n'
     '                self.selected = ("puzzle_devices", existing_index)\n'
     '                self.selected_items = {self.selected}\n'
     '                self.message = f"{source_id} is already an editable device"\n'
     '                return True\n'
     '        self.snapshot()\n'
     '        used = {str(item.get("id")) for key in ("platforms", "hazards", "enemies", "collectibles", "movable_objects", "movable_fields")\n'
     '                for item in self.doc.get(key, []) if isinstance(item, dict)}\n'
     '        new_id = source_id if source_id and source_id not in used else self._unique_id("device")\n'
     '        requires = []\n'
     '        for item in source.get("requires", []) or []:\n'
     '            if isinstance(item, dict) and isinstance(item.get("id"), str):\n'
     '                requires.append({"id": item["id"], "state": item.get("state", True)})\n'
     '            elif isinstance(item, (list, tuple)) and len(item) == 2 and isinstance(item[0], str):\n'
     '                requires.append({"id": item[0], "state": item[1]})\n'
     '        record = {\n'
     '            "id": new_id, "label": str(source.get("label", new_id)),\n'
     '            "x": float(source.get("x", 0)), "y": float(source.get("y", 0)),\n'
     '            "initial_state": source.get("initial_state", False),\n'
     '            "required": bool(source.get("required", True)),\n'
     '            "interaction_radius": float(source.get("interaction_radius", 112)),\n'
     '            "requires": requires,\n'
     '        }\n'
     '        for flag in ("hidden", "shootable", "external"):\n'
     '            if flag in source:\n'
     '                record[flag] = bool(source[flag])\n'
     '        editable.append(record)\n'
     '        self.selected = ("puzzle_devices", len(editable) - 1)\n'
     '        self.selected_items = {self.selected}\n'
     '        self.message = f"Converted {source_id} to an editable device (original kept)"\n'
     '        return True\n'),
    ("R-06 context-menu activation",
     '        elif action == "properties": self.open_property_dialog()\n',
     '        elif action == "properties": self.open_property_dialog()\n'
     '        elif action == "convert-device": self.convert_authored_device()\n'),
]

E["tests/test_wp7_engine_hardening.py"] = [
    ("T-01 fake presentation gets real default bindings",
     '            self.control_bindings = {"player1": {}, "player2": {}}',
     '            from orca_game.save_data import DEFAULT_CONTROL_BINDINGS\n'
     '            self.control_bindings = {p: dict(v) for p, v in DEFAULT_CONTROL_BINDINGS.items()}'),
    ("T-01 complete level-number branch audit",
     '    assert audited_sites == {"game.py": 83, "enemies.py": 1}\n',
     '    # Reviewed 2026-12-13. Custom levels use number 0, so every `== N` below is False for them.\n'
     '    #   game.py / enemies.py : runtime branches audited earlier (enemies.py handles 0 explicitly).\n'
     '    #   hud.py (13), renderer.py (18 x2), resume_data.py (19): campaign-only visuals/snapshots, skipped for 0.\n'
     '    #   custom_level.py (5): importer-time branches on the AUTHORED level number, never evaluated at runtime.\n'
     '    # Adding a new site must be reviewed the same way and recorded here.\n'
     '    assert audited_sites == {\n'
     '        "game.py": 83, "enemies.py": 1, "hud.py": 1, "renderer.py": 2,\n'
     '        "resume_data.py": 1, "custom_level.py": 5,\n'
     '    }\n'),
]

E["tests/test_editor_smoke.py"] = [
    ("T-02 error-log test uses a real newline",
     '    details = "Traceback (most recent call last):\\\\nRuntimeError: simulated editor failure"',
     '    details = "Traceback (most recent call last):\\nRuntimeError: simulated editor failure"'),
    ("T-02 error-log expectation",
     'endswith(details + "\\\\n")',
     'endswith(details + "\\n")'),
]

E["tests/test_custom_level.py"] = [
    ("T-03 real Editor state instead of Editor.__new__ (all occurrences)",
     "Editor.__new__(Editor)", "Editor(create_window=False)"),
]

E["orca_game/editor/app.py"].append(
    ("R-07 only malformed documents block the editor",
     '    def _document_errors(self) -> list:\n'
     '        return [issue for issue in validate_level(self.doc) if issue.severity == "error"]\n',
     '    def _document_errors(self) -> list:\n'
     '        """Errors that make the document unsafe to render or edit (malformed data).\n\n'
     '        Ordinary design errors (exit unreachable, boss arena too small, ...) are not blocking: they belong in\n'
     '        the validation panel so the author can keep editing and undo.\n'
     '        """\n'
     '        return [\n'
     '            issue for issue in validate_level(self.doc)\n'
     '            if issue.severity == "error" and issue.message.startswith("Invalid level document:")\n'
     '        ]\n'))

E["orca_game/custom_puzzle.py"] = [
    ("R-08 device timers use an epsilon",
     '            remaining = max(0.0, remaining - dt)\n            if remaining == 0:\n                due.append(key)',
     '            remaining = max(0.0, remaining - dt)\n            if remaining <= 1e-9:\n                due.append(key)'),
    ("R-08 sequence timeout uses an epsilon",
     '                if self.sequence_remaining == 0:\n',
     '                if self.sequence_remaining <= 1e-9:\n'),
]

NEW_FILES = {
    "tests/test_editor_design_errors.py": '''"""Design-time validation errors must not lock the editor (review item R-07)."""
from __future__ import annotations

import pygame

from orca_game.custom_level import validate_level


def test_design_errors_do_not_lock_the_editor(make_editor) -> None:
    editor = make_editor()
    editor.doc["exit"] = {"x": 2400, "y": 390, "w": 70, "h": 90}  # no platform nearby: a design error
    assert any(i.severity == "error" for i in validate_level(editor.doc))
    assert editor._document_errors() == []
    editor.draw()  # renders the normal editor, not the repair screen
    editor.tool = "platform"
    before = len(editor.doc["platforms"])
    editor.place((2300, 480))
    assert len(editor.doc["platforms"]) == before + 1
    editor.handle(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_z, "mod": pygame.KMOD_CTRL, "unicode": ""}))
    assert len(editor.doc["platforms"]) == before  # undo still works


def test_malformed_documents_are_still_blocked(make_editor) -> None:
    editor = make_editor()
    editor.doc["platforms"] = "not a list"
    assert editor._document_errors()
    editor.draw()  # shows the repair screen without raising
''',
}

# --------------------------------------------------------------------------------------------------
root = find_root()
print(f"Using {root.resolve()}" + ("  (dry run)" if DRY else ""))
pending: dict[Path, tuple[bytes, str]] = {}
problems = []
for rel, edits in E.items():
    path = root / rel
    if not path.exists():
        problems.append(f"missing file: {rel}")
        continue
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    src = raw.replace("\r\n", "\n")
    changed = False
    for label, old, new in edits:
        multi = label.endswith("(all occurrences)")
        count = src.count(old)
        if old != new and new in src:
            print(f"[skip] {label}: already applied")
        elif (count == 1) or (multi and count >= 1):
            src = src.replace(old, new)
            changed = True
            print(f"[ok]   {label}" + (f" ({count}x)" if multi else ""))
        else:
            problems.append(f"{label}: expected 1 match in {rel}, found {count}")
    if changed:
        pending[path] = (raw.encode("utf-8"), src.replace("\n", nl))
if problems:
    print("\nNothing was written. Problems:")
    for p in problems:
        print("  -", p)
    sys.exit(1)
new_files = {}
for rel, text in NEW_FILES.items():
    path = root / rel
    if path.exists():
        print(f"[skip] {rel}: already exists")
    else:
        new_files[path] = text
        print(f"[ok]   create {rel}")
if DRY:
    print(f"\nDry run OK: would modify {len(pending)} file(s) and create {len(new_files)}.")
else:
    for path, (_, text) in pending.items():
        path.write_bytes(text.encode("utf-8"))
        print(f"Patched {path}")
    for path, text in new_files.items():
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"Created {path}")
    print("Done." if (pending or new_files) else "Nothing to do.")
