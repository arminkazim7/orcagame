"""Mouse-and-keyboard level editor shell for custom Orca levels."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import sys
import time
import traceback
from functools import lru_cache
import uuid
from pathlib import Path

import pygame

from ..bosses import BOSS_DEFINITIONS
from ..custom_level import (
    BOSS_IDS, ENEMY_TYPES, FORMAT, VERSION, from_campaign_level, load_level, normalize_document, save_level, to_campaign_level, validate_level,
)
from ..world import create_campaign_level
from .icons import make_icon
from .commands import EditorHistory
from .geometry import hit_test as geometry_hit_test, world_position
from .model import new_document as model_new_document
from .widgets import clamp_ui_scale
from .model import EditorModel, new_document
from .commands import EditorHistory
from . import geometry
from .validation_panel import visible_issues, issue_is_error, issue_label
from .widgets import clamp_ui_scale

WIDTH, HEIGHT = 1280, 720
SIDEBAR, INSPECTOR, STATUS = 190, 250, 28
GRID = 20
def _decoration_kinds() -> list[str]:
    kinds: set[str] = set()
    for number in range(1, 22):
        try:
            kinds.update(item.kind for item in create_campaign_level(number).decorations)
        except (NotImplementedError, ValueError):
            continue
    return sorted(kinds)


PALETTE = [
    ("Select / Move", "select"), ("Pan", "pan"), ("Erase", "erase"), ("Platform", "platform"),
    ("One-way platform", "one_way"), ("Slope", "slope"),
    ("Spikes", "spikes"), ("Vent hazard", "vent"),
    *[(f"Enemy: {kind}", kind) for kind in sorted(ENEMY_TYPES)],
    ("Power-up: Sea berry", "sea-berry"),
    ("Power-up: Golden krill", "golden-krill"),
    ("Power-up: Bubble shell", "bubble-shell"),
    ("Power-up: Double shot", "double-shot"),
    ("Extra life", "life"), ("Checkpoint", "checkpoint"), ("Badge", "badge"),
    ("Player start", "start"), ("Exit zone", "exit"), ("Puzzle device", "puzzle_device"),
    ("Magnetic field", "magnetic_field"),
    ("Movable object", "movable_object"), ("Movable stop", "movable_stop"),
    ("Current zone", "current_zone"), ("Ecosystem field", "ecosystem_field"),
    ("Surface profile", "surface_profile"), ("Surface opening", "surface_opening"),
    *[(f"Boss: {boss}", f"boss:{boss}") for boss in sorted(BOSS_IDS)],
    *[(f"Decoration: {kind}", f"decoration:{kind}") for kind in _decoration_kinds()],
]


class Editor:
    def __init__(self, path: str | None = None, *, create_window: bool = True) -> None:
        """Create editor state; create_window=False keeps construction headless."""
        self._init_state(path)
        if create_window:
            self._init_window()

    def _init_state(self, path: str | None = None) -> None:
        """Initialise document and interaction state without opening a display."""
        if not pygame.font.get_init():
            pygame.font.init()
        self.screen = None
        self.clock = None
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 17)
        self.settings_path = self._recovery_directory() / ".editor-settings.json"
        self.ui_scale = self._load_ui_scale()
        if self.ui_scale != 1.0:
            self.font = pygame.font.Font(None, round(22 * self.ui_scale))
            self.small = pygame.font.Font(None, round(17 * self.ui_scale))
        self.model = EditorModel(normalize_document(load_level(path) if path else new_document()))
        self.path = Path(path) if path else None
        self.tool = "select"
        self.palette_scroll = 0
        self.icon_cache: dict[str, pygame.Surface] = {}
        self.enemy_preview_cache: dict[str, pygame.Surface | None] = {}
        self.boss_preview_cache: dict[str, pygame.Surface | None] = {}
        from ..enemy_sprites import EnemySpriteSheets
        from ..boss_sprites import BossSpriteSheets
        self.enemy_sprite_loader = EnemySpriteSheets()
        self.boss_sprite_loader = BossSpriteSheets()
        self.clipboard: list[tuple[str, dict]] = []
        self.palette_group = 0
        self.palette_focus_tool: str | None = None
        self.palette_search = ""
        self.palette_search_focus = False
        self.hovered_tool: str | None = None
        self.hover_started = 0
        self.camera_x = 0.0
        self.camera_y = 0.0
        self.zoom = 1.0
        self.grid = GRID
        self.snap = True
        self.show_grid = True
        self.selected: tuple[str, int] | None = None
        self.selected_items: set[tuple[str, int]] = set()
        self.drag_start: tuple[int, int] | None = None
        self.space_pan_held = False
        self.drag_world: tuple[float, float] | None = None
        self.box_start: tuple[float, float] | None = None
        self.box_end: tuple[float, float] | None = None
        self.placement_start: tuple[float, float] | None = None
        self.placement_end: tuple[float, float] | None = None
        self.resize_state: tuple[tuple[str, int], str, pygame.Rect, tuple[float, float]] | None = None
        self.resize_snapshotted = False
        self.show_overlays = False
        self.show_minimap = False
        self.inspector_scroll = 0
        self.inspector_rows: list[dict] = []
        self.inspector_focus_index: int | None = None
        self.inspector_popup: dict | None = None
        self.inspector_popup_rect: pygame.Rect | None = None
        self.pending_delete_targets: set[tuple[str, int]] = set()
        self.pending_delete_dependents: list[str] = []
        self.inspector_drag: tuple[str, int, float] | None = None
        self.inspector_drag_snapshotted = False
        self.history = EditorHistory(limit=250)
        self.undo = self.history.undo
        self.redo = self.history.redo
        self.dirty = False
        self.dialog = ""
        self.dialog_text = ""
        self.dialog_cursor = 0
        self.dialog_anchor: int | None = None
        self.dialog_field = ""
        self.import_index = 0
        self.pending_action: tuple[str, str | None] | None = None
        self.save_then_continue = False
        self.browser_entries: list[str] = []
        self.browser_index = 0
        self.browser_scroll = 0
        self.browser_thumbnail_cache: dict[str, tuple[pygame.Surface, str, str]] = {}
        self.message = "Ctrl+S save · Ctrl+O open · F1 help"
        self.cursor_world = (80.0, 432.0)
        self.help_open = False
        self.menu_open: str | None = None
        self.menu_index = 0
        self.context_open = False
        self.context_pos = (0, 0)
        self.context_index = 0
        self.layer_panel_open = False
        self.layer_focus_index: int | None = None
        self.layer_rows: list[tuple[pygame.Rect, str, int]] = []
        self.layer_drag: tuple[str, int] | None = None
        self.layer_drop_index: int | None = None
        self.layer_drop_target: tuple[str, int] | None = None
        self.layer_scroll = 0
        self.validation_visible = True
        self.boss_fix_rect: pygame.Rect | None = None
        self.autosave_elapsed = 0.0
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(self.path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0
        if self.recovery_candidates:
            self.dialog = "recover"
        self.fatal_error: str | None = None
        self.running = True


    def _init_window(self) -> None:
        """Create the interactive Pygame window and frame clock."""
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Orca Adventure — Level Editor")
        self.clock = pygame.time.Clock()

    @property
    def doc(self) -> dict:
        return self.model.document

    @doc.setter
    def doc(self, value: dict) -> None:
        self.model.document = value

    @property
    def selected(self):
        return self.model.selected

    @selected.setter
    def selected(self, value) -> None:
        self.model.selected = value

    @property
    def selected_items(self) -> set[tuple[str, int]]:
        return self.model.selected_items

    @selected_items.setter
    def selected_items(self, value: set[tuple[str, int]]) -> None:
        self.model.selected_items = value
    def _required_doc_value(self, key: str):
        """Return a required editor document field or raise a readable file error.

        Required editor fields are width, height, start, exit, platforms,
        background, and theme. Optional collections are accessed with .get()
        and are supplied by normalize_document() when absent.
        """
        if key not in self.doc:
            from ..custom_level import LevelFileError
            raise LevelFileError(f"Required level field {key!r} is missing")
        return self.doc[key]

    def _document_errors(self) -> list:
        return [issue for issue in validate_level(self.doc) if issue.severity == "error"]

    def _draw_document_error_screen(self, errors: list) -> None:
        """Show validation feedback without rendering malformed document values."""
        self.screen.fill((24, 30, 42))
        title = self.font.render("This level needs repair before it can be edited", True, (255, 190, 130))
        self.screen.blit(title, (28, 28))
        self.screen.blit(
            self.small.render("Open another file with Ctrl+O, or close the editor.", True, (205, 218, 230)),
            (28, 58),
        )
        for index, issue in enumerate(errors[:24]):
            line = self.small.render(f"• {issue.message}"[:145], True, (235, 220, 205))
            self.screen.blit(line, (32, 92 + index * 21))
        if len(errors) > 24:
            extra = self.small.render(f"…and {len(errors) - 24} more validation errors", True, (205, 218, 230))
            self.screen.blit(extra, (32, 92 + 24 * 21))
        pygame.display.flip()

    def _recovery_directory(self) -> Path:
        return Path(__file__).resolve().parents[2] / "custom_levels"

    def _recovery_path_for(self, document_path: Path | None) -> Path:
        if document_path is None:
            label = "untitled"
            token = self.recovery_session_id
        else:
            label = "".join(char.lower() if char.isalnum() else "-" for char in document_path.stem)
            label = "-".join(part for part in label.split("-") if part)[:32] or "level"
            identity = str(document_path.resolve()).encode("utf-8")
            token = hashlib.sha256(identity).hexdigest()[:12]
        return self._recovery_directory() / f".{label}-{token}.autosave.json"

    def _find_recovery_files(self) -> list[Path]:
        directory = self._recovery_directory()
        try:
            return sorted(directory.glob("*.autosave.json"), key=lambda item: item.stat().st_mtime, reverse=True)
        except OSError:
            return []

    def _write_recovery_copy(self) -> None:
        recovery = copy.deepcopy(self.doc)
        recovery["__editor_recovery__"] = {
            "source": str(self.path.resolve()) if self.path is not None else "",
            "saved_at": int(time.time()),
        }
        save_level(self.recovery_path, recovery)

    def cleanup_recovery_files(self, max_age_days: int = 30) -> list[Path]:
        cutoff = time.time() - max_age_days*86400
        removed: list[Path] = []
        for candidate in self._find_recovery_files():
            try:
                if candidate.stat().st_mtime < cutoff:
                    candidate.unlink(missing_ok=True)
                    removed.append(candidate)
            except OSError:
                continue
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
        self.message = f"Cleaned {len(removed)} recovery copy/copies older than {max_age_days} days"
        return removed

    def recover_selected(self) -> bool:
        candidates = self._find_recovery_files()
        if not candidates:
            self.message = "No autosave recovery files were found."
            return False
        self.recovery_index = max(0, min(self.recovery_index, len(candidates) - 1))
        candidate = candidates[self.recovery_index]
        recovered = load_level(candidate)
        metadata = recovered.pop("__editor_recovery__", {})
        source = metadata.get("source", "") if isinstance(metadata, dict) else ""
        source_path = Path(source) if source else None
        self.path = (
            source_path if source_path is not None and source_path.name.endswith(".orcalevel.json")
            and source_path.exists() else None
        )
        self.doc = recovered
        self.recovery_path = candidate
        self.recovery_candidates = candidates
        self.dirty = True
        self.message = f"Recovered {candidate.name}; save to replace its source file or use Save As"
        return True

    def _reset_recovery_for_document(self, document_path: Path | None) -> None:
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(document_path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0

    def snapshot(self) -> None:
        self.history.push(self.doc)
        self.dirty = True

    def palette_icon(self, tool: str) -> pygame.Surface:
        if tool not in self.icon_cache:
            preview = None
            try:
                if tool in ENEMY_TYPES: preview = self.enemy_sprite_loader.preview(tool, 40)
                elif tool.startswith("boss:"): preview = self.boss_sprite_loader.preview(tool.split(":", 1)[1], 40)
            except (OSError, pygame.error, RuntimeError):
                preview = None
            self.icon_cache[tool] = preview if preview is not None else make_icon(tool, round(40*self.ui_scale))
        icon = self.icon_cache[tool]
        if icon.get_width() != round(40*self.ui_scale):
            icon = pygame.transform.smoothscale(icon, (round(40*self.ui_scale), round(40*self.ui_scale)))
        return icon

    def filtered_palette(self) -> list[tuple[str, str]]:
        groups = [
            {"select", "pan", "erase"}, {"platform", "one_way", "slope"},
            {"spikes", "vent"}, set(ENEMY_TYPES),
            {"sea-berry", "golden-krill", "bubble-shell", "double-shot", "life", "checkpoint", "badge"},
            set(), {"start", "exit"}, set(),
        ]
        group = groups[self.palette_group]
        if self.palette_group == 5:
            entries = [entry for entry in PALETTE if entry[1].startswith("decoration:")]
        elif self.palette_group == 7:
            mechanics = {"puzzle_device", "magnetic_field", "movable_object", "movable_stop", "current_zone", "ecosystem_field", "surface_profile", "surface_opening"}
            entries = [entry for entry in PALETTE if entry[1].startswith("boss:") or entry[1] in mechanics]
        else:
            entries = [entry for entry in PALETTE if entry[1] in group]
        query = self.palette_search.casefold().strip()
        return [entry for entry in entries if not query or query in entry[0].casefold() or query in entry[1].casefold()]


    def _cycle_palette_tool(self, direction: int) -> bool:
        """Select the previous/next item in the active palette group."""
        entries = self.filtered_palette()
        if not entries:
            self.palette_focus_tool = None
            return False
        tools = [tool for _, tool in entries]
        current = self.tool if self.tool in tools else self.palette_focus_tool
        index = tools.index(current) if current in tools else (-1 if direction > 0 else 0)
        index = (index + (1 if direction > 0 else -1)) % len(tools)
        self.tool = tools[index]
        self.palette_focus_tool = self.tool
        row_height = 27
        visible_rows = max(1, (self.screen.get_height() - STATUS - 110) // row_height)
        row_top = index * row_height
        if row_top < self.palette_scroll:
            self.palette_scroll = row_top
        elif row_top >= self.palette_scroll + visible_rows * row_height:
            self.palette_scroll = row_top - (visible_rows - 1) * row_height
        return True

    def world_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        mods = pygame.key.get_mods()
        free_rotate = bool(self.resize_state and self.resize_state[1] == "rotate" and mods & pygame.KMOD_SHIFT)
        return world_position(
            pos, zoom=self.zoom, camera_x=self.camera_x, camera_y=self.camera_y,
            sidebar=SIDEBAR, topbar=42, grid=self.grid, snap=self.snap,
            bypass_snap=bool(mods & pygame.KMOD_ALT) or free_rotate,
        )


    def _perform_pending_action(self) -> None:
        if not self.pending_action: return
        action, payload = self.pending_action
        self.pending_action = None
        if action == "new":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.doc = normalize_document(new_document())
            self.path = None
            self._reset_recovery_for_document(None)
            self.selected = None
            self.selected_items.clear()
            self.history.clear()
            self.dirty = False
            self.message = "New level"
        elif action == "open" and payload:
            try:
                loaded = load_level(Path(payload))
            except (OSError, ValueError, TypeError, KeyError) as error:
                self.message = f"Could not open level: {error}"
            else:
                try: self.recovery_path.unlink(missing_ok=True)
                except OSError: pass
                self.doc = loaded
                self.path = Path(payload)
                self._reset_recovery_for_document(self.path)
                self.selected = None
                self.selected_items.clear()
                self.history.clear()
                self.dirty = False
                self.message = f"Opened {self.path.name}"
        elif action == "quit":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.running = False
        self.dialog = ""

    def _request_action(self, action: str, payload: str | None = None) -> None:
        if self.dirty:
            self.pending_action = (action, payload)
            self.dialog = "unsaved"
            self.dialog_text = "S Save · D Discard · C Cancel"
        else:
            self.pending_action = (action, payload)
            self._perform_pending_action()

    def _resolve_unsaved(self, choice: str) -> None:
        if choice == "c":
            self.pending_action = None
            self.dialog = ""
            return
        if choice == "d":
            self._perform_pending_action()
            return
        if choice == "s":
            if self.path is None:
                self.save_then_continue = True
                self.dialog = "save"
                self.dialog_text = "my-level.orcalevel.json"
            else:
                try:
                    save_level(self.path, self.doc)
                    self.recovery_path.unlink(missing_ok=True)
                except (OSError, ValueError) as error:
                    self.message = f"Could not save before continuing: {error}"
                    return
                self.dirty = False
                self._perform_pending_action()

    def save(self) -> None:
        if self.path is None:
            self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            return
        save_level(self.path, self.doc)
        self.browser_thumbnail_cache.pop(self.path.name, None)
        self.recovery_path.unlink(missing_ok=True)
        self.dirty = False
        self.message = f"Saved {self.path.name}"
        if self.pending_action and self.save_then_continue:
            self.save_then_continue = False
            self._perform_pending_action()

    def open_dialog(self) -> None:
        directory = Path(__file__).resolve().parents[2] / "custom_levels"
        directory.mkdir(parents=True, exist_ok=True)
        self.browser_entries = sorted(path.name for path in directory.glob("*.orcalevel.json"))
        self.browser_index = 0
        self.browser_scroll = 0
        self.dialog, self.dialog_text = "open", ""

    @lru_cache(maxsize=1)
    def _campaign_import_summaries(self) -> list[dict[str, str]]:
        """Describe all importable campaign levels and mechanic handling."""
        summaries = []
        for number in range(1, 22):
            document = from_campaign_level(create_campaign_level(number))
            authored = document.get("authored_puzzle", {})
            devices = authored.get("devices", []) if isinstance(authored, dict) else []
            source = document.get("campaign_mechanics", {})
            source_modules = source.get("source_modules", []) if isinstance(source, dict) else []
            preserved = f"{len(devices)} authored puzzle devices; {len(source_modules)} inert source modules (not executed)"
            editable = (
                f"{len(document.get('platforms', []))} platforms, "
                f"{len(document.get('enemies', []))} enemies, "
                f"{len(document.get('hazards', []))} hazards, "
                f"{len(document.get('collectibles', []))} collectibles"
            )
            summaries.append({
                "name": str(document.get("name", f"Level {number}")),
                "realm": str(document.get("realm", "unknown")),
                "preserved": preserved,
                "editable": editable,
            })
        return summaries

    def finish_dialog(self) -> None:
        mode = self.dialog
        value = self.dialog_text.strip()
        if not value and mode == "open" and self.browser_entries:
            value = self.browser_entries[self.browser_index]
        if not value and mode not in {"recover", "property_text", "level_text", "import"}:
            self.dialog = ""
            return
        try:
            if mode == "recover":
                self.recover_selected()
            elif mode == "property":
                self._apply_property(value)
            elif mode == "property_text":
                if not self.selected or not self.dialog_field:
                    raise ValueError("Select an object before editing a text property.")
                key, index = self.selected
                item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
                if not isinstance(item, dict) or not isinstance(item.get(self.dialog_field), str):
                    raise ValueError("The selected text property is no longer available.")
                self.snapshot()
                item[self.dialog_field] = value
                self.message = f"Updated {self.dialog_field}"
            elif mode == "level":
                self._apply_level_property(value)
            elif mode == "level_text":
                if self.dialog_field not in {"name", "author", "description", "realm"}:
                    raise ValueError("Unknown level text field.")
                self.snapshot()
                self.doc[self.dialog_field] = value
                self.message = f"Updated level {self.dialog_field}"
            elif mode == "import":
                number = self.import_index + 1
                self.snapshot()
                self.doc = normalize_document(from_campaign_level(create_campaign_level(number)))
                self.path = None
                self._reset_recovery_for_document(None)
                self.selected = None
                self.selected_items.clear()
                self.message = f"Imported level {number}; original mechanics source preserved"
            elif mode == "rename":
                if Path(value).name != value or "/" in value or "\\" in value: raise ValueError("Use a filename without folder paths.")
                name = value if value.endswith(".orcalevel.json") else value + ".orcalevel.json"
                directory = Path(__file__).resolve().parents[2] / "custom_levels"
                source = directory / self.browser_entries[self.browser_index]
                destination = directory / name
                if destination.exists() and destination != source: raise ValueError("That filename already exists.")
                source.rename(destination)
                self.browser_thumbnail_cache.pop(source.name, None)
                self.browser_entries[self.browser_index] = name
                if self.path == source: self.path = destination
                self.message = f"Renamed to {name}"
            elif mode == "recovery_cleanup_confirm":
                if value.lower().startswith("y"): self.cleanup_recovery_files(30)
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "recovery_delete_confirm":
                if value.lower().startswith("y") and self.recovery_candidates:
                    target = self.recovery_candidates[self.recovery_index]
                    target.unlink(missing_ok=True)
                    self.recovery_candidates = self._find_recovery_files()
                    self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
                    self.message = f"Deleted recovery copy {target.name}"
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "delete_confirm":
                if value.lower().startswith("y") and self.browser_entries:
                    directory = Path(__file__).resolve().parents[2] / "custom_levels"
                    target = directory / self.browser_entries[self.browser_index]
                    target.unlink(missing_ok=True)
                    self.browser_thumbnail_cache.pop(target.name, None)
                    if self.path == target: self.path = None
                    self.browser_entries.pop(self.browser_index)
                    self.browser_index = max(0, min(self.browser_index, len(self.browser_entries)-1))
                    self.message = f"Deleted {target.name}"
            else:
                name = value
                if Path(name).name != name or "/" in name or "\\" in name or name in {".", ".."}:
                    raise ValueError("Use a filename without folder paths.")
                if not name.endswith(".orcalevel.json"):
                    name += ".orcalevel.json"
                path = Path(__file__).resolve().parents[2] / "custom_levels" / name
                if mode == "save":
                    save_level(path, self.doc)
                    self.browser_thumbnail_cache.pop(path.name, None)
                    self.recovery_path.unlink(missing_ok=True)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.dirty = False
                    self.message = f"Saved {path.name}"
                    if self.pending_action and self.save_then_continue:
                        self.save_then_continue = False
                        self._perform_pending_action()
                elif mode == "open":
                    if self.dirty:
                        self.pending_action = ("open", str(path))
                        self.dialog = "unsaved"
                        self.dialog_text = "S Save · D Discard · C Cancel"
                        return
                    self.doc = load_level(path)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.selected = None
                    self.selected_items.clear()
                    self.undo.clear()
                    self.redo.clear()
                    self.dirty = False
                    self.message = f"Opened {path.name}"
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.message = str(exc)
        self.dialog = ""
        self.dialog_field = ""
        self.dialog_anchor = None
        pygame.key.stop_text_input()

    def _apply_property(self, expression: str) -> None:
        if not self.selected or "=" not in expression:
            raise ValueError("Property format is field=value; select an object first.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
        if not isinstance(item, dict) or field not in item:
            raise ValueError(f"{field!r} is not editable on this selection.")
        original = item[field]
        if key == "current_zones" and field == "requires":
            value = json.loads(raw)
            if not isinstance(value, list):
                raise ValueError("Current zone requirements must be a JSON array.")
        elif key == "ecosystem_fields" and field in {"center", "targets", "when"}:
            value = json.loads(raw)
            if field == "center" and (not isinstance(value, list) or len(value) != 2):
                raise ValueError("Field center must be a JSON pair [x, y].")
            if field == "targets" and not isinstance(value, list):
                raise ValueError("Field targets must be a JSON array.")
        elif isinstance(original, bool):
            if raw.lower() not in {"true", "false"}:
                raise ValueError("Boolean properties accept true or false.")
            value = raw.lower() == "true"
        elif isinstance(original, float):
            value = float(raw)
        elif isinstance(original, int):
            value = int(raw)
        else:
            value = raw
        self.snapshot()
        item[field] = value
        self.message = f"Updated {field}"

    def _apply_level_property(self, expression: str) -> None:
        if "=" not in expression:
            raise ValueError("Level property format is field=value.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        if field in {"name", "author", "description", "realm"}:
            value = raw
            self.snapshot()
            self.doc[field] = value
        elif field in {"width", "height"}:
            value = int(raw)
            self.snapshot()
            self.doc[field] = value
        elif field == "objective":
            parts = raw.split(":")
            if parts[0] not in {"reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"}:
                raise ValueError("Unknown objective type.")
            value = {"type": parts[0]}
            if parts[0] == "collect_n":
                if len(parts) != 3: raise ValueError("Use collect_n:COUNT:badge|powerup|either")
                value.update({"count": int(parts[1]), "target": parts[2]})
            self.snapshot()
            self.doc[field] = value
        elif field == "boss":
            self.snapshot()
            self.doc["boss"] = None if raw.lower() in {"", "none"} else {"id": raw}
        elif field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.get("authored_puzzle", {})
            values = authored.get(section, {})
            if not isinstance(values, dict) or name not in values:
                raise ValueError(f"{field!r} is not present in the imported mechanic data.")
            original = values[name]
            if isinstance(original, bool):
                if raw.lower() not in {"true", "false"}:
                    raise ValueError("Boolean mechanic settings accept true or false.")
                value = raw.lower() == "true"
            elif isinstance(original, int) and not isinstance(original, bool):
                value = int(raw)
            elif isinstance(original, float):
                value = float(raw)
            elif isinstance(original, (dict, list)):
                value = json.loads(raw)
                if isinstance(original, dict) and not isinstance(value, dict):
                    raise ValueError("This mechanic setting must remain a JSON object.")
                if isinstance(original, list) and not isinstance(value, list):
                    raise ValueError("This mechanic setting must remain a JSON array.")
            else:
                value = raw
            self.snapshot()
            values[name] = value
        elif field.startswith("background.") and field.split(".", 1)[1] in {"top", "bottom"}:
            colour = raw.strip()
            if not colour.startswith("#") or len(colour) not in {4, 7}: raise ValueError("Use a hex colour such as #0b7189.")
            pygame.Color(colour)
            self.snapshot()
            self._required_doc_value("background")[field.split(".", 1)[1]] = colour
        elif field.startswith("theme.") and field.split(".", 1)[1] in {"terrain", "trim", "accent", "detail", "style"}:
            subfield = field.split(".", 1)[1]
            if subfield == "style" and raw not in {"coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"}:
                raise ValueError("Unknown theme style.")
            if subfield != "style":
                if not raw.startswith("#") or len(raw) not in {4, 7}: raise ValueError("Use a hex colour such as #a94f54.")
                pygame.Color(raw)
            self.snapshot()
            self._required_doc_value("theme")[subfield] = raw
        else:
            raise ValueError("Editable fields: name, author, description, realm, width, height, objective, boss, background.top/bottom, theme.terrain/trim/accent/detail/style.")
        self.message = f"Updated level {field}"

    def playtest(self, *, from_cursor: bool = False) -> None:
        """Run the real Game and Renderer in this window without touching campaign stores."""
        issues = validate_level(self.doc)
        errors = [issue for issue in issues if issue.severity == "error"]
        if errors:
            first = errors[0]
            self.message = f"Play-test blocked: {first.message}"
            self.selected = self._selection_for_issue(first.object_id)
            self.selected_items = {self.selected} if self.selected else set()
            return
        from ..config import WINDOW_HEIGHT, WINDOW_WIDTH, TARGET_FPS
        from ..game import Game
        from ..renderer import Renderer

        try:
            world = to_campaign_level(self.doc)
            game = Game(
                custom_level=world,
                custom_objective=self.doc.get("objective", {"type": "reach_exit"}),
            )
        except (ValueError, TypeError, KeyError) as error:
            self.message = f"Play-test could not start: {error}"
            return

        if from_cursor:
            position = self.cursor_world
            if self.selected and self.selected[0] == "collectibles":
                item = self.doc.get("collectibles", [])[self.selected[1]]
                if item.get("kind") == "checkpoint":
                    position = (float(item["x"]), float(item["y"]))
            game.player.x, game.player.y = position
            game.player.vx = game.player.vy = 0.0
            game.camera.follow(game.player, game.partner)

        editor_window_size = self.screen.get_size()
        logical = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        renderer = Renderer()
        clock = pygame.time.Clock()
        game.input.release_all()
        self.message = "Play-test · Esc returns to editor"
        playing = True
        while playing and self.running and not game.level_complete:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    playing = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        playing = False
                    else:
                        game.input.press_key(pygame.key.name(event.key))
                elif event.type == pygame.KEYUP:
                    game.input.release_key(pygame.key.name(event.key))
                elif event.type == pygame.WINDOWFOCUSLOST:
                    game.input.release_all()
            dt = min(clock.tick(TARGET_FPS) / 1000.0, 1.0 / 15.0)
            if playing:
                game.update(dt)
                renderer.draw(logical, game)
                self.screen = pygame.display.get_surface() or self.screen
                window_size = self.screen.get_size()
                scaled = pygame.transform.smoothscale(logical, window_size)
                self.screen.blit(scaled, (0, 0))
                pygame.display.flip()
        game.stop()
        self.screen = pygame.display.set_mode(editor_window_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.message = (
            "Play-test complete · campaign progress was not changed"
            if game.level_complete else "Returned from play-test · editor state restored"
        )

    def fix_boss_arena(self) -> bool:
        """Widen the last solid platform, or create one, for the selected boss."""
        boss = self.doc.get("boss")
        if not isinstance(boss, dict):
            self.message = "Choose a supported boss before fixing its arena."
            return False
        definition = BOSS_DEFINITIONS.get(boss.get("id"))
        if definition is None:
            self.message = "The selected boss has no supported arena definition."
            return False
        required_width = float(definition.width) + 40.0
        if required_width > float(self._required_doc_value("width")):
            self.message = "The world is too narrow for this boss arena."
            return False
        platform = next((item for item in reversed(self._required_doc_value("platforms"))
                         if not item.get("one_way", False)), None)
        if platform is not None and float(platform.get("w", 0)) > float(definition.width):
            self.message = "The boss arena platform is already wide enough."
            return False
        self.snapshot()
        if platform is None:
            platform = {
                "id": self._unique_id("platform"),
                "x": max(0.0, min(
                    float(self._required_doc_value("width")) - required_width,
                    float(self._required_doc_value("exit")["x"]) - required_width,
                )),
                "y": min(480.0, float(self._required_doc_value("height")) - 80.0),
                "w": required_width, "h": 80.0,
                "one_way": False, "angle": 0.0,
            }
            self._required_doc_value("platforms").append(platform)
        else:
            platform["w"] = required_width
            platform["x"] = max(0.0, min(
                float(platform["x"]), float(self._required_doc_value("width")) - required_width
            ))
        self.message = f"Boss arena fixed: last solid platform is now {required_width:g} px wide"
        return True

    def fix_start_onto_platform(self) -> bool:
        """Move the start marker onto the nearest solid platform."""
        platforms = [item for item in self._required_doc_value("platforms")
                     if not item.get("one_way", False) and float(item.get("w", 0)) > 66]
        if not platforms:
            self.message = "Add a solid platform wide enough for the player first."
            return False
        start = self._required_doc_value("start")
        platform = min(platforms, key=lambda item: abs(
            (float(item["x"]) + float(item["w"]) / 2) - float(start["x"])
        ))
        self.snapshot()
        margin = 33.0
        start["x"] = max(float(platform["x"]) + margin,
                         min(float(start["x"]), float(platform["x"]) + float(platform["w"]) - margin))
        start["y"] = float(platform["y"]) - 48.0
        self.selected = ("start", 0)
        self.selected_items = {self.selected}
        self.message = f"Moved player start onto {platform.get('id', 'nearest platform')}"
        return True

    def fix_enemy_platform(self) -> bool:
        """Attach the selected enemy to the nearest authored platform."""
        if not self.selected or self.selected[0] != "enemies":
            self.message = "Select an enemy with a missing platform reference first."
            return False
        enemies = self.doc.get("enemies", [])
        if not 0 <= self.selected[1] < len(enemies):
            return False
        platforms = self._required_doc_value("platforms")
        if not platforms:
            self.message = "Add a platform before attaching an enemy."
            return False
        enemy = enemies[self.selected[1]]
        ex, ey = float(enemy.get("x", 0)), float(enemy.get("y", 0))
        platform = min(platforms, key=lambda item: math.hypot(
            float(item["x"]) + float(item["w"]) / 2 - ex,
            float(item["y"]) - ey,
        ))
        self.snapshot()
        enemy["platform"] = platform["id"]
        self.message = f"Attached {enemy.get('id', 'enemy')} to {platform['id']}"
        return True

    def _selection_for_issue(self, object_id: str | None) -> tuple[str, int] | None:
        if not object_id:
            return None
        for key in (
            "platforms", "hazards", "enemies", "collectibles", "puzzle_devices",
            "movable_objects", "movable_fields", "ecosystem_fields", "current_zones",
            "echo_surfaces", "decorations",
        ):
            for index, item in enumerate(self.doc.get(key, [])):
                if item.get("id") == object_id:
                    return key, index
        # Decorations historically have no persisted IDs; validation uses a
        # stable one-based synthetic ID so their warnings remain actionable.
        if object_id.startswith("decoration-"):
            try:
                index = int(object_id.removeprefix("decoration-")) - 1
            except ValueError:
                index = -1
            if 0 <= index < len(self.doc.get("decorations", [])):
                return "decorations", index
        if object_id == "start":
            return "start", 0
        if object_id == "exit":
            return "exit", 0
        if self.doc.get("boss") and object_id == self.doc.get("boss").get("id"):
            return "boss", 0
        return None

    def select_all(self) -> None:
        candidates = [(key, index) for key in ("platforms", "hazards", "enemies", "collectibles", "decorations")
                      for index in range(len(self.doc.get(key, [])))]
        self.selected_items = set(candidates)
        self.selected = candidates[0] if candidates else None
        self.message = f"Selected {len(candidates)} objects"

    def _selected_reference_ids(self, targets: set[tuple[str, int]]) -> set[str]:
        ids: set[str] = set()
        for key, index in targets:
            items = self.doc.get(key)
            if isinstance(items, list) and 0 <= index < len(items):
                object_id = items[index].get("id") if isinstance(items[index], dict) else None
                if isinstance(object_id, str):
                    ids.add(object_id)
            elif key == "boss" and self.doc.get("boss"):
                boss_id = self.doc["boss"].get("id")
                if isinstance(boss_id, str):
                    ids.add(boss_id)
        return ids

    def _reference_dependents(self, target_ids: set[str]) -> list[str]:
        references: list[str] = []
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        scalar_reference_keys = {"platform", "controller_id", "source_id", "object_id", "deviceId"}
        list_reference_keys = {"object_ids"}
        dependency_keys = {"requires"}

        def visit(value: object, path: str = "", parent_key: str = "") -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    child_path = f"{path}.{key}" if path else key
                    if key in scalar_reference_keys and isinstance(child, str) and child in reference_ids:
                        references.append(child_path)
                    elif key in list_reference_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, str) and entry in reference_ids:
                                references.append(f"{child_path}[{index}]")
                    elif key in dependency_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, dict) and entry.get("id") in reference_ids:
                                references.append(f"{child_path}[{index}].id")
                    visit(child, child_path, key)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    visit(child, f"{path}[{index}]", parent_key)

        for key, value in self.doc.items():
            if key not in {"platforms", "hazards", "enemies", "collectibles", "decorations",
                           "puzzle_devices", "movable_objects", "movable_fields", "current_zones",
                           "ecosystem_fields", "light_network"}:
                continue
            visit(value, key)
        return sorted(set(references))

    def _detach_references(self, target_ids: set[str]) -> None:
        platforms = self.doc.get("platforms", [])
        fallback = next((item.get("id") for item in platforms
                         if isinstance(item, dict) and item.get("id") not in target_ids), "")
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        for enemy in self.doc.get("enemies", []):
            if isinstance(enemy, dict) and enemy.get("platform") in target_ids:
                if fallback:
                    enemy["platform"] = fallback
                else:
                    enemy["__detach_for_delete__"] = True
        self.doc["enemies"] = [
            enemy for enemy in self.doc.get("enemies", [])
            if not enemy.pop("__detach_for_delete__", False)
        ]
        remaining_devices = [
            item.get("id") for item in self.doc.get("puzzle_devices", [])
            if isinstance(item, dict) and item.get("id") not in target_ids
        ]
        retained_fields = []
        for item in self.doc.get("movable_fields", []):
            if not isinstance(item, dict):
                continue
            if item.get("controller_id") in target_ids:
                if not remaining_devices:
                    continue
                item["controller_id"] = remaining_devices[0]
            if isinstance(item.get("object_ids"), list):
                item["object_ids"] = [value for value in item["object_ids"] if value not in target_ids]
                if not item["object_ids"]:
                    continue
            if isinstance(item.get("requires"), list):
                item["requires"] = [
                    requirement for requirement in item["requires"]
                    if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                ]
            retained_fields.append(item)
        self.doc["movable_fields"] = retained_fields
        for collection in ("current_zones", "puzzle_devices", "ecosystem_fields"):
            for item in self.doc.get(collection, []):
                if not isinstance(item, dict):
                    continue
                if item.get("source_id") in target_ids:
                    item["source_id"] = None
                if isinstance(item.get("requires"), list):
                    item["requires"] = [
                        requirement for requirement in item["requires"]
                        if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                    ]
        network = self.doc.get("light_network")
        if isinstance(network, dict):
            for section in ("sources", "mirrors", "receivers"):
                network[section] = [
                    item for item in network.get(section, [])
                    if not isinstance(item, dict) or item.get("deviceId") not in target_ids
                ]
            network["obstacles"] = [
                item for item in network.get("obstacles", [])
                if not isinstance(item, dict) or item.get("object_id") not in target_ids
            ]

    def _delete_selection_now(self, targets: set[tuple[str, int]], *, detach: bool = False) -> None:
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            return
        target_ids = self._selected_reference_ids(targets)
        self.snapshot()
        if detach:
            self._detach_references(target_ids)
        if remove_boss:
            self.doc["boss"] = None
        removed_platforms = {self.doc.get(key, [])[index].get("id")
                             for key, index in removable if key == "platforms"}
        for key in {key for key, _ in removable}:
            for _, index in sorted((item for item in removable if item[0] == key),
                                   key=lambda item: item[1], reverse=True):
                self.doc.get(key, []).pop(index)
        if removed_platforms and not detach:
            fallback = self._required_doc_value("platforms")[0]["id"] if self._required_doc_value("platforms") else ""
            for enemy in self.doc.get("enemies", []):
                if enemy.get("platform") in removed_platforms:
                    enemy["platform"] = fallback
        self.message = f"Deleted {len(removable) + int(remove_boss)} object(s)" + (" and detached references" if detach else "")
        self.selected = None
        self.selected_items.clear()
        self.pending_delete_targets.clear()
        self.pending_delete_dependents.clear()
        self.dialog = ""

    def delete_selection(self) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            if self.selected:
                self.message = "Start and exit markers cannot be deleted; move or replace them"
            return
        target_ids = self._selected_reference_ids(targets)
        dependents = self._reference_dependents(target_ids)
        if dependents:
            self.pending_delete_targets = targets
            self.pending_delete_dependents = dependents
            self.dialog = "delete_references"
            self.dialog_text = "D detach references and delete · C cancel"
            self.message = "Referenced by: " + ", ".join(dependents[:6])
            return
        self._delete_selection_now(targets)

    def copy_selection(self) -> None:
        self.clipboard = []
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                self.clipboard.append((key, copy.deepcopy(self.doc.get(key, [])[index])))
        if self.clipboard:
            self.message = f"Copied {len(self.clipboard)} object(s)"

    def paste_selection(self) -> None:
        if not self.clipboard:
            return
        self.snapshot()
        self.selected_items.clear()
        for key, original in self.clipboard:
            item = copy.deepcopy(original)
            item["x"] = float(item.get("x", 0)) + self.grid
            item["y"] = float(item.get("y", 0)) + self.grid
            if "id" in item:
                prefix = {"platforms": "platform", "hazards": "hazard",
                          "enemies": "enemy", "collectibles": "collectible"}.get(key, "item")
                item["id"] = self._unique_id(prefix)
            if key == "enemies" and self._required_doc_value("platforms"):
                item["platform"] = min(self._required_doc_value("platforms"), key=lambda p: abs(p["x"] - item["x"]))["id"]
            self.doc.setdefault(key, []).append(item)
            self.selected = (key, len(self.doc.get(key, [])) - 1)
            self.selected_items.add(self.selected)
        self.message = f"Pasted {len(self.selected_items)} object(s)"

    def duplicate_selection(self) -> None:
        self.copy_selection()
        self.paste_selection()

    def _unique_id(self, prefix: str) -> str:
        return self.model.unique_id(prefix)

    def nudge_selection(self, dx: float, dy: float) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        if not targets:
            return
        self.snapshot()
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                item = self.doc.get(key, [])[index]
                item["x"] = float(item.get("x", 0)) + dx
                item["y"] = float(item.get("y", 0)) + dy
            elif key in ("start", "exit"):
                self._required_doc_value(key)["x"] += dx
                self._required_doc_value(key)["y"] += dy

    def cycle_selection(self, *, reverse: bool = False) -> None:
        objects = []
        for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
            objects.extend((key, index, item.get("x", 0)) for index, item in enumerate(self.doc.get(key, [])))
        objects.sort(key=lambda item: item[2])
        if not objects:
            self.selected = None
            return
        current = next((i for i, item in enumerate(objects)
                        if self.selected == (item[0], item[1])), -1)
        current = (current + (-1 if reverse else 1)) % len(objects)
        self.selected = objects[current][:2]
        self.selected_items = {self.selected}

    def _begin_text_dialog(self, mode: str, value: str, field: str = "") -> None:
        self.dialog = mode
        self.dialog_text = value
        self.dialog_field = field
        self.dialog_cursor = len(value)
        self.dialog_anchor = None
        pygame.key.start_text_input()

    def _dialog_selection(self) -> tuple[int, int]:
        if self.dialog_anchor is None:
            return self.dialog_cursor, self.dialog_cursor
        return min(self.dialog_cursor, self.dialog_anchor), max(self.dialog_cursor, self.dialog_anchor)

    def _dialog_insert_text(self, value: str) -> None:
        if not value:
            return
        start, end = self._dialog_selection()
        self.dialog_text = self.dialog_text[:start] + value + self.dialog_text[end:]
        self.dialog_cursor = start + len(value)
        self.dialog_anchor = None

    def _dialog_delete_selection(self) -> bool:
        start, end = self._dialog_selection()
        if start == end:
            return False
        self.dialog_text = self.dialog_text[:start] + self.dialog_text[end:]
        self.dialog_cursor = start
        self.dialog_anchor = None
        return True

    def _dialog_clipboard(self, *, write: bool = False) -> str:
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            if write:
                start, end = self._dialog_selection()
                value = self.dialog_text[start:end]
                pygame.scrap.put(pygame.SCRAP_TEXT, value.encode("utf-8") + b"\\0")
                return value
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if isinstance(raw, bytes):
                return raw.split(b"\\0", 1)[0].decode("utf-8", errors="replace")
        except (pygame.error, AttributeError, OSError):
            return ""
        return ""

    def _dialog_key(self, event: pygame.event.Event) -> bool:
        mods = event.mod
        shift = bool(mods & pygame.KMOD_SHIFT)
        control = bool(mods & pygame.KMOD_CTRL)
        if control and event.key == pygame.K_a:
            self.dialog_anchor = 0
            self.dialog_cursor = len(self.dialog_text)
        elif control and event.key == pygame.K_c:
            self._dialog_clipboard(write=True)
        elif control and event.key == pygame.K_x:
            self._dialog_clipboard(write=True)
            self._dialog_delete_selection()
        elif control and event.key == pygame.K_v:
            self._dialog_insert_text(self._dialog_clipboard())
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_HOME, pygame.K_END):
            if self.dialog_anchor is None and shift:
                self.dialog_anchor = self.dialog_cursor
            if event.key == pygame.K_LEFT:
                self.dialog_cursor = max(0, self.dialog_cursor - (1 if shift or self.dialog_cursor == 0 else 1))
            elif event.key == pygame.K_RIGHT:
                self.dialog_cursor = min(len(self.dialog_text), self.dialog_cursor + 1)
            elif event.key == pygame.K_HOME:
                self.dialog_cursor = 0
            else:
                self.dialog_cursor = len(self.dialog_text)
            if not shift:
                self.dialog_anchor = None
        elif event.key == pygame.K_BACKSPACE:
            if not self._dialog_delete_selection() and self.dialog_cursor:
                self.dialog_text = self.dialog_text[:self.dialog_cursor-1] + self.dialog_text[self.dialog_cursor:]
                self.dialog_cursor -= 1
        elif event.key == pygame.K_DELETE:
            if not self._dialog_delete_selection() and self.dialog_cursor < len(self.dialog_text):
                self.dialog_text = self.dialog_text[:self.dialog_cursor] + self.dialog_text[self.dialog_cursor+1:]
        elif event.key == pygame.K_TAB and self.dialog in {"level_text"}:
            fields = ("name", "author", "description", "realm")
            index = (fields.index(self.dialog_field) + (-1 if shift else 1)) % len(fields)
            self.dialog_field = fields[index]
            self.dialog_text = str(self.doc.get(self.dialog_field, ""))
            self.dialog_cursor = len(self.dialog_text)
            self.dialog_anchor = None
        else:
            return False
        return True

    def open_property_dialog(self) -> None:
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if not isinstance(item, dict):
            return
        field = "id" if key == "boss" else next(
            (name for name in ("label", "name", "description", "kind", "type", "id")
             if isinstance(item.get(name), str)),
            next((name for name in ("x", "y", "w", "h", "angle", "scale", "kind", "type", "one_way")
                  if name in item), None),
        )
        if field:
            if isinstance(item.get(field), str):
                self._begin_text_dialog("property_text", str(item[field]), field)
            else:
                self.dialog = "property"
                self.dialog_text = f"{field}="

    def place(self, world: tuple[float, float]) -> None:
        x, y = world
        tool = self.tool
        if tool in {"pan", "erase"}:
            return
        if tool in ENEMY_TYPES and not self._required_doc_value("platforms"):
            self.message = "Add a platform before placing an enemy"
            return
        if tool == "select":
            self.selected = self.hit_test(world)
            self.selected_items = {self.selected} if self.selected else set()
            return
        self.snapshot()
        if tool in ("platform", "one_way", "slope"):
            pid = self._unique_id("platform")
            self._required_doc_value("platforms").append({
                "id": pid, "x": x, "y": y, "w": 180, "h": 20,
                "one_way": tool != "platform", "angle": 0.18 if tool == "slope" else 0.0,
            })
            self.selected = ("platforms", len(self._required_doc_value("platforms")) - 1)
        elif tool in ("spikes", "vent"):
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"),
                "kind": tool, "x": x, "y": y, "w": 70, "h": 24 if tool == "spikes" else 60})
            self.selected = ("hazards", len(self.doc.get("hazards", [])) - 1)
        elif tool in ENEMY_TYPES:
            platforms = self._required_doc_value("platforms")
            host = min(platforms, key=lambda p: abs((p["x"] + p["w"]/2) - x))
            self.doc.get("enemies", []).append({"id": self._unique_id("enemy"),
                "type": tool, "x": x, "y": y, "platform": host["id"]})
            self.selected = ("enemies", len(self.doc.get("enemies", [])) - 1)
        elif tool == "magnetic_field":
            devices = self.doc.setdefault("puzzle_devices", [])
            objects = self.doc.setdefault("movable_objects", [])
            if not devices:
                devices.append({"id": self._unique_id("device"), "label": "Magnetic controller", "x": x, "y": y, "initial_state": True, "required": False, "interaction_radius": 112, "requires": []})
            if not objects:
                oid = self._unique_id("movable")
                objects.append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.doc.setdefault("movable_fields", []).append({"id": self._unique_id("field"), "controller_id": devices[0]["id"], "x": x, "y": y, "radius": 180, "strength": 120, "object_ids": [objects[0]["id"]], "stop_radius": 18, "requires": []})
            self.selected = ("movable_fields", len(self.doc.get("movable_fields", [])) - 1)
        elif tool == "movable_object":
            oid = self._unique_id("movable")
            self.doc.setdefault("movable_objects", []).append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.selected = ("movable_objects", len(self.doc.get("movable_objects", []))-1)
        elif tool == "movable_stop":
            if not self.selected or self.selected[0] != "movable_objects":
                self.message = "Select a movable object, then click to add a stop"
                return
            obj = self.doc.get("movable_objects", [])[self.selected[1]]
            stops = obj.setdefault("stops", [])
            nearby = next((index for index, stop in enumerate(stops)
                           if len(stop) == 2 and math.hypot(float(stop[0])-x, float(stop[1])-y) <= 14), None)
            if nearby is not None:
                stop = stops.pop(nearby)
                if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                    stops.insert(0, stop)
                    self.message = f"Moved stop {nearby+1} to the start of the route"
                else:
                    self.message = f"Removed stop {nearby+1}"
            else:
                stops.append([float(x), float(y)])
                self.message = f"Added stop {len(stops)} to {obj['id']}"
        elif tool == "current_zone":
            self.doc.setdefault("current_zones", []).append({"id": self._unique_id("current"), "x": x-90, "y": y-50, "w": 180, "h": 100, "flow_x": 80.0, "flow_y": 0.0, "requires": []})
            self.selected = ("current_zones", len(self.doc.get("current_zones", []))-1)
        elif tool == "ecosystem_field":
            self.doc.setdefault("ecosystem_fields", []).append({"id": self._unique_id("eco-field"), "type": "attract", "center": [x, y], "radius": 160.0, "strength": 100.0, "falloff": "linear", "targets": ["attractible"], "enabled": True})
            self.selected = ("ecosystem_fields", len(self.doc.get("ecosystem_fields", []))-1)
        elif tool == "surface_profile":
            self.doc["surface_profile"] = {"waterline_y": y, "holes": []}
            self.selected = ("surface_profile", 0)
        elif tool == "surface_opening":
            profile = self.doc.setdefault("surface_profile", {"waterline_y": y, "holes": []})
            profile.setdefault("holes", []).append({"id": self._unique_id("opening"), "x": x-24, "y": y-8, "w": 48, "h": 16})
            self.selected = ("surface_profile", 0)
        elif tool == "puzzle_device":
            self.doc.setdefault("puzzle_devices", []).append({
                "id": self._unique_id("device"), "label": "Puzzle device",
                "x": x, "y": y, "initial_state": False, "required": True,
                "interaction_radius": 112, "requires": [],
            })
            self.selected = ("puzzle_devices", len(self.doc.get("puzzle_devices", [])) - 1)
        elif tool.startswith("boss:"):
            self.doc["boss"] = {"id": tool.split(":", 1)[1]}
            self.selected = ("boss", 0)
        elif tool in ("start", "exit"):
            self.doc[tool] = ({"x": x, "y": y} if tool == "start"
                              else {"x": x, "y": y, "w": 70, "h": 90})
            self.selected = (tool, 0)
        elif tool in ("sea-berry", "golden-krill", "bubble-shell", "double-shot"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": "powerup", "power_up": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool in ("life", "checkpoint", "badge"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool.startswith("decoration:"):
            kind = tool.split(":", 1)[1]
            self.doc.get("decorations", []).append({"kind": kind, "x": x, "y": y, "scale": 1.0})
            self.selected = ("decorations", len(self.doc.get("decorations", [])) - 1)
        if self.selected is not None:
            self.selected_items = {self.selected}

    def resize_handle_at(self, pos: tuple[int, int]) -> str | None:
        if not self.selected: return None
        key, index = self.selected
        bounds = self.object_bounds(key, index)
        if not bounds or not (key == "exit" or key in {"platforms", "hazards"}): return None
        left = SIDEBAR + (bounds.left-self.camera_x)*self.zoom
        right = SIDEBAR + (bounds.right-self.camera_x)*self.zoom
        top = 42 + (bounds.top-self.camera_y)*self.zoom
        bottom = 42 + (bounds.bottom-self.camera_y)*self.zoom
        points = {
            "nw": (left, top), "n": ((left+right)/2, top), "ne": (right, top),
            "e": (right, (top+bottom)/2), "se": (right, bottom),
            "s": ((left+right)/2, bottom), "sw": (left, bottom), "w": (left, (top+bottom)/2),
        }
        if key == "platforms":
            points["rotate"] = ((left+right)/2, top-20)
        return next((name for name, point in points.items()
                     if abs(pos[0]-point[0]) <= 7 and abs(pos[1]-point[1]) <= 7), None)

    def _apply_resize(self, world: tuple[float, float]) -> None:
        if not self.resize_state: return
        (key, index), handle, original, origin = self.resize_state
        dx, dy = world[0]-origin[0], world[1]-origin[1]
        if not (dx or dy): return
        if not self.resize_snapshotted:
            self.snapshot()
            self.resize_snapshotted = True
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if handle == "rotate":
            centre = (original.x+original.width/2, original.y+original.height/2)
            start_angle = math.atan2(origin[1]-centre[1], origin[0]-centre[0])
            current_angle = math.atan2(world[1]-centre[1], world[0]-centre[0])
            angle = float(item.get("angle", 0.0)) + current_angle - start_angle
            if not (pygame.key.get_mods() & pygame.KMOD_SHIFT):
                angle = round(angle / math.radians(5)) * math.radians(5)
            item["angle"] = angle
            return
        left, top, width, height = original.x, original.y, original.width, original.height
        if "w" in handle: left += dx; width -= dx
        if "e" in handle: width += dx
        if "n" in handle: top += dy; height -= dy
        if "s" in handle: height += dy
        if width < self.grid:
            if "w" in handle: left -= self.grid-width
            width = self.grid
        if height < self.grid:
            if "n" in handle: top -= self.grid-height
            height = self.grid
        item.update({"x": left, "y": top, "w": width, "h": height})

    def object_bounds(self, key: str, index: int) -> pygame.Rect | None:
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            if index >= len(devices): return None
            item = devices[index]
        elif key in {"movable_fields", "ecosystem_fields"}:
            fields = self.doc.get(key, [])
            if index >= len(fields): return None
            item = fields[index]
            radius = float(item.get("radius", 0))
            cx, cy = item.get("center", (item.get("x", 0), item.get("y", 0)))
            return pygame.Rect(round(float(cx) - radius), round(float(cy) - radius),
                               max(1, round(radius * 2)), max(1, round(radius * 2)))
        elif key == "echo_surfaces":
            surfaces = self.doc.get("echo_surfaces", [])
            if index >= len(surfaces): return None
            item = surfaces[index]
            return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                               max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
        elif key == "movable_objects":
            objects = self.doc.get("movable_objects", [])
            if index >= len(objects): return None
            item = objects[index]
            return pygame.Rect(
                round(float(item["x"]) - float(item.get("w", 32)) / 2),
                round(float(item["y"]) - float(item.get("h", 32)) / 2),
                max(1, round(float(item.get("w", 32)))),
                max(1, round(float(item.get("h", 32)))),
            )
        elif isinstance(self.doc.get(key), list):
            if index >= len(self.doc.get(key, [])): return None
            item = self.doc.get(key, [])[index]
        elif key in ("start", "exit"): item = self._required_doc_value(key)
        elif key == "boss" and self.doc.get("boss"):
            return pygame.Rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
        else: return None
        width = item.get("w", 32 if key == "enemies" else 24)
        height = item.get("h", 24)
        if key == "decorations": width = height = 48 * item.get("scale", 1.0)
        return pygame.Rect(item["x"], item["y"], max(1, width), max(1, height))

    def align_selection(self, mode: str) -> None:
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        targets = [target for target in targets if target[0] != "boss"]
        bounds = [(target, self.object_bounds(*target)) for target in targets]
        bounds = [(target, rect) for target, rect in bounds if rect]
        if len(bounds) < 2: self.message = "Select at least two objects to align"; return
        self.snapshot()
        lefts, rights = [r.left for _, r in bounds], [r.right for _, r in bounds]
        tops, bottoms = [r.top for _, r in bounds], [r.bottom for _, r in bounds]
        for (key, index), rect in bounds:
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            if mode == "left": item["x"] = min(lefts)
            elif mode == "right": item["x"] = max(rights) - rect.width
            elif mode == "top": item["y"] = min(tops)
            elif mode == "bottom": item["y"] = max(bottoms) - rect.height
            elif mode == "center-x": item["x"] = (min(lefts)+max(rights))/2 - rect.width/2
            elif mode == "center-y": item["y"] = (min(tops)+max(bottoms))/2 - rect.height/2
        self.message = f"Aligned selection: {mode}"

    def distribute_selection(self, axis: str = "x") -> None:
        targets = [target for target in (self.selected_items or ({self.selected} if self.selected else set()))
                   if target[0] != "boss" and self.object_bounds(*target) is not None]
        targets.sort(key=lambda target: self.object_bounds(*target).centerx if axis == "x" else self.object_bounds(*target).centery)
        if len(targets) < 3: self.message = "Select at least three objects to distribute"; return
        rects = [self.object_bounds(*target) for target in targets]
        if any(rect is None for rect in rects): return
        self.snapshot()
        first = rects[0].centerx if axis == "x" else rects[0].centery
        last = rects[-1].centerx if axis == "x" else rects[-1].centery
        step = (last-first)/(len(rects)-1)
        for i, (key, index) in enumerate(targets[1:-1], 1):
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            extent = rects[i].width if axis == "x" else rects[i].height
            item["x" if axis == "x" else "y"] = first + step*i - extent/2
        self.message = "Distributed selection horizontally" if axis == "x" else "Distributed selection vertically"

    def place_rectangle(self, start: tuple[float, float], end: tuple[float, float]) -> None:
        left, right = sorted((start[0], end[0]))
        top, bottom = sorted((start[1], end[1]))
        width, height = max(self.grid, right-left), max(self.grid, bottom-top)
        self.snapshot()
        if self.tool in {"platform", "one_way", "slope"}:
            self._required_doc_value("platforms").append({"id": self._unique_id("platform"), "x": left, "y": top,
                "w": width, "h": height, "one_way": self.tool != "platform",
                "angle": 0.18 if self.tool == "slope" else 0.0})
            self.selected = ("platforms", len(self._required_doc_value("platforms"))-1)
        elif self.tool in {"spikes", "vent"}:
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"), "kind": self.tool,
                "x": left, "y": top, "w": width, "h": height})
            self.selected = ("hazards", len(self.doc.get("hazards", []))-1)
        elif self.tool == "exit":
            self.doc["exit"] = {"x": left, "y": top, "w": width, "h": height}
            self.selected = ("exit", 0)
        self.selected_items = {self.selected} if self.selected else set()

    def hit_test(self, point: tuple[float, float]) -> tuple[str, int] | None:
        """Find the topmost editable object using pure geometry helpers."""
        if self._document_errors():
            return None
        return geometry_hit_test(self.doc, point)


    def draw(self) -> None:
        errors = self._document_errors()
        if errors:
            self._draw_document_error_screen(errors)
            return
        self.screen.fill((15, 27, 43))
        sw, sh = self.screen.get_size()
        canvas = pygame.Rect(SIDEBAR, 42, sw - SIDEBAR - INSPECTOR, sh - STATUS - 42)
        pygame.draw.rect(self.screen, (19, 51, 70), canvas)
        pygame.draw.rect(self.screen, (35, 44, 58), (0, 0, sw, 42))
        menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
        for name, x in menu_positions.items():
            active = self.menu_open == name
            if active: pygame.draw.rect(self.screen, (54, 105, 130), (x-5, 7, 54, 28), border_radius=4)
            self.screen.blit(self.font.render(name, True, (235, 242, 247)), (x, 13))
        pygame.draw.rect(self.screen, (27, 37, 52), (0, 42, SIDEBAR, sh - STATUS - 42))
        pygame.draw.rect(self.screen, (27, 37, 52), (sw - INSPECTOR, 42, INSPECTOR, sh - STATUS - 42))
        search_rect = pygame.Rect(8, 48, SIDEBAR - 16, 25)
        pygame.draw.rect(self.screen, (10, 18, 29), search_rect, border_radius=4)
        pygame.draw.rect(
            self.screen, (255, 218, 92) if self.palette_search_focus else (76, 105, 126),
            search_rect, 2 if self.palette_search_focus else 1, border_radius=4,
        )
        search_label = self.palette_search or ("Type to filter…" if self.palette_search_focus else "Search palette…")
        search_surface = self.small.render(search_label[:24], True, (245, 248, 250))
        self.screen.blit(search_surface, (14, 54))
        if self.palette_search_focus:
            caret_x = min(search_rect.right - 5, 16 + search_surface.get_width())
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, 53), (caret_x, 68), 2)
        group_names = ("Select", "Terrain", "Hazards", "Enemies", "Items", "Decor", "Markers", "Boss")
        self.screen.blit(self.small.render(f"{self.palette_group + 1}/8 {group_names[self.palette_group]} · 1–8 groups", True, (160, 205, 220)), (10, 78))
        self.screen.set_clip(pygame.Rect(0, 100, SIDEBAR, sh - STATUS - 100))
        palette_entries = self.filtered_palette()
        for i, (label, tool) in enumerate(palette_entries):
            y = 104 + i * 27 - self.palette_scroll
            if y < 46 or y > sh - STATUS - 24:
                continue
            active = tool == self.tool
            rect = pygame.Rect(8, y, SIDEBAR - 16, 24)
            pygame.draw.rect(self.screen, (54, 105, 130) if active else (38, 55, 73), rect, border_radius=4)
            if tool == self.palette_focus_tool:
                pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=4)
            icon = self.palette_icon(tool)
            self.screen.blit(pygame.transform.smoothscale(icon, (round(22*self.ui_scale), round(22*self.ui_scale))), (10, y + 1))
            self.screen.blit(self.small.render(label, True, (245, 248, 250)), (38, y + 5))
        self.screen.set_clip(None)
        if self.hovered_tool and pygame.time.get_ticks()-self.hover_started >= 500:
            label = next((name for name, tool in PALETTE if tool == self.hovered_tool), self.hovered_tool)
            mouse_x, mouse_y = pygame.mouse.get_pos()
            tip = self.small.render(f"{label} · {self.hovered_tool}", True, (245, 248, 250))
            tip_rect = tip.get_rect(topleft=(min(sw-220, mouse_x+12), min(sh-40, mouse_y+12)))
            pygame.draw.rect(self.screen, (12, 22, 36), tip_rect.inflate(12, 8), border_radius=4)
            self.screen.blit(tip, tip_rect)
        self._draw_world(canvas)
        self._draw_inspector(sw, sh)
        self._draw_layer_panel(sw, sh)
        issues = validate_level(self.doc)
        errors = sum(i.severity == "error" for i in issues)
        warnings = sum(i.severity == "warning" for i in issues)
        status = f"{self.message}    Zoom {self.zoom:.1f}×    Grid {self.grid}    Errors {errors} / Warnings {warnings}"
        pygame.draw.rect(self.screen, (10, 17, 28), (0, sh - STATUS, sw, STATUS))
        self.screen.blit(self.small.render(status[:180], True, (215, 225, 233)), (10, sh - STATUS + 7))
        if self.dialog:
            self._draw_dialog(sw, sh)
        if self.help_open:
            self._draw_help(sw, sh)
        if self.context_open:
            actions = self._context_actions()
            x, y = self.context_pos
            context_height = len(actions) * 25 + 8
            rect = pygame.Rect(min(sw-170, x), min(sh-context_height-6, y), 160, context_height)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(actions):
                row_y = rect.y+4+index*25
                if index == self.context_index:
                    focus_rect = pygame.Rect(rect.x+4, row_y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, row_y+5))
        if self.menu_open:
            items = self._menu_definitions()[self.menu_open]
            menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
            rect = pygame.Rect(menu_positions[self.menu_open]-5, 42, 190, len(items)*25+8)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(items):
                y = rect.y+4+index*25
                if index == self.menu_index:
                    focus_rect = pygame.Rect(rect.x+4, y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, y+5))
        pygame.display.flip()

    def _draw_world(self, canvas: pygame.Rect) -> None:
        top = pygame.Color(self._required_doc_value("background")["top"])
        bottom = pygame.Color(self._required_doc_value("background")["bottom"])
        for y in range(canvas.height):
            t = y / max(1, canvas.height)
            colour = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3))
            pygame.draw.line(self.screen, colour, (canvas.left, canvas.top+y), (canvas.right, canvas.top+y))
        def screen_rect(x, y, w, h):
            return pygame.Rect(round(canvas.left + (x-self.camera_x)*self.zoom),
                               round(canvas.top + (y-self.camera_y)*self.zoom),
                               max(1, round(w*self.zoom)), max(1, round(h*self.zoom)))
        if self.show_grid and self.zoom >= .35:
            step = max(10, self.grid)
            first = int(self.camera_x // step) * step
            for x in range(first, int(self.camera_x + canvas.width/self.zoom) + step, step):
                sx = round(canvas.left + (x-self.camera_x)*self.zoom)
                pygame.draw.line(self.screen, (55, 94, 108), (sx, canvas.top), (sx, canvas.bottom), 1)
            first_y = int(self.camera_y // step) * step
            for y in range(first_y, int(self.camera_y + canvas.height/self.zoom) + step, step):
                sy = round(canvas.top + (y-self.camera_y)*self.zoom)
                if canvas.top <= sy <= canvas.bottom:
                    pygame.draw.line(self.screen, (55, 94, 108), (canvas.left, sy), (canvas.right, sy), 1)
        for i, p in enumerate(self._required_doc_value("platforms")):
            rect = screen_rect(p["x"], p["y"], p["w"], p["h"])
            colour = (185, 102, 91) if not p.get("one_way") else (237, 177, 108)
            angle = float(p.get("angle", 0.0))
            if abs(angle) > 0.001:
                cx, cy = rect.center
                half_w, half_h = rect.width/2, rect.height/2
                corners = [(-half_w,-half_h),(half_w,-half_h),(half_w,half_h),(-half_w,half_h)]
                points = [(round(cx+dx*math.cos(angle)-dy*math.sin(angle)),
                           round(cy+dx*math.sin(angle)+dy*math.cos(angle))) for dx,dy in corners]
                pygame.draw.polygon(self.screen, colour, points)
            else:
                pygame.draw.rect(self.screen, colour, rect, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(p["id"], True, (245, 240, 200)), (rect.x+4, rect.y-15))
            if self.selected == ("platforms", i) or ("platforms", i) in self.selected_items:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, h in enumerate(self.doc.get("hazards", [])):
            rect = screen_rect(h["x"], h["y"], h["w"], h["h"])
            pygame.draw.rect(self.screen, (240, 91, 93), rect)
            if self.selected == ("hazards", i) or ("hazards", i) in self.selected_items: pygame.draw.rect(self.screen, (255,255,255), rect, 2)
        for i, e in enumerate(self.doc.get("enemies", [])):
            rect = screen_rect(e["x"], e["y"], 32, 24)
            if e["type"] not in self.enemy_preview_cache:
                try: self.enemy_preview_cache[e["type"]] = self.enemy_sprite_loader.preview(e["type"], 36)
                except (OSError, pygame.error, RuntimeError): self.enemy_preview_cache[e["type"]] = None
            sprite = self.enemy_preview_cache[e["type"]]
            if sprite is not None:
                self.screen.blit(sprite, sprite.get_rect(center=rect.center))
            else:
                pygame.draw.ellipse(self.screen, (226, 124, 111), rect)
                self.screen.blit(self.small.render(e["type"][:3], True, (20, 25, 30)), rect.topleft)
            if ("enemies", i) in self.selected_items or self.selected == ("enemies", i): pygame.draw.ellipse(self.screen, (255,255,255), rect, 2)
            if self.show_overlays:
                host = next((platform for platform in self._required_doc_value("platforms") if platform["id"] == e.get("platform")), None)
                if host:
                    y_line = rect.centery
                    pygame.draw.line(self.screen, (255, 235, 155), (round(canvas.left+(host["x"]-self.camera_x)*self.zoom), y_line), (round(canvas.left+(host["x"]+host["w"]-self.camera_x)*self.zoom), y_line), 1)
        for i, item in enumerate(self.doc.get("movable_objects", [])):
            pos = screen_rect(float(item["x"]) - float(item.get("w", 32)) / 2,
                              float(item["y"]) - float(item.get("h", 32)) / 2,
                              float(item.get("w", 32)), float(item.get("h", 32)))
            pygame.draw.rect(self.screen, (183, 142, 235), pos, border_radius=5)
            pygame.draw.rect(self.screen, (238, 224, 255), pos, 2, border_radius=5)
            for stop in item.get("stops", []):
                if len(stop) == 2:
                    stop_pos = screen_rect(float(stop[0]) - 4, float(stop[1]) - 4, 8, 8)
                    pygame.draw.circle(self.screen, (226, 190, 255), stop_pos.center, max(3, stop_pos.width // 2), 1)
                    pygame.draw.line(self.screen, (161, 130, 205), pos.center, stop_pos.center, 1)
            if ("movable_objects", i) in self.selected_items or self.selected == ("movable_objects", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=6)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(item.get("id", "movable"))[:18], True, (230, 210, 255)), (pos.right + 3, pos.top))
        for i, field in enumerate(self.doc.get("movable_fields", [])):
            centre = screen_rect(float(field["x"]) - 4, float(field["y"]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (183, 132, 255), centre, radius, 1)
            pygame.draw.circle(self.screen, (225, 203, 255), centre, max(4, round(5 * self.zoom)), 2)
            if ("movable_fields", i) in self.selected_items or self.selected == ("movable_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, zone in enumerate(self.doc.get("current_zones", [])):
            rect = screen_rect(float(zone["x"]), float(zone["y"]), float(zone["w"]), float(zone["h"]))
            pygame.draw.rect(self.screen, (82, 170, 230), rect, 2, border_radius=4)
            if ("current_zones", i) in self.selected_items or self.selected == ("current_zones", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(zone.get("id", "current"))[:18], True, (170, 220, 255)), (rect.x + 3, rect.y + 3))
        profile = self.doc.get("surface_profile")
        if isinstance(profile, dict):
            waterline = screen_rect(0, float(profile.get("waterline_y", 0)), float(self._required_doc_value("width")), 2)
            pygame.draw.line(self.screen, (95, 220, 235), waterline.topleft, waterline.topright, 2)
            for hole in profile.get("holes", []):
                opening = screen_rect(float(hole.get("x", 0)), float(hole.get("y", 0)), float(hole.get("w", 0)), float(hole.get("h", 0)))
                pygame.draw.rect(self.screen, (255, 220, 130), opening, 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render(str(hole.get("id", "opening")), True, (255, 220, 130)), opening.topleft)
        for i, surface in enumerate(self.doc.get("echo_surfaces", [])):
            rect = screen_rect(float(surface["x"]), float(surface["y"]), float(surface["w"]), float(surface["h"]))
            pygame.draw.rect(self.screen, (180, 155, 225), rect, 2)
            if ("echo_surfaces", i) in self.selected_items or self.selected == ("echo_surfaces", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, field in enumerate(self.doc.get("ecosystem_fields", [])):
            centre = screen_rect(float(field["center"][0]) - 4, float(field["center"][1]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (95, 220, 195), centre, radius, 1)
            pygame.draw.circle(self.screen, (180, 255, 232), centre, max(4, round(5 * self.zoom)), 2)
            if ("ecosystem_fields", i) in self.selected_items or self.selected == ("ecosystem_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, device in enumerate(self.doc.get("puzzle_devices", [])):
            pos = screen_rect(device["x"] - 10, device["y"] - 10, 20, 20)
            pygame.draw.circle(self.screen, (104, 221, 235), pos.center, max(6, pos.width // 2), 3)
            pygame.draw.circle(self.screen, (235, 248, 255), pos.center, max(2, pos.width // 5))
            if ("puzzle_devices", i) in self.selected_items or self.selected == ("puzzle_devices", i):
                pygame.draw.circle(self.screen, (255, 255, 255), pos.center, max(9, pos.width // 2 + 3), 2)
            if self.show_overlays:
                self.screen.blit(self.small.render(device.get("label", device["id"])[:18], True, (205, 240, 250)), (pos.right + 3, pos.top))
        # Imported campaign devices use a distinct amber marker: these are
        # editable authored inventory records, not generic runtime switches.
        for i, device in enumerate(self.doc.get("authored_puzzle", {}).get("devices", [])):
            pos = screen_rect(float(device.get("x", 0)) - 9, float(device.get("y", 0)) - 9, 18, 18)
            pygame.draw.rect(self.screen, (238, 174, 76), pos, 2, border_radius=3)
            pygame.draw.circle(self.screen, (255, 224, 160), pos.center, max(2, pos.width // 5))
            if ("authored_puzzle_devices", i) in self.selected_items or self.selected == ("authored_puzzle_devices", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=4)
            if self.show_overlays:
                label = device.get("label", device.get("id", "device"))
                self.screen.blit(self.small.render(str(label)[:18], True, (255, 215, 150)), (pos.right + 3, pos.top))
        for i, c in enumerate(self.doc.get("collectibles", [])):
            pos = screen_rect(c["x"], c["y"], 24, 24)
            pygame.draw.circle(self.screen, (255, 218, 112), pos.center, max(5, pos.width//2))
            if ("collectibles", i) in self.selected_items or self.selected == ("collectibles", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(6, pos.width//2), 2)
        for i, d in enumerate(self.doc.get("decorations", [])):
            pos = screen_rect(d["x"], d["y"], 18, 24)
            pygame.draw.circle(self.screen, (82, 191, 157), pos.center, max(4, pos.width//2))
            if ("decorations", i) in self.selected_items or self.selected == ("decorations", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(5, pos.width//2), 2)
        start = screen_rect(self._required_doc_value("start")["x"], self._required_doc_value("start")["y"], 18, 26)
        pygame.draw.polygon(self.screen, (245, 245, 245), [start.topleft, (start.left+start.width, start.top+6), (start.left, start.bottom)])
        ex = self._required_doc_value("exit")
        pygame.draw.rect(self.screen, (114, 221, 193), screen_rect(ex["x"], ex["y"], ex["w"], ex["h"]), 2)
        boss = self.doc.get("boss")
        if boss:
            boss_id = boss.get("id", "")
            if boss_id not in self.boss_preview_cache:
                try: self.boss_preview_cache[boss_id] = self.boss_sprite_loader.preview(boss_id, 64)
                except (OSError, pygame.error, RuntimeError): self.boss_preview_cache[boss_id] = None
            sprite = self.boss_preview_cache[boss_id]
            boss_pos = screen_rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
            if sprite is not None: self.screen.blit(sprite, sprite.get_rect(center=boss_pos.center))
            else: pygame.draw.circle(self.screen, (173, 125, 218), boss_pos.center, 20, 3)
        if self.selected:
            selected_bounds = self.object_bounds(*self.selected)
            if selected_bounds and (self.selected[0] == "exit" or self.selected[0] in {"platforms", "hazards"}):
                left = canvas.left + (selected_bounds.left-self.camera_x)*self.zoom
                right = canvas.left + (selected_bounds.right-self.camera_x)*self.zoom
                top = canvas.top + (selected_bounds.top-self.camera_y)*self.zoom
                bottom = canvas.top + (selected_bounds.bottom-self.camera_y)*self.zoom
                handle_points = [(left,top),((left+right)/2,top),(right,top),(right,(top+bottom)/2),
                                 (right,bottom),((left+right)/2,bottom),(left,bottom),(left,(top+bottom)/2)]
                for hx, hy in handle_points:
                    pygame.draw.rect(self.screen, (250,250,250), pygame.Rect(hx-4,hy-4,8,8))
                if self.selected[0] == "platforms":
                    pygame.draw.circle(self.screen, (255, 215, 120), (round((left+right)/2), round(top-20)), 5)
        if self.placement_start and self.placement_end:
            left = canvas.left + (min(self.placement_start[0], self.placement_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.placement_start[1], self.placement_end[1])-self.camera_y)*self.zoom
            width = max(1, abs(self.placement_end[0]-self.placement_start[0])*self.zoom)
            height = max(1, abs(self.placement_end[1]-self.placement_start[1])*self.zoom)
            pygame.draw.rect(self.screen, (255, 255, 255), pygame.Rect(left, top, width, height), 2)
        if self.box_start and self.box_end:
            left = canvas.left + (min(self.box_start[0], self.box_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.box_start[1], self.box_end[1])-self.camera_y)*self.zoom
            width = abs(self.box_end[0]-self.box_start[0])*self.zoom
            height = abs(self.box_end[1]-self.box_start[1])*self.zoom
            pygame.draw.rect(self.screen, (150, 225, 255), pygame.Rect(left, top, width, height), 1)
        if self.show_overlays:
            self.screen.blit(self.small.render("Jump reach · camera viewport · patrol ranges · platform IDs", True, (240, 240, 210)), (canvas.left+8, canvas.top+8))
            cursor_x = canvas.left + (self.cursor_world[0]-self.camera_x)*self.zoom
            cursor_y = canvas.top + (self.cursor_world[1]-self.camera_y)*self.zoom
            pygame.draw.circle(self.screen, (180, 225, 245), (round(cursor_x), round(cursor_y)), max(1, round(200*self.zoom)), 1)
            pygame.draw.rect(self.screen, (180, 225, 245), (round(cursor_x-480*self.zoom), round(cursor_y-270*self.zoom), round(960*self.zoom), round(540*self.zoom)), 1)
            if self.doc.get("boss"):
                arena = next((p for p in reversed(self._required_doc_value("platforms")) if not p.get("one_way")), None)
                if arena:
                    arena_rect = screen_rect(arena["x"], arena["y"], arena["w"], 210)
                    pygame.draw.rect(self.screen, (255, 190, 130), arena_rect, 2)
        if self.show_minimap:
            mini = pygame.Rect(canvas.right-150, canvas.bottom-55, 140, 45)
            pygame.draw.rect(self.screen, (8, 20, 32), mini)
            scale = mini.width / max(1, self._required_doc_value("width"))
            y_scale = mini.height / max(1, self._required_doc_value("height"))
            for platform in self._required_doc_value("platforms"):
                pygame.draw.rect(self.screen, (210, 150, 120), (mini.x+platform["x"]*scale, mini.y+platform["y"]*y_scale, max(1,platform["w"]*scale), max(1,platform["h"]*y_scale)))
            view = pygame.Rect(mini.x+self.camera_x*scale, mini.y+self.camera_y*y_scale, max(2,canvas.width/self.zoom*scale), max(2,canvas.height/self.zoom*y_scale))
            pygame.draw.rect(self.screen, (240, 240, 240), view, 1)

    def _property_item(self):
        if not self.selected: return None
        key, index = self.selected
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            return devices[index] if index < len(devices) else None
        if key == "surface_profile":
            return self.doc.get("surface_profile")
        if isinstance(self.doc.get(key), list):
            return self.doc.get(key, [])[index] if index < len(self.doc.get(key, [])) else None
        return self.doc.get(key)

    def _reference_options(self, key: str, field: str) -> tuple[str, ...]:
        platforms = tuple(str(item.get("id")) for item in self.doc.get("platforms", [])
                          if isinstance(item, dict) and item.get("id"))
        devices = tuple(str(item.get("id")) for item in self.doc.get("puzzle_devices", [])
                        if isinstance(item, dict) and item.get("id"))
        objects = tuple(str(item.get("id")) for item in self.doc.get("movable_objects", [])
                        if isinstance(item, dict) and item.get("id"))
        if key == "enemies" and field == "platform":
            return platforms
        if key == "movable_fields" and field == "controller_id":
            return devices
        if key == "ecosystem_fields" and field == "source_id":
            return ("none", *devices)
        if key == "movable_fields" and field == "object_ids":
            return objects
        if key in {"movable_fields", "current_zones"} and field == "requires":
            return devices
        if key == "puzzle_devices" and field == "requires":
            return (*(item for item in devices if not self.selected or item != self._property_item().get("id")), *(f"object:{item}" for item in objects))
        return ()

    def _toggle_reference_option(self, field: str, option: str) -> None:
        if not self.selected:
            return
        key, _ = self.selected
        item = self._property_item()
        if not isinstance(item, dict):
            return
        current = item.get(field, [])
        if not isinstance(current, list):
            current = []
        if field == "object_ids":
            updated = [value for value in current if isinstance(value, str)]
            if option in updated:
                updated.remove(option)
            else:
                updated.append(option)
        else:
            updated = [dict(value) for value in current if isinstance(value, dict)]
            existing = next((entry for entry in updated if entry.get("id") == option), None)
            if existing is not None:
                updated.remove(existing)
            else:
                state: object = 1 if option.startswith("object:") else True
                updated.append({"id": option, "state": state})
        self.snapshot()
        item[field] = updated
        self.message = f"Updated {field} references"

    def _inspector_specs(self) -> list[tuple[str, str, object, str, tuple[str, ...]]]:
        enum_values = {
            "objective": ("reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"),
            "objective.target": ("badge", "powerup", "either"),
            "boss": ("none", *sorted(BOSS_IDS)),
            "id": tuple(sorted(BOSS_IDS)),
            "type": tuple(sorted(ENEMY_TYPES)),
            "power_up": ("sea-berry", "golden-krill", "bubble-shell", "double-shot"),
            "theme.style": ("coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"),
        }
        specs: list[tuple[str, str, object, str, tuple[str, ...]]] = []
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if not isinstance(item, dict): return specs
            for field, value in item.items():
                if field == "id" and key != "boss": continue
                kind, options = "text", ()
                reference_options = self._reference_options(key, field)
                if reference_options and field in {"object_ids", "requires"}:
                    kind, options = "refs", reference_options
                if isinstance(value, bool): kind = "bool"
                elif isinstance(value, (int, float)): kind = "number"
                elif key == "echo_surfaces" and field == "material":
                    kind, options = "enum", ("stone", "hollow", "absorbing")
                elif key == "ecosystem_fields" and field == "type":
                    kind, options = "enum", ("attract", "repel", "flee_light", "lure")
                elif key == "ecosystem_fields" and field == "falloff":
                    kind, options = "enum", ("linear", "smoothstep", "constant")
                elif field == "type": kind, options = "enum", enum_values["type"]
                elif field == "kind":
                    options = (("spikes", "vent") if key == "hazards" else
                               ("powerup", "life", "checkpoint", "badge") if key == "collectibles" else
                               tuple(_decoration_kinds()))
                    kind = "enum"
                elif field == "power_up": kind, options = "enum", enum_values["power_up"]
                elif field == "platform": kind, options = "enum", tuple(p["id"] for p in self._required_doc_value("platforms"))
                elif key == "movable_fields" and field == "controller_id":
                    kind, options = "enum", tuple(device["id"] for device in self.doc.get("puzzle_devices", []))
                elif key == "ecosystem_fields" and field == "source_id":
                    kind, options = "enum", ("none", *(device["id"] for device in self.doc.get("puzzle_devices", [])))
                elif field == "id" and key == "boss": kind, options = "enum", enum_values["id"]
                elif field in {"terrain", "trim", "accent", "detail"}: kind = "color"
                if key == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "movable_fields" and field in {"object_ids", "requires"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "ecosystem_fields" and field in {"center", "targets", "when"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "surface_profile" and field == "holes":
                    value = json.dumps(value, separators=(",", ":"))
                if key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                specs.append((field, field.replace("_", " ").title(), value, kind, options))
            return specs
        objective = self.doc.get("objective", {"type": "reach_exit"})
        specs.extend([
            ("name", "Name", self.doc.get("name", ""), "text", ()),
            ("author", "Author", self.doc.get("author", ""), "text", ()),
            ("description", "Description", self.doc.get("description", ""), "text", ()),
            ("width", "Width", self.doc.get("width", 4800), "number", ()),
            ("height", "Height", self.doc.get("height", 840), "number", ()),
            ("realm", "Realm", self.doc.get("realm", ""), "text", ()),
            ("objective", "Objective", objective.get("type", "reach_exit"), "enum", enum_values["objective"]),
        ])
        if self.doc.get("light_network") is not None:
            specs.append((
                "light_network", "Light Network (JSON)",
                json.dumps(self.doc.get("light_network", {}), separators=(",", ":")), "text", (),
            ))
        if objective.get("type") == "collect_n":
            specs.extend([
                ("objective.count", "Objective count", objective.get("count", 1), "number", ()),
                ("objective.target", "Objective target", objective.get("target", "either"), "enum", enum_values["objective.target"]),
            ])
        specs.append(("boss", "Boss", (self.doc.get("boss") or {}).get("id", "none"), "enum", enum_values["boss"]))
        for group, fields in (("background", ("top", "bottom")), ("theme", ("terrain", "trim", "accent", "detail"))):
            for field in fields:
                name = f"{group}.{field}"
                specs.append((name, name.replace(".", " ").title(), self.doc.get(group, {}).get(field, ""), "color", ()))
        specs.append(("theme.style", "Theme style", self._required_doc_value("theme").get("style", "coral"), "enum", enum_values["theme.style"]))
        authored = self.doc.get("authored_puzzle")
        if isinstance(authored, dict):
            for section in ("settings", "module_constants"):
                values = authored.get(section, {})
                if not isinstance(values, dict):
                    continue
                for setting_name, setting_value in sorted(values.items()):
                    field = f"authored_puzzle.{section}.{setting_name}"
                    label = f"{section[:-1].title()}: {setting_name}"
                    if isinstance(setting_value, bool):
                        kind = "bool"
                        display_value = setting_value
                    elif isinstance(setting_value, (int, float)):
                        kind = "number"
                        display_value = setting_value
                    elif isinstance(setting_value, (dict, list)):
                        kind = "text"
                        display_value = json.dumps(setting_value, separators=(",", ":"), sort_keys=True)
                    else:
                        kind = "text"
                        display_value = setting_value
                    specs.append((field, label, display_value, kind, ()))
        return specs

    def _set_inspector_value(self, field: str, value: object) -> None:
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if isinstance(item, dict):
                if key == "ecosystem_fields" and field == "source_id" and value == "none":
                    item[field] = None
                elif key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    try:
                        parsed = value if isinstance(value, list) else json.loads(str(value))
                    except (TypeError, json.JSONDecodeError):
                        self.message = "Dependencies must be a valid JSON array"
                        return
                    if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                        self.message = "Dependencies must be a JSON array of objects"
                        return
                    item[field] = parsed
                else:
                    item[field] = value
            return
        if field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.setdefault("authored_puzzle", {})
            authored.setdefault(section, {})[name] = value
        elif field.startswith("background.") or field.startswith("theme."):
            group, name = field.split(".", 1)
            self._required_doc_value(group)[name] = value
        elif field == "objective":
            previous = self.doc.get("objective", {})
            self.doc["objective"] = {"type": value}
            if value == "collect_n":
                self.doc.get("objective", {}).update({"count": previous.get("count", 1), "target": previous.get("target", "either")})
        elif field == "objective.count":
            self.doc.setdefault("objective", {})["count"] = int(value)
        elif field == "objective.target":
            self.doc.setdefault("objective", {})["target"] = value
        elif field == "boss":
            self.doc["boss"] = None if value == "none" else {"id": value}
        else:
            self.doc[field] = value

    def _inspector_step(self, field: str) -> float:
        if field in {"width", "height", "x", "y", "w", "h"}: return 10.0
        if field == "angle": return math.radians(5)
        if field == "scale": return 0.1
        return 1.0

    def _apply_inspector_value(self, field: str, value: object) -> None:
        previous_message = self.message
        if not self.selected and field == "light_network":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Light network must be valid JSON"
                return
            if not isinstance(parsed, dict):
                self.message = "Light network must be a JSON object"
                return
            value = parsed
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            self.message = "Authored puzzle devices are preserved read-only; use Convert to editable device."
            return
        if self.selected and self.selected[0] == "surface_profile" and field == "holes":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Surface openings must be valid JSON"
                return
            if not isinstance(parsed, list) or any(not isinstance(hole, dict) for hole in parsed):
                self.message = "Surface openings must be an array of opening objects"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{field} must be valid JSON"
                return
            if field == "bounds" and (not isinstance(parsed, list) or len(parsed) != 4):
                self.message = "Bounds must be [min_x,max_x,min_y,max_y]"
                return
            if field == "stops" and (not isinstance(parsed, list) or any(not isinstance(stop, list) or len(stop) != 2 for stop in parsed)):
                self.message = "Stops must be an array of [x,y] pairs"
                return
            if field == "field_response_tags" and (not isinstance(parsed, list) or any(not isinstance(tag, str) or not tag.strip() for tag in parsed)):
                self.message = "Field response tags must be an array of non-empty strings"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_fields" and field in {"object_ids", "requires"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{'Object IDs' if field == 'object_ids' else 'Field activation dependencies'} must be a valid JSON array"
                return
            if field == "object_ids":
                if not isinstance(parsed, list) or any(not isinstance(item, str) or not item.strip() for item in parsed):
                    self.message = "Object IDs must be an array of non-empty strings"
                    return
            elif not isinstance(parsed, list) or any(
                not isinstance(item, dict)
                or not isinstance(item.get("id"), str) or not item["id"].strip()
                or type(item.get("state", True)) not in (bool, int)
                for item in parsed
            ):
                self.message = 'Field activation dependencies must be an array of {"id","state"} objects'
                return
            value = parsed
        if self.selected and self.selected[0] in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Dependencies must be a valid JSON array"
                return
            if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                self.message = "Dependencies must be a JSON array of objects"
                return
            value = parsed
        self.snapshot()
        self._set_inspector_value(field, value)
        if self.message == previous_message:
            self.message = f"Updated {field}"

    def _adjust_inspector_number(self, field: str, delta: float) -> None:
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row is None: return
        value = float(row["value"]) + delta
        if field in {"width", "height", "w", "h", "objective.count"}: value = max(10 if field != "objective.count" else 1, value)
        if field == "scale": value = max(0.1, min(5.0, value))
        if field == "angle": value = max(-math.pi, min(math.pi, value))
        if field == "width": value = min(20000, value)
        if field == "height": value = min(2000, value)
        if field in {"x", "y"}: value = max(0, value)
        cast_value = int(round(value)) if isinstance(row["value"], int) else value
        self._apply_inspector_value(field, cast_value)

    def _open_inspector_popup(self, field: str, options: tuple[str, ...], kind: str) -> None:
        value = next((row["value"] for row in self.inspector_rows if row["field"] == field), None)
        self.inspector_popup = {"field": field, "options": options, "kind": kind,
                                "index": options.index(str(value)) if str(value) in options else 0, "scroll": 0}
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row:
            control = row["control"]
            self.inspector_popup_rect = pygame.Rect(control.x, control.bottom+2, max(120, control.width), min(180, max(1, len(options))*23+8))
        else:
            self.inspector_popup_rect = None

    def _choose_inspector_popup(self, index: int) -> None:
        if not self.inspector_popup: return
        options = self.inspector_popup["options"]
        if 0 <= index < len(options):
            if self.inspector_popup["kind"] == "refs":
                self._toggle_reference_option(self.inspector_popup["field"], options[index])
            else:
                self._apply_inspector_value(self.inspector_popup["field"], options[index])
        self.inspector_popup = None
        self.inspector_popup_rect = None

    def _handle_inspector_click(self, pos: tuple[int, int]) -> bool:
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            if rect.collidepoint(pos):
                if self.inspector_popup["kind"] == "color":
                    col = max(1, rect.width//26)
                    index = ((pos[1]-rect.y-4)//24)*col + (pos[0]-rect.x-4)//24
                else:
                    index = self.inspector_popup.get("scroll", 0) + (pos[1]-rect.y-4)//23
                self._choose_inspector_popup(index)
                return True
            self.inspector_popup = None
            self.inspector_popup_rect = None
        for index, row in enumerate(self.inspector_rows):
            if row["rect"].collidepoint(pos):
                self.inspector_focus_index = index
                field, kind = row["field"], row["kind"]
                if kind == "bool":
                    self._apply_inspector_value(field, not bool(row["value"]))
                elif kind == "enum":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "refs":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "color":
                    self._open_inspector_popup(field, ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8"), "color")
                elif kind == "number":
                    if row["minus"].collidepoint(pos): self._adjust_inspector_number(field, -self._inspector_step(field))
                    elif row["plus"].collidepoint(pos): self._adjust_inspector_number(field, self._inspector_step(field))
                    else:
                        self.inspector_drag = (field, pos[0], float(row["value"]))
                        self.inspector_drag_snapshotted = False
                else:
                    self.dialog = "property" if self.selected else "level"
                    self.dialog_text = f"{field}={row['value']}"
                return True
        return False

    def _activate_inspector_focus(self) -> None:
        row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
        if row is None: return
        if row["kind"] == "bool": self._apply_inspector_value(row["field"], not bool(row["value"]))
        elif row["kind"] in {"enum", "color", "refs"}:
            options = row["options"] if row["kind"] in {"enum", "refs"} else ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8")
            self._open_inspector_popup(row["field"], options, row["kind"])
        elif row["kind"] == "number":
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"
        else:
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"

    def _move_inspector_focus(self, delta: int) -> None:
        specs = self._inspector_specs()
        if not specs: self.inspector_focus_index = None; return
        if self.inspector_focus_index is None:
            self.inspector_focus_index = 0
        else:
            self.inspector_focus_index = (self.inspector_focus_index+delta) % len(specs)
        visible_height = max(0, self.screen.get_height()-330-158)
        top = self.inspector_focus_index*24
        if top < self.inspector_scroll: self.inspector_scroll = top
        elif top+24 > self.inspector_scroll+visible_height: self.inspector_scroll = max(0,top+24-visible_height)

    def reorder_draw_order(self, key: str, source_index: int, destination_index: int) -> None:
        if not isinstance(self.doc.get(key), list): return
        items = self.doc.get(key, [])
        if not (0 <= source_index < len(items) and 0 <= destination_index < len(items)) or source_index == destination_index: return
        self.snapshot()
        item = items.pop(source_index)
        if source_index < destination_index: destination_index -= 1
        destination_index = max(0,min(destination_index,len(items)))
        items.insert(destination_index, item)
        self.selected = (key, destination_index)
        self.selected_items = {self.selected}
        self.message = f"Reordered {key[:-1]} draw order"

    def _layer_items(self) -> list[tuple[str, int, dict]]:
        return [(key, index, obj) for key in ("platforms", "hazards", "decorations", "enemies", "collectibles")
                for index, obj in enumerate(self.doc.get(key, []))]

    def _move_layer_focus(self, delta: int) -> bool:
        items = self._layer_items()
        if not items:
            self.layer_focus_index = None
            self.layer_scroll = 0
            return False
        current = self.layer_focus_index
        self.layer_focus_index = 0 if current is None else (current + delta) % len(items)
        visible = max(1, (min(300, self.screen.get_height()-STATUS-120)-40)//24)
        if self.layer_focus_index < self.layer_scroll:
            self.layer_scroll = self.layer_focus_index
        elif self.layer_focus_index >= self.layer_scroll + visible:
            self.layer_scroll = self.layer_focus_index - visible + 1
        return True

    def _activate_layer_focus(self) -> bool:
        items = self._layer_items()
        if self.layer_focus_index is None or not 0 <= self.layer_focus_index < len(items):
            return False
        key, index, _ = items[self.layer_focus_index]
        self.selected = (key, index)
        self.selected_items = {self.selected}
        self.message = f"Selected {key[:-1]} from draw order"
        return True

    def _draw_layer_panel(self, sw: int, sh: int) -> None:
        self.layer_rows = []
        if not self.layer_panel_open: return
        rect = pygame.Rect(sw-INSPECTOR-210, 100, 200, min(300, sh-STATUS-120))
        pygame.draw.rect(self.screen, (18,30,47), rect, border_radius=6)
        pygame.draw.rect(self.screen, (128,191,205), rect, 1, border_radius=6)
        self.screen.blit(self.small.render("Draw order · ↑/↓ focus · Enter select · Esc close",True,(245,248,250)),(rect.x+8,rect.y+8))
        items = self._layer_items()
        visible = max(1,(rect.height-40)//24)
        self.layer_scroll = max(0,min(self.layer_scroll,max(0,len(items)-visible)))
        for row_index,(key,index,obj) in enumerate(items[self.layer_scroll:self.layer_scroll+visible]):
            y = rect.y+32+row_index*24
            row = pygame.Rect(rect.x+6,y,rect.width-12,22)
            absolute_index = self.layer_scroll + row_index
            if self.selected == (key,index): pygame.draw.rect(self.screen,(54,105,130),row,border_radius=3)
            elif self.layer_drag == (key,index): pygame.draw.rect(self.screen,(79,115,93),row,border_radius=3)
            if self.layer_focus_index == absolute_index:
                pygame.draw.rect(self.screen,(255,220,135),row,2,border_radius=3)
            label = str(obj.get("id",obj.get("kind",obj.get("type",key[:-1]))))
            self.screen.blit(self.small.render(f"{key[:-1]} · {label}"[:25],True,(225,233,238)),(row.x+5,row.y+4))
            self.layer_rows.append((row,key,index))
            if self.layer_drop_index == row_index and self.layer_drag:
                pygame.draw.line(self.screen,(255,220,135),(row.x,row.y),(row.right,row.y),2)
        if not items: self.screen.blit(self.small.render("No drawable objects",True,(190,205,215)),(rect.x+8,rect.y+40))

    def _draw_inspector(self, sw: int, sh: int) -> None:
        x = sw - INSPECTOR + 14
        self.boss_fix_rect = None
        self.inspector_rows = []
        self.screen.blit(self.font.render("Properties", True, (240, 244, 247)), (x, 56))
        self.screen.blit(self.small.render(self.doc.get("name", "Untitled"), True, (191, 213, 226)), (x, 84))
        self.screen.blit(self.small.render(f"World: {self._required_doc_value("width")} × {self._required_doc_value("height")}", True, (191, 213, 226)), (x, 104))
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            badge = self.small.render("PRESERVED · READ ONLY  |  Ctrl+E: convert simple device", True, (255, 205, 125))
            self.screen.blit(badge, (x, 132))
        if len(self.selected_items) > 1:
            self.screen.blit(self.small.render(f"{len(self.selected_items)} objects selected", True, (255, 220, 135)), (x, 132))
            actions = (("Align L", "left"), ("Align R", "right"), ("Align T", "top"),
                       ("Align B", "bottom"), ("Center X", "center-x"), ("Center Y", "center-y"),
                       ("Dist X", "dist-x"), ("Dist Y", "dist-y"))
            for index, (label, action) in enumerate(actions):
                row, col = divmod(index, 2)
                rect = pygame.Rect(x + col*108, 158 + row*30, 100, 24)
                pygame.draw.rect(self.screen, (49, 83, 105), rect, border_radius=4)
                self.screen.blit(self.small.render(label, True, (245, 248, 250)), (rect.x+8, rect.y+5))
        else:
            if self.selected:
                key, index = self.selected
                self.screen.blit(self.small.render(f"Selected: {key} {index+1}", True, (255, 220, 135)), (x, 132))
            else:
                self.screen.blit(self.small.render("Level properties · Ctrl+L", True, (255, 220, 135)), (x, 132))
            specs = self._inspector_specs()
            row_height = 24
            clip_rect = pygame.Rect(x, 158, INSPECTOR-28, max(0, sh-330-158))
            old_clip = self.screen.get_clip()
            self.screen.set_clip(clip_rect)
            for n, (field, label, value, kind, options) in enumerate(specs):
                y = 158+n*row_height-self.inspector_scroll
                if y < 158-row_height or y > sh-330: continue
                rect = pygame.Rect(x, y, INSPECTOR-28, 22)
                control = pygame.Rect(x+94, y+2, INSPECTOR-28-98, 18)
                selected = self.inspector_focus_index == n
                pygame.draw.rect(self.screen, (44, 66, 84) if selected else (38, 55, 73), rect, border_radius=3)
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label[:13], True, (210, 221, 229)), (x+5, y+4))
                minus = pygame.Rect(control.x, control.y, 18, 18)
                plus = pygame.Rect(control.right-18, control.y, 18, 18)
                if kind == "number":
                    pygame.draw.rect(self.screen, (62, 91, 112), minus, border_radius=3)
                    pygame.draw.rect(self.screen, (62, 91, 112), plus, border_radius=3)
                    self.screen.blit(self.small.render("−", True, (245,245,245)), (minus.x+5, minus.y+2))
                    self.screen.blit(self.small.render("+", True, (245,245,245)), (plus.x+5, plus.y+2))
                    text = f"{value:.2f}" if isinstance(value, float) else str(value)
                    self.screen.blit(self.small.render(text[:8], True, (250, 230, 170)), (minus.right+5, control.y+2))
                elif kind == "bool":
                    box = pygame.Rect(control.x+3, control.y+2, 14, 14)
                    pygame.draw.rect(self.screen, (225, 230, 232), box, 1, border_radius=2)
                    if value: pygame.draw.line(self.screen, (130, 225, 175), box.topleft, box.bottomright, 2)
                    self.screen.blit(self.small.render("On" if value else "Off", True, (235,240,245)), (box.right+7, control.y+2))
                elif kind == "enum":
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:12], True, (245, 235, 190)), (control.x+5, control.y+2))
                    self.screen.blit(self.small.render("▾", True, (220,230,240)), (control.right-14, control.y+1))
                elif kind == "color":
                    colour_rect = pygame.Rect(control.x+3, control.y+2, 24, 14)
                    try: pygame.draw.rect(self.screen, pygame.Color(str(value)), colour_rect)
                    except ValueError: pygame.draw.rect(self.screen, (120,120,120), colour_rect)
                    pygame.draw.rect(self.screen, (220,230,235), colour_rect, 1)
                    self.screen.blit(self.small.render(str(value)[:9], True, (235,240,245)), (colour_rect.right+5, control.y+2))
                else:
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:13], True, (245, 235, 190)), (control.x+5, control.y+2))
                self.inspector_rows.append({"rect": rect, "control": control, "minus": minus,
                                            "plus": plus, "field": field, "label": label,
                                            "kind": kind, "options": options, "value": value,
                                            "index": n})
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 1, border_radius=3)
            self.screen.set_clip(old_clip)
        if self.validation_visible:
            issues = validate_level(self.doc)
            y = max(450, sh - 270)
            self.screen.blit(self.font.render("Validation", True, (240, 244, 247)), (x, y))
            self.validation_fix_rect = None
            self.validation_fix_action = None
            start_problem = any(issue.severity == "error" and issue.object_id == "start"
                                and "supports the start position" in issue.message for issue in issues)
            selected_enemies = self.doc.get("enemies", [])
            enemy_problem = (
                self.selected is not None and self.selected[0] == "enemies"
                and 0 <= self.selected[1] < len(selected_enemies)
                and any(issue.severity == "error" and issue.object_id == selected_enemies[self.selected[1]].get("id")
                        and "references missing platform" in issue.message for issue in issues)
            )
            if start_problem or enemy_problem:
                self.validation_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                self.validation_fix_action = "start" if start_problem else "enemy"
                pygame.draw.rect(self.screen, (62, 112, 101), self.validation_fix_rect, border_radius=4)
                caption = "Fix start" if start_problem else "Attach enemy"
                self.screen.blit(self.small.render(caption, True, (250, 250, 245)),
                                 (self.validation_fix_rect.x+6, self.validation_fix_rect.y+5))
            if self.doc.get("boss") and any(
                issue.severity == "error" and (
                    "boss arena rule" in issue.message or "last non-one-way arena platform" in issue.message
                ) for issue in issues
            ):
                self.boss_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                pygame.draw.rect(self.screen, (62, 112, 101), self.boss_fix_rect, border_radius=4)
                self.screen.blit(self.small.render("Fix boss arena", True, (250, 250, 245)),
                                 (self.boss_fix_rect.x+6, self.boss_fix_rect.y+5))
            for i, issue in enumerate(issues[:8]):
                colour = (255, 150, 150) if issue.severity == "error" else (255, 220, 135)
                self.screen.blit(self.small.render(f"{'!' if issue.severity == 'error' else '△'} {str(issue)[:29]}", True, colour), (x, y+25+i*18))
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            pygame.draw.rect(self.screen, (17, 29, 43), rect, border_radius=4)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=4)
            if self.inspector_popup["kind"] == "color":
                for i, colour in enumerate(self.inspector_popup["options"]):
                    col, row = i%4, i//4
                    swatch = pygame.Rect(rect.x+6+col*28, rect.y+6+row*24, 22, 18)
                    pygame.draw.rect(self.screen, pygame.Color(colour), swatch)
                    if i == self.inspector_popup["index"]: pygame.draw.rect(self.screen, (255,255,255), swatch, 2)
            else:
                options = self.inspector_popup["options"]
                visible = max(1, (rect.height-8)//23)
                scroll = self.inspector_popup.get("scroll", 0)
                selected_refs: set[str] = set()
                if self.inspector_popup["kind"] == "refs" and self.selected:
                    current_item = self._property_item()
                    current_values = current_item.get(self.inspector_popup["field"], []) if isinstance(current_item, dict) else []
                    if self.inspector_popup["field"] == "object_ids":
                        selected_refs = {str(value) for value in current_values if isinstance(value, str)}
                    else:
                        selected_refs = {str(value.get("id")) for value in current_values
                                         if isinstance(value, dict) and value.get("id")}
                for i, option in enumerate(options[scroll:scroll+visible]):
                    row_y = rect.y+4+i*23
                    if scroll+i == self.inspector_popup["index"]:
                        pygame.draw.rect(self.screen, (54,105,130), (rect.x+3,row_y,rect.width-6,22), border_radius=3)
                    prefix = "✓ " if option in selected_refs else "  "
                    self.screen.blit(self.small.render((prefix + str(option))[:20], True, (242,247,250)), (rect.x+8,row_y+4))

    def reorder_selection(self, direction: str) -> bool:
        """Reorder selected objects within their own draw-order collections."""
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        grouped: dict[str, set[int]] = {}
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                grouped.setdefault(key, set()).add(index)
        if not grouped or direction not in {"front", "back", "forward", "backward"}:
            return False

        changes: dict[str, tuple[list[dict], set[int]]] = {}
        changed = False
        for key, indices in grouped.items():
            items = self.doc.get(key, [])
            reordered_items = list(items)
            selected_indices = set(indices)
            if direction in {"front", "back"}:
                moving = [items[index] for index in sorted(indices)]
                remaining = [item for index, item in enumerate(items) if index not in indices]
                if direction == "front":
                    reordered_items = remaining + moving
                    new_indices = set(range(len(remaining), len(items)))
                else:
                    reordered_items = moving + remaining
                    new_indices = set(range(len(moving)))
            elif direction == "forward":
                for index in range(len(reordered_items)-2, -1, -1):
                    if index in selected_indices and index+1 not in selected_indices:
                        reordered_items[index], reordered_items[index+1] = reordered_items[index+1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index+1)
                new_indices = selected_indices
            else:
                for index in range(1, len(reordered_items)):
                    if index in selected_indices and index-1 not in selected_indices:
                        reordered_items[index], reordered_items[index-1] = reordered_items[index-1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index-1)
                new_indices = selected_indices

            changed = changed or any(before is not after for before, after in zip(items, reordered_items))
            changes[key] = (reordered_items, new_indices)

        if not changed:
            return False
        self.snapshot()
        reordered: set[tuple[str, int]] = set()
        for key, (items, indices) in changes.items():
            self.doc.setdefault(key, [])[:] = items
            reordered.update((key, index) for index in indices)
        self.selected_items = reordered
        self.selected = min(reordered) if reordered else None
        self.message = {
            "front": "Moved selection to front",
            "back": "Moved selection to back",
            "forward": "Moved selection forward",
            "backward": "Moved selection backward",
        }[direction]
        return True

    def _context_actions(self) -> tuple[tuple[str, str], ...]:
        return (
            ("Duplicate", "duplicate"), ("Delete", "delete"),
            ("Bring to front", "front"), ("Send to back", "back"),
            ("Move forward", "forward"), ("Move backward", "backward"),
            ("Properties…", "properties"),
        )

    def _activate_context_item(self, index: int) -> None:
        actions = tuple(action for _, action in self._context_actions())
        if index < 0 or index >= len(actions): return
        action = actions[index]
        self.context_open = False
        if action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "properties": self.open_property_dialog()
        elif action in {"front", "back", "forward", "backward"}:
            self.reorder_selection(action)

    def _load_ui_scale(self) -> float:
        try:
            value = float(json.loads(self.settings_path.read_text(encoding="utf-8")).get("ui_scale", 1.0))
            return clamp_ui_scale(value)
        except (OSError, ValueError, TypeError, AttributeError):
            return 1.0

    def set_ui_scale(self, value: float) -> None:
        self.ui_scale = clamp_ui_scale(value)
        self.font = pygame.font.Font(None, round(22*self.ui_scale))
        self.small = pygame.font.Font(None, round(17*self.ui_scale))
        self.icon_cache.clear()
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.settings_path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"ui_scale": self.ui_scale}), encoding="utf-8")
            temporary.replace(self.settings_path)
        except OSError as error:
            self.message = f"Could not save UI scale: {error}"

    def _menu_definitions(self) -> dict[str, tuple[tuple[str, str], ...]]:
        return {
            "File": (("New", "new"), ("Open…", "open"), ("Save", "save"), ("Save As…", "save-as"), ("Import authored level…", "import"), ("Quit", "quit")),
            "Edit": (("Undo", "undo"), ("Redo", "redo"), ("Copy", "copy"), ("Cut", "cut"), ("Paste", "paste"), ("Duplicate", "duplicate"), ("Delete", "delete"), ("Select all", "select-all")),
            "View": (("Toggle grid", "grid"), ("Toggle snap", "snap"), ("Toggle overlays", "overlays"), ("Toggle mini-map", "minimap"), ("Validation panel", "validation")),
            "Level": (("Level properties…", "properties"), ("Jump to start", "home"), ("Jump to exit", "end")),
            "Play": (("Play-test", "play"), ("Play-test from cursor", "play-cursor")),
            "Help": (("Keyboard shortcuts", "help"),),
        }

    def _activate_menu_item(self, action: str) -> None:
        self.menu_open = None
        if action == "new": self._request_action("new")
        elif action == "open": self.open_dialog()
        elif action == "save": self.save()
        elif action == "save-as": self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
        elif action == "import": self.import_index = 0; self.dialog, self.dialog_text = "import", ""
        elif action == "quit": self._request_action("quit")
        elif action == "undo" and self.undo: self.doc = self.history.undo_document(self.doc); self.dirty = True
        elif action == "redo" and self.redo: self.doc = self.history.redo_document(self.doc); self.dirty = True
        elif action == "copy": self.copy_selection()
        elif action == "cut": self.copy_selection(); self.delete_selection()
        elif action == "paste": self.paste_selection()
        elif action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "select-all": self.select_all()
        elif action == "grid": self.show_grid = not self.show_grid
        elif action == "snap": self.snap = not self.snap
        elif action == "overlays": self.show_overlays = not self.show_overlays
        elif action == "minimap": self.show_minimap = not self.show_minimap
        elif action == "validation": self.validation_visible = not self.validation_visible
        elif action == "properties": self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
        elif action == "home": self.camera_x = max(0, self._required_doc_value("start")["x"]-200); self.camera_y = max(0, self._required_doc_value("start")["y"]-150)
        elif action == "end": self.camera_x = max(0, self._required_doc_value("exit")["x"]-200); self.camera_y = max(0, self._required_doc_value("exit")["y"]-150)
        elif action == "play": self.playtest()
        elif action == "play-cursor": self.playtest(from_cursor=True)
        elif action == "help": self.help_open = True

    def _draw_help(self, sw: int, sh: int) -> None:
        lines = (
            "EDITOR SHORTCUTS",
            "Ctrl+N New   Ctrl+O Open   Ctrl+S Save   Ctrl+Shift+S Save As",
            "Ctrl+I Import   Ctrl+Z/Y Undo/Redo   Ctrl+C/X/V Copy/Cut/Paste   Ctrl+D Duplicate",
            "Ctrl+A Select all   Delete Remove   Arrows Nudge · Shift=10× · Alt=1px",
            "G Grid   Shift+G Grid size   S Snap   +/-/0 Zoom   Wheel zooms to cursor",
            "Home Start   End Exit   I/J/K/L Cursor   Enter Place   Tab/Shift+Tab Cycle objects",
            "1–8 Palette groups   [ ] Cycle items   Ctrl+K Search palette   P Edit string property",
            "Shift-click multi-select   Drag empty canvas box-selects   Drag handles resizes",
            "Drag platforms/hazards/exit to size   Drag rotate knob (Shift = free angle)",
            "F5 Play-test   Shift+F5 cursor/checkpoint   F6 Validation   F7 Overlays   F8 Mini-map   F9 Draw order (↑/↓, Enter, Esc)",
            "Shift+A Align left   Shift+D Distribute horizontally   Inspector has more align actions",
            "PageUp/PageDown move selection in draw order · Right-click offers front/back/step actions",
            "Ctrl+Tab focuses inspector · Tab cycles fields · Arrows adjust · Space toggles · Enter selects",
            "F10 or Alt+letter opens menus · ↑/↓ navigate · Enter activate · Esc close",
            "Ctrl+Plus/Minus changes UI scale (saved); Ctrl+0 resets it",
            "F1 or ? Close this help   Esc Clear selection / return from test",
        )
        panel = pygame.Rect(60, 55, min(1120, sw - 120), min(590, sh - 90))
        pygame.draw.rect(self.screen, (18, 30, 47), panel, border_radius=10)
        pygame.draw.rect(self.screen, (128, 191, 205), panel, 2, border_radius=10)
        for index, line in enumerate(lines):
            self.screen.blit(self.small.render(line, True, (242, 247, 250)), (panel.x + 22, panel.y + 18 + index * 34))

    def _draw_level_thumbnail(self, filename: str, rect: pygame.Rect) -> None:
        cached = self.browser_thumbnail_cache.get(filename)
        if cached:
            surface, name, description = cached
            self.screen.blit(surface, rect)
            pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
            self.screen.blit(self.small.render(name[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
            self.screen.blit(self.small.render(description[:38],True,(195,210,220)),(rect.x,rect.bottom+23))
            return
        try:
            directory = Path(__file__).resolve().parents[2] / "custom_levels"
            doc = load_level(directory / filename)
        except (OSError, ValueError, TypeError, KeyError) as error:
            pygame.draw.rect(self.screen, (16, 25, 38), rect, border_radius=5)
            self.screen.blit(self.small.render(f"Preview unavailable: {str(error)[:28]}", True, (255,170,150)), (rect.x+8,rect.y+8))
            return
        surface = pygame.Surface(rect.size)
        try:
            top = pygame.Color(doc.get("background", {}).get("top", "#0b7189"))
            bottom = pygame.Color(doc.get("background", {}).get("bottom", "#43c6ac"))
        except ValueError:
            top, bottom = pygame.Color("#0b7189"), pygame.Color("#43c6ac")
        for y in range(rect.height):
            t = y/max(1,rect.height-1)
            colour = tuple(round(top[i]*(1-t)+bottom[i]*t) for i in range(3))
            pygame.draw.line(surface, colour, (0,y), (rect.width,y))
        margin = 8
        scale = min((rect.width-2*margin)/max(1,doc["width"]), (rect.height-2*margin)/max(1,doc["height"]))
        world_w, world_h = doc["width"]*scale, doc["height"]*scale
        ox, oy = (rect.width-world_w)/2, (rect.height-world_h)/2
        def box(x: float, y: float, w: float, h: float) -> pygame.Rect:
            return pygame.Rect(round(ox+x*scale),round(oy+y*scale),max(1,round(w*scale)),max(1,round(h*scale)))
        try: terrain = pygame.Color(doc.get("theme",{}).get("terrain","#a94f54"))
        except ValueError: terrain = pygame.Color("#a94f54")
        for platform in doc.get("platforms",[]): pygame.draw.rect(surface,terrain,box(platform["x"],platform["y"],platform["w"],platform["h"]))
        for hazard in doc.get("hazards",[]): pygame.draw.rect(surface,(235,100,100),box(hazard["x"],hazard["y"],hazard["w"],hazard["h"]))
        for enemy in doc.get("enemies",[]): pygame.draw.circle(surface,(235,145,120),box(enemy["x"],enemy["y"],24,24).center,max(2,round(5*scale)))
        for item in doc.get("collectibles",[]): pygame.draw.circle(surface,(255,220,120),box(item["x"],item["y"],18,18).center,max(2,round(4*scale)))
        exit_box = doc["exit"]
        pygame.draw.rect(surface,(110,245,190),box(exit_box["x"],exit_box["y"],exit_box["w"],exit_box["h"]),1)
        start = doc["start"]
        pygame.draw.circle(surface,(130,210,255),box(start["x"],start["y"],12,12).center,max(2,round(4*scale)))
        self.browser_thumbnail_cache[filename] = (surface.copy(), doc.get("name",filename), doc.get("description",""))
        self.screen.blit(surface,rect)
        pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
        self.screen.blit(self.small.render(doc.get("name",filename)[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
        self.screen.blit(self.small.render(doc.get("description","")[:38],True,(195,210,220)),(rect.x,rect.bottom+23))

    def _draw_dialog(self, sw: int, sh: int) -> None:
        height = 430 if self.dialog == "import" else 360 if self.dialog == "open" else 340 if self.dialog in {"recover", "delete_references"} else 180 if self.dialog in {"unsaved", "rename", "delete_confirm"} else 150
        rect = pygame.Rect(sw//2-250, sh//2-height//2, 500, height)
        pygame.draw.rect(self.screen, (23, 35, 51), rect, border_radius=8)
        pygame.draw.rect(self.screen, (128, 191, 205), rect, 2, border_radius=8)
        heading = "Recover autosave · ↑/↓ choose · Enter recover · Esc skip" if self.dialog == "recover" else (
            "Open custom level · ↑/↓ choose · Enter open · type a filename" if self.dialog == "open" else (
            "Unsaved changes · S Save · D Discard · C Cancel" if self.dialog == "unsaved" else
            "Rename selected level · Enter confirms" if self.dialog == "rename" else
            "Delete selected level? Type yes and press Enter" if self.dialog == "delete_confirm" else
            "Referenced objects · D detach and delete · C cancel" if self.dialog == "delete_references" else
            "Delete this recovery copy? Type yes and press Enter" if self.dialog == "recovery_delete_confirm" else
            "Remove recovery copies older than 30 days? Type yes" if self.dialog == "recovery_cleanup_confirm" else
            "Import campaign level number (1–21)" if self.dialog == "import" else
            "Edit property as field=value" if self.dialog == "property" else
            "Edit level property as field=value" if self.dialog == "level" else
            "Save as · enter filename"
        ))
        self.screen.blit(self.font.render(heading, True, (245,245,245)), (rect.x+18, rect.y+16))
        if self.dialog == "import":
            summaries = self._campaign_import_summaries()
            visible_start = max(0, min(self.import_index - 8, 20))
            for row, index in enumerate(range(visible_start, min(21, visible_start + 16))):
                item = summaries[index]
                colour = (255, 225, 145) if index == self.import_index else (210, 225, 235)
                marker = "› " if index == self.import_index else "  "
                line = f"{marker}{index + 1:02d}. {item['realm']} · {item['name']}"
                row_rect = pygame.Rect(rect.x+18, rect.y+44+row*16, rect.width-36, 16)
                if index == self.import_index:
                    pygame.draw.rect(self.screen, (95, 145, 170), row_rect, 1, border_radius=2)
                self.screen.blit(self.small.render(line[:62], True, colour), (rect.x+22, rect.y+48+row*16))
            selected = summaries[self.import_index]
            self.screen.blit(self.small.render(f"Preserved: {selected['preserved'][:62]}", True, (255, 205, 130)), (rect.x+22, rect.bottom-74))
            self.screen.blit(self.small.render(f"Editable now: {selected['editable'][:62]}", True, (155, 225, 195)), (rect.x+22, rect.bottom-56))
        elif self.dialog == "open":
            for visible_index, name in enumerate(self.browser_entries[self.browser_scroll:self.browser_scroll+10]):
                index = self.browser_scroll+visible_index
                colour = (255, 220, 135) if index == self.browser_index else (210, 221, 229)
                self.screen.blit(self.small.render(name[:35], True, colour), (rect.x+22, rect.y+52+visible_index*22))
            if self.browser_entries:
                self._draw_level_thumbnail(self.browser_entries[self.browser_index], pygame.Rect(rect.x+270,rect.y+52,210,145))
            if not self.browser_entries:
                self.screen.blit(self.small.render("No saved levels yet. Type a new filename below to open by name.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
        elif self.dialog == "delete_references":
            for index, dependent in enumerate(self.pending_delete_dependents[:8]):
                self.screen.blit(self.small.render(dependent[:62], True, (255, 210, 145)),
                                 (rect.x+22, rect.y+52+index*22))
        elif self.dialog == "recover":
            for index, candidate in enumerate(self.recovery_candidates[:8]):
                colour = (255, 220, 135) if index == self.recovery_index else (210, 221, 229)
                self.screen.blit(self.small.render(candidate.name[:58], True, colour), (rect.x+22, rect.y+52+index*24))
            if not self.recovery_candidates:
                self.screen.blit(self.small.render("No recovery files were found.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
            self.screen.blit(self.small.render("Delete removes one · C cleans copies older than 30 days",True,(190,205,215)),(rect.x+22,rect.y+265))
        input_modes = {"save", "open", "rename", "delete_confirm", "recovery_delete_confirm", "recovery_cleanup_confirm", "property", "level", "property_text", "level_text"}
        if self.dialog in input_modes:
            input_rect = pygame.Rect(rect.x+18, rect.bottom-54, rect.width-36, 36)
            pygame.draw.rect(self.screen, (10, 18, 29), input_rect, border_radius=4)
            pygame.draw.rect(self.screen, (255, 218, 92), input_rect, 2, border_radius=4)
            label = f"{self.dialog_field}: " if self.dialog in {"property_text", "level_text"} else ""
            prefix = self.font.render(label, True, (180, 205, 220))
            self.screen.blit(prefix, (rect.x+26, rect.bottom-46))
            start, end = self._dialog_selection()
            text_surface = self.font.render(self.dialog_text, True, (255,255,255))
            if end > start:
                left = self.font.size(self.dialog_text[:start])[0]
                width = max(2, self.font.size(self.dialog_text[start:end])[0])
                pygame.draw.rect(self.screen, (55, 105, 145), (rect.x+26+prefix.get_width()+left, rect.bottom-46, width, 22))
            self.screen.blit(text_surface, (rect.x+26+prefix.get_width(), rect.bottom-46))
            caret_x = rect.x+26+prefix.get_width()+self.font.size(self.dialog_text[:self.dialog_cursor])[0]
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, rect.bottom-48), (caret_x, rect.bottom-28), 2)
        if self.dialog in {"property_text", "level_text"}:
            hint = "Ctrl+A select · Ctrl+C/X/V copy/cut/paste · Shift+arrows select · Tab changes level field"
            self.screen.blit(self.small.render(hint, True, (175, 205, 220)), (rect.x+20, rect.bottom-78))

    def handle(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.mod & pygame.KMOD_CTRL and event.key == pygame.K_o:
                self.open_dialog()
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focus_index is None:
                self.space_pan_held = True
                return
        if event.type == pygame.QUIT:
            if self.dirty: self._request_action("quit")
            else: self.running = False
        elif self.dialog and event.type == pygame.KEYDOWN:
            if self.dialog == "delete_references":
                if event.key == pygame.K_d:
                    self._delete_selection_now(self.pending_delete_targets, detach=True)
                elif event.key in (pygame.K_c, pygame.K_ESCAPE):
                    self.pending_delete_targets.clear()
                    self.pending_delete_dependents.clear()
                    self.dialog = ""
                return
            if self.dialog == "unsaved":
                if event.key == pygame.K_s: self._resolve_unsaved("s")
                elif event.key == pygame.K_d: self._resolve_unsaved("d")
                elif event.key in (pygame.K_c, pygame.K_ESCAPE): self._resolve_unsaved("c")
                return
            if self.dialog == "open" and event.key == pygame.K_F2 and self.browser_entries:
                self.dialog = "rename"
                self.dialog_text = self.browser_entries[self.browser_index]
                return
            if self.dialog == "open" and event.key == pygame.K_DELETE and self.browser_entries:
                self.dialog = "delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_DELETE and self.recovery_candidates:
                self.dialog = "recovery_delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_c:
                self.dialog = "recovery_cleanup_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "import" and event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                self.import_index = (self.import_index + delta) % 21
            elif self.dialog in {"property_text", "level_text"} and self._dialog_key(event):
                return
            elif event.key == pygame.K_ESCAPE:
                self.dialog = ""
                self.dialog_field = ""
                self.dialog_anchor = None
                pygame.key.stop_text_input()
                if self.save_then_continue: self.save_then_continue = False; self.pending_action = None
            elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.dialog_text = ""
            elif self.dialog == "open" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.browser_entries:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.browser_index = (self.browser_index + delta) % len(self.browser_entries)
                    self.browser_scroll = max(0,min(self.browser_scroll,self.browser_index))
                    if self.browser_index >= self.browser_scroll+10: self.browser_scroll = self.browser_index-9
            elif self.dialog == "recover" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.recovery_candidates:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.recovery_index = (self.recovery_index + delta) % len(self.recovery_candidates)
            elif event.key == pygame.K_RETURN: self.finish_dialog()
            elif event.key == pygame.K_BACKSPACE: self.dialog_text = self.dialog_text[:-1]
            elif event.unicode and event.unicode.isprintable() and self.dialog not in {"property_text", "level_text"}:
                self.dialog_text += event.unicode
                self.dialog_cursor = len(self.dialog_text)
            return
        elif event.type == pygame.TEXTINPUT and self.dialog in {"property_text", "level_text"}:
            self._dialog_insert_text(event.text)
            return
        elif event.type == pygame.TEXTINPUT and self.palette_search_focus:
            self.palette_search += event.text
            entries = self.filtered_palette()
            self.palette_focus_tool = entries[0][1] if entries else None
            return
        elif event.type == pygame.KEYDOWN:
            mods = getattr(event, "mod", pygame.key.get_mods())
            if self.inspector_popup:
                options = self.inspector_popup["options"]
                if event.key == pygame.K_ESCAPE:
                    self.inspector_popup = None; self.inspector_popup_rect = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                    self.inspector_popup["index"] = (self.inspector_popup["index"]+delta) % max(1,len(options))
                    if self.inspector_popup["kind"] in {"enum", "refs"}:
                        visible = max(1,(self.inspector_popup_rect.height-8)//23)
                        index = self.inspector_popup["index"]
                        scroll = self.inspector_popup.get("scroll",0)
                        if index < scroll: self.inspector_popup["scroll"] = index
                        elif index >= scroll+visible: self.inspector_popup["scroll"] = index-visible+1
                elif event.key == pygame.K_RETURN: self._choose_inspector_popup(self.inspector_popup["index"])
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_TAB:
                self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1)
                return
            if self.inspector_focus_index is not None:
                row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
                if event.key == pygame.K_ESCAPE: self.inspector_focus_index = None; return
                if event.key == pygame.K_TAB:
                    self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1); return
                if row and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key == pygame.K_LEFT else 1
                    if row["kind"] == "number": self._adjust_inspector_number(row["field"],delta*self._inspector_step(row["field"]))
                    elif row["kind"] == "enum" and row["options"]:
                        current = str(row["value"]); index = row["options"].index(current) if current in row["options"] else 0
                        self._apply_inspector_value(row["field"],row["options"][(index+delta)%len(row["options"])])
                    return
                if row and event.key == pygame.K_SPACE and row["kind"] == "bool":
                    self._apply_inspector_value(row["field"],not bool(row["value"])); return
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self._activate_inspector_focus(); return
            if self.context_open:
                if event.key == pygame.K_ESCAPE: self.context_open = False
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.context_index = (self.context_index + (-1 if event.key == pygame.K_UP else 1)) % len(self._context_actions())
                elif event.key == pygame.K_RETURN: self._activate_context_item(self.context_index)
                return
            if self.menu_open:
                items = self._menu_definitions()[self.menu_open]
                if event.key == pygame.K_ESCAPE: self.menu_open = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.menu_index = (self.menu_index + (-1 if event.key == pygame.K_UP else 1)) % len(items)
                elif event.key == pygame.K_RETURN: self._activate_menu_item(items[self.menu_index][1])
                return
            if self.layer_panel_open:
                if event.key == pygame.K_ESCAPE:
                    self.layer_panel_open = False
                    self.layer_focus_index = None
                    return
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    self._move_layer_focus(-1 if event.key == pygame.K_UP else 1)
                    return
                if event.key == pygame.K_RETURN:
                    self._activate_layer_focus()
                    return
            if event.key == pygame.K_F10:
                self.menu_open = "File" if self.menu_open is None else None
                self.menu_index = 0
                return
            if mods & pygame.KMOD_ALT:
                menu_key = {pygame.K_f: "File", pygame.K_e: "Edit", pygame.K_v: "View", pygame.K_l: "Level", pygame.K_p: "Play", pygame.K_h: "Help"}.get(event.key)
                if menu_key:
                    self.menu_open = menu_key
                    self.menu_index = 0
                    return
            if self.palette_search_focus:
                if event.key == pygame.K_ESCAPE:
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.key == pygame.K_RETURN:
                    entries = self.filtered_palette()
                    if entries:
                        self.tool = entries[0][1]
                        self.palette_focus_tool = self.tool
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.palette_search = ""
                elif event.key == pygame.K_BACKSPACE: self.palette_search = self.palette_search[:-1]
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_s and mods & pygame.KMOD_SHIFT:
                self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.set_ui_scale(self.ui_scale+0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_MINUS: self.set_ui_scale(self.ui_scale-0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_0: self.set_ui_scale(1.0)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_s: self.save()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_o: self.open_dialog()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_i:
                self.import_index = 0
                self.dialog = "import"
                self.dialog_text = ""
                pygame.key.stop_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_n:
                self._request_action("new")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_l:
                self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_k:
                self.palette_search_focus = True
                self.inspector_focus_index = None
                pygame.key.start_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_z and self.undo:
                self.redo.append(copy.deepcopy(self.doc)); self.doc = self.undo.pop(); self.dirty = True
            elif (mods & pygame.KMOD_CTRL and event.key == pygame.K_y or
                  mods & pygame.KMOD_CTRL and mods & pygame.KMOD_SHIFT and event.key == pygame.K_z) and self.redo:
                self.undo.append(copy.deepcopy(self.doc)); self.doc = self.redo.pop(); self.dirty = True
            elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_a:
                self.select_all()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_c:
                self.copy_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_x:
                self.copy_selection(); self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_v:
                self.paste_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_d:
                self.duplicate_selection()
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_UP, pygame.K_DOWN) and self.selected:
                delta = -1 if event.key == pygame.K_UP else 1
                destination = self.selected[1] + delta if delta < 0 else self.selected[1] + 2
                self.reorder_draw_order(self.selected[0], self.selected[1], destination)
            elif event.key in (pygame.K_i, pygame.K_j, pygame.K_k, pygame.K_l):
                step = self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_j else step if event.key == pygame.K_l else 0
                dy = -step if event.key == pygame.K_i else step if event.key == pygame.K_k else 0
                cursor_x = max(0.0, min(float(self._required_doc_value("width")), self.cursor_world[0] + dx))
                cursor_y = max(0.0, min(float(self._required_doc_value("height")), self.cursor_world[1] + dy))
                self.cursor_world = (cursor_x, cursor_y)
                canvas = pygame.Rect(SIDEBAR, 42, self.screen.get_width()-SIDEBAR-INSPECTOR, self.screen.get_height()-STATUS-42)
                screen_x = SIDEBAR + (cursor_x-self.camera_x)*self.zoom
                screen_y = 42 + (cursor_y-self.camera_y)*self.zoom
                if screen_x < canvas.left+32: self.camera_x = max(0.0, cursor_x-32/self.zoom)
                elif screen_x > canvas.right-32: self.camera_x = min(self._required_doc_value("width"), cursor_x-(canvas.width-32)/self.zoom)
                if screen_y < canvas.top+32: self.camera_y = max(0.0, cursor_y-32/self.zoom)
                elif screen_y > canvas.bottom-32: self.camera_y = min(self._required_doc_value("height"), cursor_y-(canvas.height-32)/self.zoom)
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                step = 1 if mods & pygame.KMOD_ALT else self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_LEFT else step if event.key == pygame.K_RIGHT else 0
                dy = -step if event.key == pygame.K_UP else step if event.key == pygame.K_DOWN else 0
                self.nudge_selection(dx, dy)
            elif event.key == pygame.K_PAGEUP:
                self.reorder_selection("forward")
            elif event.key == pygame.K_PAGEDOWN:
                self.reorder_selection("backward")
            elif event.key == pygame.K_TAB:
                self.cycle_selection(reverse=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_RETURN:
                self.place(self.cursor_world)
            elif event.key == pygame.K_s and not (mods & pygame.KMOD_CTRL):
                self.snap = not self.snap
            elif event.key == pygame.K_HOME:
                self.camera_x = max(0, self._required_doc_value("start")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("start")["y"] - 150)
            elif event.key == pygame.K_END:
                self.camera_x = max(0, self._required_doc_value("exit")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("exit")["y"] - 150)
            elif event.key == pygame.K_p and self.selected:
                self.open_property_dialog()
            elif event.key == pygame.K_g and mods & pygame.KMOD_SHIFT:
                self.grid = {10: 20, 20: 40, 40: 80, 80: 10}[self.grid]
            elif event.key == pygame.K_g: self.show_grid = not self.show_grid
            elif event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.zoom = min(2.0, self.zoom * 1.15)
            elif event.key == pygame.K_MINUS: self.zoom = max(.25, self.zoom / 1.15)
            elif event.key == pygame.K_0: self.zoom = 1.0
            elif event.key == pygame.K_F1 or event.unicode == "?": self.help_open = not self.help_open
            elif event.key == pygame.K_F5: self.playtest(from_cursor=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_F6: self.validation_visible = not self.validation_visible
            elif event.key == pygame.K_F7: self.show_overlays = not self.show_overlays
            elif event.key == pygame.K_F8: self.show_minimap = not self.show_minimap
            elif event.key == pygame.K_F9:
                self.layer_panel_open = not self.layer_panel_open
                if self.layer_panel_open:
                    self.palette_search_focus = False
                    self.inspector_focus_index = None
                    self.layer_focus_index = 0 if self._layer_items() else None
                else:
                    self.layer_focus_index = None
            elif pygame.K_1 <= event.key <= pygame.K_8:
                self.palette_group = event.key - pygame.K_1
                self.palette_scroll = 0
                entries = self.filtered_palette()
                self.palette_focus_tool = entries[0][1] if entries else None
                if self.palette_focus_tool: self.tool = self.palette_focus_tool
            elif event.key == pygame.K_LEFTBRACKET:
                self._cycle_palette_tool(-1)
            elif event.key == pygame.K_RIGHTBRACKET:
                self._cycle_palette_tool(1)
            elif event.key == pygame.K_a and mods & pygame.KMOD_SHIFT: self.align_selection("left")
            elif event.key == pygame.K_d and mods & pygame.KMOD_SHIFT: self.distribute_selection("x")
            elif event.key == pygame.K_ESCAPE:
                self.selected = None
                self.selected_items.clear()
        elif event.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x < SIDEBAR:
                max_scroll = max(0, len(self.filtered_palette()) * 27 - (self.screen.get_height() - STATUS - 110))
                self.palette_scroll = max(0, min(max_scroll, self.palette_scroll - event.y * 54))
            elif self.layer_panel_open and pygame.Rect(self.screen.get_width()-INSPECTOR-210,100,200,min(300,self.screen.get_height()-STATUS-120)).collidepoint((mouse_x,mouse_y)):
                count = sum(len(self.doc.get(key,[])) for key in ("platforms","hazards","decorations","enemies","collectibles"))
                visible = max(1,(min(300,self.screen.get_height()-STATUS-120)-40)//24)
                self.layer_scroll = max(0,min(max(0,count-visible),self.layer_scroll-event.y))
            elif mouse_x >= self.screen.get_width()-INSPECTOR and mouse_y >= 150:
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint((mouse_x,mouse_y)) and self.inspector_popup["kind"] == "enum":
                    visible = max(1, (self.inspector_popup_rect.height-8)//23)
                    maximum = max(0, len(self.inspector_popup["options"])-visible)
                    self.inspector_popup["scroll"] = max(0, min(maximum, self.inspector_popup.get("scroll",0)-event.y))
                else:
                    visible_height = max(0, self.screen.get_height()-330-158)
                    maximum = max(0, len(self._inspector_specs())*24-visible_height)
                    self.inspector_scroll = max(0, min(maximum, self.inspector_scroll-event.y*30))
            elif pygame.key.get_mods() & pygame.KMOD_CTRL:
                self.camera_x = max(0, self.camera_x - event.y * 80)
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT:
                self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.y * 80))
            else:
                anchor_x = self.camera_x + (mouse_x - SIDEBAR) / self.zoom
                anchor_y = self.camera_y + (mouse_y - 42) / self.zoom
                self.zoom = max(.25, min(2.0, self.zoom * (1.12 if event.y > 0 else .89)))
                self.camera_x = max(0, anchor_x - (mouse_x - SIDEBAR) / self.zoom)
                self.camera_y = max(0, anchor_y - (mouse_y - 42) / self.zoom)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.space_pan_held and SIDEBAR <= event.pos[0] < self.screen.get_width() - INSPECTOR and event.pos[1] >= 42:
                self.drag_start = event.pos
                return
            if event.button == 1 and self.layer_panel_open:
                for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                    if row_rect.collidepoint(event.pos):
                        self.layer_focus_index = self.layer_scroll + row_index
                        self.layer_drag = (key,index)
                        self.layer_drop_index = row_index
                        self.layer_drop_target = (key,index)
                        return
            if event.button == 1 and self.inspector_popup and self.inspector_popup_rect and not self.inspector_popup_rect.collidepoint(event.pos):
                self.inspector_popup = None
                self.inspector_popup_rect = None
            if event.button == 1 and not (event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73):
                if self.palette_search_focus:
                    pygame.key.stop_text_input()
                self.palette_search_focus = False
            if event.button == 1 and self.context_open:
                x, y = self.context_pos
                context_height = len(self._context_actions()) * 25 + 8
                rect = pygame.Rect(min(self.screen.get_width()-170, x), min(self.screen.get_height()-context_height-6, y), 160, context_height)
                if rect.collidepoint(event.pos):
                    self.context_index = max(0, min(len(self._context_actions())-1, (event.pos[1]-rect.y-4)//25))
                    self._activate_context_item(self.context_index)
                    return
                self.context_open = False
            if event.button == 1 and self.menu_open:
                menu_x = {"File":12,"Edit":70,"View":126,"Level":188,"Play":254,"Help":312}[self.menu_open]-5
                menu_rect = pygame.Rect(menu_x, 42, 190, len(self._menu_definitions()[self.menu_open])*25+8)
                top_menu = event.pos[1] < 42 and any(x-5 <= event.pos[0] <= x+50 for x in (12,70,126,188,254,312))
                if not top_menu and not menu_rect.collidepoint(event.pos): self.menu_open = None
            if event.button == 3:
                self.context_open = False
            if event.button == 3 and SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                target = self.hit_test(self.world_pos(event.pos))
                self.selected = target
                self.selected_items = {target} if target else set()
                if target:
                    self.context_open = True
                    self.context_pos = event.pos
                    self.context_index = 0
                return
            if event.button == 1 and event.pos[1] < 42:
                menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
                clicked = next((name for name, x in menu_positions.items() if x-5 <= event.pos[0] <= x+50), None)
                if clicked:
                    self.menu_open = None if self.menu_open == clicked else clicked
                    self.menu_index = 0
            elif event.button == 1 and self.menu_open and 42 <= event.pos[1] < 42+len(self._menu_definitions()[self.menu_open])*25+8 and {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]-5 <= event.pos[0] <= {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]+185:
                index = (event.pos[1]-46)//25
                items = self._menu_definitions()[self.menu_open]
                if 0 <= index < len(items): self._activate_menu_item(items[index][1])
            elif event.button == 1 and event.pos[0] >= self.screen.get_width()-INSPECTOR:
                x = self.screen.get_width()-INSPECTOR+14
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint(event.pos):
                    self._handle_inspector_click(event.pos)
                    return
                if self.boss_fix_rect and self.boss_fix_rect.collidepoint(event.pos):
                    self.fix_boss_arena()
                elif getattr(self, "validation_fix_rect", None) and self.validation_fix_rect.collidepoint(event.pos):
                    if self.validation_fix_action == "start":
                        self.fix_start_onto_platform()
                    elif self.validation_fix_action == "enemy":
                        self.fix_enemy_platform()
                elif len(self.selected_items) > 1 and 158 <= event.pos[1] < 278:
                    actions = ("left", "right", "top", "bottom", "center-x", "center-y", "dist-x", "dist-y")
                    index = (event.pos[1]-158)//30*2 + (1 if event.pos[0] >= x+108 else 0)
                    if 0 <= index < len(actions):
                        action = actions[index]
                        self.distribute_selection(action[-1] if action.startswith("dist-") else "x") if action.startswith("dist-") else self.align_selection(action)
                elif self.validation_visible and event.pos[1] >= max(450, self.screen.get_height()-270):
                    issue_index = (event.pos[1] - max(450, self.screen.get_height()-270) - 25) // 18
                    issues = validate_level(self.doc)
                    if 0 <= issue_index < min(8, len(issues)):
                        issue = issues[issue_index]
                        self.selected = self._selection_for_issue(issue.object_id)
                        self.selected_items = {self.selected} if self.selected else set()
                        bounds = self.object_bounds(*self.selected) if self.selected else None
                        if bounds:
                            self.camera_x = max(0, bounds.centerx - 250)
                            self.camera_y = max(0, bounds.centery - 180)
                else:
                    self._handle_inspector_click(event.pos)
            elif event.button == 1:
                if event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73:
                    self.palette_search_focus = True
                    self.palette_scroll = 0
                elif event.pos[0] < SIDEBAR and event.pos[1] >= 100:
                    self.palette_search_focus = False
                    self.hovered_tool = None
                    idx = (event.pos[1] - 104 + self.palette_scroll) // 27
                    entries = self.filtered_palette()
                    if 0 <= idx < len(entries):
                        self.tool = entries[idx][1]
                        self.palette_focus_tool = self.tool
                elif SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                    self.palette_search_focus = False
                    if self.show_minimap:
                        mini = pygame.Rect(self.screen.get_width()-INSPECTOR-150, self.screen.get_height()-STATUS-55, 140, 45)
                        if mini.collidepoint(event.pos):
                            self.camera_x = max(0, min(self._required_doc_value("width"), (event.pos[0]-mini.x)/mini.width*self._required_doc_value("width")))
                            self.camera_y = max(0, min(self._required_doc_value("height"), (event.pos[1]-mini.y)/mini.height*self._required_doc_value("height")))
                            return
                    world = self.world_pos(event.pos)
                    self.cursor_world = world
                    if self.tool == "pan":
                        self.drag_start = event.pos
                    elif self.tool == "erase":
                        target = self.hit_test(world)
                        self.selected = target
                        self.selected_items = {target} if target else set()
                        self.delete_selection()
                    elif self.tool in {"platform", "one_way", "slope", "spikes", "vent", "exit"}:
                        self.placement_start = world
                        self.placement_end = world
                    elif self.tool == "select":
                        self.palette_search_focus = False
                        handle = self.resize_handle_at(event.pos) if self.selected else None
                        if handle and self.selected:
                            bounds = self.object_bounds(*self.selected)
                            self.resize_state = (self.selected, handle, bounds.copy(), world)
                            self.resize_snapshotted = False
                            self.drag_world = None
                            return
                        target = self.hit_test(world)
                        mods = pygame.key.get_mods()
                        if mods & pygame.KMOD_SHIFT and target:
                            if target in self.selected_items:
                                self.selected_items.remove(target)
                            else:
                                self.selected_items.add(target)
                            self.selected = target if target in self.selected_items else (next(iter(self.selected_items)) if self.selected_items else None)
                        else:
                            self.selected = target
                            self.selected_items = {target} if target else set()
                        if self.selected:
                            self.drag_world = world
                            self.box_start = self.box_end = None
                        else:
                            self.box_start = world
                            self.box_end = world
                    else:
                        self.place(world)
            elif event.button == 2:
                self.drag_start = event.pos
        elif event.type == pygame.MOUSEMOTION and self.layer_drag:
            self.layer_drop_index = None
            self.layer_drop_target = None
            for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                if row_rect.collidepoint(event.pos):
                    self.layer_drop_index = row_index
                    self.layer_drop_target = (key,index)
                    break
        elif event.type == pygame.MOUSEMOTION and self.inspector_drag:
            field, start_x, original = self.inspector_drag
            delta = round((event.pos[0]-start_x)/5)
            if delta:
                value = original + delta*self._inspector_step(field)
                if field in {"width","height","w","h","objective.count"}: value = max(1 if field == "objective.count" else 10, value)
                if field == "scale": value = max(0.1, min(5.0, value))
                if field == "angle": value = max(-math.pi, min(math.pi, value))
                if field == "width": value = min(20000, value)
                if field == "height": value = min(2000, value)
                if field in {"x","y"}: value = max(0, value)
                row = next((item for item in self.inspector_rows if item["field"] == field), None)
                if row and isinstance(row["value"], int): value = int(round(value))
                if not self.inspector_drag_snapshotted:
                    self.snapshot()
                    self.inspector_drag_snapshotted = True
                self._set_inspector_value(field, value)
                self.dirty = True
        elif event.type == pygame.MOUSEMOTION and self.drag_start:
            self.camera_x = max(0, self.camera_x - event.rel[0] / self.zoom)
            self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.rel[1] / self.zoom))
        elif event.type == pygame.MOUSEMOTION and self.resize_state:
            self._apply_resize(self.world_pos(event.pos))
        elif event.type == pygame.MOUSEMOTION and self.box_start:
            self.box_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and self.placement_start:
            self.placement_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and event.pos[0] < SIDEBAR:
            idx = (event.pos[1] - 104 + self.palette_scroll) // 27
            entries = self.filtered_palette()
            self.hovered_tool = entries[idx][1] if 0 <= idx < len(entries) else None
            self.hover_started = pygame.time.get_ticks()
        elif event.type == pygame.MOUSEMOTION:
            self.hovered_tool = None
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button in (1, 2): self.drag_start = None
            if event.button == 1 and self.layer_drag:
                source_key, source_index = self.layer_drag
                if self.layer_drop_target and self.layer_drop_target[0] == source_key:
                    self.reorder_draw_order(source_key,source_index,self.layer_drop_target[1])
                self.layer_drag = None
                self.layer_drop_index = None
                self.layer_drop_target = None
            if event.button == 1 and self.inspector_drag:
                self.inspector_drag = None
                self.inspector_drag_snapshotted = False
            if event.button == 1 and self.resize_state:
                self.resize_state = None
                self.resize_snapshotted = False
            if event.button == 1 and self.placement_start:
                self.placement_end = self.world_pos(event.pos)
                self.place_rectangle(self.placement_start, self.placement_end)
                self.placement_start = self.placement_end = None
            if event.button == 1 and self.box_start:
                self.box_end = self.world_pos(event.pos)
                left, right = sorted((self.box_start[0], self.box_end[0]))
                top, bottom = sorted((self.box_start[1], self.box_end[1]))
                box = pygame.Rect(left, top, right-left or 1, bottom-top or 1)
                found = set()
                for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
                    for index, _ in enumerate(self.doc.get(key, [])):
                        bounds = self.object_bounds(key, index)
                        if bounds and bounds.colliderect(box): found.add((key, index))
                for key in ("start", "exit", "boss"):
                    bounds = self.object_bounds(key, 0)
                    if bounds and bounds.colliderect(box): found.add((key, 0))
                self.selected_items = found
                self.selected = next(iter(found)) if found else None
                self.box_start = self.box_end = None
            if event.button == 1 and self.drag_world and self.selected:
                now = self.world_pos(event.pos)
                dx, dy = now[0]-self.drag_world[0], now[1]-self.drag_world[1]
                targets = set(self.selected_items) or {self.selected}
                if dx or dy:
                    self.snapshot()
                    for key, index in targets:
                        if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                            item = self.doc.get(key, [])[index]
                            item["x"] += dx
                            item["y"] += dy
                            if key == "movable_objects":
                                item["bounds"] = [
                                    float(item["bounds"][0]) + dx, float(item["bounds"][1]) + dx,
                                    float(item["bounds"][2]) + dy, float(item["bounds"][3]) + dy,
                                ]
                                item["stops"] = [[float(stop[0]) + dx, float(stop[1]) + dy] for stop in item.get("stops", [])]
                        elif key in ("start", "exit"):
                            self._required_doc_value(key)["x"] += dx
                            self._required_doc_value(key)["y"] += dy
                self.drag_world = None

    def _capture_editor_error(self, details: str) -> None:
        """Persist diagnostics and show a recoverable error screen instead of exiting."""
        self.fatal_error = details
        directory = self._recovery_directory()
        try:
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / "editor-errors.log").open("a", encoding="utf-8") as log:
                log.write("\n" + "=" * 72 + "\n" + details + "\n")
        except OSError:
            pass
        try:
            self._write_recovery_copy()
        except (OSError, ValueError, TypeError):
            pass

    def _draw_error_screen(self) -> None:
        self.screen.fill((24, 30, 42))
        title = self.font.render("The editor encountered an unexpected error", True, (255, 190, 130))
        self.screen.blit(title, (32, 32))
        lines = [
            "Your window is still open. A recovery copy was attempted.",
            "Press C to copy diagnostic details, or Q / close to exit.",
            *self.fatal_error.splitlines()[-18:],
        ]
        for index, line in enumerate(lines):
            surface = self.small.render(line[:150], True, (220, 226, 236))
            self.screen.blit(surface, (32, 78 + index * 22))
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            try:
                dt = self.clock.tick(60) / 1000.0
                if self.fatal_error is not None:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or (
                            event.type == pygame.KEYDOWN and event.key in (pygame.K_q, pygame.K_ESCAPE)
                        ):
                            self.running = False
                        elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                            try:
                                pygame.scrap.init()
                                pygame.scrap.put(pygame.SCRAP_TEXT, self.fatal_error.encode("utf-8"))
                            except pygame.error:
                                pass
                    self._draw_error_screen()
                    continue
                self.autosave_elapsed += dt
                if self.autosave_elapsed >= 60.0 and self.dirty:
                    try:
                        self._write_recovery_copy()
                        self.message = f"Autosaved recovery for {self.doc.get('name', 'Untitled')}"
                    except (OSError, ValueError) as error:
                        self.message = f"Autosave failed: {error}"
                    self.autosave_elapsed = 0.0
                for event in pygame.event.get():
                    self.handle(event)
                if self.dirty:
                    pygame.display.set_caption("Orca Adventure — Level Editor *")
                else:
                    pygame.display.set_caption("Orca Adventure — Level Editor")
                self.draw()
            except Exception:
                self._capture_editor_error(traceback.format_exc())
        pygame.quit()


def main(path: str | None = None) -> None:
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    Editor(path).run()


if __name__ == "__main__":
    main()def new_document() -> dict:
    """Compatibility wrapper around the window-independent document factory."""
    return model_new_document()


class Editor:
    def __init__(self, path: str | None = None, *, create_window: bool = True) -> None:
        """Create editor state; create_window=False keeps construction headless."""
        self._init_state(path)
        if create_window:
            self._init_window()

    def _init_state(self, path: str | None = None) -> None:
        """Initialise document and interaction state without opening a display."""
        if not pygame.font.get_init():
            pygame.font.init()
        self.screen = None
        self.clock = None
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 17)
        self.settings_path = self._recovery_directory() / ".editor-settings.json"
        self.ui_scale = self._load_ui_scale()
        if self.ui_scale != 1.0:
            self.font = pygame.font.Font(None, round(22 * self.ui_scale))
            self.small = pygame.font.Font(None, round(17 * self.ui_scale))
        self.model = EditorModel(normalize_document(load_level(path) if path else new_document()))
        self.path = Path(path) if path else None
        self.tool = "select"
        self.palette_scroll = 0
        self.icon_cache: dict[str, pygame.Surface] = {}
        self.enemy_preview_cache: dict[str, pygame.Surface | None] = {}
        self.boss_preview_cache: dict[str, pygame.Surface | None] = {}
        from ..enemy_sprites import EnemySpriteSheets
        from ..boss_sprites import BossSpriteSheets
        self.enemy_sprite_loader = EnemySpriteSheets()
        self.boss_sprite_loader = BossSpriteSheets()
        self.clipboard: list[tuple[str, dict]] = []
        self.palette_group = 0
        self.palette_focus_tool: str | None = None
        self.palette_search = ""
        self.palette_search_focus = False
        self.hovered_tool: str | None = None
        self.hover_started = 0
        self.camera_x = 0.0
        self.camera_y = 0.0
        self.zoom = 1.0
        self.grid = GRID
        self.snap = True
        self.show_grid = True
        self.selected: tuple[str, int] | None = None
        self.selected_items: set[tuple[str, int]] = set()
        self.drag_start: tuple[int, int] | None = None
        self.space_pan_held = False
        self.drag_world: tuple[float, float] | None = None
        self.box_start: tuple[float, float] | None = None
        self.box_end: tuple[float, float] | None = None
        self.placement_start: tuple[float, float] | None = None
        self.placement_end: tuple[float, float] | None = None
        self.resize_state: tuple[tuple[str, int], str, pygame.Rect, tuple[float, float]] | None = None
        self.resize_snapshotted = False
        self.show_overlays = False
        self.show_minimap = False
        self.inspector_scroll = 0
        self.inspector_rows: list[dict] = []
        self.inspector_focus_index: int | None = None
        self.inspector_popup: dict | None = None
        self.inspector_popup_rect: pygame.Rect | None = None
        self.pending_delete_targets: set[tuple[str, int]] = set()
        self.pending_delete_dependents: list[str] = []
        self.inspector_drag: tuple[str, int, float] | None = None
        self.inspector_drag_snapshotted = False
        self.history = EditorHistory(limit=250)
        self.undo = self.history.undo
        self.redo = self.history.redo
        self.dirty = False
        self.dialog = ""
        self.dialog_text = ""
        self.dialog_cursor = 0
        self.dialog_anchor: int | None = None
        self.dialog_field = ""
        self.import_index = 0
        self.pending_action: tuple[str, str | None] | None = None
        self.save_then_continue = False
        self.browser_entries: list[str] = []
        self.browser_index = 0
        self.browser_scroll = 0
        self.browser_thumbnail_cache: dict[str, tuple[pygame.Surface, str, str]] = {}
        self.message = "Ctrl+S save · Ctrl+O open · F1 help"
        self.cursor_world = (80.0, 432.0)
        self.help_open = False
        self.menu_open: str | None = None
        self.menu_index = 0
        self.context_open = False
        self.context_pos = (0, 0)
        self.context_index = 0
        self.layer_panel_open = False
        self.layer_focus_index: int | None = None
        self.layer_rows: list[tuple[pygame.Rect, str, int]] = []
        self.layer_drag: tuple[str, int] | None = None
        self.layer_drop_index: int | None = None
        self.layer_drop_target: tuple[str, int] | None = None
        self.layer_scroll = 0
        self.validation_visible = True
        self.boss_fix_rect: pygame.Rect | None = None
        self.autosave_elapsed = 0.0
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(self.path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0
        if self.recovery_candidates:
            self.dialog = "recover"
        self.fatal_error: str | None = None
        self.running = True


    def _init_window(self) -> None:
        """Create the interactive Pygame window and frame clock."""
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Orca Adventure — Level Editor")
        self.clock = pygame.time.Clock()

    @property
    def doc(self) -> dict:
        return self.model.document

    @doc.setter
    def doc(self, value: dict) -> None:
        self.model.document = value

    @property
    def selected(self):
        return self.model.selected

    @selected.setter
    def selected(self, value) -> None:
        self.model.selected = value

    @property
    def selected_items(self) -> set[tuple[str, int]]:
        return self.model.selected_items

    @selected_items.setter
    def selected_items(self, value: set[tuple[str, int]]) -> None:
        self.model.selected_items = value
    def _required_doc_value(self, key: str):
        """Return a required editor document field or raise a readable file error.

        Required editor fields are width, height, start, exit, platforms,
        background, and theme. Optional collections are accessed with .get()
        and are supplied by normalize_document() when absent.
        """
        if key not in self.doc:
            from ..custom_level import LevelFileError
            raise LevelFileError(f"Required level field {key!r} is missing")
        return self.doc[key]

    def _document_errors(self) -> list:
        return [issue for issue in validate_level(self.doc) if issue.severity == "error"]

    def _draw_document_error_screen(self, errors: list) -> None:
        """Show validation feedback without rendering malformed document values."""
        self.screen.fill((24, 30, 42))
        title = self.font.render("This level needs repair before it can be edited", True, (255, 190, 130))
        self.screen.blit(title, (28, 28))
        self.screen.blit(
            self.small.render("Open another file with Ctrl+O, or close the editor.", True, (205, 218, 230)),
            (28, 58),
        )
        for index, issue in enumerate(errors[:24]):
            line = self.small.render(f"• {issue.message}"[:145], True, (235, 220, 205))
            self.screen.blit(line, (32, 92 + index * 21))
        if len(errors) > 24:
            extra = self.small.render(f"…and {len(errors) - 24} more validation errors", True, (205, 218, 230))
            self.screen.blit(extra, (32, 92 + 24 * 21))
        pygame.display.flip()

    def _recovery_directory(self) -> Path:
        return Path(__file__).resolve().parents[2] / "custom_levels"

    def _recovery_path_for(self, document_path: Path | None) -> Path:
        if document_path is None:
            label = "untitled"
            token = self.recovery_session_id
        else:
            label = "".join(char.lower() if char.isalnum() else "-" for char in document_path.stem)
            label = "-".join(part for part in label.split("-") if part)[:32] or "level"
            identity = str(document_path.resolve()).encode("utf-8")
            token = hashlib.sha256(identity).hexdigest()[:12]
        return self._recovery_directory() / f".{label}-{token}.autosave.json"

    def _find_recovery_files(self) -> list[Path]:
        directory = self._recovery_directory()
        try:
            return sorted(directory.glob("*.autosave.json"), key=lambda item: item.stat().st_mtime, reverse=True)
        except OSError:
            return []

    def _write_recovery_copy(self) -> None:
        recovery = copy.deepcopy(self.doc)
        recovery["__editor_recovery__"] = {
            "source": str(self.path.resolve()) if self.path is not None else "",
            "saved_at": int(time.time()),
        }
        save_level(self.recovery_path, recovery)

    def cleanup_recovery_files(self, max_age_days: int = 30) -> list[Path]:
        cutoff = time.time() - max_age_days*86400
        removed: list[Path] = []
        for candidate in self._find_recovery_files():
            try:
                if candidate.stat().st_mtime < cutoff:
                    candidate.unlink(missing_ok=True)
                    removed.append(candidate)
            except OSError:
                continue
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
        self.message = f"Cleaned {len(removed)} recovery copy/copies older than {max_age_days} days"
        return removed

    def recover_selected(self) -> bool:
        candidates = self._find_recovery_files()
        if not candidates:
            self.message = "No autosave recovery files were found."
            return False
        self.recovery_index = max(0, min(self.recovery_index, len(candidates) - 1))
        candidate = candidates[self.recovery_index]
        recovered = load_level(candidate)
        metadata = recovered.pop("__editor_recovery__", {})
        source = metadata.get("source", "") if isinstance(metadata, dict) else ""
        source_path = Path(source) if source else None
        self.path = (
            source_path if source_path is not None and source_path.name.endswith(".orcalevel.json")
            and source_path.exists() else None
        )
        self.doc = recovered
        self.recovery_path = candidate
        self.recovery_candidates = candidates
        self.dirty = True
        self.message = f"Recovered {candidate.name}; save to replace its source file or use Save As"
        return True

    def _reset_recovery_for_document(self, document_path: Path | None) -> None:
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(document_path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0

    def snapshot(self) -> None:
        self.history.push(self.doc)
        self.dirty = True

    def palette_icon(self, tool: str) -> pygame.Surface:
        if tool not in self.icon_cache:
            preview = None
            try:
                if tool in ENEMY_TYPES: preview = self.enemy_sprite_loader.preview(tool, 40)
                elif tool.startswith("boss:"): preview = self.boss_sprite_loader.preview(tool.split(":", 1)[1], 40)
            except (OSError, pygame.error, RuntimeError):
                preview = None
            self.icon_cache[tool] = preview if preview is not None else make_icon(tool, round(40*self.ui_scale))
        icon = self.icon_cache[tool]
        if icon.get_width() != round(40*self.ui_scale):
            icon = pygame.transform.smoothscale(icon, (round(40*self.ui_scale), round(40*self.ui_scale)))
        return icon

    def filtered_palette(self) -> list[tuple[str, str]]:
        groups = [
            {"select", "pan", "erase"}, {"platform", "one_way", "slope"},
            {"spikes", "vent"}, set(ENEMY_TYPES),
            {"sea-berry", "golden-krill", "bubble-shell", "double-shot", "life", "checkpoint", "badge"},
            set(), {"start", "exit"}, set(),
        ]
        group = groups[self.palette_group]
        if self.palette_group == 5:
            entries = [entry for entry in PALETTE if entry[1].startswith("decoration:")]
        elif self.palette_group == 7:
            mechanics = {"puzzle_device", "magnetic_field", "movable_object", "movable_stop", "current_zone", "ecosystem_field", "surface_profile", "surface_opening"}
            entries = [entry for entry in PALETTE if entry[1].startswith("boss:") or entry[1] in mechanics]
        else:
            entries = [entry for entry in PALETTE if entry[1] in group]
        query = self.palette_search.casefold().strip()
        return [entry for entry in entries if not query or query in entry[0].casefold() or query in entry[1].casefold()]


    def _cycle_palette_tool(self, direction: int) -> bool:
        """Select the previous/next item in the active palette group."""
        entries = self.filtered_palette()
        if not entries:
            self.palette_focus_tool = None
            return False
        tools = [tool for _, tool in entries]
        current = self.tool if self.tool in tools else self.palette_focus_tool
        index = tools.index(current) if current in tools else (-1 if direction > 0 else 0)
        index = (index + (1 if direction > 0 else -1)) % len(tools)
        self.tool = tools[index]
        self.palette_focus_tool = self.tool
        row_height = 27
        visible_rows = max(1, (self.screen.get_height() - STATUS - 110) // row_height)
        row_top = index * row_height
        if row_top < self.palette_scroll:
            self.palette_scroll = row_top
        elif row_top >= self.palette_scroll + visible_rows * row_height:
            self.palette_scroll = row_top - (visible_rows - 1) * row_height
        return True

    def world_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        mods = pygame.key.get_mods()
        bypass_snap = bool(mods & pygame.KMOD_ALT)
        if self.resize_state and self.resize_state[1] == "rotate" and mods & pygame.KMOD_SHIFT:
            bypass_snap = True
        return geometry.world_position(
            pos, zoom=self.zoom, camera_x=self.camera_x, camera_y=self.camera_y,
            sidebar=SIDEBAR, topbar=42, grid=self.grid, snap=self.snap,
            bypass_snap=bypass_snap,
        )
    def _perform_pending_action(self) -> None:
        if not self.pending_action: return
        action, payload = self.pending_action
        self.pending_action = None
        if action == "new":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.doc = normalize_document(new_document())
            self.path = None
            self._reset_recovery_for_document(None)
            self.selected = None
            self.selected_items.clear()
            self.undo.clear()
            self.redo.clear()
            self.dirty = False
            self.message = "New level"
        elif action == "open" and payload:
            try:
                loaded = load_level(Path(payload))
            except (OSError, ValueError, TypeError, KeyError) as error:
                self.message = f"Could not open level: {error}"
            else:
                try: self.recovery_path.unlink(missing_ok=True)
                except OSError: pass
                self.doc = loaded
                self.path = Path(payload)
                self._reset_recovery_for_document(self.path)
                self.selected = None
                self.selected_items.clear()
                self.undo.clear()
                self.redo.clear()
                self.dirty = False
                self.message = f"Opened {self.path.name}"
        elif action == "quit":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.running = False
        self.dialog = ""

    def _request_action(self, action: str, payload: str | None = None) -> None:
        if self.dirty:
            self.pending_action = (action, payload)
            self.dialog = "unsaved"
            self.dialog_text = "S Save · D Discard · C Cancel"
        else:
            self.pending_action = (action, payload)
            self._perform_pending_action()

    def _resolve_unsaved(self, choice: str) -> None:
        if choice == "c":
            self.pending_action = None
            self.dialog = ""
            return
        if choice == "d":
            self._perform_pending_action()
            return
        if choice == "s":
            if self.path is None:
                self.save_then_continue = True
                self.dialog = "save"
                self.dialog_text = "my-level.orcalevel.json"
            else:
                try:
                    save_level(self.path, self.doc)
                    self.recovery_path.unlink(missing_ok=True)
                except (OSError, ValueError) as error:
                    self.message = f"Could not save before continuing: {error}"
                    return
                self.dirty = False
                self._perform_pending_action()

    def save(self) -> None:
        if self.path is None:
            self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            return
        save_level(self.path, self.doc)
        self.browser_thumbnail_cache.pop(self.path.name, None)
        self.recovery_path.unlink(missing_ok=True)
        self.dirty = False
        self.message = f"Saved {self.path.name}"
        if self.pending_action and self.save_then_continue:
            self.save_then_continue = False
            self._perform_pending_action()

    def open_dialog(self) -> None:
        directory = Path(__file__).resolve().parents[2] / "custom_levels"
        directory.mkdir(parents=True, exist_ok=True)
        self.browser_entries = sorted(path.name for path in directory.glob("*.orcalevel.json"))
        self.browser_index = 0
        self.browser_scroll = 0
        self.dialog, self.dialog_text = "open", ""

    @lru_cache(maxsize=1)
    def _campaign_import_summaries(self) -> list[dict[str, str]]:
        """Describe all importable campaign levels and mechanic handling."""
        summaries = []
        for number in range(1, 22):
            document = from_campaign_level(create_campaign_level(number))
            authored = document.get("authored_puzzle", {})
            devices = authored.get("devices", []) if isinstance(authored, dict) else []
            source = document.get("campaign_mechanics", {})
            source_modules = source.get("source_modules", []) if isinstance(source, dict) else []
            preserved = f"{len(devices)} authored puzzle devices; {len(source_modules)} inert source modules (not executed)"
            editable = (
                f"{len(document.get('platforms', []))} platforms, "
                f"{len(document.get('enemies', []))} enemies, "
                f"{len(document.get('hazards', []))} hazards, "
                f"{len(document.get('collectibles', []))} collectibles"
            )
            summaries.append({
                "name": str(document.get("name", f"Level {number}")),
                "realm": str(document.get("realm", "unknown")),
                "preserved": preserved,
                "editable": editable,
            })
        return summaries

    def finish_dialog(self) -> None:
        mode = self.dialog
        value = self.dialog_text.strip()
        if not value and mode == "open" and self.browser_entries:
            value = self.browser_entries[self.browser_index]
        if not value and mode not in {"recover", "property_text", "level_text", "import"}:
            self.dialog = ""
            return
        try:
            if mode == "recover":
                self.recover_selected()
            elif mode == "property":
                self._apply_property(value)
            elif mode == "property_text":
                if not self.selected or not self.dialog_field:
                    raise ValueError("Select an object before editing a text property.")
                key, index = self.selected
                item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
                if not isinstance(item, dict) or not isinstance(item.get(self.dialog_field), str):
                    raise ValueError("The selected text property is no longer available.")
                self.snapshot()
                item[self.dialog_field] = value
                self.message = f"Updated {self.dialog_field}"
            elif mode == "level":
                self._apply_level_property(value)
            elif mode == "level_text":
                if self.dialog_field not in {"name", "author", "description", "realm"}:
                    raise ValueError("Unknown level text field.")
                self.snapshot()
                self.doc[self.dialog_field] = value
                self.message = f"Updated level {self.dialog_field}"
            elif mode == "import":
                number = self.import_index + 1
                self.snapshot()
                self.doc = normalize_document(from_campaign_level(create_campaign_level(number)))
                self.path = None
                self._reset_recovery_for_document(None)
                self.selected = None
                self.selected_items.clear()
                self.message = f"Imported level {number}; original mechanics source preserved"
            elif mode == "rename":
                if Path(value).name != value or "/" in value or "\\" in value: raise ValueError("Use a filename without folder paths.")
                name = value if value.endswith(".orcalevel.json") else value + ".orcalevel.json"
                directory = Path(__file__).resolve().parents[2] / "custom_levels"
                source = directory / self.browser_entries[self.browser_index]
                destination = directory / name
                if destination.exists() and destination != source: raise ValueError("That filename already exists.")
                source.rename(destination)
                self.browser_thumbnail_cache.pop(source.name, None)
                self.browser_entries[self.browser_index] = name
                if self.path == source: self.path = destination
                self.message = f"Renamed to {name}"
            elif mode == "recovery_cleanup_confirm":
                if value.lower().startswith("y"): self.cleanup_recovery_files(30)
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "recovery_delete_confirm":
                if value.lower().startswith("y") and self.recovery_candidates:
                    target = self.recovery_candidates[self.recovery_index]
                    target.unlink(missing_ok=True)
                    self.recovery_candidates = self._find_recovery_files()
                    self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
                    self.message = f"Deleted recovery copy {target.name}"
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "delete_confirm":
                if value.lower().startswith("y") and self.browser_entries:
                    directory = Path(__file__).resolve().parents[2] / "custom_levels"
                    target = directory / self.browser_entries[self.browser_index]
                    target.unlink(missing_ok=True)
                    self.browser_thumbnail_cache.pop(target.name, None)
                    if self.path == target: self.path = None
                    self.browser_entries.pop(self.browser_index)
                    self.browser_index = max(0, min(self.browser_index, len(self.browser_entries)-1))
                    self.message = f"Deleted {target.name}"
            else:
                name = value
                if Path(name).name != name or "/" in name or "\\" in name or name in {".", ".."}:
                    raise ValueError("Use a filename without folder paths.")
                if not name.endswith(".orcalevel.json"):
                    name += ".orcalevel.json"
                path = Path(__file__).resolve().parents[2] / "custom_levels" / name
                if mode == "save":
                    save_level(path, self.doc)
                    self.browser_thumbnail_cache.pop(path.name, None)
                    self.recovery_path.unlink(missing_ok=True)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.dirty = False
                    self.message = f"Saved {path.name}"
                    if self.pending_action and self.save_then_continue:
                        self.save_then_continue = False
                        self._perform_pending_action()
                elif mode == "open":
                    if self.dirty:
                        self.pending_action = ("open", str(path))
                        self.dialog = "unsaved"
                        self.dialog_text = "S Save · D Discard · C Cancel"
                        return
                    self.doc = load_level(path)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.selected = None
                    self.selected_items.clear()
                    self.undo.clear()
                    self.redo.clear()
                    self.dirty = False
                    self.message = f"Opened {path.name}"
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.message = str(exc)
        self.dialog = ""
        self.dialog_field = ""
        self.dialog_anchor = None
        pygame.key.stop_text_input()

    def _apply_property(self, expression: str) -> None:
        if not self.selected or "=" not in expression:
            raise ValueError("Property format is field=value; select an object first.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
        if not isinstance(item, dict) or field not in item:
            raise ValueError(f"{field!r} is not editable on this selection.")
        original = item[field]
        if key == "current_zones" and field == "requires":
            value = json.loads(raw)
            if not isinstance(value, list):
                raise ValueError("Current zone requirements must be a JSON array.")
        elif key == "ecosystem_fields" and field in {"center", "targets", "when"}:
            value = json.loads(raw)
            if field == "center" and (not isinstance(value, list) or len(value) != 2):
                raise ValueError("Field center must be a JSON pair [x, y].")
            if field == "targets" and not isinstance(value, list):
                raise ValueError("Field targets must be a JSON array.")
        elif isinstance(original, bool):
            if raw.lower() not in {"true", "false"}:
                raise ValueError("Boolean properties accept true or false.")
            value = raw.lower() == "true"
        elif isinstance(original, float):
            value = float(raw)
        elif isinstance(original, int):
            value = int(raw)
        else:
            value = raw
        self.snapshot()
        item[field] = value
        self.message = f"Updated {field}"

    def _apply_level_property(self, expression: str) -> None:
        if "=" not in expression:
            raise ValueError("Level property format is field=value.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        if field in {"name", "author", "description", "realm"}:
            value = raw
            self.snapshot()
            self.doc[field] = value
        elif field in {"width", "height"}:
            value = int(raw)
            self.snapshot()
            self.doc[field] = value
        elif field == "objective":
            parts = raw.split(":")
            if parts[0] not in {"reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"}:
                raise ValueError("Unknown objective type.")
            value = {"type": parts[0]}
            if parts[0] == "collect_n":
                if len(parts) != 3: raise ValueError("Use collect_n:COUNT:badge|powerup|either")
                value.update({"count": int(parts[1]), "target": parts[2]})
            self.snapshot()
            self.doc[field] = value
        elif field == "boss":
            self.snapshot()
            self.doc["boss"] = None if raw.lower() in {"", "none"} else {"id": raw}
        elif field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.get("authored_puzzle", {})
            values = authored.get(section, {})
            if not isinstance(values, dict) or name not in values:
                raise ValueError(f"{field!r} is not present in the imported mechanic data.")
            original = values[name]
            if isinstance(original, bool):
                if raw.lower() not in {"true", "false"}:
                    raise ValueError("Boolean mechanic settings accept true or false.")
                value = raw.lower() == "true"
            elif isinstance(original, int) and not isinstance(original, bool):
                value = int(raw)
            elif isinstance(original, float):
                value = float(raw)
            elif isinstance(original, (dict, list)):
                value = json.loads(raw)
                if isinstance(original, dict) and not isinstance(value, dict):
                    raise ValueError("This mechanic setting must remain a JSON object.")
                if isinstance(original, list) and not isinstance(value, list):
                    raise ValueError("This mechanic setting must remain a JSON array.")
            else:
                value = raw
            self.snapshot()
            values[name] = value
        elif field.startswith("background.") and field.split(".", 1)[1] in {"top", "bottom"}:
            colour = raw.strip()
            if not colour.startswith("#") or len(colour) not in {4, 7}: raise ValueError("Use a hex colour such as #0b7189.")
            pygame.Color(colour)
            self.snapshot()
            self._required_doc_value("background")[field.split(".", 1)[1]] = colour
        elif field.startswith("theme.") and field.split(".", 1)[1] in {"terrain", "trim", "accent", "detail", "style"}:
            subfield = field.split(".", 1)[1]
            if subfield == "style" and raw not in {"coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"}:
                raise ValueError("Unknown theme style.")
            if subfield != "style":
                if not raw.startswith("#") or len(raw) not in {4, 7}: raise ValueError("Use a hex colour such as #a94f54.")
                pygame.Color(raw)
            self.snapshot()
            self._required_doc_value("theme")[subfield] = raw
        else:
            raise ValueError("Editable fields: name, author, description, realm, width, height, objective, boss, background.top/bottom, theme.terrain/trim/accent/detail/style.")
        self.message = f"Updated level {field}"

    def playtest(self, *, from_cursor: bool = False) -> None:
        """Run the real Game and Renderer in this window without touching campaign stores."""
        issues = validate_level(self.doc)
        errors = [issue for issue in issues if issue.severity == "error"]
        if errors:
            first = errors[0]
            self.message = f"Play-test blocked: {first.message}"
            self.selected = self._selection_for_issue(first.object_id)
            self.selected_items = {self.selected} if self.selected else set()
            return
        from ..config import WINDOW_HEIGHT, WINDOW_WIDTH, TARGET_FPS
        from ..game import Game
        from ..renderer import Renderer

        try:
            world = to_campaign_level(self.doc)
            game = Game(
                custom_level=world,
                custom_objective=self.doc.get("objective", {"type": "reach_exit"}),
            )
        except (ValueError, TypeError, KeyError) as error:
            self.message = f"Play-test could not start: {error}"
            return

        if from_cursor:
            position = self.cursor_world
            if self.selected and self.selected[0] == "collectibles":
                item = self.doc.get("collectibles", [])[self.selected[1]]
                if item.get("kind") == "checkpoint":
                    position = (float(item["x"]), float(item["y"]))
            game.player.x, game.player.y = position
            game.player.vx = game.player.vy = 0.0
            game.camera.follow(game.player, game.partner)

        editor_window_size = self.screen.get_size()
        logical = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        renderer = Renderer()
        clock = pygame.time.Clock()
        game.input.release_all()
        self.message = "Play-test · Esc returns to editor"
        playing = True
        while playing and self.running and not game.level_complete:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    playing = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        playing = False
                    else:
                        game.input.press_key(pygame.key.name(event.key))
                elif event.type == pygame.KEYUP:
                    game.input.release_key(pygame.key.name(event.key))
                elif event.type == pygame.WINDOWFOCUSLOST:
                    game.input.release_all()
            dt = min(clock.tick(TARGET_FPS) / 1000.0, 1.0 / 15.0)
            if playing:
                game.update(dt)
                renderer.draw(logical, game)
                self.screen = pygame.display.get_surface() or self.screen
                window_size = self.screen.get_size()
                scaled = pygame.transform.smoothscale(logical, window_size)
                self.screen.blit(scaled, (0, 0))
                pygame.display.flip()
        game.stop()
        self.screen = pygame.display.set_mode(editor_window_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.message = (
            "Play-test complete · campaign progress was not changed"
            if game.level_complete else "Returned from play-test · editor state restored"
        )

    def fix_boss_arena(self) -> bool:
        """Widen the last solid platform, or create one, for the selected boss."""
        boss = self.doc.get("boss")
        if not isinstance(boss, dict):
            self.message = "Choose a supported boss before fixing its arena."
            return False
        definition = BOSS_DEFINITIONS.get(boss.get("id"))
        if definition is None:
            self.message = "The selected boss has no supported arena definition."
            return False
        required_width = float(definition.width) + 40.0
        if required_width > float(self._required_doc_value("width")):
            self.message = "The world is too narrow for this boss arena."
            return False
        platform = next((item for item in reversed(self._required_doc_value("platforms"))
                         if not item.get("one_way", False)), None)
        if platform is not None and float(platform.get("w", 0)) > float(definition.width):
            self.message = "The boss arena platform is already wide enough."
            return False
        self.snapshot()
        if platform is None:
            platform = {
                "id": self._unique_id("platform"),
                "x": max(0.0, min(
                    float(self._required_doc_value("width")) - required_width,
                    float(self._required_doc_value("exit")["x"]) - required_width,
                )),
                "y": min(480.0, float(self._required_doc_value("height")) - 80.0),
                "w": required_width, "h": 80.0,
                "one_way": False, "angle": 0.0,
            }
            self._required_doc_value("platforms").append(platform)
        else:
            platform["w"] = required_width
            platform["x"] = max(0.0, min(
                float(platform["x"]), float(self._required_doc_value("width")) - required_width
            ))
        self.message = f"Boss arena fixed: last solid platform is now {required_width:g} px wide"
        return True

    def fix_start_onto_platform(self) -> bool:
        """Move the start marker onto the nearest solid platform."""
        platforms = [item for item in self._required_doc_value("platforms")
                     if not item.get("one_way", False) and float(item.get("w", 0)) > 66]
        if not platforms:
            self.message = "Add a solid platform wide enough for the player first."
            return False
        start = self._required_doc_value("start")
        platform = min(platforms, key=lambda item: abs(
            (float(item["x"]) + float(item["w"]) / 2) - float(start["x"])
        ))
        self.snapshot()
        margin = 33.0
        start["x"] = max(float(platform["x"]) + margin,
                         min(float(start["x"]), float(platform["x"]) + float(platform["w"]) - margin))
        start["y"] = float(platform["y"]) - 48.0
        self.selected = ("start", 0)
        self.selected_items = {self.selected}
        self.message = f"Moved player start onto {platform.get('id', 'nearest platform')}"
        return True

    def fix_enemy_platform(self) -> bool:
        """Attach the selected enemy to the nearest authored platform."""
        if not self.selected or self.selected[0] != "enemies":
            self.message = "Select an enemy with a missing platform reference first."
            return False
        enemies = self.doc.get("enemies", [])
        if not 0 <= self.selected[1] < len(enemies):
            return False
        platforms = self._required_doc_value("platforms")
        if not platforms:
            self.message = "Add a platform before attaching an enemy."
            return False
        enemy = enemies[self.selected[1]]
        ex, ey = float(enemy.get("x", 0)), float(enemy.get("y", 0))
        platform = min(platforms, key=lambda item: math.hypot(
            float(item["x"]) + float(item["w"]) / 2 - ex,
            float(item["y"]) - ey,
        ))
        self.snapshot()
        enemy["platform"] = platform["id"]
        self.message = f"Attached {enemy.get('id', 'enemy')} to {platform['id']}"
        return True

    def _selection_for_issue(self, object_id: str | None) -> tuple[str, int] | None:
        if not object_id:
            return None
        for key in (
            "platforms", "hazards", "enemies", "collectibles", "puzzle_devices",
            "movable_objects", "movable_fields", "ecosystem_fields", "current_zones",
            "echo_surfaces", "decorations",
        ):
            for index, item in enumerate(self.doc.get(key, [])):
                if item.get("id") == object_id:
                    return key, index
        # Decorations historically have no persisted IDs; validation uses a
        # stable one-based synthetic ID so their warnings remain actionable.
        if object_id.startswith("decoration-"):
            try:
                index = int(object_id.removeprefix("decoration-")) - 1
            except ValueError:
                index = -1
            if 0 <= index < len(self.doc.get("decorations", [])):
                return "decorations", index
        if object_id == "start":
            return "start", 0
        if object_id == "exit":
            return "exit", 0
        if self.doc.get("boss") and object_id == self.doc.get("boss").get("id"):
            return "boss", 0
        return None

    def select_all(self) -> None:
        candidates = [(key, index) for key in ("platforms", "hazards", "enemies", "collectibles", "decorations")
                      for index in range(len(self.doc.get(key, [])))]
        self.selected_items = set(candidates)
        self.selected = candidates[0] if candidates else None
        self.message = f"Selected {len(candidates)} objects"

    def _selected_reference_ids(self, targets: set[tuple[str, int]]) -> set[str]:
        ids: set[str] = set()
        for key, index in targets:
            items = self.doc.get(key)
            if isinstance(items, list) and 0 <= index < len(items):
                object_id = items[index].get("id") if isinstance(items[index], dict) else None
                if isinstance(object_id, str):
                    ids.add(object_id)
            elif key == "boss" and self.doc.get("boss"):
                boss_id = self.doc["boss"].get("id")
                if isinstance(boss_id, str):
                    ids.add(boss_id)
        return ids

    def _reference_dependents(self, target_ids: set[str]) -> list[str]:
        references: list[str] = []
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        scalar_reference_keys = {"platform", "controller_id", "source_id", "object_id", "deviceId"}
        list_reference_keys = {"object_ids"}
        dependency_keys = {"requires"}

        def visit(value: object, path: str = "", parent_key: str = "") -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    child_path = f"{path}.{key}" if path else key
                    if key in scalar_reference_keys and isinstance(child, str) and child in reference_ids:
                        references.append(child_path)
                    elif key in list_reference_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, str) and entry in reference_ids:
                                references.append(f"{child_path}[{index}]")
                    elif key in dependency_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, dict) and entry.get("id") in reference_ids:
                                references.append(f"{child_path}[{index}].id")
                    visit(child, child_path, key)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    visit(child, f"{path}[{index}]", parent_key)

        for key, value in self.doc.items():
            if key not in {"platforms", "hazards", "enemies", "collectibles", "decorations",
                           "puzzle_devices", "movable_objects", "movable_fields", "current_zones",
                           "ecosystem_fields", "light_network"}:
                continue
            visit(value, key)
        return sorted(set(references))

    def _detach_references(self, target_ids: set[str]) -> None:
        platforms = self.doc.get("platforms", [])
        fallback = next((item.get("id") for item in platforms
                         if isinstance(item, dict) and item.get("id") not in target_ids), "")
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        for enemy in self.doc.get("enemies", []):
            if isinstance(enemy, dict) and enemy.get("platform") in target_ids:
                if fallback:
                    enemy["platform"] = fallback
                else:
                    enemy["__detach_for_delete__"] = True
        self.doc["enemies"] = [
            enemy for enemy in self.doc.get("enemies", [])
            if not enemy.pop("__detach_for_delete__", False)
        ]
        remaining_devices = [
            item.get("id") for item in self.doc.get("puzzle_devices", [])
            if isinstance(item, dict) and item.get("id") not in target_ids
        ]
        retained_fields = []
        for item in self.doc.get("movable_fields", []):
            if not isinstance(item, dict):
                continue
            if item.get("controller_id") in target_ids:
                if not remaining_devices:
                    continue
                item["controller_id"] = remaining_devices[0]
            if isinstance(item.get("object_ids"), list):
                item["object_ids"] = [value for value in item["object_ids"] if value not in target_ids]
                if not item["object_ids"]:
                    continue
            if isinstance(item.get("requires"), list):
                item["requires"] = [
                    requirement for requirement in item["requires"]
                    if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                ]
            retained_fields.append(item)
        self.doc["movable_fields"] = retained_fields
        for collection in ("current_zones", "puzzle_devices", "ecosystem_fields"):
            for item in self.doc.get(collection, []):
                if not isinstance(item, dict):
                    continue
                if item.get("source_id") in target_ids:
                    item["source_id"] = None
                if isinstance(item.get("requires"), list):
                    item["requires"] = [
                        requirement for requirement in item["requires"]
                        if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                    ]
        network = self.doc.get("light_network")
        if isinstance(network, dict):
            for section in ("sources", "mirrors", "receivers"):
                network[section] = [
                    item for item in network.get(section, [])
                    if not isinstance(item, dict) or item.get("deviceId") not in target_ids
                ]
            network["obstacles"] = [
                item for item in network.get("obstacles", [])
                if not isinstance(item, dict) or item.get("object_id") not in target_ids
            ]

    def _delete_selection_now(self, targets: set[tuple[str, int]], *, detach: bool = False) -> None:
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            return
        target_ids = self._selected_reference_ids(targets)
        self.snapshot()
        if detach:
            self._detach_references(target_ids)
        if remove_boss:
            self.doc["boss"] = None
        removed_platforms = {self.doc.get(key, [])[index].get("id")
                             for key, index in removable if key == "platforms"}
        for key in {key for key, _ in removable}:
            for _, index in sorted((item for item in removable if item[0] == key),
                                   key=lambda item: item[1], reverse=True):
                self.doc.get(key, []).pop(index)
        if removed_platforms and not detach:
            fallback = self._required_doc_value("platforms")[0]["id"] if self._required_doc_value("platforms") else ""
            for enemy in self.doc.get("enemies", []):
                if enemy.get("platform") in removed_platforms:
                    enemy["platform"] = fallback
        self.message = f"Deleted {len(removable) + int(remove_boss)} object(s)" + (" and detached references" if detach else "")
        self.selected = None
        self.selected_items.clear()
        self.pending_delete_targets.clear()
        self.pending_delete_dependents.clear()
        self.dialog = ""

    def delete_selection(self) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            if self.selected:
                self.message = "Start and exit markers cannot be deleted; move or replace them"
            return
        target_ids = self._selected_reference_ids(targets)
        dependents = self._reference_dependents(target_ids)
        if dependents:
            self.pending_delete_targets = targets
            self.pending_delete_dependents = dependents
            self.dialog = "delete_references"
            self.dialog_text = "D detach references and delete · C cancel"
            self.message = "Referenced by: " + ", ".join(dependents[:6])
            return
        self._delete_selection_now(targets)

    def copy_selection(self) -> None:
        self.clipboard = []
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                self.clipboard.append((key, copy.deepcopy(self.doc.get(key, [])[index])))
        if self.clipboard:
            self.message = f"Copied {len(self.clipboard)} object(s)"

    def paste_selection(self) -> None:
        if not self.clipboard:
            return
        self.snapshot()
        self.selected_items.clear()
        for key, original in self.clipboard:
            item = copy.deepcopy(original)
            item["x"] = float(item.get("x", 0)) + self.grid
            item["y"] = float(item.get("y", 0)) + self.grid
            if "id" in item:
                prefix = {"platforms": "platform", "hazards": "hazard",
                          "enemies": "enemy", "collectibles": "collectible"}.get(key, "item")
                item["id"] = self._unique_id(prefix)
            if key == "enemies" and self._required_doc_value("platforms"):
                item["platform"] = min(self._required_doc_value("platforms"), key=lambda p: abs(p["x"] - item["x"]))["id"]
            self.doc.setdefault(key, []).append(item)
            self.selected = (key, len(self.doc.get(key, [])) - 1)
            self.selected_items.add(self.selected)
        self.message = f"Pasted {len(self.selected_items)} object(s)"

    def duplicate_selection(self) -> None:
        self.copy_selection()
        self.paste_selection()

    def _unique_id(self, prefix: str) -> str:
        return self.model.unique_id(prefix)

    def nudge_selection(self, dx: float, dy: float) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        if not targets:
            return
        self.snapshot()
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                item = self.doc.get(key, [])[index]
                item["x"] = float(item.get("x", 0)) + dx
                item["y"] = float(item.get("y", 0)) + dy
            elif key in ("start", "exit"):
                self._required_doc_value(key)["x"] += dx
                self._required_doc_value(key)["y"] += dy

    def cycle_selection(self, *, reverse: bool = False) -> None:
        objects = []
        for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
            objects.extend((key, index, item.get("x", 0)) for index, item in enumerate(self.doc.get(key, [])))
        objects.sort(key=lambda item: item[2])
        if not objects:
            self.selected = None
            return
        current = next((i for i, item in enumerate(objects)
                        if self.selected == (item[0], item[1])), -1)
        current = (current + (-1 if reverse else 1)) % len(objects)
        self.selected = objects[current][:2]
        self.selected_items = {self.selected}

    def _begin_text_dialog(self, mode: str, value: str, field: str = "") -> None:
        self.dialog = mode
        self.dialog_text = value
        self.dialog_field = field
        self.dialog_cursor = len(value)
        self.dialog_anchor = None
        pygame.key.start_text_input()

    def _dialog_selection(self) -> tuple[int, int]:
        if self.dialog_anchor is None:
            return self.dialog_cursor, self.dialog_cursor
        return min(self.dialog_cursor, self.dialog_anchor), max(self.dialog_cursor, self.dialog_anchor)

    def _dialog_insert_text(self, value: str) -> None:
        if not value:
            return
        start, end = self._dialog_selection()
        self.dialog_text = self.dialog_text[:start] + value + self.dialog_text[end:]
        self.dialog_cursor = start + len(value)
        self.dialog_anchor = None

    def _dialog_delete_selection(self) -> bool:
        start, end = self._dialog_selection()
        if start == end:
            return False
        self.dialog_text = self.dialog_text[:start] + self.dialog_text[end:]
        self.dialog_cursor = start
        self.dialog_anchor = None
        return True

    def _dialog_clipboard(self, *, write: bool = False) -> str:
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            if write:
                start, end = self._dialog_selection()
                value = self.dialog_text[start:end]
                pygame.scrap.put(pygame.SCRAP_TEXT, value.encode("utf-8") + b"\\0")
                return value
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if isinstance(raw, bytes):
                return raw.split(b"\\0", 1)[0].decode("utf-8", errors="replace")
        except (pygame.error, AttributeError, OSError):
            return ""
        return ""

    def _dialog_key(self, event: pygame.event.Event) -> bool:
        mods = event.mod
        shift = bool(mods & pygame.KMOD_SHIFT)
        control = bool(mods & pygame.KMOD_CTRL)
        if control and event.key == pygame.K_a:
            self.dialog_anchor = 0
            self.dialog_cursor = len(self.dialog_text)
        elif control and event.key == pygame.K_c:
            self._dialog_clipboard(write=True)
        elif control and event.key == pygame.K_x:
            self._dialog_clipboard(write=True)
            self._dialog_delete_selection()
        elif control and event.key == pygame.K_v:
            self._dialog_insert_text(self._dialog_clipboard())
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_HOME, pygame.K_END):
            if self.dialog_anchor is None and shift:
                self.dialog_anchor = self.dialog_cursor
            if event.key == pygame.K_LEFT:
                self.dialog_cursor = max(0, self.dialog_cursor - (1 if shift or self.dialog_cursor == 0 else 1))
            elif event.key == pygame.K_RIGHT:
                self.dialog_cursor = min(len(self.dialog_text), self.dialog_cursor + 1)
            elif event.key == pygame.K_HOME:
                self.dialog_cursor = 0
            else:
                self.dialog_cursor = len(self.dialog_text)
            if not shift:
                self.dialog_anchor = None
        elif event.key == pygame.K_BACKSPACE:
            if not self._dialog_delete_selection() and self.dialog_cursor:
                self.dialog_text = self.dialog_text[:self.dialog_cursor-1] + self.dialog_text[self.dialog_cursor:]
                self.dialog_cursor -= 1
        elif event.key == pygame.K_DELETE:
            if not self._dialog_delete_selection() and self.dialog_cursor < len(self.dialog_text):
                self.dialog_text = self.dialog_text[:self.dialog_cursor] + self.dialog_text[self.dialog_cursor+1:]
        elif event.key == pygame.K_TAB and self.dialog in {"level_text"}:
            fields = ("name", "author", "description", "realm")
            index = (fields.index(self.dialog_field) + (-1 if shift else 1)) % len(fields)
            self.dialog_field = fields[index]
            self.dialog_text = str(self.doc.get(self.dialog_field, ""))
            self.dialog_cursor = len(self.dialog_text)
            self.dialog_anchor = None
        else:
            return False
        return True

    def open_property_dialog(self) -> None:
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if not isinstance(item, dict):
            return
        field = "id" if key == "boss" else next(
            (name for name in ("label", "name", "description", "kind", "type", "id")
             if isinstance(item.get(name), str)),
            next((name for name in ("x", "y", "w", "h", "angle", "scale", "kind", "type", "one_way")
                  if name in item), None),
        )
        if field:
            if isinstance(item.get(field), str):
                self._begin_text_dialog("property_text", str(item[field]), field)
            else:
                self.dialog = "property"
                self.dialog_text = f"{field}="

    def place(self, world: tuple[float, float]) -> None:
        x, y = world
        tool = self.tool
        if tool in {"pan", "erase"}:
            return
        if tool in ENEMY_TYPES and not self._required_doc_value("platforms"):
            self.message = "Add a platform before placing an enemy"
            return
        if tool == "select":
            self.selected = self.hit_test(world)
            self.selected_items = {self.selected} if self.selected else set()
            return
        self.snapshot()
        if tool in ("platform", "one_way", "slope"):
            pid = self._unique_id("platform")
            self._required_doc_value("platforms").append({
                "id": pid, "x": x, "y": y, "w": 180, "h": 20,
                "one_way": tool != "platform", "angle": 0.18 if tool == "slope" else 0.0,
            })
            self.selected = ("platforms", len(self._required_doc_value("platforms")) - 1)
        elif tool in ("spikes", "vent"):
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"),
                "kind": tool, "x": x, "y": y, "w": 70, "h": 24 if tool == "spikes" else 60})
            self.selected = ("hazards", len(self.doc.get("hazards", [])) - 1)
        elif tool in ENEMY_TYPES:
            platforms = self._required_doc_value("platforms")
            host = min(platforms, key=lambda p: abs((p["x"] + p["w"]/2) - x))
            self.doc.get("enemies", []).append({"id": self._unique_id("enemy"),
                "type": tool, "x": x, "y": y, "platform": host["id"]})
            self.selected = ("enemies", len(self.doc.get("enemies", [])) - 1)
        elif tool == "magnetic_field":
            devices = self.doc.setdefault("puzzle_devices", [])
            objects = self.doc.setdefault("movable_objects", [])
            if not devices:
                devices.append({"id": self._unique_id("device"), "label": "Magnetic controller", "x": x, "y": y, "initial_state": True, "required": False, "interaction_radius": 112, "requires": []})
            if not objects:
                oid = self._unique_id("movable")
                objects.append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.doc.setdefault("movable_fields", []).append({"id": self._unique_id("field"), "controller_id": devices[0]["id"], "x": x, "y": y, "radius": 180, "strength": 120, "object_ids": [objects[0]["id"]], "stop_radius": 18, "requires": []})
            self.selected = ("movable_fields", len(self.doc.get("movable_fields", [])) - 1)
        elif tool == "movable_object":
            oid = self._unique_id("movable")
            self.doc.setdefault("movable_objects", []).append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.selected = ("movable_objects", len(self.doc.get("movable_objects", []))-1)
        elif tool == "movable_stop":
            if not self.selected or self.selected[0] != "movable_objects":
                self.message = "Select a movable object, then click to add a stop"
                return
            obj = self.doc.get("movable_objects", [])[self.selected[1]]
            stops = obj.setdefault("stops", [])
            nearby = next((index for index, stop in enumerate(stops)
                           if len(stop) == 2 and math.hypot(float(stop[0])-x, float(stop[1])-y) <= 14), None)
            if nearby is not None:
                stop = stops.pop(nearby)
                if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                    stops.insert(0, stop)
                    self.message = f"Moved stop {nearby+1} to the start of the route"
                else:
                    self.message = f"Removed stop {nearby+1}"
            else:
                stops.append([float(x), float(y)])
                self.message = f"Added stop {len(stops)} to {obj['id']}"
        elif tool == "current_zone":
            self.doc.setdefault("current_zones", []).append({"id": self._unique_id("current"), "x": x-90, "y": y-50, "w": 180, "h": 100, "flow_x": 80.0, "flow_y": 0.0, "requires": []})
            self.selected = ("current_zones", len(self.doc.get("current_zones", []))-1)
        elif tool == "ecosystem_field":
            self.doc.setdefault("ecosystem_fields", []).append({"id": self._unique_id("eco-field"), "type": "attract", "center": [x, y], "radius": 160.0, "strength": 100.0, "falloff": "linear", "targets": ["attractible"], "enabled": True})
            self.selected = ("ecosystem_fields", len(self.doc.get("ecosystem_fields", []))-1)
        elif tool == "surface_profile":
            self.doc["surface_profile"] = {"waterline_y": y, "holes": []}
            self.selected = ("surface_profile", 0)
        elif tool == "surface_opening":
            profile = self.doc.setdefault("surface_profile", {"waterline_y": y, "holes": []})
            profile.setdefault("holes", []).append({"id": self._unique_id("opening"), "x": x-24, "y": y-8, "w": 48, "h": 16})
            self.selected = ("surface_profile", 0)
        elif tool == "puzzle_device":
            self.doc.setdefault("puzzle_devices", []).append({
                "id": self._unique_id("device"), "label": "Puzzle device",
                "x": x, "y": y, "initial_state": False, "required": True,
                "interaction_radius": 112, "requires": [],
            })
            self.selected = ("puzzle_devices", len(self.doc.get("puzzle_devices", [])) - 1)
        elif tool.startswith("boss:"):
            self.doc["boss"] = {"id": tool.split(":", 1)[1]}
            self.selected = ("boss", 0)
        elif tool in ("start", "exit"):
            self.doc[tool] = ({"x": x, "y": y} if tool == "start"
                              else {"x": x, "y": y, "w": 70, "h": 90})
            self.selected = (tool, 0)
        elif tool in ("sea-berry", "golden-krill", "bubble-shell", "double-shot"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": "powerup", "power_up": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool in ("life", "checkpoint", "badge"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool.startswith("decoration:"):
            kind = tool.split(":", 1)[1]
            self.doc.get("decorations", []).append({"kind": kind, "x": x, "y": y, "scale": 1.0})
            self.selected = ("decorations", len(self.doc.get("decorations", [])) - 1)
        if self.selected is not None:
            self.selected_items = {self.selected}

    def resize_handle_at(self, pos: tuple[int, int]) -> str | None:
        if not self.selected: return None
        key, index = self.selected
        bounds = self.object_bounds(key, index)
        if not bounds or not (key == "exit" or key in {"platforms", "hazards"}): return None
        left = SIDEBAR + (bounds.left-self.camera_x)*self.zoom
        right = SIDEBAR + (bounds.right-self.camera_x)*self.zoom
        top = 42 + (bounds.top-self.camera_y)*self.zoom
        bottom = 42 + (bounds.bottom-self.camera_y)*self.zoom
        points = {
            "nw": (left, top), "n": ((left+right)/2, top), "ne": (right, top),
            "e": (right, (top+bottom)/2), "se": (right, bottom),
            "s": ((left+right)/2, bottom), "sw": (left, bottom), "w": (left, (top+bottom)/2),
        }
        if key == "platforms":
            points["rotate"] = ((left+right)/2, top-20)
        return next((name for name, point in points.items()
                     if abs(pos[0]-point[0]) <= 7 and abs(pos[1]-point[1]) <= 7), None)

    def _apply_resize(self, world: tuple[float, float]) -> None:
        if not self.resize_state: return
        (key, index), handle, original, origin = self.resize_state
        dx, dy = world[0]-origin[0], world[1]-origin[1]
        if not (dx or dy): return
        if not self.resize_snapshotted:
            self.snapshot()
            self.resize_snapshotted = True
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if handle == "rotate":
            centre = (original.x+original.width/2, original.y+original.height/2)
            start_angle = math.atan2(origin[1]-centre[1], origin[0]-centre[0])
            current_angle = math.atan2(world[1]-centre[1], world[0]-centre[0])
            angle = float(item.get("angle", 0.0)) + current_angle - start_angle
            if not (pygame.key.get_mods() & pygame.KMOD_SHIFT):
                angle = round(angle / math.radians(5)) * math.radians(5)
            item["angle"] = angle
            return
        left, top, width, height = original.x, original.y, original.width, original.height
        if "w" in handle: left += dx; width -= dx
        if "e" in handle: width += dx
        if "n" in handle: top += dy; height -= dy
        if "s" in handle: height += dy
        if width < self.grid:
            if "w" in handle: left -= self.grid-width
            width = self.grid
        if height < self.grid:
            if "n" in handle: top -= self.grid-height
            height = self.grid
        item.update({"x": left, "y": top, "w": width, "h": height})

    def object_bounds(self, key: str, index: int) -> pygame.Rect | None:
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            if index >= len(devices): return None
            item = devices[index]
        elif key in {"movable_fields", "ecosystem_fields"}:
            fields = self.doc.get(key, [])
            if index >= len(fields): return None
            item = fields[index]
            radius = float(item.get("radius", 0))
            cx, cy = item.get("center", (item.get("x", 0), item.get("y", 0)))
            return pygame.Rect(round(float(cx) - radius), round(float(cy) - radius),
                               max(1, round(radius * 2)), max(1, round(radius * 2)))
        elif key == "echo_surfaces":
            surfaces = self.doc.get("echo_surfaces", [])
            if index >= len(surfaces): return None
            item = surfaces[index]
            return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                               max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
        elif key == "movable_objects":
            objects = self.doc.get("movable_objects", [])
            if index >= len(objects): return None
            item = objects[index]
            return pygame.Rect(
                round(float(item["x"]) - float(item.get("w", 32)) / 2),
                round(float(item["y"]) - float(item.get("h", 32)) / 2),
                max(1, round(float(item.get("w", 32)))),
                max(1, round(float(item.get("h", 32)))),
            )
        elif isinstance(self.doc.get(key), list):
            if index >= len(self.doc.get(key, [])): return None
            item = self.doc.get(key, [])[index]
        elif key in ("start", "exit"): item = self._required_doc_value(key)
        elif key == "boss" and self.doc.get("boss"):
            return pygame.Rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
        else: return None
        width = item.get("w", 32 if key == "enemies" else 24)
        height = item.get("h", 24)
        if key == "decorations": width = height = 48 * item.get("scale", 1.0)
        return pygame.Rect(item["x"], item["y"], max(1, width), max(1, height))

    def align_selection(self, mode: str) -> None:
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        targets = [target for target in targets if target[0] != "boss"]
        bounds = [(target, self.object_bounds(*target)) for target in targets]
        bounds = [(target, rect) for target, rect in bounds if rect]
        if len(bounds) < 2: self.message = "Select at least two objects to align"; return
        self.snapshot()
        lefts, rights = [r.left for _, r in bounds], [r.right for _, r in bounds]
        tops, bottoms = [r.top for _, r in bounds], [r.bottom for _, r in bounds]
        for (key, index), rect in bounds:
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            if mode == "left": item["x"] = min(lefts)
            elif mode == "right": item["x"] = max(rights) - rect.width
            elif mode == "top": item["y"] = min(tops)
            elif mode == "bottom": item["y"] = max(bottoms) - rect.height
            elif mode == "center-x": item["x"] = (min(lefts)+max(rights))/2 - rect.width/2
            elif mode == "center-y": item["y"] = (min(tops)+max(bottoms))/2 - rect.height/2
        self.message = f"Aligned selection: {mode}"

    def distribute_selection(self, axis: str = "x") -> None:
        targets = [target for target in (self.selected_items or ({self.selected} if self.selected else set()))
                   if target[0] != "boss" and self.object_bounds(*target) is not None]
        targets.sort(key=lambda target: self.object_bounds(*target).centerx if axis == "x" else self.object_bounds(*target).centery)
        if len(targets) < 3: self.message = "Select at least three objects to distribute"; return
        rects = [self.object_bounds(*target) for target in targets]
        if any(rect is None for rect in rects): return
        self.snapshot()
        first = rects[0].centerx if axis == "x" else rects[0].centery
        last = rects[-1].centerx if axis == "x" else rects[-1].centery
        step = (last-first)/(len(rects)-1)
        for i, (key, index) in enumerate(targets[1:-1], 1):
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            extent = rects[i].width if axis == "x" else rects[i].height
            item["x" if axis == "x" else "y"] = first + step*i - extent/2
        self.message = "Distributed selection horizontally" if axis == "x" else "Distributed selection vertically"

    def place_rectangle(self, start: tuple[float, float], end: tuple[float, float]) -> None:
        left, right = sorted((start[0], end[0]))
        top, bottom = sorted((start[1], end[1]))
        width, height = max(self.grid, right-left), max(self.grid, bottom-top)
        self.snapshot()
        if self.tool in {"platform", "one_way", "slope"}:
            self._required_doc_value("platforms").append({"id": self._unique_id("platform"), "x": left, "y": top,
                "w": width, "h": height, "one_way": self.tool != "platform",
                "angle": 0.18 if self.tool == "slope" else 0.0})
            self.selected = ("platforms", len(self._required_doc_value("platforms"))-1)
        elif self.tool in {"spikes", "vent"}:
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"), "kind": self.tool,
                "x": left, "y": top, "w": width, "h": height})
            self.selected = ("hazards", len(self.doc.get("hazards", []))-1)
        elif self.tool == "exit":
            self.doc["exit"] = {"x": left, "y": top, "w": width, "h": height}
            self.selected = ("exit", 0)
        self.selected_items = {self.selected} if self.selected else set()

    def hit_test(self, point: tuple[float, float]) -> tuple[str, int] | None:
        if self._document_errors():
            return None
        x, y = point
        movable_fields = self.doc.get("movable_fields", [])
        for i in range(len(movable_fields) - 1, -1, -1):
            item = movable_fields[i]
            if math.hypot(x - float(item.get("x", 0)), y - float(item.get("y", 0))) <= 14:
                return "movable_fields", i
        current_zones = self.doc.get("current_zones", [])
        for i in range(len(current_zones) - 1, -1, -1):
            item = current_zones[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return "current_zones", i
        echo_surfaces = self.doc.get("echo_surfaces", [])
        for i in range(len(echo_surfaces) - 1, -1, -1):
            item = echo_surfaces[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return "echo_surfaces", i
        ecosystem_fields = self.doc.get("ecosystem_fields", [])
        for i in range(len(ecosystem_fields) - 1, -1, -1):
            item = ecosystem_fields[i]
            centre = item.get("center", (0, 0))
            if math.hypot(x - float(centre[0]), y - float(centre[1])) <= 14:
                return "ecosystem_fields", i
        movable_objects = self.doc.get("movable_objects", [])
        for i in range(len(movable_objects) - 1, -1, -1):
            item = movable_objects[i]
            if abs(x - float(item.get("x", 0))) <= max(16, float(item.get("w", 32)) / 2) and abs(y - float(item.get("y", 0))) <= max(16, float(item.get("h", 32)) / 2):
                return "movable_objects", i
        authored_devices = self.doc.get("authored_puzzle", {}).get("devices", [])
        for i in range(len(authored_devices) - 1, -1, -1):
            device = authored_devices[i]
            if abs(x - float(device.get("x", 0))) <= 14 and abs(y - float(device.get("y", 0))) <= 14:
                return "authored_puzzle_devices", i
        for key in ("puzzle_devices", "collectibles", "enemies", "hazards", "platforms"):
            items = self.doc.get(key, [])
            for i in range(len(items) - 1, -1, -1):
                obj = items[i]
                ox, oy = obj["x"], obj["y"]
                w, h = obj.get("w", 38), obj.get("h", 28)
                if ox <= x <= ox + w and oy <= y <= oy + h:
                    return key, i
        if abs(x - self._required_doc_value("start")["x"]) < 24 and abs(y - self._required_doc_value("start")["y"]) < 24:
            return "start", 0
        exit_box = self._required_doc_value("exit")
        if exit_box["x"] <= x <= exit_box["x"] + exit_box["w"] and exit_box["y"] <= y <= exit_box["y"] + exit_box["h"]:
            return "exit", 0
        if self.doc.get("boss") and max(0, self._required_doc_value("width")-100) <= x <= self._required_doc_value("width")-52 and 400 <= y <= 448:
            return "boss", 0
        for i in range(len(self.doc.get("decorations", [])) - 1, -1, -1):
            item = self.doc.get("decorations", [])[i]
            extent = 24 * item.get("scale", 1)
            if abs(x - item["x"]) < extent and abs(y - item["y"]) < extent:
                return "decorations", i
        return None

    def draw(self) -> None:
        errors = self._document_errors()
        if errors:
            self._draw_document_error_screen(errors)
            return
        self.screen.fill((15, 27, 43))
        sw, sh = self.screen.get_size()
        canvas = pygame.Rect(SIDEBAR, 42, sw - SIDEBAR - INSPECTOR, sh - STATUS - 42)
        pygame.draw.rect(self.screen, (19, 51, 70), canvas)
        pygame.draw.rect(self.screen, (35, 44, 58), (0, 0, sw, 42))
        menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
        for name, x in menu_positions.items():
            active = self.menu_open == name
            if active: pygame.draw.rect(self.screen, (54, 105, 130), (x-5, 7, 54, 28), border_radius=4)
            self.screen.blit(self.font.render(name, True, (235, 242, 247)), (x, 13))
        pygame.draw.rect(self.screen, (27, 37, 52), (0, 42, SIDEBAR, sh - STATUS - 42))
        pygame.draw.rect(self.screen, (27, 37, 52), (sw - INSPECTOR, 42, INSPECTOR, sh - STATUS - 42))
        search_rect = pygame.Rect(8, 48, SIDEBAR - 16, 25)
        pygame.draw.rect(self.screen, (10, 18, 29), search_rect, border_radius=4)
        pygame.draw.rect(
            self.screen, (255, 218, 92) if self.palette_search_focus else (76, 105, 126),
            search_rect, 2 if self.palette_search_focus else 1, border_radius=4,
        )
        search_label = self.palette_search or ("Type to filter…" if self.palette_search_focus else "Search palette…")
        search_surface = self.small.render(search_label[:24], True, (245, 248, 250))
        self.screen.blit(search_surface, (14, 54))
        if self.palette_search_focus:
            caret_x = min(search_rect.right - 5, 16 + search_surface.get_width())
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, 53), (caret_x, 68), 2)
        group_names = ("Select", "Terrain", "Hazards", "Enemies", "Items", "Decor", "Markers", "Boss")
        self.screen.blit(self.small.render(f"{self.palette_group + 1}/8 {group_names[self.palette_group]} · 1–8 groups", True, (160, 205, 220)), (10, 78))
        self.screen.set_clip(pygame.Rect(0, 100, SIDEBAR, sh - STATUS - 100))
        palette_entries = self.filtered_palette()
        for i, (label, tool) in enumerate(palette_entries):
            y = 104 + i * 27 - self.palette_scroll
            if y < 46 or y > sh - STATUS - 24:
                continue
            active = tool == self.tool
            rect = pygame.Rect(8, y, SIDEBAR - 16, 24)
            pygame.draw.rect(self.screen, (54, 105, 130) if active else (38, 55, 73), rect, border_radius=4)
            if tool == self.palette_focus_tool:
                pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=4)
            icon = self.palette_icon(tool)
            self.screen.blit(pygame.transform.smoothscale(icon, (round(22*self.ui_scale), round(22*self.ui_scale))), (10, y + 1))
            self.screen.blit(self.small.render(label, True, (245, 248, 250)), (38, y + 5))
        self.screen.set_clip(None)
        if self.hovered_tool and pygame.time.get_ticks()-self.hover_started >= 500:
            label = next((name for name, tool in PALETTE if tool == self.hovered_tool), self.hovered_tool)
            mouse_x, mouse_y = pygame.mouse.get_pos()
            tip = self.small.render(f"{label} · {self.hovered_tool}", True, (245, 248, 250))
            tip_rect = tip.get_rect(topleft=(min(sw-220, mouse_x+12), min(sh-40, mouse_y+12)))
            pygame.draw.rect(self.screen, (12, 22, 36), tip_rect.inflate(12, 8), border_radius=4)
            self.screen.blit(tip, tip_rect)
        self._draw_world(canvas)
        self._draw_inspector(sw, sh)
        self._draw_layer_panel(sw, sh)
        issues = validate_level(self.doc)
        errors = sum(i.severity == "error" for i in issues)
        warnings = sum(i.severity == "warning" for i in issues)
        status = f"{self.message}    Zoom {self.zoom:.1f}×    Grid {self.grid}    Errors {errors} / Warnings {warnings}"
        pygame.draw.rect(self.screen, (10, 17, 28), (0, sh - STATUS, sw, STATUS))
        self.screen.blit(self.small.render(status[:180], True, (215, 225, 233)), (10, sh - STATUS + 7))
        if self.dialog:
            self._draw_dialog(sw, sh)
        if self.help_open:
            self._draw_help(sw, sh)
        if self.context_open:
            actions = self._context_actions()
            x, y = self.context_pos
            context_height = len(actions) * 25 + 8
            rect = pygame.Rect(min(sw-170, x), min(sh-context_height-6, y), 160, context_height)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(actions):
                row_y = rect.y+4+index*25
                if index == self.context_index:
                    focus_rect = pygame.Rect(rect.x+4, row_y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, row_y+5))
        if self.menu_open:
            items = self._menu_definitions()[self.menu_open]
            menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
            rect = pygame.Rect(menu_positions[self.menu_open]-5, 42, 190, len(items)*25+8)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(items):
                y = rect.y+4+index*25
                if index == self.menu_index:
                    focus_rect = pygame.Rect(rect.x+4, y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, y+5))
        pygame.display.flip()

    def _draw_world(self, canvas: pygame.Rect) -> None:
        top = pygame.Color(self._required_doc_value("background")["top"])
        bottom = pygame.Color(self._required_doc_value("background")["bottom"])
        for y in range(canvas.height):
            t = y / max(1, canvas.height)
            colour = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3))
            pygame.draw.line(self.screen, colour, (canvas.left, canvas.top+y), (canvas.right, canvas.top+y))
        def screen_rect(x, y, w, h):
            return pygame.Rect(round(canvas.left + (x-self.camera_x)*self.zoom),
                               round(canvas.top + (y-self.camera_y)*self.zoom),
                               max(1, round(w*self.zoom)), max(1, round(h*self.zoom)))
        if self.show_grid and self.zoom >= .35:
            step = max(10, self.grid)
            first = int(self.camera_x // step) * step
            for x in range(first, int(self.camera_x + canvas.width/self.zoom) + step, step):
                sx = round(canvas.left + (x-self.camera_x)*self.zoom)
                pygame.draw.line(self.screen, (55, 94, 108), (sx, canvas.top), (sx, canvas.bottom), 1)
            first_y = int(self.camera_y // step) * step
            for y in range(first_y, int(self.camera_y + canvas.height/self.zoom) + step, step):
                sy = round(canvas.top + (y-self.camera_y)*self.zoom)
                if canvas.top <= sy <= canvas.bottom:
                    pygame.draw.line(self.screen, (55, 94, 108), (canvas.left, sy), (canvas.right, sy), 1)
        for i, p in enumerate(self._required_doc_value("platforms")):
            rect = screen_rect(p["x"], p["y"], p["w"], p["h"])
            colour = (185, 102, 91) if not p.get("one_way") else (237, 177, 108)
            angle = float(p.get("angle", 0.0))
            if abs(angle) > 0.001:
                cx, cy = rect.center
                half_w, half_h = rect.width/2, rect.height/2
                corners = [(-half_w,-half_h),(half_w,-half_h),(half_w,half_h),(-half_w,half_h)]
                points = [(round(cx+dx*math.cos(angle)-dy*math.sin(angle)),
                           round(cy+dx*math.sin(angle)+dy*math.cos(angle))) for dx,dy in corners]
                pygame.draw.polygon(self.screen, colour, points)
            else:
                pygame.draw.rect(self.screen, colour, rect, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(p["id"], True, (245, 240, 200)), (rect.x+4, rect.y-15))
            if self.selected == ("platforms", i) or ("platforms", i) in self.selected_items:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, h in enumerate(self.doc.get("hazards", [])):
            rect = screen_rect(h["x"], h["y"], h["w"], h["h"])
            pygame.draw.rect(self.screen, (240, 91, 93), rect)
            if self.selected == ("hazards", i) or ("hazards", i) in self.selected_items: pygame.draw.rect(self.screen, (255,255,255), rect, 2)
        for i, e in enumerate(self.doc.get("enemies", [])):
            rect = screen_rect(e["x"], e["y"], 32, 24)
            if e["type"] not in self.enemy_preview_cache:
                try: self.enemy_preview_cache[e["type"]] = self.enemy_sprite_loader.preview(e["type"], 36)
                except (OSError, pygame.error, RuntimeError): self.enemy_preview_cache[e["type"]] = None
            sprite = self.enemy_preview_cache[e["type"]]
            if sprite is not None:
                self.screen.blit(sprite, sprite.get_rect(center=rect.center))
            else:
                pygame.draw.ellipse(self.screen, (226, 124, 111), rect)
                self.screen.blit(self.small.render(e["type"][:3], True, (20, 25, 30)), rect.topleft)
            if ("enemies", i) in self.selected_items or self.selected == ("enemies", i): pygame.draw.ellipse(self.screen, (255,255,255), rect, 2)
            if self.show_overlays:
                host = next((platform for platform in self._required_doc_value("platforms") if platform["id"] == e.get("platform")), None)
                if host:
                    y_line = rect.centery
                    pygame.draw.line(self.screen, (255, 235, 155), (round(canvas.left+(host["x"]-self.camera_x)*self.zoom), y_line), (round(canvas.left+(host["x"]+host["w"]-self.camera_x)*self.zoom), y_line), 1)
        for i, item in enumerate(self.doc.get("movable_objects", [])):
            pos = screen_rect(float(item["x"]) - float(item.get("w", 32)) / 2,
                              float(item["y"]) - float(item.get("h", 32)) / 2,
                              float(item.get("w", 32)), float(item.get("h", 32)))
            pygame.draw.rect(self.screen, (183, 142, 235), pos, border_radius=5)
            pygame.draw.rect(self.screen, (238, 224, 255), pos, 2, border_radius=5)
            for stop in item.get("stops", []):
                if len(stop) == 2:
                    stop_pos = screen_rect(float(stop[0]) - 4, float(stop[1]) - 4, 8, 8)
                    pygame.draw.circle(self.screen, (226, 190, 255), stop_pos.center, max(3, stop_pos.width // 2), 1)
                    pygame.draw.line(self.screen, (161, 130, 205), pos.center, stop_pos.center, 1)
            if ("movable_objects", i) in self.selected_items or self.selected == ("movable_objects", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=6)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(item.get("id", "movable"))[:18], True, (230, 210, 255)), (pos.right + 3, pos.top))
        for i, field in enumerate(self.doc.get("movable_fields", [])):
            centre = screen_rect(float(field["x"]) - 4, float(field["y"]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (183, 132, 255), centre, radius, 1)
            pygame.draw.circle(self.screen, (225, 203, 255), centre, max(4, round(5 * self.zoom)), 2)
            if ("movable_fields", i) in self.selected_items or self.selected == ("movable_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, zone in enumerate(self.doc.get("current_zones", [])):
            rect = screen_rect(float(zone["x"]), float(zone["y"]), float(zone["w"]), float(zone["h"]))
            pygame.draw.rect(self.screen, (82, 170, 230), rect, 2, border_radius=4)
            if ("current_zones", i) in self.selected_items or self.selected == ("current_zones", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(zone.get("id", "current"))[:18], True, (170, 220, 255)), (rect.x + 3, rect.y + 3))
        profile = self.doc.get("surface_profile")
        if isinstance(profile, dict):
            waterline = screen_rect(0, float(profile.get("waterline_y", 0)), float(self._required_doc_value("width")), 2)
            pygame.draw.line(self.screen, (95, 220, 235), waterline.topleft, waterline.topright, 2)
            for hole in profile.get("holes", []):
                opening = screen_rect(float(hole.get("x", 0)), float(hole.get("y", 0)), float(hole.get("w", 0)), float(hole.get("h", 0)))
                pygame.draw.rect(self.screen, (255, 220, 130), opening, 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render(str(hole.get("id", "opening")), True, (255, 220, 130)), opening.topleft)
        for i, surface in enumerate(self.doc.get("echo_surfaces", [])):
            rect = screen_rect(float(surface["x"]), float(surface["y"]), float(surface["w"]), float(surface["h"]))
            pygame.draw.rect(self.screen, (180, 155, 225), rect, 2)
            if ("echo_surfaces", i) in self.selected_items or self.selected == ("echo_surfaces", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, field in enumerate(self.doc.get("ecosystem_fields", [])):
            centre = screen_rect(float(field["center"][0]) - 4, float(field["center"][1]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (95, 220, 195), centre, radius, 1)
            pygame.draw.circle(self.screen, (180, 255, 232), centre, max(4, round(5 * self.zoom)), 2)
            if ("ecosystem_fields", i) in self.selected_items or self.selected == ("ecosystem_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, device in enumerate(self.doc.get("puzzle_devices", [])):
            pos = screen_rect(device["x"] - 10, device["y"] - 10, 20, 20)
            pygame.draw.circle(self.screen, (104, 221, 235), pos.center, max(6, pos.width // 2), 3)
            pygame.draw.circle(self.screen, (235, 248, 255), pos.center, max(2, pos.width // 5))
            if ("puzzle_devices", i) in self.selected_items or self.selected == ("puzzle_devices", i):
                pygame.draw.circle(self.screen, (255, 255, 255), pos.center, max(9, pos.width // 2 + 3), 2)
            if self.show_overlays:
                self.screen.blit(self.small.render(device.get("label", device["id"])[:18], True, (205, 240, 250)), (pos.right + 3, pos.top))
        # Imported campaign devices use a distinct amber marker: these are
        # editable authored inventory records, not generic runtime switches.
        for i, device in enumerate(self.doc.get("authored_puzzle", {}).get("devices", [])):
            pos = screen_rect(float(device.get("x", 0)) - 9, float(device.get("y", 0)) - 9, 18, 18)
            pygame.draw.rect(self.screen, (238, 174, 76), pos, 2, border_radius=3)
            pygame.draw.circle(self.screen, (255, 224, 160), pos.center, max(2, pos.width // 5))
            if ("authored_puzzle_devices", i) in self.selected_items or self.selected == ("authored_puzzle_devices", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=4)
            if self.show_overlays:
                label = device.get("label", device.get("id", "device"))
                self.screen.blit(self.small.render(str(label)[:18], True, (255, 215, 150)), (pos.right + 3, pos.top))
        for i, c in enumerate(self.doc.get("collectibles", [])):
            pos = screen_rect(c["x"], c["y"], 24, 24)
            pygame.draw.circle(self.screen, (255, 218, 112), pos.center, max(5, pos.width//2))
            if ("collectibles", i) in self.selected_items or self.selected == ("collectibles", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(6, pos.width//2), 2)
        for i, d in enumerate(self.doc.get("decorations", [])):
            pos = screen_rect(d["x"], d["y"], 18, 24)
            pygame.draw.circle(self.screen, (82, 191, 157), pos.center, max(4, pos.width//2))
            if ("decorations", i) in self.selected_items or self.selected == ("decorations", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(5, pos.width//2), 2)
        start = screen_rect(self._required_doc_value("start")["x"], self._required_doc_value("start")["y"], 18, 26)
        pygame.draw.polygon(self.screen, (245, 245, 245), [start.topleft, (start.left+start.width, start.top+6), (start.left, start.bottom)])
        ex = self._required_doc_value("exit")
        pygame.draw.rect(self.screen, (114, 221, 193), screen_rect(ex["x"], ex["y"], ex["w"], ex["h"]), 2)
        boss = self.doc.get("boss")
        if boss:
            boss_id = boss.get("id", "")
            if boss_id not in self.boss_preview_cache:
                try: self.boss_preview_cache[boss_id] = self.boss_sprite_loader.preview(boss_id, 64)
                except (OSError, pygame.error, RuntimeError): self.boss_preview_cache[boss_id] = None
            sprite = self.boss_preview_cache[boss_id]
            boss_pos = screen_rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
            if sprite is not None: self.screen.blit(sprite, sprite.get_rect(center=boss_pos.center))
            else: pygame.draw.circle(self.screen, (173, 125, 218), boss_pos.center, 20, 3)
        if self.selected:
            selected_bounds = self.object_bounds(*self.selected)
            if selected_bounds and (self.selected[0] == "exit" or self.selected[0] in {"platforms", "hazards"}):
                left = canvas.left + (selected_bounds.left-self.camera_x)*self.zoom
                right = canvas.left + (selected_bounds.right-self.camera_x)*self.zoom
                top = canvas.top + (selected_bounds.top-self.camera_y)*self.zoom
                bottom = canvas.top + (selected_bounds.bottom-self.camera_y)*self.zoom
                handle_points = [(left,top),((left+right)/2,top),(right,top),(right,(top+bottom)/2),
                                 (right,bottom),((left+right)/2,bottom),(left,bottom),(left,(top+bottom)/2)]
                for hx, hy in handle_points:
                    pygame.draw.rect(self.screen, (250,250,250), pygame.Rect(hx-4,hy-4,8,8))
                if self.selected[0] == "platforms":
                    pygame.draw.circle(self.screen, (255, 215, 120), (round((left+right)/2), round(top-20)), 5)
        if self.placement_start and self.placement_end:
            left = canvas.left + (min(self.placement_start[0], self.placement_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.placement_start[1], self.placement_end[1])-self.camera_y)*self.zoom
            width = max(1, abs(self.placement_end[0]-self.placement_start[0])*self.zoom)
            height = max(1, abs(self.placement_end[1]-self.placement_start[1])*self.zoom)
            pygame.draw.rect(self.screen, (255, 255, 255), pygame.Rect(left, top, width, height), 2)
        if self.box_start and self.box_end:
            left = canvas.left + (min(self.box_start[0], self.box_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.box_start[1], self.box_end[1])-self.camera_y)*self.zoom
            width = abs(self.box_end[0]-self.box_start[0])*self.zoom
            height = abs(self.box_end[1]-self.box_start[1])*self.zoom
            pygame.draw.rect(self.screen, (150, 225, 255), pygame.Rect(left, top, width, height), 1)
        if self.show_overlays:
            self.screen.blit(self.small.render("Jump reach · camera viewport · patrol ranges · platform IDs", True, (240, 240, 210)), (canvas.left+8, canvas.top+8))
            cursor_x = canvas.left + (self.cursor_world[0]-self.camera_x)*self.zoom
            cursor_y = canvas.top + (self.cursor_world[1]-self.camera_y)*self.zoom
            pygame.draw.circle(self.screen, (180, 225, 245), (round(cursor_x), round(cursor_y)), max(1, round(200*self.zoom)), 1)
            pygame.draw.rect(self.screen, (180, 225, 245), (round(cursor_x-480*self.zoom), round(cursor_y-270*self.zoom), round(960*self.zoom), round(540*self.zoom)), 1)
            if self.doc.get("boss"):
                arena = next((p for p in reversed(self._required_doc_value("platforms")) if not p.get("one_way")), None)
                if arena:
                    arena_rect = screen_rect(arena["x"], arena["y"], arena["w"], 210)
                    pygame.draw.rect(self.screen, (255, 190, 130), arena_rect, 2)
        if self.show_minimap:
            mini = pygame.Rect(canvas.right-150, canvas.bottom-55, 140, 45)
            pygame.draw.rect(self.screen, (8, 20, 32), mini)
            scale = mini.width / max(1, self._required_doc_value("width"))
            y_scale = mini.height / max(1, self._required_doc_value("height"))
            for platform in self._required_doc_value("platforms"):
                pygame.draw.rect(self.screen, (210, 150, 120), (mini.x+platform["x"]*scale, mini.y+platform["y"]*y_scale, max(1,platform["w"]*scale), max(1,platform["h"]*y_scale)))
            view = pygame.Rect(mini.x+self.camera_x*scale, mini.y+self.camera_y*y_scale, max(2,canvas.width/self.zoom*scale), max(2,canvas.height/self.zoom*y_scale))
            pygame.draw.rect(self.screen, (240, 240, 240), view, 1)

    def _property_item(self):
        if not self.selected: return None
        key, index = self.selected
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            return devices[index] if index < len(devices) else None
        if key == "surface_profile":
            return self.doc.get("surface_profile")
        if isinstance(self.doc.get(key), list):
            return self.doc.get(key, [])[index] if index < len(self.doc.get(key, [])) else None
        return self.doc.get(key)

    def _reference_options(self, key: str, field: str) -> tuple[str, ...]:
        platforms = tuple(str(item.get("id")) for item in self.doc.get("platforms", [])
                          if isinstance(item, dict) and item.get("id"))
        devices = tuple(str(item.get("id")) for item in self.doc.get("puzzle_devices", [])
                        if isinstance(item, dict) and item.get("id"))
        objects = tuple(str(item.get("id")) for item in self.doc.get("movable_objects", [])
                        if isinstance(item, dict) and item.get("id"))
        if key == "enemies" and field == "platform":
            return platforms
        if key == "movable_fields" and field == "controller_id":
            return devices
        if key == "ecosystem_fields" and field == "source_id":
            return ("none", *devices)
        if key == "movable_fields" and field == "object_ids":
            return objects
        if key in {"movable_fields", "current_zones"} and field == "requires":
            return devices
        if key == "puzzle_devices" and field == "requires":
            return (*(item for item in devices if not self.selected or item != self._property_item().get("id")), *(f"object:{item}" for item in objects))
        return ()

    def _toggle_reference_option(self, field: str, option: str) -> None:
        if not self.selected:
            return
        key, _ = self.selected
        item = self._property_item()
        if not isinstance(item, dict):
            return
        current = item.get(field, [])
        if not isinstance(current, list):
            current = []
        if field == "object_ids":
            updated = [value for value in current if isinstance(value, str)]
            if option in updated:
                updated.remove(option)
            else:
                updated.append(option)
        else:
            updated = [dict(value) for value in current if isinstance(value, dict)]
            existing = next((entry for entry in updated if entry.get("id") == option), None)
            if existing is not None:
                updated.remove(existing)
            else:
                state: object = 1 if option.startswith("object:") else True
                updated.append({"id": option, "state": state})
        self.snapshot()
        item[field] = updated
        self.message = f"Updated {field} references"

    def _inspector_specs(self) -> list[tuple[str, str, object, str, tuple[str, ...]]]:
        enum_values = {
            "objective": ("reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"),
            "objective.target": ("badge", "powerup", "either"),
            "boss": ("none", *sorted(BOSS_IDS)),
            "id": tuple(sorted(BOSS_IDS)),
            "type": tuple(sorted(ENEMY_TYPES)),
            "power_up": ("sea-berry", "golden-krill", "bubble-shell", "double-shot"),
            "theme.style": ("coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"),
        }
        specs: list[tuple[str, str, object, str, tuple[str, ...]]] = []
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if not isinstance(item, dict): return specs
            for field, value in item.items():
                if field == "id" and key != "boss": continue
                kind, options = "text", ()
                reference_options = self._reference_options(key, field)
                if reference_options and field in {"object_ids", "requires"}:
                    kind, options = "refs", reference_options
                if isinstance(value, bool): kind = "bool"
                elif isinstance(value, (int, float)): kind = "number"
                elif key == "echo_surfaces" and field == "material":
                    kind, options = "enum", ("stone", "hollow", "absorbing")
                elif key == "ecosystem_fields" and field == "type":
                    kind, options = "enum", ("attract", "repel", "flee_light", "lure")
                elif key == "ecosystem_fields" and field == "falloff":
                    kind, options = "enum", ("linear", "smoothstep", "constant")
                elif field == "type": kind, options = "enum", enum_values["type"]
                elif field == "kind":
                    options = (("spikes", "vent") if key == "hazards" else
                               ("powerup", "life", "checkpoint", "badge") if key == "collectibles" else
                               tuple(_decoration_kinds()))
                    kind = "enum"
                elif field == "power_up": kind, options = "enum", enum_values["power_up"]
                elif field == "platform": kind, options = "enum", tuple(p["id"] for p in self._required_doc_value("platforms"))
                elif key == "movable_fields" and field == "controller_id":
                    kind, options = "enum", tuple(device["id"] for device in self.doc.get("puzzle_devices", []))
                elif key == "ecosystem_fields" and field == "source_id":
                    kind, options = "enum", ("none", *(device["id"] for device in self.doc.get("puzzle_devices", [])))
                elif field == "id" and key == "boss": kind, options = "enum", enum_values["id"]
                elif field in {"terrain", "trim", "accent", "detail"}: kind = "color"
                if key == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "movable_fields" and field in {"object_ids", "requires"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "ecosystem_fields" and field in {"center", "targets", "when"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "surface_profile" and field == "holes":
                    value = json.dumps(value, separators=(",", ":"))
                if key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                specs.append((field, field.replace("_", " ").title(), value, kind, options))
            return specs
        objective = self.doc.get("objective", {"type": "reach_exit"})
        specs.extend([
            ("name", "Name", self.doc.get("name", ""), "text", ()),
            ("author", "Author", self.doc.get("author", ""), "text", ()),
            ("description", "Description", self.doc.get("description", ""), "text", ()),
            ("width", "Width", self.doc.get("width", 4800), "number", ()),
            ("height", "Height", self.doc.get("height", 840), "number", ()),
            ("realm", "Realm", self.doc.get("realm", ""), "text", ()),
            ("objective", "Objective", objective.get("type", "reach_exit"), "enum", enum_values["objective"]),
        ])
        if self.doc.get("light_network") is not None:
            specs.append((
                "light_network", "Light Network (JSON)",
                json.dumps(self.doc.get("light_network", {}), separators=(",", ":")), "text", (),
            ))
        if objective.get("type") == "collect_n":
            specs.extend([
                ("objective.count", "Objective count", objective.get("count", 1), "number", ()),
                ("objective.target", "Objective target", objective.get("target", "either"), "enum", enum_values["objective.target"]),
            ])
        specs.append(("boss", "Boss", (self.doc.get("boss") or {}).get("id", "none"), "enum", enum_values["boss"]))
        for group, fields in (("background", ("top", "bottom")), ("theme", ("terrain", "trim", "accent", "detail"))):
            for field in fields:
                name = f"{group}.{field}"
                specs.append((name, name.replace(".", " ").title(), self.doc.get(group, {}).get(field, ""), "color", ()))
        specs.append(("theme.style", "Theme style", self._required_doc_value("theme").get("style", "coral"), "enum", enum_values["theme.style"]))
        authored = self.doc.get("authored_puzzle")
        if isinstance(authored, dict):
            for section in ("settings", "module_constants"):
                values = authored.get(section, {})
                if not isinstance(values, dict):
                    continue
                for setting_name, setting_value in sorted(values.items()):
                    field = f"authored_puzzle.{section}.{setting_name}"
                    label = f"{section[:-1].title()}: {setting_name}"
                    if isinstance(setting_value, bool):
                        kind = "bool"
                        display_value = setting_value
                    elif isinstance(setting_value, (int, float)):
                        kind = "number"
                        display_value = setting_value
                    elif isinstance(setting_value, (dict, list)):
                        kind = "text"
                        display_value = json.dumps(setting_value, separators=(",", ":"), sort_keys=True)
                    else:
                        kind = "text"
                        display_value = setting_value
                    specs.append((field, label, display_value, kind, ()))
        return specs

    def _set_inspector_value(self, field: str, value: object) -> None:
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if isinstance(item, dict):
                if key == "ecosystem_fields" and field == "source_id" and value == "none":
                    item[field] = None
                elif key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    try:
                        parsed = value if isinstance(value, list) else json.loads(str(value))
                    except (TypeError, json.JSONDecodeError):
                        self.message = "Dependencies must be a valid JSON array"
                        return
                    if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                        self.message = "Dependencies must be a JSON array of objects"
                        return
                    item[field] = parsed
                else:
                    item[field] = value
            return
        if field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.setdefault("authored_puzzle", {})
            authored.setdefault(section, {})[name] = value
        elif field.startswith("background.") or field.startswith("theme."):
            group, name = field.split(".", 1)
            self._required_doc_value(group)[name] = value
        elif field == "objective":
            previous = self.doc.get("objective", {})
            self.doc["objective"] = {"type": value}
            if value == "collect_n":
                self.doc.get("objective", {}).update({"count": previous.get("count", 1), "target": previous.get("target", "either")})
        elif field == "objective.count":
            self.doc.setdefault("objective", {})["count"] = int(value)
        elif field == "objective.target":
            self.doc.setdefault("objective", {})["target"] = value
        elif field == "boss":
            self.doc["boss"] = None if value == "none" else {"id": value}
        else:
            self.doc[field] = value

    def _inspector_step(self, field: str) -> float:
        if field in {"width", "height", "x", "y", "w", "h"}: return 10.0
        if field == "angle": return math.radians(5)
        if field == "scale": return 0.1
        return 1.0

    def _apply_inspector_value(self, field: str, value: object) -> None:
        previous_message = self.message
        if not self.selected and field == "light_network":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Light network must be valid JSON"
                return
            if not isinstance(parsed, dict):
                self.message = "Light network must be a JSON object"
                return
            value = parsed
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            self.message = "Authored puzzle devices are preserved read-only; use Convert to editable device."
            return
        if self.selected and self.selected[0] == "surface_profile" and field == "holes":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Surface openings must be valid JSON"
                return
            if not isinstance(parsed, list) or any(not isinstance(hole, dict) for hole in parsed):
                self.message = "Surface openings must be an array of opening objects"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{field} must be valid JSON"
                return
            if field == "bounds" and (not isinstance(parsed, list) or len(parsed) != 4):
                self.message = "Bounds must be [min_x,max_x,min_y,max_y]"
                return
            if field == "stops" and (not isinstance(parsed, list) or any(not isinstance(stop, list) or len(stop) != 2 for stop in parsed)):
                self.message = "Stops must be an array of [x,y] pairs"
                return
            if field == "field_response_tags" and (not isinstance(parsed, list) or any(not isinstance(tag, str) or not tag.strip() for tag in parsed)):
                self.message = "Field response tags must be an array of non-empty strings"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_fields" and field in {"object_ids", "requires"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{'Object IDs' if field == 'object_ids' else 'Field activation dependencies'} must be a valid JSON array"
                return
            if field == "object_ids":
                if not isinstance(parsed, list) or any(not isinstance(item, str) or not item.strip() for item in parsed):
                    self.message = "Object IDs must be an array of non-empty strings"
                    return
            elif not isinstance(parsed, list) or any(
                not isinstance(item, dict)
                or not isinstance(item.get("id"), str) or not item["id"].strip()
                or type(item.get("state", True)) not in (bool, int)
                for item in parsed
            ):
                self.message = 'Field activation dependencies must be an array of {"id","state"} objects'
                return
            value = parsed
        if self.selected and self.selected[0] in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Dependencies must be a valid JSON array"
                return
            if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                self.message = "Dependencies must be a JSON array of objects"
                return
            value = parsed
        self.snapshot()
        self._set_inspector_value(field, value)
        if self.message == previous_message:
            self.message = f"Updated {field}"

    def _adjust_inspector_number(self, field: str, delta: float) -> None:
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row is None: return
        value = float(row["value"]) + delta
        if field in {"width", "height", "w", "h", "objective.count"}: value = max(10 if field != "objective.count" else 1, value)
        if field == "scale": value = max(0.1, min(5.0, value))
        if field == "angle": value = max(-math.pi, min(math.pi, value))
        if field == "width": value = min(20000, value)
        if field == "height": value = min(2000, value)
        if field in {"x", "y"}: value = max(0, value)
        cast_value = int(round(value)) if isinstance(row["value"], int) else value
        self._apply_inspector_value(field, cast_value)

    def _open_inspector_popup(self, field: str, options: tuple[str, ...], kind: str) -> None:
        value = next((row["value"] for row in self.inspector_rows if row["field"] == field), None)
        self.inspector_popup = {"field": field, "options": options, "kind": kind,
                                "index": options.index(str(value)) if str(value) in options else 0, "scroll": 0}
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row:
            control = row["control"]
            self.inspector_popup_rect = pygame.Rect(control.x, control.bottom+2, max(120, control.width), min(180, max(1, len(options))*23+8))
        else:
            self.inspector_popup_rect = None

    def _choose_inspector_popup(self, index: int) -> None:
        if not self.inspector_popup: return
        options = self.inspector_popup["options"]
        if 0 <= index < len(options):
            if self.inspector_popup["kind"] == "refs":
                self._toggle_reference_option(self.inspector_popup["field"], options[index])
            else:
                self._apply_inspector_value(self.inspector_popup["field"], options[index])
        self.inspector_popup = None
        self.inspector_popup_rect = None

    def _handle_inspector_click(self, pos: tuple[int, int]) -> bool:
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            if rect.collidepoint(pos):
                if self.inspector_popup["kind"] == "color":
                    col = max(1, rect.width//26)
                    index = ((pos[1]-rect.y-4)//24)*col + (pos[0]-rect.x-4)//24
                else:
                    index = self.inspector_popup.get("scroll", 0) + (pos[1]-rect.y-4)//23
                self._choose_inspector_popup(index)
                return True
            self.inspector_popup = None
            self.inspector_popup_rect = None
        for index, row in enumerate(self.inspector_rows):
            if row["rect"].collidepoint(pos):
                self.inspector_focus_index = index
                field, kind = row["field"], row["kind"]
                if kind == "bool":
                    self._apply_inspector_value(field, not bool(row["value"]))
                elif kind == "enum":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "refs":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "color":
                    self._open_inspector_popup(field, ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8"), "color")
                elif kind == "number":
                    if row["minus"].collidepoint(pos): self._adjust_inspector_number(field, -self._inspector_step(field))
                    elif row["plus"].collidepoint(pos): self._adjust_inspector_number(field, self._inspector_step(field))
                    else:
                        self.inspector_drag = (field, pos[0], float(row["value"]))
                        self.inspector_drag_snapshotted = False
                else:
                    self.dialog = "property" if self.selected else "level"
                    self.dialog_text = f"{field}={row['value']}"
                return True
        return False

    def _activate_inspector_focus(self) -> None:
        row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
        if row is None: return
        if row["kind"] == "bool": self._apply_inspector_value(row["field"], not bool(row["value"]))
        elif row["kind"] in {"enum", "color", "refs"}:
            options = row["options"] if row["kind"] in {"enum", "refs"} else ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8")
            self._open_inspector_popup(row["field"], options, row["kind"])
        elif row["kind"] == "number":
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"
        else:
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"

    def _move_inspector_focus(self, delta: int) -> None:
        specs = self._inspector_specs()
        if not specs: self.inspector_focus_index = None; return
        if self.inspector_focus_index is None:
            self.inspector_focus_index = 0
        else:
            self.inspector_focus_index = (self.inspector_focus_index+delta) % len(specs)
        visible_height = max(0, self.screen.get_height()-330-158)
        top = self.inspector_focus_index*24
        if top < self.inspector_scroll: self.inspector_scroll = top
        elif top+24 > self.inspector_scroll+visible_height: self.inspector_scroll = max(0,top+24-visible_height)

    def reorder_draw_order(self, key: str, source_index: int, destination_index: int) -> None:
        if not isinstance(self.doc.get(key), list): return
        items = self.doc.get(key, [])
        if not (0 <= source_index < len(items) and 0 <= destination_index < len(items)) or source_index == destination_index: return
        self.snapshot()
        item = items.pop(source_index)
        if source_index < destination_index: destination_index -= 1
        destination_index = max(0,min(destination_index,len(items)))
        items.insert(destination_index, item)
        self.selected = (key, destination_index)
        self.selected_items = {self.selected}
        self.message = f"Reordered {key[:-1]} draw order"

    def _layer_items(self) -> list[tuple[str, int, dict]]:
        return [(key, index, obj) for key in ("platforms", "hazards", "decorations", "enemies", "collectibles")
                for index, obj in enumerate(self.doc.get(key, []))]

    def _move_layer_focus(self, delta: int) -> bool:
        items = self._layer_items()
        if not items:
            self.layer_focus_index = None
            self.layer_scroll = 0
            return False
        current = self.layer_focus_index
        self.layer_focus_index = 0 if current is None else (current + delta) % len(items)
        visible = max(1, (min(300, self.screen.get_height()-STATUS-120)-40)//24)
        if self.layer_focus_index < self.layer_scroll:
            self.layer_scroll = self.layer_focus_index
        elif self.layer_focus_index >= self.layer_scroll + visible:
            self.layer_scroll = self.layer_focus_index - visible + 1
        return True

    def _activate_layer_focus(self) -> bool:
        items = self._layer_items()
        if self.layer_focus_index is None or not 0 <= self.layer_focus_index < len(items):
            return False
        key, index, _ = items[self.layer_focus_index]
        self.selected = (key, index)
        self.selected_items = {self.selected}
        self.message = f"Selected {key[:-1]} from draw order"
        return True

    def _draw_layer_panel(self, sw: int, sh: int) -> None:
        self.layer_rows = []
        if not self.layer_panel_open: return
        rect = pygame.Rect(sw-INSPECTOR-210, 100, 200, min(300, sh-STATUS-120))
        pygame.draw.rect(self.screen, (18,30,47), rect, border_radius=6)
        pygame.draw.rect(self.screen, (128,191,205), rect, 1, border_radius=6)
        self.screen.blit(self.small.render("Draw order · ↑/↓ focus · Enter select · Esc close",True,(245,248,250)),(rect.x+8,rect.y+8))
        items = self._layer_items()
        visible = max(1,(rect.height-40)//24)
        self.layer_scroll = max(0,min(self.layer_scroll,max(0,len(items)-visible)))
        for row_index,(key,index,obj) in enumerate(items[self.layer_scroll:self.layer_scroll+visible]):
            y = rect.y+32+row_index*24
            row = pygame.Rect(rect.x+6,y,rect.width-12,22)
            absolute_index = self.layer_scroll + row_index
            if self.selected == (key,index): pygame.draw.rect(self.screen,(54,105,130),row,border_radius=3)
            elif self.layer_drag == (key,index): pygame.draw.rect(self.screen,(79,115,93),row,border_radius=3)
            if self.layer_focus_index == absolute_index:
                pygame.draw.rect(self.screen,(255,220,135),row,2,border_radius=3)
            label = str(obj.get("id",obj.get("kind",obj.get("type",key[:-1]))))
            self.screen.blit(self.small.render(f"{key[:-1]} · {label}"[:25],True,(225,233,238)),(row.x+5,row.y+4))
            self.layer_rows.append((row,key,index))
            if self.layer_drop_index == row_index and self.layer_drag:
                pygame.draw.line(self.screen,(255,220,135),(row.x,row.y),(row.right,row.y),2)
        if not items: self.screen.blit(self.small.render("No drawable objects",True,(190,205,215)),(rect.x+8,rect.y+40))

    def _draw_inspector(self, sw: int, sh: int) -> None:
        x = sw - INSPECTOR + 14
        self.boss_fix_rect = None
        self.inspector_rows = []
        self.screen.blit(self.font.render("Properties", True, (240, 244, 247)), (x, 56))
        self.screen.blit(self.small.render(self.doc.get("name", "Untitled"), True, (191, 213, 226)), (x, 84))
        self.screen.blit(self.small.render(f"World: {self._required_doc_value("width")} × {self._required_doc_value("height")}", True, (191, 213, 226)), (x, 104))
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            badge = self.small.render("PRESERVED · READ ONLY  |  Ctrl+E: convert simple device", True, (255, 205, 125))
            self.screen.blit(badge, (x, 132))
        if len(self.selected_items) > 1:
            self.screen.blit(self.small.render(f"{len(self.selected_items)} objects selected", True, (255, 220, 135)), (x, 132))
            actions = (("Align L", "left"), ("Align R", "right"), ("Align T", "top"),
                       ("Align B", "bottom"), ("Center X", "center-x"), ("Center Y", "center-y"),
                       ("Dist X", "dist-x"), ("Dist Y", "dist-y"))
            for index, (label, action) in enumerate(actions):
                row, col = divmod(index, 2)
                rect = pygame.Rect(x + col*108, 158 + row*30, 100, 24)
                pygame.draw.rect(self.screen, (49, 83, 105), rect, border_radius=4)
                self.screen.blit(self.small.render(label, True, (245, 248, 250)), (rect.x+8, rect.y+5))
        else:
            if self.selected:
                key, index = self.selected
                self.screen.blit(self.small.render(f"Selected: {key} {index+1}", True, (255, 220, 135)), (x, 132))
            else:
                self.screen.blit(self.small.render("Level properties · Ctrl+L", True, (255, 220, 135)), (x, 132))
            specs = self._inspector_specs()
            row_height = 24
            clip_rect = pygame.Rect(x, 158, INSPECTOR-28, max(0, sh-330-158))
            old_clip = self.screen.get_clip()
            self.screen.set_clip(clip_rect)
            for n, (field, label, value, kind, options) in enumerate(specs):
                y = 158+n*row_height-self.inspector_scroll
                if y < 158-row_height or y > sh-330: continue
                rect = pygame.Rect(x, y, INSPECTOR-28, 22)
                control = pygame.Rect(x+94, y+2, INSPECTOR-28-98, 18)
                selected = self.inspector_focus_index == n
                pygame.draw.rect(self.screen, (44, 66, 84) if selected else (38, 55, 73), rect, border_radius=3)
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label[:13], True, (210, 221, 229)), (x+5, y+4))
                minus = pygame.Rect(control.x, control.y, 18, 18)
                plus = pygame.Rect(control.right-18, control.y, 18, 18)
                if kind == "number":
                    pygame.draw.rect(self.screen, (62, 91, 112), minus, border_radius=3)
                    pygame.draw.rect(self.screen, (62, 91, 112), plus, border_radius=3)
                    self.screen.blit(self.small.render("−", True, (245,245,245)), (minus.x+5, minus.y+2))
                    self.screen.blit(self.small.render("+", True, (245,245,245)), (plus.x+5, plus.y+2))
                    text = f"{value:.2f}" if isinstance(value, float) else str(value)
                    self.screen.blit(self.small.render(text[:8], True, (250, 230, 170)), (minus.right+5, control.y+2))
                elif kind == "bool":
                    box = pygame.Rect(control.x+3, control.y+2, 14, 14)
                    pygame.draw.rect(self.screen, (225, 230, 232), box, 1, border_radius=2)
                    if value: pygame.draw.line(self.screen, (130, 225, 175), box.topleft, box.bottomright, 2)
                    self.screen.blit(self.small.render("On" if value else "Off", True, (235,240,245)), (box.right+7, control.y+2))
                elif kind == "enum":
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:12], True, (245, 235, 190)), (control.x+5, control.y+2))
                    self.screen.blit(self.small.render("▾", True, (220,230,240)), (control.right-14, control.y+1))
                elif kind == "color":
                    colour_rect = pygame.Rect(control.x+3, control.y+2, 24, 14)
                    try: pygame.draw.rect(self.screen, pygame.Color(str(value)), colour_rect)
                    except ValueError: pygame.draw.rect(self.screen, (120,120,120), colour_rect)
                    pygame.draw.rect(self.screen, (220,230,235), colour_rect, 1)
                    self.screen.blit(self.small.render(str(value)[:9], True, (235,240,245)), (colour_rect.right+5, control.y+2))
                else:
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:13], True, (245, 235, 190)), (control.x+5, control.y+2))
                self.inspector_rows.append({"rect": rect, "control": control, "minus": minus,
                                            "plus": plus, "field": field, "label": label,
                                            "kind": kind, "options": options, "value": value,
                                            "index": n})
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 1, border_radius=3)
            self.screen.set_clip(old_clip)
        if self.validation_visible:
            issues = validate_level(self.doc)
            y = max(450, sh - 270)
            self.screen.blit(self.font.render("Validation", True, (240, 244, 247)), (x, y))
            self.validation_fix_rect = None
            self.validation_fix_action = None
            start_problem = any(issue.severity == "error" and issue.object_id == "start"
                                and "supports the start position" in issue.message for issue in issues)
            selected_enemies = self.doc.get("enemies", [])
            enemy_problem = (
                self.selected is not None and self.selected[0] == "enemies"
                and 0 <= self.selected[1] < len(selected_enemies)
                and any(issue.severity == "error" and issue.object_id == selected_enemies[self.selected[1]].get("id")
                        and "references missing platform" in issue.message for issue in issues)
            )
            if start_problem or enemy_problem:
                self.validation_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                self.validation_fix_action = "start" if start_problem else "enemy"
                pygame.draw.rect(self.screen, (62, 112, 101), self.validation_fix_rect, border_radius=4)
                caption = "Fix start" if start_problem else "Attach enemy"
                self.screen.blit(self.small.render(caption, True, (250, 250, 245)),
                                 (self.validation_fix_rect.x+6, self.validation_fix_rect.y+5))
            if self.doc.get("boss") and any(
                issue.severity == "error" and (
                    "boss arena rule" in issue.message or "last non-one-way arena platform" in issue.message
                ) for issue in issues
            ):
                self.boss_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                pygame.draw.rect(self.screen, (62, 112, 101), self.boss_fix_rect, border_radius=4)
                self.screen.blit(self.small.render("Fix boss arena", True, (250, 250, 245)),
                                 (self.boss_fix_rect.x+6, self.boss_fix_rect.y+5))
            for i, issue in enumerate(issues[:8]):
                colour = (255, 150, 150) if issue.severity == "error" else (255, 220, 135)
                self.screen.blit(self.small.render(f"{'!' if issue.severity == 'error' else '△'} {str(issue)[:29]}", True, colour), (x, y+25+i*18))
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            pygame.draw.rect(self.screen, (17, 29, 43), rect, border_radius=4)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=4)
            if self.inspector_popup["kind"] == "color":
                for i, colour in enumerate(self.inspector_popup["options"]):
                    col, row = i%4, i//4
                    swatch = pygame.Rect(rect.x+6+col*28, rect.y+6+row*24, 22, 18)
                    pygame.draw.rect(self.screen, pygame.Color(colour), swatch)
                    if i == self.inspector_popup["index"]: pygame.draw.rect(self.screen, (255,255,255), swatch, 2)
            else:
                options = self.inspector_popup["options"]
                visible = max(1, (rect.height-8)//23)
                scroll = self.inspector_popup.get("scroll", 0)
                selected_refs: set[str] = set()
                if self.inspector_popup["kind"] == "refs" and self.selected:
                    current_item = self._property_item()
                    current_values = current_item.get(self.inspector_popup["field"], []) if isinstance(current_item, dict) else []
                    if self.inspector_popup["field"] == "object_ids":
                        selected_refs = {str(value) for value in current_values if isinstance(value, str)}
                    else:
                        selected_refs = {str(value.get("id")) for value in current_values
                                         if isinstance(value, dict) and value.get("id")}
                for i, option in enumerate(options[scroll:scroll+visible]):
                    row_y = rect.y+4+i*23
                    if scroll+i == self.inspector_popup["index"]:
                        pygame.draw.rect(self.screen, (54,105,130), (rect.x+3,row_y,rect.width-6,22), border_radius=3)
                    prefix = "✓ " if option in selected_refs else "  "
                    self.screen.blit(self.small.render((prefix + str(option))[:20], True, (242,247,250)), (rect.x+8,row_y+4))

    def reorder_selection(self, direction: str) -> bool:
        """Reorder selected objects within their own draw-order collections."""
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        grouped: dict[str, set[int]] = {}
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                grouped.setdefault(key, set()).add(index)
        if not grouped or direction not in {"front", "back", "forward", "backward"}:
            return False

        changes: dict[str, tuple[list[dict], set[int]]] = {}
        changed = False
        for key, indices in grouped.items():
            items = self.doc.get(key, [])
            reordered_items = list(items)
            selected_indices = set(indices)
            if direction in {"front", "back"}:
                moving = [items[index] for index in sorted(indices)]
                remaining = [item for index, item in enumerate(items) if index not in indices]
                if direction == "front":
                    reordered_items = remaining + moving
                    new_indices = set(range(len(remaining), len(items)))
                else:
                    reordered_items = moving + remaining
                    new_indices = set(range(len(moving)))
            elif direction == "forward":
                for index in range(len(reordered_items)-2, -1, -1):
                    if index in selected_indices and index+1 not in selected_indices:
                        reordered_items[index], reordered_items[index+1] = reordered_items[index+1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index+1)
                new_indices = selected_indices
            else:
                for index in range(1, len(reordered_items)):
                    if index in selected_indices and index-1 not in selected_indices:
                        reordered_items[index], reordered_items[index-1] = reordered_items[index-1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index-1)
                new_indices = selected_indices

            changed = changed or any(before is not after for before, after in zip(items, reordered_items))
            changes[key] = (reordered_items, new_indices)

        if not changed:
            return False
        self.snapshot()
        reordered: set[tuple[str, int]] = set()
        for key, (items, indices) in changes.items():
            self.doc.setdefault(key, [])[:] = items
            reordered.update((key, index) for index in indices)
        self.selected_items = reordered
        self.selected = min(reordered) if reordered else None
        self.message = {
            "front": "Moved selection to front",
            "back": "Moved selection to back",
            "forward": "Moved selection forward",
            "backward": "Moved selection backward",
        }[direction]
        return True

    def _context_actions(self) -> tuple[tuple[str, str], ...]:
        return (
            ("Duplicate", "duplicate"), ("Delete", "delete"),
            ("Bring to front", "front"), ("Send to back", "back"),
            ("Move forward", "forward"), ("Move backward", "backward"),
            ("Properties…", "properties"),
        )

    def _activate_context_item(self, index: int) -> None:
        actions = tuple(action for _, action in self._context_actions())
        if index < 0 or index >= len(actions): return
        action = actions[index]
        self.context_open = False
        if action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "properties": self.open_property_dialog()
        elif action in {"front", "back", "forward", "backward"}:
            self.reorder_selection(action)

    def _load_ui_scale(self) -> float:
        try:
            value = float(json.loads(self.settings_path.read_text(encoding="utf-8")).get("ui_scale", 1.0))
            return max(0.75, min(1.25, value))
        except (OSError, ValueError, TypeError, AttributeError):
            return 1.0

    def set_ui_scale(self, value: float) -> None:
        self.ui_scale = max(0.75, min(1.25, round(value, 2)))
        self.font = pygame.font.Font(None, round(22*self.ui_scale))
        self.small = pygame.font.Font(None, round(17*self.ui_scale))
        self.icon_cache.clear()
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.settings_path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"ui_scale": self.ui_scale}), encoding="utf-8")
            temporary.replace(self.settings_path)
        except OSError as error:
            self.message = f"Could not save UI scale: {error}"

    def _menu_definitions(self) -> dict[str, tuple[tuple[str, str], ...]]:
        return {
            "File": (("New", "new"), ("Open…", "open"), ("Save", "save"), ("Save As…", "save-as"), ("Import authored level…", "import"), ("Quit", "quit")),
            "Edit": (("Undo", "undo"), ("Redo", "redo"), ("Copy", "copy"), ("Cut", "cut"), ("Paste", "paste"), ("Duplicate", "duplicate"), ("Delete", "delete"), ("Select all", "select-all")),
            "View": (("Toggle grid", "grid"), ("Toggle snap", "snap"), ("Toggle overlays", "overlays"), ("Toggle mini-map", "minimap"), ("Validation panel", "validation")),
            "Level": (("Level properties…", "properties"), ("Jump to start", "home"), ("Jump to exit", "end")),
            "Play": (("Play-test", "play"), ("Play-test from cursor", "play-cursor")),
            "Help": (("Keyboard shortcuts", "help"),),
        }

    def _activate_menu_item(self, action: str) -> None:
        self.menu_open = None
        if action == "new": self._request_action("new")
        elif action == "open": self.open_dialog()
        elif action == "save": self.save()
        elif action == "save-as": self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
        elif action == "import": self.import_index = 0; self.dialog, self.dialog_text = "import", ""
        elif action == "quit": self._request_action("quit")
        elif action == "undo" and self.undo: self.redo.append(copy.deepcopy(self.doc)); self.doc = self.undo.pop(); self.dirty = True
        elif action == "redo" and self.redo: self.undo.append(copy.deepcopy(self.doc)); self.doc = self.redo.pop(); self.dirty = True
        elif action == "copy": self.copy_selection()
        elif action == "cut": self.copy_selection(); self.delete_selection()
        elif action == "paste": self.paste_selection()
        elif action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "select-all": self.select_all()
        elif action == "grid": self.show_grid = not self.show_grid
        elif action == "snap": self.snap = not self.snap
        elif action == "overlays": self.show_overlays = not self.show_overlays
        elif action == "minimap": self.show_minimap = not self.show_minimap
        elif action == "validation": self.validation_visible = not self.validation_visible
        elif action == "properties": self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
        elif action == "home": self.camera_x = max(0, self._required_doc_value("start")["x"]-200); self.camera_y = max(0, self._required_doc_value("start")["y"]-150)
        elif action == "end": self.camera_x = max(0, self._required_doc_value("exit")["x"]-200); self.camera_y = max(0, self._required_doc_value("exit")["y"]-150)
        elif action == "play": self.playtest()
        elif action == "play-cursor": self.playtest(from_cursor=True)
        elif action == "help": self.help_open = True

    def _draw_help(self, sw: int, sh: int) -> None:
        lines = (
            "EDITOR SHORTCUTS",
            "Ctrl+N New   Ctrl+O Open   Ctrl+S Save   Ctrl+Shift+S Save As",
            "Ctrl+I Import   Ctrl+Z/Y Undo/Redo   Ctrl+C/X/V Copy/Cut/Paste   Ctrl+D Duplicate",
            "Ctrl+A Select all   Delete Remove   Arrows Nudge · Shift=10× · Alt=1px",
            "G Grid   Shift+G Grid size   S Snap   +/-/0 Zoom   Wheel zooms to cursor",
            "Home Start   End Exit   I/J/K/L Cursor   Enter Place   Tab/Shift+Tab Cycle objects",
            "1–8 Palette groups   [ ] Cycle items   Ctrl+K Search palette   P Edit string property",
            "Shift-click multi-select   Drag empty canvas box-selects   Drag handles resizes",
            "Drag platforms/hazards/exit to size   Drag rotate knob (Shift = free angle)",
            "F5 Play-test   Shift+F5 cursor/checkpoint   F6 Validation   F7 Overlays   F8 Mini-map   F9 Draw order (↑/↓, Enter, Esc)",
            "Shift+A Align left   Shift+D Distribute horizontally   Inspector has more align actions",
            "PageUp/PageDown move selection in draw order · Right-click offers front/back/step actions",
            "Ctrl+Tab focuses inspector · Tab cycles fields · Arrows adjust · Space toggles · Enter selects",
            "F10 or Alt+letter opens menus · ↑/↓ navigate · Enter activate · Esc close",
            "Ctrl+Plus/Minus changes UI scale (saved); Ctrl+0 resets it",
            "F1 or ? Close this help   Esc Clear selection / return from test",
        )
        panel = pygame.Rect(60, 55, min(1120, sw - 120), min(590, sh - 90))
        pygame.draw.rect(self.screen, (18, 30, 47), panel, border_radius=10)
        pygame.draw.rect(self.screen, (128, 191, 205), panel, 2, border_radius=10)
        for index, line in enumerate(lines):
            self.screen.blit(self.small.render(line, True, (242, 247, 250)), (panel.x + 22, panel.y + 18 + index * 34))

    def _draw_level_thumbnail(self, filename: str, rect: pygame.Rect) -> None:
        cached = self.browser_thumbnail_cache.get(filename)
        if cached:
            surface, name, description = cached
            self.screen.blit(surface, rect)
            pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
            self.screen.blit(self.small.render(name[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
            self.screen.blit(self.small.render(description[:38],True,(195,210,220)),(rect.x,rect.bottom+23))
            return
        try:
            directory = Path(__file__).resolve().parents[2] / "custom_levels"
            doc = load_level(directory / filename)
        except (OSError, ValueError, TypeError, KeyError) as error:
            pygame.draw.rect(self.screen, (16, 25, 38), rect, border_radius=5)
            self.screen.blit(self.small.render(f"Preview unavailable: {str(error)[:28]}", True, (255,170,150)), (rect.x+8,rect.y+8))
            return
        surface = pygame.Surface(rect.size)
        try:
            top = pygame.Color(doc.get("background", {}).get("top", "#0b7189"))
            bottom = pygame.Color(doc.get("background", {}).get("bottom", "#43c6ac"))
        except ValueError:
            top, bottom = pygame.Color("#0b7189"), pygame.Color("#43c6ac")
        for y in range(rect.height):
            t = y/max(1,rect.height-1)
            colour = tuple(round(top[i]*(1-t)+bottom[i]*t) for i in range(3))
            pygame.draw.line(surface, colour, (0,y), (rect.width,y))
        margin = 8
        scale = min((rect.width-2*margin)/max(1,doc["width"]), (rect.height-2*margin)/max(1,doc["height"]))
        world_w, world_h = doc["width"]*scale, doc["height"]*scale
        ox, oy = (rect.width-world_w)/2, (rect.height-world_h)/2
        def box(x: float, y: float, w: float, h: float) -> pygame.Rect:
            return pygame.Rect(round(ox+x*scale),round(oy+y*scale),max(1,round(w*scale)),max(1,round(h*scale)))
        try: terrain = pygame.Color(doc.get("theme",{}).get("terrain","#a94f54"))
        except ValueError: terrain = pygame.Color("#a94f54")
        for platform in doc.get("platforms",[]): pygame.draw.rect(surface,terrain,box(platform["x"],platform["y"],platform["w"],platform["h"]))
        for hazard in doc.get("hazards",[]): pygame.draw.rect(surface,(235,100,100),box(hazard["x"],hazard["y"],hazard["w"],hazard["h"]))
        for enemy in doc.get("enemies",[]): pygame.draw.circle(surface,(235,145,120),box(enemy["x"],enemy["y"],24,24).center,max(2,round(5*scale)))
        for item in doc.get("collectibles",[]): pygame.draw.circle(surface,(255,220,120),box(item["x"],item["y"],18,18).center,max(2,round(4*scale)))
        exit_box = doc["exit"]
        pygame.draw.rect(surface,(110,245,190),box(exit_box["x"],exit_box["y"],exit_box["w"],exit_box["h"]),1)
        start = doc["start"]
        pygame.draw.circle(surface,(130,210,255),box(start["x"],start["y"],12,12).center,max(2,round(4*scale)))
        self.browser_thumbnail_cache[filename] = (surface.copy(), doc.get("name",filename), doc.get("description",""))
        self.screen.blit(surface,rect)
        pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
        self.screen.blit(self.small.render(doc.get("name",filename)[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
        self.screen.blit(self.small.render(doc.get("description","")[:38],True,(195,210,220)),(rect.x,rect.bottom+23))

    def _draw_dialog(self, sw: int, sh: int) -> None:
        height = 430 if self.dialog == "import" else 360 if self.dialog == "open" else 340 if self.dialog in {"recover", "delete_references"} else 180 if self.dialog in {"unsaved", "rename", "delete_confirm"} else 150
        rect = pygame.Rect(sw//2-250, sh//2-height//2, 500, height)
        pygame.draw.rect(self.screen, (23, 35, 51), rect, border_radius=8)
        pygame.draw.rect(self.screen, (128, 191, 205), rect, 2, border_radius=8)
        heading = "Recover autosave · ↑/↓ choose · Enter recover · Esc skip" if self.dialog == "recover" else (
            "Open custom level · ↑/↓ choose · Enter open · type a filename" if self.dialog == "open" else (
            "Unsaved changes · S Save · D Discard · C Cancel" if self.dialog == "unsaved" else
            "Rename selected level · Enter confirms" if self.dialog == "rename" else
            "Delete selected level? Type yes and press Enter" if self.dialog == "delete_confirm" else
            "Referenced objects · D detach and delete · C cancel" if self.dialog == "delete_references" else
            "Delete this recovery copy? Type yes and press Enter" if self.dialog == "recovery_delete_confirm" else
            "Remove recovery copies older than 30 days? Type yes" if self.dialog == "recovery_cleanup_confirm" else
            "Import campaign level number (1–21)" if self.dialog == "import" else
            "Edit property as field=value" if self.dialog == "property" else
            "Edit level property as field=value" if self.dialog == "level" else
            "Save as · enter filename"
        ))
        self.screen.blit(self.font.render(heading, True, (245,245,245)), (rect.x+18, rect.y+16))
        if self.dialog == "import":
            summaries = self._campaign_import_summaries()
            visible_start = max(0, min(self.import_index - 8, 20))
            for row, index in enumerate(range(visible_start, min(21, visible_start + 16))):
                item = summaries[index]
                colour = (255, 225, 145) if index == self.import_index else (210, 225, 235)
                marker = "› " if index == self.import_index else "  "
                line = f"{marker}{index + 1:02d}. {item['realm']} · {item['name']}"
                row_rect = pygame.Rect(rect.x+18, rect.y+44+row*16, rect.width-36, 16)
                if index == self.import_index:
                    pygame.draw.rect(self.screen, (95, 145, 170), row_rect, 1, border_radius=2)
                self.screen.blit(self.small.render(line[:62], True, colour), (rect.x+22, rect.y+48+row*16))
            selected = summaries[self.import_index]
            self.screen.blit(self.small.render(f"Preserved: {selected['preserved'][:62]}", True, (255, 205, 130)), (rect.x+22, rect.bottom-74))
            self.screen.blit(self.small.render(f"Editable now: {selected['editable'][:62]}", True, (155, 225, 195)), (rect.x+22, rect.bottom-56))
        elif self.dialog == "open":
            for visible_index, name in enumerate(self.browser_entries[self.browser_scroll:self.browser_scroll+10]):
                index = self.browser_scroll+visible_index
                colour = (255, 220, 135) if index == self.browser_index else (210, 221, 229)
                self.screen.blit(self.small.render(name[:35], True, colour), (rect.x+22, rect.y+52+visible_index*22))
            if self.browser_entries:
                self._draw_level_thumbnail(self.browser_entries[self.browser_index], pygame.Rect(rect.x+270,rect.y+52,210,145))
            if not self.browser_entries:
                self.screen.blit(self.small.render("No saved levels yet. Type a new filename below to open by name.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
        elif self.dialog == "delete_references":
            for index, dependent in enumerate(self.pending_delete_dependents[:8]):
                self.screen.blit(self.small.render(dependent[:62], True, (255, 210, 145)),
                                 (rect.x+22, rect.y+52+index*22))
        elif self.dialog == "recover":
            for index, candidate in enumerate(self.recovery_candidates[:8]):
                colour = (255, 220, 135) if index == self.recovery_index else (210, 221, 229)
                self.screen.blit(self.small.render(candidate.name[:58], True, colour), (rect.x+22, rect.y+52+index*24))
            if not self.recovery_candidates:
                self.screen.blit(self.small.render("No recovery files were found.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
            self.screen.blit(self.small.render("Delete removes one · C cleans copies older than 30 days",True,(190,205,215)),(rect.x+22,rect.y+265))
        input_modes = {"save", "open", "rename", "delete_confirm", "recovery_delete_confirm", "recovery_cleanup_confirm", "property", "level", "property_text", "level_text"}
        if self.dialog in input_modes:
            input_rect = pygame.Rect(rect.x+18, rect.bottom-54, rect.width-36, 36)
            pygame.draw.rect(self.screen, (10, 18, 29), input_rect, border_radius=4)
            pygame.draw.rect(self.screen, (255, 218, 92), input_rect, 2, border_radius=4)
            label = f"{self.dialog_field}: " if self.dialog in {"property_text", "level_text"} else ""
            prefix = self.font.render(label, True, (180, 205, 220))
            self.screen.blit(prefix, (rect.x+26, rect.bottom-46))
            start, end = self._dialog_selection()
            text_surface = self.font.render(self.dialog_text, True, (255,255,255))
            if end > start:
                left = self.font.size(self.dialog_text[:start])[0]
                width = max(2, self.font.size(self.dialog_text[start:end])[0])
                pygame.draw.rect(self.screen, (55, 105, 145), (rect.x+26+prefix.get_width()+left, rect.bottom-46, width, 22))
            self.screen.blit(text_surface, (rect.x+26+prefix.get_width(), rect.bottom-46))
            caret_x = rect.x+26+prefix.get_width()+self.font.size(self.dialog_text[:self.dialog_cursor])[0]
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, rect.bottom-48), (caret_x, rect.bottom-28), 2)
        if self.dialog in {"property_text", "level_text"}:
            hint = "Ctrl+A select · Ctrl+C/X/V copy/cut/paste · Shift+arrows select · Tab changes level field"
            self.screen.blit(self.small.render(hint, True, (175, 205, 220)), (rect.x+20, rect.bottom-78))

    def handle(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.mod & pygame.KMOD_CTRL and event.key == pygame.K_o:
                self.open_dialog()
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focus_index is None:
                self.space_pan_held = True
                return
        if event.type == pygame.QUIT:
            if self.dirty: self._request_action("quit")
            else: self.running = False
        elif self.dialog and event.type == pygame.KEYDOWN:
            if self.dialog == "delete_references":
                if event.key == pygame.K_d:
                    self._delete_selection_now(self.pending_delete_targets, detach=True)
                elif event.key in (pygame.K_c, pygame.K_ESCAPE):
                    self.pending_delete_targets.clear()
                    self.pending_delete_dependents.clear()
                    self.dialog = ""
                return
            if self.dialog == "unsaved":
                if event.key == pygame.K_s: self._resolve_unsaved("s")
                elif event.key == pygame.K_d: self._resolve_unsaved("d")
                elif event.key in (pygame.K_c, pygame.K_ESCAPE): self._resolve_unsaved("c")
                return
            if self.dialog == "open" and event.key == pygame.K_F2 and self.browser_entries:
                self.dialog = "rename"
                self.dialog_text = self.browser_entries[self.browser_index]
                return
            if self.dialog == "open" and event.key == pygame.K_DELETE and self.browser_entries:
                self.dialog = "delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_DELETE and self.recovery_candidates:
                self.dialog = "recovery_delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_c:
                self.dialog = "recovery_cleanup_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "import" and event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                self.import_index = (self.import_index + delta) % 21
            elif self.dialog in {"property_text", "level_text"} and self._dialog_key(event):
                return
            elif event.key == pygame.K_ESCAPE:
                self.dialog = ""
                self.dialog_field = ""
                self.dialog_anchor = None
                pygame.key.stop_text_input()
                if self.save_then_continue: self.save_then_continue = False; self.pending_action = None
            elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.dialog_text = ""
            elif self.dialog == "open" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.browser_entries:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.browser_index = (self.browser_index + delta) % len(self.browser_entries)
                    self.browser_scroll = max(0,min(self.browser_scroll,self.browser_index))
                    if self.browser_index >= self.browser_scroll+10: self.browser_scroll = self.browser_index-9
            elif self.dialog == "recover" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.recovery_candidates:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.recovery_index = (self.recovery_index + delta) % len(self.recovery_candidates)
            elif event.key == pygame.K_RETURN: self.finish_dialog()
            elif event.key == pygame.K_BACKSPACE: self.dialog_text = self.dialog_text[:-1]
            elif event.unicode and event.unicode.isprintable() and self.dialog not in {"property_text", "level_text"}:
                self.dialog_text += event.unicode
                self.dialog_cursor = len(self.dialog_text)
            return
        elif event.type == pygame.TEXTINPUT and self.dialog in {"property_text", "level_text"}:
            self._dialog_insert_text(event.text)
            return
        elif event.type == pygame.TEXTINPUT and self.palette_search_focus:
            self.palette_search += event.text
            entries = self.filtered_palette()
            self.palette_focus_tool = entries[0][1] if entries else None
            return
        elif event.type == pygame.KEYDOWN:
            mods = getattr(event, "mod", pygame.key.get_mods())
            if self.inspector_popup:
                options = self.inspector_popup["options"]
                if event.key == pygame.K_ESCAPE:
                    self.inspector_popup = None; self.inspector_popup_rect = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                    self.inspector_popup["index"] = (self.inspector_popup["index"]+delta) % max(1,len(options))
                    if self.inspector_popup["kind"] in {"enum", "refs"}:
                        visible = max(1,(self.inspector_popup_rect.height-8)//23)
                        index = self.inspector_popup["index"]
                        scroll = self.inspector_popup.get("scroll",0)
                        if index < scroll: self.inspector_popup["scroll"] = index
                        elif index >= scroll+visible: self.inspector_popup["scroll"] = index-visible+1
                elif event.key == pygame.K_RETURN: self._choose_inspector_popup(self.inspector_popup["index"])
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_TAB:
                self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1)
                return
            if self.inspector_focus_index is not None:
                row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
                if event.key == pygame.K_ESCAPE: self.inspector_focus_index = None; return
                if event.key == pygame.K_TAB:
                    self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1); return
                if row and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key == pygame.K_LEFT else 1
                    if row["kind"] == "number": self._adjust_inspector_number(row["field"],delta*self._inspector_step(row["field"]))
                    elif row["kind"] == "enum" and row["options"]:
                        current = str(row["value"]); index = row["options"].index(current) if current in row["options"] else 0
                        self._apply_inspector_value(row["field"],row["options"][(index+delta)%len(row["options"])])
                    return
                if row and event.key == pygame.K_SPACE and row["kind"] == "bool":
                    self._apply_inspector_value(row["field"],not bool(row["value"])); return
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self._activate_inspector_focus(); return
            if self.context_open:
                if event.key == pygame.K_ESCAPE: self.context_open = False
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.context_index = (self.context_index + (-1 if event.key == pygame.K_UP else 1)) % len(self._context_actions())
                elif event.key == pygame.K_RETURN: self._activate_context_item(self.context_index)
                return
            if self.menu_open:
                items = self._menu_definitions()[self.menu_open]
                if event.key == pygame.K_ESCAPE: self.menu_open = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.menu_index = (self.menu_index + (-1 if event.key == pygame.K_UP else 1)) % len(items)
                elif event.key == pygame.K_RETURN: self._activate_menu_item(items[self.menu_index][1])
                return
            if self.layer_panel_open:
                if event.key == pygame.K_ESCAPE:
                    self.layer_panel_open = False
                    self.layer_focus_index = None
                    return
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    self._move_layer_focus(-1 if event.key == pygame.K_UP else 1)
                    return
                if event.key == pygame.K_RETURN:
                    self._activate_layer_focus()
                    return
            if event.key == pygame.K_F10:
                self.menu_open = "File" if self.menu_open is None else None
                self.menu_index = 0
                return
            if mods & pygame.KMOD_ALT:
                menu_key = {pygame.K_f: "File", pygame.K_e: "Edit", pygame.K_v: "View", pygame.K_l: "Level", pygame.K_p: "Play", pygame.K_h: "Help"}.get(event.key)
                if menu_key:
                    self.menu_open = menu_key
                    self.menu_index = 0
                    return
            if self.palette_search_focus:
                if event.key == pygame.K_ESCAPE:
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.key == pygame.K_RETURN:
                    entries = self.filtered_palette()
                    if entries:
                        self.tool = entries[0][1]
                        self.palette_focus_tool = self.tool
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.palette_search = ""
                elif event.key == pygame.K_BACKSPACE: self.palette_search = self.palette_search[:-1]
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_s and mods & pygame.KMOD_SHIFT:
                self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.set_ui_scale(self.ui_scale+0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_MINUS: self.set_ui_scale(self.ui_scale-0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_0: self.set_ui_scale(1.0)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_s: self.save()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_o: self.open_dialog()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_i:
                self.import_index = 0
                self.dialog = "import"
                self.dialog_text = ""
                pygame.key.stop_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_n:
                self._request_action("new")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_l:
                self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_k:
                self.palette_search_focus = True
                self.inspector_focus_index = None
                pygame.key.start_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_z and self.undo:
                self.redo.append(copy.deepcopy(self.doc)); self.doc = self.undo.pop(); self.dirty = True
            elif (mods & pygame.KMOD_CTRL and event.key == pygame.K_y or
                  mods & pygame.KMOD_CTRL and mods & pygame.KMOD_SHIFT and event.key == pygame.K_z) and self.redo:
                self.undo.append(copy.deepcopy(self.doc)); self.doc = self.redo.pop(); self.dirty = True
            elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_a:
                self.select_all()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_c:
                self.copy_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_x:
                self.copy_selection(); self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_v:
                self.paste_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_d:
                self.duplicate_selection()
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_UP, pygame.K_DOWN) and self.selected:
                delta = -1 if event.key == pygame.K_UP else 1
                destination = self.selected[1] + delta if delta < 0 else self.selected[1] + 2
                self.reorder_draw_order(self.selected[0], self.selected[1], destination)
            elif event.key in (pygame.K_i, pygame.K_j, pygame.K_k, pygame.K_l):
                step = self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_j else step if event.key == pygame.K_l else 0
                dy = -step if event.key == pygame.K_i else step if event.key == pygame.K_k else 0
                cursor_x = max(0.0, min(float(self._required_doc_value("width")), self.cursor_world[0] + dx))
                cursor_y = max(0.0, min(float(self._required_doc_value("height")), self.cursor_world[1] + dy))
                self.cursor_world = (cursor_x, cursor_y)
                canvas = pygame.Rect(SIDEBAR, 42, self.screen.get_width()-SIDEBAR-INSPECTOR, self.screen.get_height()-STATUS-42)
                screen_x = SIDEBAR + (cursor_x-self.camera_x)*self.zoom
                screen_y = 42 + (cursor_y-self.camera_y)*self.zoom
                if screen_x < canvas.left+32: self.camera_x = max(0.0, cursor_x-32/self.zoom)
                elif screen_x > canvas.right-32: self.camera_x = min(self._required_doc_value("width"), cursor_x-(canvas.width-32)/self.zoom)
                if screen_y < canvas.top+32: self.camera_y = max(0.0, cursor_y-32/self.zoom)
                elif screen_y > canvas.bottom-32: self.camera_y = min(self._required_doc_value("height"), cursor_y-(canvas.height-32)/self.zoom)
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                step = 1 if mods & pygame.KMOD_ALT else self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_LEFT else step if event.key == pygame.K_RIGHT else 0
                dy = -step if event.key == pygame.K_UP else step if event.key == pygame.K_DOWN else 0
                self.nudge_selection(dx, dy)
            elif event.key == pygame.K_PAGEUP:
                self.reorder_selection("forward")
            elif event.key == pygame.K_PAGEDOWN:
                self.reorder_selection("backward")
            elif event.key == pygame.K_TAB:
                self.cycle_selection(reverse=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_RETURN:
                self.place(self.cursor_world)
            elif event.key == pygame.K_s and not (mods & pygame.KMOD_CTRL):
                self.snap = not self.snap
            elif event.key == pygame.K_HOME:
                self.camera_x = max(0, self._required_doc_value("start")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("start")["y"] - 150)
            elif event.key == pygame.K_END:
                self.camera_x = max(0, self._required_doc_value("exit")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("exit")["y"] - 150)
            elif event.key == pygame.K_p and self.selected:
                self.open_property_dialog()
            elif event.key == pygame.K_g and mods & pygame.KMOD_SHIFT:
                self.grid = {10: 20, 20: 40, 40: 80, 80: 10}[self.grid]
            elif event.key == pygame.K_g: self.show_grid = not self.show_grid
            elif event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.zoom = min(2.0, self.zoom * 1.15)
            elif event.key == pygame.K_MINUS: self.zoom = max(.25, self.zoom / 1.15)
            elif event.key == pygame.K_0: self.zoom = 1.0
            elif event.key == pygame.K_F1 or event.unicode == "?": self.help_open = not self.help_open
            elif event.key == pygame.K_F5: self.playtest(from_cursor=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_F6: self.validation_visible = not self.validation_visible
            elif event.key == pygame.K_F7: self.show_overlays = not self.show_overlays
            elif event.key == pygame.K_F8: self.show_minimap = not self.show_minimap
            elif event.key == pygame.K_F9:
                self.layer_panel_open = not self.layer_panel_open
                if self.layer_panel_open:
                    self.palette_search_focus = False
                    self.inspector_focus_index = None
                    self.layer_focus_index = 0 if self._layer_items() else None
                else:
                    self.layer_focus_index = None
            elif pygame.K_1 <= event.key <= pygame.K_8:
                self.palette_group = event.key - pygame.K_1
                self.palette_scroll = 0
                entries = self.filtered_palette()
                self.palette_focus_tool = entries[0][1] if entries else None
                if self.palette_focus_tool: self.tool = self.palette_focus_tool
            elif event.key == pygame.K_LEFTBRACKET:
                self._cycle_palette_tool(-1)
            elif event.key == pygame.K_RIGHTBRACKET:
                self._cycle_palette_tool(1)
            elif event.key == pygame.K_a and mods & pygame.KMOD_SHIFT: self.align_selection("left")
            elif event.key == pygame.K_d and mods & pygame.KMOD_SHIFT: self.distribute_selection("x")
            elif event.key == pygame.K_ESCAPE:
                self.selected = None
                self.selected_items.clear()
        elif event.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x < SIDEBAR:
                max_scroll = max(0, len(self.filtered_palette()) * 27 - (self.screen.get_height() - STATUS - 110))
                self.palette_scroll = max(0, min(max_scroll, self.palette_scroll - event.y * 54))
            elif self.layer_panel_open and pygame.Rect(self.screen.get_width()-INSPECTOR-210,100,200,min(300,self.screen.get_height()-STATUS-120)).collidepoint((mouse_x,mouse_y)):
                count = sum(len(self.doc.get(key,[])) for key in ("platforms","hazards","decorations","enemies","collectibles"))
                visible = max(1,(min(300,self.screen.get_height()-STATUS-120)-40)//24)
                self.layer_scroll = max(0,min(max(0,count-visible),self.layer_scroll-event.y))
            elif mouse_x >= self.screen.get_width()-INSPECTOR and mouse_y >= 150:
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint((mouse_x,mouse_y)) and self.inspector_popup["kind"] == "enum":
                    visible = max(1, (self.inspector_popup_rect.height-8)//23)
                    maximum = max(0, len(self.inspector_popup["options"])-visible)
                    self.inspector_popup["scroll"] = max(0, min(maximum, self.inspector_popup.get("scroll",0)-event.y))
                else:
                    visible_height = max(0, self.screen.get_height()-330-158)
                    maximum = max(0, len(self._inspector_specs())*24-visible_height)
                    self.inspector_scroll = max(0, min(maximum, self.inspector_scroll-event.y*30))
            elif pygame.key.get_mods() & pygame.KMOD_CTRL:
                self.camera_x = max(0, self.camera_x - event.y * 80)
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT:
                self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.y * 80))
            else:
                anchor_x = self.camera_x + (mouse_x - SIDEBAR) / self.zoom
                anchor_y = self.camera_y + (mouse_y - 42) / self.zoom
                self.zoom = max(.25, min(2.0, self.zoom * (1.12 if event.y > 0 else .89)))
                self.camera_x = max(0, anchor_x - (mouse_x - SIDEBAR) / self.zoom)
                self.camera_y = max(0, anchor_y - (mouse_y - 42) / self.zoom)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.space_pan_held and SIDEBAR <= event.pos[0] < self.screen.get_width() - INSPECTOR and event.pos[1] >= 42:
                self.drag_start = event.pos
                return
            if event.button == 1 and self.layer_panel_open:
                for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                    if row_rect.collidepoint(event.pos):
                        self.layer_focus_index = self.layer_scroll + row_index
                        self.layer_drag = (key,index)
                        self.layer_drop_index = row_index
                        self.layer_drop_target = (key,index)
                        return
            if event.button == 1 and self.inspector_popup and self.inspector_popup_rect and not self.inspector_popup_rect.collidepoint(event.pos):
                self.inspector_popup = None
                self.inspector_popup_rect = None
            if event.button == 1 and not (event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73):
                if self.palette_search_focus:
                    pygame.key.stop_text_input()
                self.palette_search_focus = False
            if event.button == 1 and self.context_open:
                x, y = self.context_pos
                context_height = len(self._context_actions()) * 25 + 8
                rect = pygame.Rect(min(self.screen.get_width()-170, x), min(self.screen.get_height()-context_height-6, y), 160, context_height)
                if rect.collidepoint(event.pos):
                    self.context_index = max(0, min(len(self._context_actions())-1, (event.pos[1]-rect.y-4)//25))
                    self._activate_context_item(self.context_index)
                    return
                self.context_open = False
            if event.button == 1 and self.menu_open:
                menu_x = {"File":12,"Edit":70,"View":126,"Level":188,"Play":254,"Help":312}[self.menu_open]-5
                menu_rect = pygame.Rect(menu_x, 42, 190, len(self._menu_definitions()[self.menu_open])*25+8)
                top_menu = event.pos[1] < 42 and any(x-5 <= event.pos[0] <= x+50 for x in (12,70,126,188,254,312))
                if not top_menu and not menu_rect.collidepoint(event.pos): self.menu_open = None
            if event.button == 3:
                self.context_open = False
            if event.button == 3 and SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                target = self.hit_test(self.world_pos(event.pos))
                self.selected = target
                self.selected_items = {target} if target else set()
                if target:
                    self.context_open = True
                    self.context_pos = event.pos
                    self.context_index = 0
                return
            if event.button == 1 and event.pos[1] < 42:
                menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
                clicked = next((name for name, x in menu_positions.items() if x-5 <= event.pos[0] <= x+50), None)
                if clicked:
                    self.menu_open = None if self.menu_open == clicked else clicked
                    self.menu_index = 0
            elif event.button == 1 and self.menu_open and 42 <= event.pos[1] < 42+len(self._menu_definitions()[self.menu_open])*25+8 and {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]-5 <= event.pos[0] <= {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]+185:
                index = (event.pos[1]-46)//25
                items = self._menu_definitions()[self.menu_open]
                if 0 <= index < len(items): self._activate_menu_item(items[index][1])
            elif event.button == 1 and event.pos[0] >= self.screen.get_width()-INSPECTOR:
                x = self.screen.get_width()-INSPECTOR+14
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint(event.pos):
                    self._handle_inspector_click(event.pos)
                    return
                if self.boss_fix_rect and self.boss_fix_rect.collidepoint(event.pos):
                    self.fix_boss_arena()
                elif getattr(self, "validation_fix_rect", None) and self.validation_fix_rect.collidepoint(event.pos):
                    if self.validation_fix_action == "start":
                        self.fix_start_onto_platform()
                    elif self.validation_fix_action == "enemy":
                        self.fix_enemy_platform()
                elif len(self.selected_items) > 1 and 158 <= event.pos[1] < 278:
                    actions = ("left", "right", "top", "bottom", "center-x", "center-y", "dist-x", "dist-y")
                    index = (event.pos[1]-158)//30*2 + (1 if event.pos[0] >= x+108 else 0)
                    if 0 <= index < len(actions):
                        action = actions[index]
                        self.distribute_selection(action[-1] if action.startswith("dist-") else "x") if action.startswith("dist-") else self.align_selection(action)
                elif self.validation_visible and event.pos[1] >= max(450, self.screen.get_height()-270):
                    issue_index = (event.pos[1] - max(450, self.screen.get_height()-270) - 25) // 18
                    issues = validate_level(self.doc)
                    if 0 <= issue_index < min(8, len(issues)):
                        issue = issues[issue_index]
                        self.selected = self._selection_for_issue(issue.object_id)
                        self.selected_items = {self.selected} if self.selected else set()
                        bounds = self.object_bounds(*self.selected) if self.selected else None
                        if bounds:
                            self.camera_x = max(0, bounds.centerx - 250)
                            self.camera_y = max(0, bounds.centery - 180)
                else:
                    self._handle_inspector_click(event.pos)
            elif event.button == 1:
                if event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73:
                    self.palette_search_focus = True
                    self.palette_scroll = 0
                elif event.pos[0] < SIDEBAR and event.pos[1] >= 100:
                    self.palette_search_focus = False
                    self.hovered_tool = None
                    idx = (event.pos[1] - 104 + self.palette_scroll) // 27
                    entries = self.filtered_palette()
                    if 0 <= idx < len(entries):
                        self.tool = entries[idx][1]
                        self.palette_focus_tool = self.tool
                elif SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                    self.palette_search_focus = False
                    if self.show_minimap:
                        mini = pygame.Rect(self.screen.get_width()-INSPECTOR-150, self.screen.get_height()-STATUS-55, 140, 45)
                        if mini.collidepoint(event.pos):
                            self.camera_x = max(0, min(self._required_doc_value("width"), (event.pos[0]-mini.x)/mini.width*self._required_doc_value("width")))
                            self.camera_y = max(0, min(self._required_doc_value("height"), (event.pos[1]-mini.y)/mini.height*self._required_doc_value("height")))
                            return
                    world = self.world_pos(event.pos)
                    self.cursor_world = world
                    if self.tool == "pan":
                        self.drag_start = event.pos
                    elif self.tool == "erase":
                        target = self.hit_test(world)
                        self.selected = target
                        self.selected_items = {target} if target else set()
                        self.delete_selection()
                    elif self.tool in {"platform", "one_way", "slope", "spikes", "vent", "exit"}:
                        self.placement_start = world
                        self.placement_end = world
                    elif self.tool == "select":
                        self.palette_search_focus = False
                        handle = self.resize_handle_at(event.pos) if self.selected else None
                        if handle and self.selected:
                            bounds = self.object_bounds(*self.selected)
                            self.resize_state = (self.selected, handle, bounds.copy(), world)
                            self.resize_snapshotted = False
                            self.drag_world = None
                            return
                        target = self.hit_test(world)
                        mods = pygame.key.get_mods()
                        if mods & pygame.KMOD_SHIFT and target:
                            if target in self.selected_items:
                                self.selected_items.remove(target)
                            else:
                                self.selected_items.add(target)
                            self.selected = target if target in self.selected_items else (next(iter(self.selected_items)) if self.selected_items else None)
                        else:
                            self.selected = target
                            self.selected_items = {target} if target else set()
                        if self.selected:
                            self.drag_world = world
                            self.box_start = self.box_end = None
                        else:
                            self.box_start = world
                            self.box_end = world
                    else:
                        self.place(world)
            elif event.button == 2:
                self.drag_start = event.pos
        elif event.type == pygame.MOUSEMOTION and self.layer_drag:
            self.layer_drop_index = None
            self.layer_drop_target = None
            for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                if row_rect.collidepoint(event.pos):
                    self.layer_drop_index = row_index
                    self.layer_drop_target = (key,index)
                    break
        elif event.type == pygame.MOUSEMOTION and self.inspector_drag:
            field, start_x, original = self.inspector_drag
            delta = round((event.pos[0]-start_x)/5)
            if delta:
                value = original + delta*self._inspector_step(field)
                if field in {"width","height","w","h","objective.count"}: value = max(1 if field == "objective.count" else 10, value)
                if field == "scale": value = max(0.1, min(5.0, value))
                if field == "angle": value = max(-math.pi, min(math.pi, value))
                if field == "width": value = min(20000, value)
                if field == "height": value = min(2000, value)
                if field in {"x","y"}: value = max(0, value)
                row = next((item for item in self.inspector_rows if item["field"] == field), None)
                if row and isinstance(row["value"], int): value = int(round(value))
                if not self.inspector_drag_snapshotted:
                    self.snapshot()
                    self.inspector_drag_snapshotted = True
                self._set_inspector_value(field, value)
                self.dirty = True
        elif event.type == pygame.MOUSEMOTION and self.drag_start:
            self.camera_x = max(0, self.camera_x - event.rel[0] / self.zoom)
            self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.rel[1] / self.zoom))
        elif event.type == pygame.MOUSEMOTION and self.resize_state:
            self._apply_resize(self.world_pos(event.pos))
        elif event.type == pygame.MOUSEMOTION and self.box_start:
            self.box_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and self.placement_start:
            self.placement_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and event.pos[0] < SIDEBAR:
            idx = (event.pos[1] - 104 + self.palette_scroll) // 27
            entries = self.filtered_palette()
            self.hovered_tool = entries[idx][1] if 0 <= idx < len(entries) else None
            self.hover_started = pygame.time.get_ticks()
        elif event.type == pygame.MOUSEMOTION:
            self.hovered_tool = None
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button in (1, 2): self.drag_start = None
            if event.button == 1 and self.layer_drag:
                source_key, source_index = self.layer_drag
                if self.layer_drop_target and self.layer_drop_target[0] == source_key:
                    self.reorder_draw_order(source_key,source_index,self.layer_drop_target[1])
                self.layer_drag = None
                self.layer_drop_index = None
                self.layer_drop_target = None
            if event.button == 1 and self.inspector_drag:
                self.inspector_drag = None
                self.inspector_drag_snapshotted = False
            if event.button == 1 and self.resize_state:
                self.resize_state = None
                self.resize_snapshotted = False
            if event.button == 1 and self.placement_start:
                self.placement_end = self.world_pos(event.pos)
                self.place_rectangle(self.placement_start, self.placement_end)
                self.placement_start = self.placement_end = None
            if event.button == 1 and self.box_start:
                self.box_end = self.world_pos(event.pos)
                left, right = sorted((self.box_start[0], self.box_end[0]))
                top, bottom = sorted((self.box_start[1], self.box_end[1]))
                box = pygame.Rect(left, top, right-left or 1, bottom-top or 1)
                found = set()
                for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
                    for index, _ in enumerate(self.doc.get(key, [])):
                        bounds = self.object_bounds(key, index)
                        if bounds and bounds.colliderect(box): found.add((key, index))
                for key in ("start", "exit", "boss"):
                    bounds = self.object_bounds(key, 0)
                    if bounds and bounds.colliderect(box): found.add((key, 0))
                self.selected_items = found
                self.selected = next(iter(found)) if found else None
                self.box_start = self.box_end = None
            if event.button == 1 and self.drag_world and self.selected:
                now = self.world_pos(event.pos)
                dx, dy = now[0]-self.drag_world[0], now[1]-self.drag_world[1]
                targets = set(self.selected_items) or {self.selected}
                if dx or dy:
                    self.snapshot()
                    for key, index in targets:
                        if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                            item = self.doc.get(key, [])[index]
                            item["x"] += dx
                            item["y"] += dy
                            if key == "movable_objects":
                                item["bounds"] = [
                                    float(item["bounds"][0]) + dx, float(item["bounds"][1]) + dx,
                                    float(item["bounds"][2]) + dy, float(item["bounds"][3]) + dy,
                                ]
                                item["stops"] = [[float(stop[0]) + dx, float(stop[1]) + dy] for stop in item.get("stops", [])]
                        elif key in ("start", "exit"):
                            self._required_doc_value(key)["x"] += dx
                            self._required_doc_value(key)["y"] += dy
                self.drag_world = None

    def _capture_editor_error(self, details: str) -> None:
        """Persist diagnostics and show a recoverable error screen instead of exiting."""
        self.fatal_error = details
        directory = self._recovery_directory()
        try:
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / "editor-errors.log").open("a", encoding="utf-8") as log:
                log.write("\n" + "=" * 72 + "\n" + details + "\n")
        except OSError:
            pass
        try:
            self._write_recovery_copy()
        except (OSError, ValueError, TypeError):
            pass

    def _draw_error_screen(self) -> None:
        self.screen.fill((24, 30, 42))
        title = self.font.render("The editor encountered an unexpected error", True, (255, 190, 130))
        self.screen.blit(title, (32, 32))
        lines = [
            "Your window is still open. A recovery copy was attempted.",
            "Press C to copy diagnostic details, or Q / close to exit.",
            *self.fatal_error.splitlines()[-18:],
        ]
        for index, line in enumerate(lines):
            surface = self.small.render(line[:150], True, (220, 226, 236))
            self.screen.blit(surface, (32, 78 + index * 22))
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            try:
                dt = self.clock.tick(60) / 1000.0
                if self.fatal_error is not None:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or (
                            event.type == pygame.KEYDOWN and event.key in (pygame.K_q, pygame.K_ESCAPE)
                        ):
                            self.running = False
                        elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                            try:
                                pygame.scrap.init()
                                pygame.scrap.put(pygame.SCRAP_TEXT, self.fatal_error.encode("utf-8"))
                            except pygame.error:
                                pass
                    self._draw_error_screen()
                    continue
                self.autosave_elapsed += dt
                if self.autosave_elapsed >= 60.0 and self.dirty:
                    try:
                        self._write_recovery_copy()
                        self.message = f"Autosaved recovery for {self.doc.get('name', 'Untitled')}"
                    except (OSError, ValueError) as error:
                        self.message = f"Autosave failed: {error}"
                    self.autosave_elapsed = 0.0
                for event in pygame.event.get():
                    self.handle(event)
                if self.dirty:
                    pygame.display.set_caption("Orca Adventure — Level Editor *")
                else:
                    pygame.display.set_caption("Orca Adventure — Level Editor")
                self.draw()
            except Exception:
                self._capture_editor_error(traceback.format_exc())
        pygame.quit()


def main(path: str | None = None) -> None:
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    Editor(path).run()


if __name__ == "__main__":
    main()    def __init__(self, path: str | None = None, *, create_window: bool = True) -> None:
        self._init_state(path)
        if create_window:
            self._init_window()

    def _init_window(self) -> None:
        """Create the display only when interactive editing is requested."""
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Orca Adventure — Level Editor")

    def _required_doc_value(self, key: str):
        """Return a required editor document field or raise a readable file error.

        Required editor fields are width, height, start, exit, platforms,
        background, and theme. Optional collections are accessed with .get()
        and are supplied by normalize_document() when absent.
        """
        if key not in self.doc:
            from ..custom_level import LevelFileError
            raise LevelFileError(f"Required level field {key!r} is missing")
        return self.doc[key]

    def _document_errors(self) -> list:
        return [issue for issue in validate_level(self.doc) if issue.severity == "error"]

    def _draw_document_error_screen(self, errors: list) -> None:
        """Show validation feedback without rendering malformed document values."""
        self.screen.fill((24, 30, 42))
        title = self.font.render("This level needs repair before it can be edited", True, (255, 190, 130))
        self.screen.blit(title, (28, 28))
        self.screen.blit(
            self.small.render("Open another file with Ctrl+O, or close the editor.", True, (205, 218, 230)),
            (28, 58),
        )
        for index, issue in enumerate(errors[:24]):
            line = self.small.render(f"• {issue.message}"[:145], True, (235, 220, 205))
            self.screen.blit(line, (32, 92 + index * 21))
        if len(errors) > 24:
            extra = self.small.render(f"…and {len(errors) - 24} more validation errors", True, (205, 218, 230))
            self.screen.blit(extra, (32, 92 + 24 * 21))
        pygame.display.flip()

    def _recovery_directory(self) -> Path:
        return Path(__file__).resolve().parents[2] / "custom_levels"

    def _recovery_path_for(self, document_path: Path | None) -> Path:
        if document_path is None:
            label = "untitled"
            token = self.recovery_session_id
        else:
            label = "".join(char.lower() if char.isalnum() else "-" for char in document_path.stem)
            label = "-".join(part for part in label.split("-") if part)[:32] or "level"
            identity = str(document_path.resolve()).encode("utf-8")
            token = hashlib.sha256(identity).hexdigest()[:12]
        return self._recovery_directory() / f".{label}-{token}.autosave.json"

    def _find_recovery_files(self) -> list[Path]:
        directory = self._recovery_directory()
        try:
            return sorted(directory.glob("*.autosave.json"), key=lambda item: item.stat().st_mtime, reverse=True)
        except OSError:
            return []

    def _write_recovery_copy(self) -> None:
        recovery = copy.deepcopy(self.doc)
        recovery["__editor_recovery__"] = {
            "source": str(self.path.resolve()) if self.path is not None else "",
            "saved_at": int(time.time()),
        }
        save_level(self.recovery_path, recovery)

    def cleanup_recovery_files(self, max_age_days: int = 30) -> list[Path]:
        cutoff = time.time() - max_age_days*86400
        removed: list[Path] = []
        for candidate in self._find_recovery_files():
            try:
                if candidate.stat().st_mtime < cutoff:
                    candidate.unlink(missing_ok=True)
                    removed.append(candidate)
            except OSError:
                continue
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
        self.message = f"Cleaned {len(removed)} recovery copy/copies older than {max_age_days} days"
        return removed

    def recover_selected(self) -> bool:
        candidates = self._find_recovery_files()
        if not candidates:
            self.message = "No autosave recovery files were found."
            return False
        self.recovery_index = max(0, min(self.recovery_index, len(candidates) - 1))
        candidate = candidates[self.recovery_index]
        recovered = load_level(candidate)
        metadata = recovered.pop("__editor_recovery__", {})
        source = metadata.get("source", "") if isinstance(metadata, dict) else ""
        source_path = Path(source) if source else None
        self.path = (
            source_path if source_path is not None and source_path.name.endswith(".orcalevel.json")
            and source_path.exists() else None
        )
        self.doc = recovered
        self.recovery_path = candidate
        self.recovery_candidates = candidates
        self.dirty = True
        self.message = f"Recovered {candidate.name}; save to replace its source file or use Save As"
        return True

    def _reset_recovery_for_document(self, document_path: Path | None) -> None:
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(document_path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0

    def snapshot(self) -> None:
        self.history.push(self.doc)
        self.dirty = True

    def palette_icon(self, tool: str) -> pygame.Surface:
        if tool not in self.icon_cache:
            preview = None
            try:
                if tool in ENEMY_TYPES: preview = self.enemy_sprite_loader.preview(tool, 40)
                elif tool.startswith("boss:"): preview = self.boss_sprite_loader.preview(tool.split(":", 1)[1], 40)
            except (OSError, pygame.error, RuntimeError):
                preview = None
            self.icon_cache[tool] = preview if preview is not None else make_icon(tool, round(40*self.ui_scale))
        icon = self.icon_cache[tool]
        if icon.get_width() != round(40*self.ui_scale):
            icon = pygame.transform.smoothscale(icon, (round(40*self.ui_scale), round(40*self.ui_scale)))
        return icon

    def filtered_palette(self) -> list[tuple[str, str]]:
        groups = [
            {"select", "pan", "erase"}, {"platform", "one_way", "slope"},
            {"spikes", "vent"}, set(ENEMY_TYPES),
            {"sea-berry", "golden-krill", "bubble-shell", "double-shot", "life", "checkpoint", "badge"},
            set(), {"start", "exit"}, set(),
        ]
        group = groups[self.palette_group]
        if self.palette_group == 5:
            entries = [entry for entry in PALETTE if entry[1].startswith("decoration:")]
        elif self.palette_group == 7:
            mechanics = {"puzzle_device", "magnetic_field", "movable_object", "movable_stop", "current_zone", "ecosystem_field", "surface_profile", "surface_opening"}
            entries = [entry for entry in PALETTE if entry[1].startswith("boss:") or entry[1] in mechanics]
        else:
            entries = [entry for entry in PALETTE if entry[1] in group]
        query = self.palette_search.casefold().strip()
        return [entry for entry in entries if not query or query in entry[0].casefold() or query in entry[1].casefold()]


    def _cycle_palette_tool(self, direction: int) -> bool:
        """Select the previous/next item in the active palette group."""
        entries = self.filtered_palette()
        if not entries:
            self.palette_focus_tool = None
            return False
        tools = [tool for _, tool in entries]
        current = self.tool if self.tool in tools else self.palette_focus_tool
        index = tools.index(current) if current in tools else (-1 if direction > 0 else 0)
        index = (index + (1 if direction > 0 else -1)) % len(tools)
        self.tool = tools[index]
        self.palette_focus_tool = self.tool
        row_height = 27
        visible_rows = max(1, (self.screen.get_height() - STATUS - 110) // row_height)
        row_top = index * row_height
        if row_top < self.palette_scroll:
            self.palette_scroll = row_top
        elif row_top >= self.palette_scroll + visible_rows * row_height:
            self.palette_scroll = row_top - (visible_rows - 1) * row_height
        return True

    def world_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        mods = pygame.key.get_mods()
        bypass_snap = bool(mods & pygame.KMOD_ALT)
        if self.resize_state and self.resize_state[1] == "rotate" and mods & pygame.KMOD_SHIFT:
            bypass_snap = True
        return geometry.world_position(
            pos, zoom=self.zoom, camera_x=self.camera_x, camera_y=self.camera_y,
            sidebar=SIDEBAR, topbar=42, grid=self.grid, snap=self.snap,
            bypass_snap=bypass_snap,
        )
    def _perform_pending_action(self) -> None:
        if not self.pending_action: return
        action, payload = self.pending_action
        self.pending_action = None
        if action == "new":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.doc = normalize_document(new_document())
            self.path = None
            self._reset_recovery_for_document(None)
            self.selected = None
            self.selected_items.clear()
            self.undo.clear()
            self.redo.clear()
            self.dirty = False
            self.message = "New level"
        elif action == "open" and payload:
            try:
                loaded = load_level(Path(payload))
            except (OSError, ValueError, TypeError, KeyError) as error:
                self.message = f"Could not open level: {error}"
            else:
                try: self.recovery_path.unlink(missing_ok=True)
                except OSError: pass
                self.doc = loaded
                self.path = Path(payload)
                self._reset_recovery_for_document(self.path)
                self.selected = None
                self.selected_items.clear()
                self.undo.clear()
                self.redo.clear()
                self.dirty = False
                self.message = f"Opened {self.path.name}"
        elif action == "quit":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.running = False
        self.dialog = ""

    def _request_action(self, action: str, payload: str | None = None) -> None:
        if self.dirty:
            self.pending_action = (action, payload)
            self.dialog = "unsaved"
            self.dialog_text = "S Save · D Discard · C Cancel"
        else:
            self.pending_action = (action, payload)
            self._perform_pending_action()

    def _resolve_unsaved(self, choice: str) -> None:
        if choice == "c":
            self.pending_action = None
            self.dialog = ""
            return
        if choice == "d":
            self._perform_pending_action()
            return
        if choice == "s":
            if self.path is None:
                self.save_then_continue = True
                self.dialog = "save"
                self.dialog_text = "my-level.orcalevel.json"
            else:
                try:
                    save_level(self.path, self.doc)
                    self.recovery_path.unlink(missing_ok=True)
                except (OSError, ValueError) as error:
                    self.message = f"Could not save before continuing: {error}"
                    return
                self.dirty = False
                self._perform_pending_action()

    def save(self) -> None:
        if self.path is None:
            self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            return
        save_level(self.path, self.doc)
        self.browser_thumbnail_cache.pop(self.path.name, None)
        self.recovery_path.unlink(missing_ok=True)
        self.dirty = False
        self.message = f"Saved {self.path.name}"
        if self.pending_action and self.save_then_continue:
            self.save_then_continue = False
            self._perform_pending_action()

    def open_dialog(self) -> None:
        directory = Path(__file__).resolve().parents[2] / "custom_levels"
        directory.mkdir(parents=True, exist_ok=True)
        self.browser_entries = sorted(path.name for path in directory.glob("*.orcalevel.json"))
        self.browser_index = 0
        self.browser_scroll = 0
        self.dialog, self.dialog_text = "open", ""

    @lru_cache(maxsize=1)
    def _campaign_import_summaries(self) -> list[dict[str, str]]:
        """Describe all importable campaign levels and mechanic handling."""
        summaries = []
        for number in range(1, 22):
            document = from_campaign_level(create_campaign_level(number))
            authored = document.get("authored_puzzle", {})
            devices = authored.get("devices", []) if isinstance(authored, dict) else []
            source = document.get("campaign_mechanics", {})
            source_modules = source.get("source_modules", []) if isinstance(source, dict) else []
            preserved = f"{len(devices)} authored puzzle devices; {len(source_modules)} inert source modules (not executed)"
            editable = (
                f"{len(document.get('platforms', []))} platforms, "
                f"{len(document.get('enemies', []))} enemies, "
                f"{len(document.get('hazards', []))} hazards, "
                f"{len(document.get('collectibles', []))} collectibles"
            )
            summaries.append({
                "name": str(document.get("name", f"Level {number}")),
                "realm": str(document.get("realm", "unknown")),
                "preserved": preserved,
                "editable": editable,
            })
        return summaries

    def finish_dialog(self) -> None:
        mode = self.dialog
        value = self.dialog_text.strip()
        if not value and mode == "open" and self.browser_entries:
            value = self.browser_entries[self.browser_index]
        if not value and mode not in {"recover", "property_text", "level_text", "import"}:
            self.dialog = ""
            return
        try:
            if mode == "recover":
                self.recover_selected()
            elif mode == "property":
                self._apply_property(value)
            elif mode == "property_text":
                if not self.selected or not self.dialog_field:
                    raise ValueError("Select an object before editing a text property.")
                key, index = self.selected
                item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
                if not isinstance(item, dict) or not isinstance(item.get(self.dialog_field), str):
                    raise ValueError("The selected text property is no longer available.")
                self.snapshot()
                item[self.dialog_field] = value
                self.message = f"Updated {self.dialog_field}"
            elif mode == "level":
                self._apply_level_property(value)
            elif mode == "level_text":
                if self.dialog_field not in {"name", "author", "description", "realm"}:
                    raise ValueError("Unknown level text field.")
                self.snapshot()
                self.doc[self.dialog_field] = value
                self.message = f"Updated level {self.dialog_field}"
            elif mode == "import":
                number = self.import_index + 1
                self.snapshot()
                self.doc = normalize_document(from_campaign_level(create_campaign_level(number)))
                self.path = None
                self._reset_recovery_for_document(None)
                self.selected = None
                self.selected_items.clear()
                self.message = f"Imported level {number}; original mechanics source preserved"
            elif mode == "rename":
                if Path(value).name != value or "/" in value or "\\" in value: raise ValueError("Use a filename without folder paths.")
                name = value if value.endswith(".orcalevel.json") else value + ".orcalevel.json"
                directory = Path(__file__).resolve().parents[2] / "custom_levels"
                source = directory / self.browser_entries[self.browser_index]
                destination = directory / name
                if destination.exists() and destination != source: raise ValueError("That filename already exists.")
                source.rename(destination)
                self.browser_thumbnail_cache.pop(source.name, None)
                self.browser_entries[self.browser_index] = name
                if self.path == source: self.path = destination
                self.message = f"Renamed to {name}"
            elif mode == "recovery_cleanup_confirm":
                if value.lower().startswith("y"): self.cleanup_recovery_files(30)
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "recovery_delete_confirm":
                if value.lower().startswith("y") and self.recovery_candidates:
                    target = self.recovery_candidates[self.recovery_index]
                    target.unlink(missing_ok=True)
                    self.recovery_candidates = self._find_recovery_files()
                    self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
                    self.message = f"Deleted recovery copy {target.name}"
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "delete_confirm":
                if value.lower().startswith("y") and self.browser_entries:
                    directory = Path(__file__).resolve().parents[2] / "custom_levels"
                    target = directory / self.browser_entries[self.browser_index]
                    target.unlink(missing_ok=True)
                    self.browser_thumbnail_cache.pop(target.name, None)
                    if self.path == target: self.path = None
                    self.browser_entries.pop(self.browser_index)
                    self.browser_index = max(0, min(self.browser_index, len(self.browser_entries)-1))
                    self.message = f"Deleted {target.name}"
            else:
                name = value
                if Path(name).name != name or "/" in name or "\\" in name or name in {".", ".."}:
                    raise ValueError("Use a filename without folder paths.")
                if not name.endswith(".orcalevel.json"):
                    name += ".orcalevel.json"
                path = Path(__file__).resolve().parents[2] / "custom_levels" / name
                if mode == "save":
                    save_level(path, self.doc)
                    self.browser_thumbnail_cache.pop(path.name, None)
                    self.recovery_path.unlink(missing_ok=True)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.dirty = False
                    self.message = f"Saved {path.name}"
                    if self.pending_action and self.save_then_continue:
                        self.save_then_continue = False
                        self._perform_pending_action()
                elif mode == "open":
                    if self.dirty:
                        self.pending_action = ("open", str(path))
                        self.dialog = "unsaved"
                        self.dialog_text = "S Save · D Discard · C Cancel"
                        return
                    self.doc = load_level(path)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.selected = None
                    self.selected_items.clear()
                    self.undo.clear()
                    self.redo.clear()
                    self.dirty = False
                    self.message = f"Opened {path.name}"
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.message = str(exc)
        self.dialog = ""
        self.dialog_field = ""
        self.dialog_anchor = None
        pygame.key.stop_text_input()

    def _apply_property(self, expression: str) -> None:
        if not self.selected or "=" not in expression:
            raise ValueError("Property format is field=value; select an object first.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
        if not isinstance(item, dict) or field not in item:
            raise ValueError(f"{field!r} is not editable on this selection.")
        original = item[field]
        if key == "current_zones" and field == "requires":
            value = json.loads(raw)
            if not isinstance(value, list):
                raise ValueError("Current zone requirements must be a JSON array.")
        elif key == "ecosystem_fields" and field in {"center", "targets", "when"}:
            value = json.loads(raw)
            if field == "center" and (not isinstance(value, list) or len(value) != 2):
                raise ValueError("Field center must be a JSON pair [x, y].")
            if field == "targets" and not isinstance(value, list):
                raise ValueError("Field targets must be a JSON array.")
        elif isinstance(original, bool):
            if raw.lower() not in {"true", "false"}:
                raise ValueError("Boolean properties accept true or false.")
            value = raw.lower() == "true"
        elif isinstance(original, float):
            value = float(raw)
        elif isinstance(original, int):
            value = int(raw)
        else:
            value = raw
        self.snapshot()
        item[field] = value
        self.message = f"Updated {field}"

    def _apply_level_property(self, expression: str) -> None:
        if "=" not in expression:
            raise ValueError("Level property format is field=value.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        if field in {"name", "author", "description", "realm"}:
            value = raw
            self.snapshot()
            self.doc[field] = value
        elif field in {"width", "height"}:
            value = int(raw)
            self.snapshot()
            self.doc[field] = value
        elif field == "objective":
            parts = raw.split(":")
            if parts[0] not in {"reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"}:
                raise ValueError("Unknown objective type.")
            value = {"type": parts[0]}
            if parts[0] == "collect_n":
                if len(parts) != 3: raise ValueError("Use collect_n:COUNT:badge|powerup|either")
                value.update({"count": int(parts[1]), "target": parts[2]})
            self.snapshot()
            self.doc[field] = value
        elif field == "boss":
            self.snapshot()
            self.doc["boss"] = None if raw.lower() in {"", "none"} else {"id": raw}
        elif field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.get("authored_puzzle", {})
            values = authored.get(section, {})
            if not isinstance(values, dict) or name not in values:
                raise ValueError(f"{field!r} is not present in the imported mechanic data.")
            original = values[name]
            if isinstance(original, bool):
                if raw.lower() not in {"true", "false"}:
                    raise ValueError("Boolean mechanic settings accept true or false.")
                value = raw.lower() == "true"
            elif isinstance(original, int) and not isinstance(original, bool):
                value = int(raw)
            elif isinstance(original, float):
                value = float(raw)
            elif isinstance(original, (dict, list)):
                value = json.loads(raw)
                if isinstance(original, dict) and not isinstance(value, dict):
                    raise ValueError("This mechanic setting must remain a JSON object.")
                if isinstance(original, list) and not isinstance(value, list):
                    raise ValueError("This mechanic setting must remain a JSON array.")
            else:
                value = raw
            self.snapshot()
            values[name] = value
        elif field.startswith("background.") and field.split(".", 1)[1] in {"top", "bottom"}:
            colour = raw.strip()
            if not colour.startswith("#") or len(colour) not in {4, 7}: raise ValueError("Use a hex colour such as #0b7189.")
            pygame.Color(colour)
            self.snapshot()
            self._required_doc_value("background")[field.split(".", 1)[1]] = colour
        elif field.startswith("theme.") and field.split(".", 1)[1] in {"terrain", "trim", "accent", "detail", "style"}:
            subfield = field.split(".", 1)[1]
            if subfield == "style" and raw not in {"coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"}:
                raise ValueError("Unknown theme style.")
            if subfield != "style":
                if not raw.startswith("#") or len(raw) not in {4, 7}: raise ValueError("Use a hex colour such as #a94f54.")
                pygame.Color(raw)
            self.snapshot()
            self._required_doc_value("theme")[subfield] = raw
        else:
            raise ValueError("Editable fields: name, author, description, realm, width, height, objective, boss, background.top/bottom, theme.terrain/trim/accent/detail/style.")
        self.message = f"Updated level {field}"

    def playtest(self, *, from_cursor: bool = False) -> None:
        """Run the real Game and Renderer in this window without touching campaign stores."""
        issues = validate_level(self.doc)
        errors = [issue for issue in issues if issue.severity == "error"]
        if errors:
            first = errors[0]
            self.message = f"Play-test blocked: {first.message}"
            self.selected = self._selection_for_issue(first.object_id)
            self.selected_items = {self.selected} if self.selected else set()
            return
        from ..config import WINDOW_HEIGHT, WINDOW_WIDTH, TARGET_FPS
        from ..game import Game
        from ..renderer import Renderer

        try:
            world = to_campaign_level(self.doc)
            game = Game(
                custom_level=world,
                custom_objective=self.doc.get("objective", {"type": "reach_exit"}),
            )
        except (ValueError, TypeError, KeyError) as error:
            self.message = f"Play-test could not start: {error}"
            return

        if from_cursor:
            position = self.cursor_world
            if self.selected and self.selected[0] == "collectibles":
                item = self.doc.get("collectibles", [])[self.selected[1]]
                if item.get("kind") == "checkpoint":
                    position = (float(item["x"]), float(item["y"]))
            game.player.x, game.player.y = position
            game.player.vx = game.player.vy = 0.0
            game.camera.follow(game.player, game.partner)

        editor_window_size = self.screen.get_size()
        logical = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        renderer = Renderer()
        clock = pygame.time.Clock()
        game.input.release_all()
        self.message = "Play-test · Esc returns to editor"
        playing = True
        while playing and self.running and not game.level_complete:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    playing = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        playing = False
                    else:
                        game.input.press_key(pygame.key.name(event.key))
                elif event.type == pygame.KEYUP:
                    game.input.release_key(pygame.key.name(event.key))
                elif event.type == pygame.WINDOWFOCUSLOST:
                    game.input.release_all()
            dt = min(clock.tick(TARGET_FPS) / 1000.0, 1.0 / 15.0)
            if playing:
                game.update(dt)
                renderer.draw(logical, game)
                self.screen = pygame.display.get_surface() or self.screen
                window_size = self.screen.get_size()
                scaled = pygame.transform.smoothscale(logical, window_size)
                self.screen.blit(scaled, (0, 0))
                pygame.display.flip()
        game.stop()
        self.screen = pygame.display.set_mode(editor_window_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.message = (
            "Play-test complete · campaign progress was not changed"
            if game.level_complete else "Returned from play-test · editor state restored"
        )

    def fix_boss_arena(self) -> bool:
        """Widen the last solid platform, or create one, for the selected boss."""
        boss = self.doc.get("boss")
        if not isinstance(boss, dict):
            self.message = "Choose a supported boss before fixing its arena."
            return False
        definition = BOSS_DEFINITIONS.get(boss.get("id"))
        if definition is None:
            self.message = "The selected boss has no supported arena definition."
            return False
        required_width = float(definition.width) + 40.0
        if required_width > float(self._required_doc_value("width")):
            self.message = "The world is too narrow for this boss arena."
            return False
        platform = next((item for item in reversed(self._required_doc_value("platforms"))
                         if not item.get("one_way", False)), None)
        if platform is not None and float(platform.get("w", 0)) > float(definition.width):
            self.message = "The boss arena platform is already wide enough."
            return False
        self.snapshot()
        if platform is None:
            platform = {
                "id": self._unique_id("platform"),
                "x": max(0.0, min(
                    float(self._required_doc_value("width")) - required_width,
                    float(self._required_doc_value("exit")["x"]) - required_width,
                )),
                "y": min(480.0, float(self._required_doc_value("height")) - 80.0),
                "w": required_width, "h": 80.0,
                "one_way": False, "angle": 0.0,
            }
            self._required_doc_value("platforms").append(platform)
        else:
            platform["w"] = required_width
            platform["x"] = max(0.0, min(
                float(platform["x"]), float(self._required_doc_value("width")) - required_width
            ))
        self.message = f"Boss arena fixed: last solid platform is now {required_width:g} px wide"
        return True

    def fix_start_onto_platform(self) -> bool:
        """Move the start marker onto the nearest solid platform."""
        platforms = [item for item in self._required_doc_value("platforms")
                     if not item.get("one_way", False) and float(item.get("w", 0)) > 66]
        if not platforms:
            self.message = "Add a solid platform wide enough for the player first."
            return False
        start = self._required_doc_value("start")
        platform = min(platforms, key=lambda item: abs(
            (float(item["x"]) + float(item["w"]) / 2) - float(start["x"])
        ))
        self.snapshot()
        margin = 33.0
        start["x"] = max(float(platform["x"]) + margin,
                         min(float(start["x"]), float(platform["x"]) + float(platform["w"]) - margin))
        start["y"] = float(platform["y"]) - 48.0
        self.selected = ("start", 0)
        self.selected_items = {self.selected}
        self.message = f"Moved player start onto {platform.get('id', 'nearest platform')}"
        return True

    def fix_enemy_platform(self) -> bool:
        """Attach the selected enemy to the nearest authored platform."""
        if not self.selected or self.selected[0] != "enemies":
            self.message = "Select an enemy with a missing platform reference first."
            return False
        enemies = self.doc.get("enemies", [])
        if not 0 <= self.selected[1] < len(enemies):
            return False
        platforms = self._required_doc_value("platforms")
        if not platforms:
            self.message = "Add a platform before attaching an enemy."
            return False
        enemy = enemies[self.selected[1]]
        ex, ey = float(enemy.get("x", 0)), float(enemy.get("y", 0))
        platform = min(platforms, key=lambda item: math.hypot(
            float(item["x"]) + float(item["w"]) / 2 - ex,
            float(item["y"]) - ey,
        ))
        self.snapshot()
        enemy["platform"] = platform["id"]
        self.message = f"Attached {enemy.get('id', 'enemy')} to {platform['id']}"
        return True

    def _selection_for_issue(self, object_id: str | None) -> tuple[str, int] | None:
        if not object_id:
            return None
        for key in (
            "platforms", "hazards", "enemies", "collectibles", "puzzle_devices",
            "movable_objects", "movable_fields", "ecosystem_fields", "current_zones",
            "echo_surfaces", "decorations",
        ):
            for index, item in enumerate(self.doc.get(key, [])):
                if item.get("id") == object_id:
                    return key, index
        # Decorations historically have no persisted IDs; validation uses a
        # stable one-based synthetic ID so their warnings remain actionable.
        if object_id.startswith("decoration-"):
            try:
                index = int(object_id.removeprefix("decoration-")) - 1
            except ValueError:
                index = -1
            if 0 <= index < len(self.doc.get("decorations", [])):
                return "decorations", index
        if object_id == "start":
            return "start", 0
        if object_id == "exit":
            return "exit", 0
        if self.doc.get("boss") and object_id == self.doc.get("boss").get("id"):
            return "boss", 0
        return None

    def select_all(self) -> None:
        candidates = [(key, index) for key in ("platforms", "hazards", "enemies", "collectibles", "decorations")
                      for index in range(len(self.doc.get(key, [])))]
        self.selected_items = set(candidates)
        self.selected = candidates[0] if candidates else None
        self.message = f"Selected {len(candidates)} objects"

    def _selected_reference_ids(self, targets: set[tuple[str, int]]) -> set[str]:
        ids: set[str] = set()
        for key, index in targets:
            items = self.doc.get(key)
            if isinstance(items, list) and 0 <= index < len(items):
                object_id = items[index].get("id") if isinstance(items[index], dict) else None
                if isinstance(object_id, str):
                    ids.add(object_id)
            elif key == "boss" and self.doc.get("boss"):
                boss_id = self.doc["boss"].get("id")
                if isinstance(boss_id, str):
                    ids.add(boss_id)
        return ids

    def _reference_dependents(self, target_ids: set[str]) -> list[str]:
        references: list[str] = []
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        scalar_reference_keys = {"platform", "controller_id", "source_id", "object_id", "deviceId"}
        list_reference_keys = {"object_ids"}
        dependency_keys = {"requires"}

        def visit(value: object, path: str = "", parent_key: str = "") -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    child_path = f"{path}.{key}" if path else key
                    if key in scalar_reference_keys and isinstance(child, str) and child in reference_ids:
                        references.append(child_path)
                    elif key in list_reference_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, str) and entry in reference_ids:
                                references.append(f"{child_path}[{index}]")
                    elif key in dependency_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, dict) and entry.get("id") in reference_ids:
                                references.append(f"{child_path}[{index}].id")
                    visit(child, child_path, key)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    visit(child, f"{path}[{index}]", parent_key)

        for key, value in self.doc.items():
            if key not in {"platforms", "hazards", "enemies", "collectibles", "decorations",
                           "puzzle_devices", "movable_objects", "movable_fields", "current_zones",
                           "ecosystem_fields", "light_network"}:
                continue
            visit(value, key)
        return sorted(set(references))

    def _detach_references(self, target_ids: set[str]) -> None:
        platforms = self.doc.get("platforms", [])
        fallback = next((item.get("id") for item in platforms
                         if isinstance(item, dict) and item.get("id") not in target_ids), "")
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        for enemy in self.doc.get("enemies", []):
            if isinstance(enemy, dict) and enemy.get("platform") in target_ids:
                if fallback:
                    enemy["platform"] = fallback
                else:
                    enemy["__detach_for_delete__"] = True
        self.doc["enemies"] = [
            enemy for enemy in self.doc.get("enemies", [])
            if not enemy.pop("__detach_for_delete__", False)
        ]
        remaining_devices = [
            item.get("id") for item in self.doc.get("puzzle_devices", [])
            if isinstance(item, dict) and item.get("id") not in target_ids
        ]
        retained_fields = []
        for item in self.doc.get("movable_fields", []):
            if not isinstance(item, dict):
                continue
            if item.get("controller_id") in target_ids:
                if not remaining_devices:
                    continue
                item["controller_id"] = remaining_devices[0]
            if isinstance(item.get("object_ids"), list):
                item["object_ids"] = [value for value in item["object_ids"] if value not in target_ids]
                if not item["object_ids"]:
                    continue
            if isinstance(item.get("requires"), list):
                item["requires"] = [
                    requirement for requirement in item["requires"]
                    if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                ]
            retained_fields.append(item)
        self.doc["movable_fields"] = retained_fields
        for collection in ("current_zones", "puzzle_devices", "ecosystem_fields"):
            for item in self.doc.get(collection, []):
                if not isinstance(item, dict):
                    continue
                if item.get("source_id") in target_ids:
                    item["source_id"] = None
                if isinstance(item.get("requires"), list):
                    item["requires"] = [
                        requirement for requirement in item["requires"]
                        if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                    ]
        network = self.doc.get("light_network")
        if isinstance(network, dict):
            for section in ("sources", "mirrors", "receivers"):
                network[section] = [
                    item for item in network.get(section, [])
                    if not isinstance(item, dict) or item.get("deviceId") not in target_ids
                ]
            network["obstacles"] = [
                item for item in network.get("obstacles", [])
                if not isinstance(item, dict) or item.get("object_id") not in target_ids
            ]

    def _delete_selection_now(self, targets: set[tuple[str, int]], *, detach: bool = False) -> None:
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            return
        target_ids = self._selected_reference_ids(targets)
        self.snapshot()
        if detach:
            self._detach_references(target_ids)
        if remove_boss:
            self.doc["boss"] = None
        removed_platforms = {self.doc.get(key, [])[index].get("id")
                             for key, index in removable if key == "platforms"}
        for key in {key for key, _ in removable}:
            for _, index in sorted((item for item in removable if item[0] == key),
                                   key=lambda item: item[1], reverse=True):
                self.doc.get(key, []).pop(index)
        if removed_platforms and not detach:
            fallback = self._required_doc_value("platforms")[0]["id"] if self._required_doc_value("platforms") else ""
            for enemy in self.doc.get("enemies", []):
                if enemy.get("platform") in removed_platforms:
                    enemy["platform"] = fallback
        self.message = f"Deleted {len(removable) + int(remove_boss)} object(s)" + (" and detached references" if detach else "")
        self.selected = None
        self.selected_items.clear()
        self.pending_delete_targets.clear()
        self.pending_delete_dependents.clear()
        self.dialog = ""

    def delete_selection(self) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            if self.selected:
                self.message = "Start and exit markers cannot be deleted; move or replace them"
            return
        target_ids = self._selected_reference_ids(targets)
        dependents = self._reference_dependents(target_ids)
        if dependents:
            self.pending_delete_targets = targets
            self.pending_delete_dependents = dependents
            self.dialog = "delete_references"
            self.dialog_text = "D detach references and delete · C cancel"
            self.message = "Referenced by: " + ", ".join(dependents[:6])
            return
        self._delete_selection_now(targets)

    def copy_selection(self) -> None:
        self.clipboard = []
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                self.clipboard.append((key, copy.deepcopy(self.doc.get(key, [])[index])))
        if self.clipboard:
            self.message = f"Copied {len(self.clipboard)} object(s)"

    def paste_selection(self) -> None:
        if not self.clipboard:
            return
        self.snapshot()
        self.selected_items.clear()
        for key, original in self.clipboard:
            item = copy.deepcopy(original)
            item["x"] = float(item.get("x", 0)) + self.grid
            item["y"] = float(item.get("y", 0)) + self.grid
            if "id" in item:
                prefix = {"platforms": "platform", "hazards": "hazard",
                          "enemies": "enemy", "collectibles": "collectible"}.get(key, "item")
                item["id"] = self._unique_id(prefix)
            if key == "enemies" and self._required_doc_value("platforms"):
                item["platform"] = min(self._required_doc_value("platforms"), key=lambda p: abs(p["x"] - item["x"]))["id"]
            self.doc.setdefault(key, []).append(item)
            self.selected = (key, len(self.doc.get(key, [])) - 1)
            self.selected_items.add(self.selected)
        self.message = f"Pasted {len(self.selected_items)} object(s)"

    def duplicate_selection(self) -> None:
        self.copy_selection()
        self.paste_selection()

    def _unique_id(self, prefix: str) -> str:
        return self.model.unique_id(prefix)

    def nudge_selection(self, dx: float, dy: float) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        if not targets:
            return
        self.snapshot()
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                item = self.doc.get(key, [])[index]
                item["x"] = float(item.get("x", 0)) + dx
                item["y"] = float(item.get("y", 0)) + dy
            elif key in ("start", "exit"):
                self._required_doc_value(key)["x"] += dx
                self._required_doc_value(key)["y"] += dy

    def cycle_selection(self, *, reverse: bool = False) -> None:
        objects = []
        for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
            objects.extend((key, index, item.get("x", 0)) for index, item in enumerate(self.doc.get(key, [])))
        objects.sort(key=lambda item: item[2])
        if not objects:
            self.selected = None
            return
        current = next((i for i, item in enumerate(objects)
                        if self.selected == (item[0], item[1])), -1)
        current = (current + (-1 if reverse else 1)) % len(objects)
        self.selected = objects[current][:2]
        self.selected_items = {self.selected}

    def _begin_text_dialog(self, mode: str, value: str, field: str = "") -> None:
        self.dialog = mode
        self.dialog_text = value
        self.dialog_field = field
        self.dialog_cursor = len(value)
        self.dialog_anchor = None
        pygame.key.start_text_input()

    def _dialog_selection(self) -> tuple[int, int]:
        if self.dialog_anchor is None:
            return self.dialog_cursor, self.dialog_cursor
        return min(self.dialog_cursor, self.dialog_anchor), max(self.dialog_cursor, self.dialog_anchor)

    def _dialog_insert_text(self, value: str) -> None:
        if not value:
            return
        start, end = self._dialog_selection()
        self.dialog_text = self.dialog_text[:start] + value + self.dialog_text[end:]
        self.dialog_cursor = start + len(value)
        self.dialog_anchor = None

    def _dialog_delete_selection(self) -> bool:
        start, end = self._dialog_selection()
        if start == end:
            return False
        self.dialog_text = self.dialog_text[:start] + self.dialog_text[end:]
        self.dialog_cursor = start
        self.dialog_anchor = None
        return True

    def _dialog_clipboard(self, *, write: bool = False) -> str:
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            if write:
                start, end = self._dialog_selection()
                value = self.dialog_text[start:end]
                pygame.scrap.put(pygame.SCRAP_TEXT, value.encode("utf-8") + b"\\0")
                return value
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if isinstance(raw, bytes):
                return raw.split(b"\\0", 1)[0].decode("utf-8", errors="replace")
        except (pygame.error, AttributeError, OSError):
            return ""
        return ""

    def _dialog_key(self, event: pygame.event.Event) -> bool:
        mods = event.mod
        shift = bool(mods & pygame.KMOD_SHIFT)
        control = bool(mods & pygame.KMOD_CTRL)
        if control and event.key == pygame.K_a:
            self.dialog_anchor = 0
            self.dialog_cursor = len(self.dialog_text)
        elif control and event.key == pygame.K_c:
            self._dialog_clipboard(write=True)
        elif control and event.key == pygame.K_x:
            self._dialog_clipboard(write=True)
            self._dialog_delete_selection()
        elif control and event.key == pygame.K_v:
            self._dialog_insert_text(self._dialog_clipboard())
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_HOME, pygame.K_END):
            if self.dialog_anchor is None and shift:
                self.dialog_anchor = self.dialog_cursor
            if event.key == pygame.K_LEFT:
                self.dialog_cursor = max(0, self.dialog_cursor - (1 if shift or self.dialog_cursor == 0 else 1))
            elif event.key == pygame.K_RIGHT:
                self.dialog_cursor = min(len(self.dialog_text), self.dialog_cursor + 1)
            elif event.key == pygame.K_HOME:
                self.dialog_cursor = 0
            else:
                self.dialog_cursor = len(self.dialog_text)
            if not shift:
                self.dialog_anchor = None
        elif event.key == pygame.K_BACKSPACE:
            if not self._dialog_delete_selection() and self.dialog_cursor:
                self.dialog_text = self.dialog_text[:self.dialog_cursor-1] + self.dialog_text[self.dialog_cursor:]
                self.dialog_cursor -= 1
        elif event.key == pygame.K_DELETE:
            if not self._dialog_delete_selection() and self.dialog_cursor < len(self.dialog_text):
                self.dialog_text = self.dialog_text[:self.dialog_cursor] + self.dialog_text[self.dialog_cursor+1:]
        elif event.key == pygame.K_TAB and self.dialog in {"level_text"}:
            fields = ("name", "author", "description", "realm")
            index = (fields.index(self.dialog_field) + (-1 if shift else 1)) % len(fields)
            self.dialog_field = fields[index]
            self.dialog_text = str(self.doc.get(self.dialog_field, ""))
            self.dialog_cursor = len(self.dialog_text)
            self.dialog_anchor = None
        else:
            return False
        return True

    def open_property_dialog(self) -> None:
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if not isinstance(item, dict):
            return
        field = "id" if key == "boss" else next(
            (name for name in ("label", "name", "description", "kind", "type", "id")
             if isinstance(item.get(name), str)),
            next((name for name in ("x", "y", "w", "h", "angle", "scale", "kind", "type", "one_way")
                  if name in item), None),
        )
        if field:
            if isinstance(item.get(field), str):
                self._begin_text_dialog("property_text", str(item[field]), field)
            else:
                self.dialog = "property"
                self.dialog_text = f"{field}="

    def place(self, world: tuple[float, float]) -> None:
        x, y = world
        tool = self.tool
        if tool in {"pan", "erase"}:
            return
        if tool in ENEMY_TYPES and not self._required_doc_value("platforms"):
            self.message = "Add a platform before placing an enemy"
            return
        if tool == "select":
            self.selected = self.hit_test(world)
            self.selected_items = {self.selected} if self.selected else set()
            return
        self.snapshot()
        if tool in ("platform", "one_way", "slope"):
            pid = self._unique_id("platform")
            self._required_doc_value("platforms").append({
                "id": pid, "x": x, "y": y, "w": 180, "h": 20,
                "one_way": tool != "platform", "angle": 0.18 if tool == "slope" else 0.0,
            })
            self.selected = ("platforms", len(self._required_doc_value("platforms")) - 1)
        elif tool in ("spikes", "vent"):
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"),
                "kind": tool, "x": x, "y": y, "w": 70, "h": 24 if tool == "spikes" else 60})
            self.selected = ("hazards", len(self.doc.get("hazards", [])) - 1)
        elif tool in ENEMY_TYPES:
            platforms = self._required_doc_value("platforms")
            host = min(platforms, key=lambda p: abs((p["x"] + p["w"]/2) - x))
            self.doc.get("enemies", []).append({"id": self._unique_id("enemy"),
                "type": tool, "x": x, "y": y, "platform": host["id"]})
            self.selected = ("enemies", len(self.doc.get("enemies", [])) - 1)
        elif tool == "magnetic_field":
            devices = self.doc.setdefault("puzzle_devices", [])
            objects = self.doc.setdefault("movable_objects", [])
            if not devices:
                devices.append({"id": self._unique_id("device"), "label": "Magnetic controller", "x": x, "y": y, "initial_state": True, "required": False, "interaction_radius": 112, "requires": []})
            if not objects:
                oid = self._unique_id("movable")
                objects.append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.doc.setdefault("movable_fields", []).append({"id": self._unique_id("field"), "controller_id": devices[0]["id"], "x": x, "y": y, "radius": 180, "strength": 120, "object_ids": [objects[0]["id"]], "stop_radius": 18, "requires": []})
            self.selected = ("movable_fields", len(self.doc.get("movable_fields", [])) - 1)
        elif tool == "movable_object":
            oid = self._unique_id("movable")
            self.doc.setdefault("movable_objects", []).append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.selected = ("movable_objects", len(self.doc.get("movable_objects", []))-1)
        elif tool == "movable_stop":
            if not self.selected or self.selected[0] != "movable_objects":
                self.message = "Select a movable object, then click to add a stop"
                return
            obj = self.doc.get("movable_objects", [])[self.selected[1]]
            stops = obj.setdefault("stops", [])
            nearby = next((index for index, stop in enumerate(stops)
                           if len(stop) == 2 and math.hypot(float(stop[0])-x, float(stop[1])-y) <= 14), None)
            if nearby is not None:
                stop = stops.pop(nearby)
                if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                    stops.insert(0, stop)
                    self.message = f"Moved stop {nearby+1} to the start of the route"
                else:
                    self.message = f"Removed stop {nearby+1}"
            else:
                stops.append([float(x), float(y)])
                self.message = f"Added stop {len(stops)} to {obj['id']}"
        elif tool == "current_zone":
            self.doc.setdefault("current_zones", []).append({"id": self._unique_id("current"), "x": x-90, "y": y-50, "w": 180, "h": 100, "flow_x": 80.0, "flow_y": 0.0, "requires": []})
            self.selected = ("current_zones", len(self.doc.get("current_zones", []))-1)
        elif tool == "ecosystem_field":
            self.doc.setdefault("ecosystem_fields", []).append({"id": self._unique_id("eco-field"), "type": "attract", "center": [x, y], "radius": 160.0, "strength": 100.0, "falloff": "linear", "targets": ["attractible"], "enabled": True})
            self.selected = ("ecosystem_fields", len(self.doc.get("ecosystem_fields", []))-1)
        elif tool == "surface_profile":
            self.doc["surface_profile"] = {"waterline_y": y, "holes": []}
            self.selected = ("surface_profile", 0)
        elif tool == "surface_opening":
            profile = self.doc.setdefault("surface_profile", {"waterline_y": y, "holes": []})
            profile.setdefault("holes", []).append({"id": self._unique_id("opening"), "x": x-24, "y": y-8, "w": 48, "h": 16})
            self.selected = ("surface_profile", 0)
        elif tool == "puzzle_device":
            self.doc.setdefault("puzzle_devices", []).append({
                "id": self._unique_id("device"), "label": "Puzzle device",
                "x": x, "y": y, "initial_state": False, "required": True,
                "interaction_radius": 112, "requires": [],
            })
            self.selected = ("puzzle_devices", len(self.doc.get("puzzle_devices", [])) - 1)
        elif tool.startswith("boss:"):
            self.doc["boss"] = {"id": tool.split(":", 1)[1]}
            self.selected = ("boss", 0)
        elif tool in ("start", "exit"):
            self.doc[tool] = ({"x": x, "y": y} if tool == "start"
                              else {"x": x, "y": y, "w": 70, "h": 90})
            self.selected = (tool, 0)
        elif tool in ("sea-berry", "golden-krill", "bubble-shell", "double-shot"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": "powerup", "power_up": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool in ("life", "checkpoint", "badge"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool.startswith("decoration:"):
            kind = tool.split(":", 1)[1]
            self.doc.get("decorations", []).append({"kind": kind, "x": x, "y": y, "scale": 1.0})
            self.selected = ("decorations", len(self.doc.get("decorations", [])) - 1)
        if self.selected is not None:
            self.selected_items = {self.selected}

    def resize_handle_at(self, pos: tuple[int, int]) -> str | None:
        if not self.selected: return None
        key, index = self.selected
        bounds = self.object_bounds(key, index)
        if not bounds or not (key == "exit" or key in {"platforms", "hazards"}): return None
        left = SIDEBAR + (bounds.left-self.camera_x)*self.zoom
        right = SIDEBAR + (bounds.right-self.camera_x)*self.zoom
        top = 42 + (bounds.top-self.camera_y)*self.zoom
        bottom = 42 + (bounds.bottom-self.camera_y)*self.zoom
        points = {
            "nw": (left, top), "n": ((left+right)/2, top), "ne": (right, top),
            "e": (right, (top+bottom)/2), "se": (right, bottom),
            "s": ((left+right)/2, bottom), "sw": (left, bottom), "w": (left, (top+bottom)/2),
        }
        if key == "platforms":
            points["rotate"] = ((left+right)/2, top-20)
        return next((name for name, point in points.items()
                     if abs(pos[0]-point[0]) <= 7 and abs(pos[1]-point[1]) <= 7), None)

    def _apply_resize(self, world: tuple[float, float]) -> None:
        if not self.resize_state: return
        (key, index), handle, original, origin = self.resize_state
        dx, dy = world[0]-origin[0], world[1]-origin[1]
        if not (dx or dy): return
        if not self.resize_snapshotted:
            self.snapshot()
            self.resize_snapshotted = True
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if handle == "rotate":
            centre = (original.x+original.width/2, original.y+original.height/2)
            start_angle = math.atan2(origin[1]-centre[1], origin[0]-centre[0])
            current_angle = math.atan2(world[1]-centre[1], world[0]-centre[0])
            angle = float(item.get("angle", 0.0)) + current_angle - start_angle
            if not (pygame.key.get_mods() & pygame.KMOD_SHIFT):
                angle = round(angle / math.radians(5)) * math.radians(5)
            item["angle"] = angle
            return
        left, top, width, height = original.x, original.y, original.width, original.height
        if "w" in handle: left += dx; width -= dx
        if "e" in handle: width += dx
        if "n" in handle: top += dy; height -= dy
        if "s" in handle: height += dy
        if width < self.grid:
            if "w" in handle: left -= self.grid-width
            width = self.grid
        if height < self.grid:
            if "n" in handle: top -= self.grid-height
            height = self.grid
        item.update({"x": left, "y": top, "w": width, "h": height})

    def object_bounds(self, key: str, index: int) -> pygame.Rect | None:
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            if index >= len(devices): return None
            item = devices[index]
        elif key in {"movable_fields", "ecosystem_fields"}:
            fields = self.doc.get(key, [])
            if index >= len(fields): return None
            item = fields[index]
            radius = float(item.get("radius", 0))
            cx, cy = item.get("center", (item.get("x", 0), item.get("y", 0)))
            return pygame.Rect(round(float(cx) - radius), round(float(cy) - radius),
                               max(1, round(radius * 2)), max(1, round(radius * 2)))
        elif key == "echo_surfaces":
            surfaces = self.doc.get("echo_surfaces", [])
            if index >= len(surfaces): return None
            item = surfaces[index]
            return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                               max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
        elif key == "movable_objects":
            objects = self.doc.get("movable_objects", [])
            if index >= len(objects): return None
            item = objects[index]
            return pygame.Rect(
                round(float(item["x"]) - float(item.get("w", 32)) / 2),
                round(float(item["y"]) - float(item.get("h", 32)) / 2),
                max(1, round(float(item.get("w", 32)))),
                max(1, round(float(item.get("h", 32)))),
            )
        elif isinstance(self.doc.get(key), list):
            if index >= len(self.doc.get(key, [])): return None
            item = self.doc.get(key, [])[index]
        elif key in ("start", "exit"): item = self._required_doc_value(key)
        elif key == "boss" and self.doc.get("boss"):
            return pygame.Rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
        else: return None
        width = item.get("w", 32 if key == "enemies" else 24)
        height = item.get("h", 24)
        if key == "decorations": width = height = 48 * item.get("scale", 1.0)
        return pygame.Rect(item["x"], item["y"], max(1, width), max(1, height))

    def align_selection(self, mode: str) -> None:
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        targets = [target for target in targets if target[0] != "boss"]
        bounds = [(target, self.object_bounds(*target)) for target in targets]
        bounds = [(target, rect) for target, rect in bounds if rect]
        if len(bounds) < 2: self.message = "Select at least two objects to align"; return
        self.snapshot()
        lefts, rights = [r.left for _, r in bounds], [r.right for _, r in bounds]
        tops, bottoms = [r.top for _, r in bounds], [r.bottom for _, r in bounds]
        for (key, index), rect in bounds:
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            if mode == "left": item["x"] = min(lefts)
            elif mode == "right": item["x"] = max(rights) - rect.width
            elif mode == "top": item["y"] = min(tops)
            elif mode == "bottom": item["y"] = max(bottoms) - rect.height
            elif mode == "center-x": item["x"] = (min(lefts)+max(rights))/2 - rect.width/2
            elif mode == "center-y": item["y"] = (min(tops)+max(bottoms))/2 - rect.height/2
        self.message = f"Aligned selection: {mode}"

    def distribute_selection(self, axis: str = "x") -> None:
        targets = [target for target in (self.selected_items or ({self.selected} if self.selected else set()))
                   if target[0] != "boss" and self.object_bounds(*target) is not None]
        targets.sort(key=lambda target: self.object_bounds(*target).centerx if axis == "x" else self.object_bounds(*target).centery)
        if len(targets) < 3: self.message = "Select at least three objects to distribute"; return
        rects = [self.object_bounds(*target) for target in targets]
        if any(rect is None for rect in rects): return
        self.snapshot()
        first = rects[0].centerx if axis == "x" else rects[0].centery
        last = rects[-1].centerx if axis == "x" else rects[-1].centery
        step = (last-first)/(len(rects)-1)
        for i, (key, index) in enumerate(targets[1:-1], 1):
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            extent = rects[i].width if axis == "x" else rects[i].height
            item["x" if axis == "x" else "y"] = first + step*i - extent/2
        self.message = "Distributed selection horizontally" if axis == "x" else "Distributed selection vertically"

    def place_rectangle(self, start: tuple[float, float], end: tuple[float, float]) -> None:
        left, right = sorted((start[0], end[0]))
        top, bottom = sorted((start[1], end[1]))
        width, height = max(self.grid, right-left), max(self.grid, bottom-top)
        self.snapshot()
        if self.tool in {"platform", "one_way", "slope"}:
            self._required_doc_value("platforms").append({"id": self._unique_id("platform"), "x": left, "y": top,
                "w": width, "h": height, "one_way": self.tool != "platform",
                "angle": 0.18 if self.tool == "slope" else 0.0})
            self.selected = ("platforms", len(self._required_doc_value("platforms"))-1)
        elif self.tool in {"spikes", "vent"}:
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"), "kind": self.tool,
                "x": left, "y": top, "w": width, "h": height})
            self.selected = ("hazards", len(self.doc.get("hazards", []))-1)
        elif self.tool == "exit":
            self.doc["exit"] = {"x": left, "y": top, "w": width, "h": height}
            self.selected = ("exit", 0)
        self.selected_items = {self.selected} if self.selected else set()

    def hit_test(self, point: tuple[float, float]) -> tuple[str, int] | None:
        if self._document_errors():
            return None
        x, y = point
        movable_fields = self.doc.get("movable_fields", [])
        for i in range(len(movable_fields) - 1, -1, -1):
            item = movable_fields[i]
            if math.hypot(x - float(item.get("x", 0)), y - float(item.get("y", 0))) <= 14:
                return "movable_fields", i
        current_zones = self.doc.get("current_zones", [])
        for i in range(len(current_zones) - 1, -1, -1):
            item = current_zones[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return "current_zones", i
        echo_surfaces = self.doc.get("echo_surfaces", [])
        for i in range(len(echo_surfaces) - 1, -1, -1):
            item = echo_surfaces[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return "echo_surfaces", i
        ecosystem_fields = self.doc.get("ecosystem_fields", [])
        for i in range(len(ecosystem_fields) - 1, -1, -1):
            item = ecosystem_fields[i]
            centre = item.get("center", (0, 0))
            if math.hypot(x - float(centre[0]), y - float(centre[1])) <= 14:
                return "ecosystem_fields", i
        movable_objects = self.doc.get("movable_objects", [])
        for i in range(len(movable_objects) - 1, -1, -1):
            item = movable_objects[i]
            if abs(x - float(item.get("x", 0))) <= max(16, float(item.get("w", 32)) / 2) and abs(y - float(item.get("y", 0))) <= max(16, float(item.get("h", 32)) / 2):
                return "movable_objects", i
        authored_devices = self.doc.get("authored_puzzle", {}).get("devices", [])
        for i in range(len(authored_devices) - 1, -1, -1):
            device = authored_devices[i]
            if abs(x - float(device.get("x", 0))) <= 14 and abs(y - float(device.get("y", 0))) <= 14:
                return "authored_puzzle_devices", i
        for key in ("puzzle_devices", "collectibles", "enemies", "hazards", "platforms"):
            items = self.doc.get(key, [])
            for i in range(len(items) - 1, -1, -1):
                obj = items[i]
                ox, oy = obj["x"], obj["y"]
                w, h = obj.get("w", 38), obj.get("h", 28)
                if ox <= x <= ox + w and oy <= y <= oy + h:
                    return key, i
        if abs(x - self._required_doc_value("start")["x"]) < 24 and abs(y - self._required_doc_value("start")["y"]) < 24:
            return "start", 0
        exit_box = self._required_doc_value("exit")
        if exit_box["x"] <= x <= exit_box["x"] + exit_box["w"] and exit_box["y"] <= y <= exit_box["y"] + exit_box["h"]:
            return "exit", 0
        if self.doc.get("boss") and max(0, self._required_doc_value("width")-100) <= x <= self._required_doc_value("width")-52 and 400 <= y <= 448:
            return "boss", 0
        for i in range(len(self.doc.get("decorations", [])) - 1, -1, -1):
            item = self.doc.get("decorations", [])[i]
            extent = 24 * item.get("scale", 1)
            if abs(x - item["x"]) < extent and abs(y - item["y"]) < extent:
                return "decorations", i
        return None

    def draw(self) -> None:
        errors = self._document_errors()
        if errors:
            self._draw_document_error_screen(errors)
            return
        self.screen.fill((15, 27, 43))
        sw, sh = self.screen.get_size()
        canvas = pygame.Rect(SIDEBAR, 42, sw - SIDEBAR - INSPECTOR, sh - STATUS - 42)
        pygame.draw.rect(self.screen, (19, 51, 70), canvas)
        pygame.draw.rect(self.screen, (35, 44, 58), (0, 0, sw, 42))
        menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
        for name, x in menu_positions.items():
            active = self.menu_open == name
            if active: pygame.draw.rect(self.screen, (54, 105, 130), (x-5, 7, 54, 28), border_radius=4)
            self.screen.blit(self.font.render(name, True, (235, 242, 247)), (x, 13))
        pygame.draw.rect(self.screen, (27, 37, 52), (0, 42, SIDEBAR, sh - STATUS - 42))
        pygame.draw.rect(self.screen, (27, 37, 52), (sw - INSPECTOR, 42, INSPECTOR, sh - STATUS - 42))
        search_rect = pygame.Rect(8, 48, SIDEBAR - 16, 25)
        pygame.draw.rect(self.screen, (10, 18, 29), search_rect, border_radius=4)
        pygame.draw.rect(
            self.screen, (255, 218, 92) if self.palette_search_focus else (76, 105, 126),
            search_rect, 2 if self.palette_search_focus else 1, border_radius=4,
        )
        search_label = self.palette_search or ("Type to filter…" if self.palette_search_focus else "Search palette…")
        search_surface = self.small.render(search_label[:24], True, (245, 248, 250))
        self.screen.blit(search_surface, (14, 54))
        if self.palette_search_focus:
            caret_x = min(search_rect.right - 5, 16 + search_surface.get_width())
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, 53), (caret_x, 68), 2)
        group_names = ("Select", "Terrain", "Hazards", "Enemies", "Items", "Decor", "Markers", "Boss")
        self.screen.blit(self.small.render(f"{self.palette_group + 1}/8 {group_names[self.palette_group]} · 1–8 groups", True, (160, 205, 220)), (10, 78))
        self.screen.set_clip(pygame.Rect(0, 100, SIDEBAR, sh - STATUS - 100))
        palette_entries = self.filtered_palette()
        for i, (label, tool) in enumerate(palette_entries):
            y = 104 + i * 27 - self.palette_scroll
            if y < 46 or y > sh - STATUS - 24:
                continue
            active = tool == self.tool
            rect = pygame.Rect(8, y, SIDEBAR - 16, 24)
            pygame.draw.rect(self.screen, (54, 105, 130) if active else (38, 55, 73), rect, border_radius=4)
            if tool == self.palette_focus_tool:
                pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=4)
            icon = self.palette_icon(tool)
            self.screen.blit(pygame.transform.smoothscale(icon, (round(22*self.ui_scale), round(22*self.ui_scale))), (10, y + 1))
            self.screen.blit(self.small.render(label, True, (245, 248, 250)), (38, y + 5))
        self.screen.set_clip(None)
        if self.hovered_tool and pygame.time.get_ticks()-self.hover_started >= 500:
            label = next((name for name, tool in PALETTE if tool == self.hovered_tool), self.hovered_tool)
            mouse_x, mouse_y = pygame.mouse.get_pos()
            tip = self.small.render(f"{label} · {self.hovered_tool}", True, (245, 248, 250))
            tip_rect = tip.get_rect(topleft=(min(sw-220, mouse_x+12), min(sh-40, mouse_y+12)))
            pygame.draw.rect(self.screen, (12, 22, 36), tip_rect.inflate(12, 8), border_radius=4)
            self.screen.blit(tip, tip_rect)
        self._draw_world(canvas)
        self._draw_inspector(sw, sh)
        self._draw_layer_panel(sw, sh)
        issues = validate_level(self.doc)
        errors = sum(i.severity == "error" for i in issues)
        warnings = sum(i.severity == "warning" for i in issues)
        status = f"{self.message}    Zoom {self.zoom:.1f}×    Grid {self.grid}    Errors {errors} / Warnings {warnings}"
        pygame.draw.rect(self.screen, (10, 17, 28), (0, sh - STATUS, sw, STATUS))
        self.screen.blit(self.small.render(status[:180], True, (215, 225, 233)), (10, sh - STATUS + 7))
        if self.dialog:
            self._draw_dialog(sw, sh)
        if self.help_open:
            self._draw_help(sw, sh)
        if self.context_open:
            actions = self._context_actions()
            x, y = self.context_pos
            context_height = len(actions) * 25 + 8
            rect = pygame.Rect(min(sw-170, x), min(sh-context_height-6, y), 160, context_height)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(actions):
                row_y = rect.y+4+index*25
                if index == self.context_index:
                    focus_rect = pygame.Rect(rect.x+4, row_y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, row_y+5))
        if self.menu_open:
            items = self._menu_definitions()[self.menu_open]
            menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
            rect = pygame.Rect(menu_positions[self.menu_open]-5, 42, 190, len(items)*25+8)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(items):
                y = rect.y+4+index*25
                if index == self.menu_index:
                    focus_rect = pygame.Rect(rect.x+4, y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, y+5))
        pygame.display.flip()

    def _draw_world(self, canvas: pygame.Rect) -> None:
        top = pygame.Color(self._required_doc_value("background")["top"])
        bottom = pygame.Color(self._required_doc_value("background")["bottom"])
        for y in range(canvas.height):
            t = y / max(1, canvas.height)
            colour = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3))
            pygame.draw.line(self.screen, colour, (canvas.left, canvas.top+y), (canvas.right, canvas.top+y))
        def screen_rect(x, y, w, h):
            return pygame.Rect(round(canvas.left + (x-self.camera_x)*self.zoom),
                               round(canvas.top + (y-self.camera_y)*self.zoom),
                               max(1, round(w*self.zoom)), max(1, round(h*self.zoom)))
        if self.show_grid and self.zoom >= .35:
            step = max(10, self.grid)
            first = int(self.camera_x // step) * step
            for x in range(first, int(self.camera_x + canvas.width/self.zoom) + step, step):
                sx = round(canvas.left + (x-self.camera_x)*self.zoom)
                pygame.draw.line(self.screen, (55, 94, 108), (sx, canvas.top), (sx, canvas.bottom), 1)
            first_y = int(self.camera_y // step) * step
            for y in range(first_y, int(self.camera_y + canvas.height/self.zoom) + step, step):
                sy = round(canvas.top + (y-self.camera_y)*self.zoom)
                if canvas.top <= sy <= canvas.bottom:
                    pygame.draw.line(self.screen, (55, 94, 108), (canvas.left, sy), (canvas.right, sy), 1)
        for i, p in enumerate(self._required_doc_value("platforms")):
            rect = screen_rect(p["x"], p["y"], p["w"], p["h"])
            colour = (185, 102, 91) if not p.get("one_way") else (237, 177, 108)
            angle = float(p.get("angle", 0.0))
            if abs(angle) > 0.001:
                cx, cy = rect.center
                half_w, half_h = rect.width/2, rect.height/2
                corners = [(-half_w,-half_h),(half_w,-half_h),(half_w,half_h),(-half_w,half_h)]
                points = [(round(cx+dx*math.cos(angle)-dy*math.sin(angle)),
                           round(cy+dx*math.sin(angle)+dy*math.cos(angle))) for dx,dy in corners]
                pygame.draw.polygon(self.screen, colour, points)
            else:
                pygame.draw.rect(self.screen, colour, rect, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(p["id"], True, (245, 240, 200)), (rect.x+4, rect.y-15))
            if self.selected == ("platforms", i) or ("platforms", i) in self.selected_items:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, h in enumerate(self.doc.get("hazards", [])):
            rect = screen_rect(h["x"], h["y"], h["w"], h["h"])
            pygame.draw.rect(self.screen, (240, 91, 93), rect)
            if self.selected == ("hazards", i) or ("hazards", i) in self.selected_items: pygame.draw.rect(self.screen, (255,255,255), rect, 2)
        for i, e in enumerate(self.doc.get("enemies", [])):
            rect = screen_rect(e["x"], e["y"], 32, 24)
            if e["type"] not in self.enemy_preview_cache:
                try: self.enemy_preview_cache[e["type"]] = self.enemy_sprite_loader.preview(e["type"], 36)
                except (OSError, pygame.error, RuntimeError): self.enemy_preview_cache[e["type"]] = None
            sprite = self.enemy_preview_cache[e["type"]]
            if sprite is not None:
                self.screen.blit(sprite, sprite.get_rect(center=rect.center))
            else:
                pygame.draw.ellipse(self.screen, (226, 124, 111), rect)
                self.screen.blit(self.small.render(e["type"][:3], True, (20, 25, 30)), rect.topleft)
            if ("enemies", i) in self.selected_items or self.selected == ("enemies", i): pygame.draw.ellipse(self.screen, (255,255,255), rect, 2)
            if self.show_overlays:
                host = next((platform for platform in self._required_doc_value("platforms") if platform["id"] == e.get("platform")), None)
                if host:
                    y_line = rect.centery
                    pygame.draw.line(self.screen, (255, 235, 155), (round(canvas.left+(host["x"]-self.camera_x)*self.zoom), y_line), (round(canvas.left+(host["x"]+host["w"]-self.camera_x)*self.zoom), y_line), 1)
        for i, item in enumerate(self.doc.get("movable_objects", [])):
            pos = screen_rect(float(item["x"]) - float(item.get("w", 32)) / 2,
                              float(item["y"]) - float(item.get("h", 32)) / 2,
                              float(item.get("w", 32)), float(item.get("h", 32)))
            pygame.draw.rect(self.screen, (183, 142, 235), pos, border_radius=5)
            pygame.draw.rect(self.screen, (238, 224, 255), pos, 2, border_radius=5)
            for stop in item.get("stops", []):
                if len(stop) == 2:
                    stop_pos = screen_rect(float(stop[0]) - 4, float(stop[1]) - 4, 8, 8)
                    pygame.draw.circle(self.screen, (226, 190, 255), stop_pos.center, max(3, stop_pos.width // 2), 1)
                    pygame.draw.line(self.screen, (161, 130, 205), pos.center, stop_pos.center, 1)
            if ("movable_objects", i) in self.selected_items or self.selected == ("movable_objects", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=6)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(item.get("id", "movable"))[:18], True, (230, 210, 255)), (pos.right + 3, pos.top))
        for i, field in enumerate(self.doc.get("movable_fields", [])):
            centre = screen_rect(float(field["x"]) - 4, float(field["y"]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (183, 132, 255), centre, radius, 1)
            pygame.draw.circle(self.screen, (225, 203, 255), centre, max(4, round(5 * self.zoom)), 2)
            if ("movable_fields", i) in self.selected_items or self.selected == ("movable_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, zone in enumerate(self.doc.get("current_zones", [])):
            rect = screen_rect(float(zone["x"]), float(zone["y"]), float(zone["w"]), float(zone["h"]))
            pygame.draw.rect(self.screen, (82, 170, 230), rect, 2, border_radius=4)
            if ("current_zones", i) in self.selected_items or self.selected == ("current_zones", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(zone.get("id", "current"))[:18], True, (170, 220, 255)), (rect.x + 3, rect.y + 3))
        profile = self.doc.get("surface_profile")
        if isinstance(profile, dict):
            waterline = screen_rect(0, float(profile.get("waterline_y", 0)), float(self._required_doc_value("width")), 2)
            pygame.draw.line(self.screen, (95, 220, 235), waterline.topleft, waterline.topright, 2)
            for hole in profile.get("holes", []):
                opening = screen_rect(float(hole.get("x", 0)), float(hole.get("y", 0)), float(hole.get("w", 0)), float(hole.get("h", 0)))
                pygame.draw.rect(self.screen, (255, 220, 130), opening, 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render(str(hole.get("id", "opening")), True, (255, 220, 130)), opening.topleft)
        for i, surface in enumerate(self.doc.get("echo_surfaces", [])):
            rect = screen_rect(float(surface["x"]), float(surface["y"]), float(surface["w"]), float(surface["h"]))
            pygame.draw.rect(self.screen, (180, 155, 225), rect, 2)
            if ("echo_surfaces", i) in self.selected_items or self.selected == ("echo_surfaces", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, field in enumerate(self.doc.get("ecosystem_fields", [])):
            centre = screen_rect(float(field["center"][0]) - 4, float(field["center"][1]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (95, 220, 195), centre, radius, 1)
            pygame.draw.circle(self.screen, (180, 255, 232), centre, max(4, round(5 * self.zoom)), 2)
            if ("ecosystem_fields", i) in self.selected_items or self.selected == ("ecosystem_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, device in enumerate(self.doc.get("puzzle_devices", [])):
            pos = screen_rect(device["x"] - 10, device["y"] - 10, 20, 20)
            pygame.draw.circle(self.screen, (104, 221, 235), pos.center, max(6, pos.width // 2), 3)
            pygame.draw.circle(self.screen, (235, 248, 255), pos.center, max(2, pos.width // 5))
            if ("puzzle_devices", i) in self.selected_items or self.selected == ("puzzle_devices", i):
                pygame.draw.circle(self.screen, (255, 255, 255), pos.center, max(9, pos.width // 2 + 3), 2)
            if self.show_overlays:
                self.screen.blit(self.small.render(device.get("label", device["id"])[:18], True, (205, 240, 250)), (pos.right + 3, pos.top))
        # Imported campaign devices use a distinct amber marker: these are
        # editable authored inventory records, not generic runtime switches.
        for i, device in enumerate(self.doc.get("authored_puzzle", {}).get("devices", [])):
            pos = screen_rect(float(device.get("x", 0)) - 9, float(device.get("y", 0)) - 9, 18, 18)
            pygame.draw.rect(self.screen, (238, 174, 76), pos, 2, border_radius=3)
            pygame.draw.circle(self.screen, (255, 224, 160), pos.center, max(2, pos.width // 5))
            if ("authored_puzzle_devices", i) in self.selected_items or self.selected == ("authored_puzzle_devices", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=4)
            if self.show_overlays:
                label = device.get("label", device.get("id", "device"))
                self.screen.blit(self.small.render(str(label)[:18], True, (255, 215, 150)), (pos.right + 3, pos.top))
        for i, c in enumerate(self.doc.get("collectibles", [])):
            pos = screen_rect(c["x"], c["y"], 24, 24)
            pygame.draw.circle(self.screen, (255, 218, 112), pos.center, max(5, pos.width//2))
            if ("collectibles", i) in self.selected_items or self.selected == ("collectibles", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(6, pos.width//2), 2)
        for i, d in enumerate(self.doc.get("decorations", [])):
            pos = screen_rect(d["x"], d["y"], 18, 24)
            pygame.draw.circle(self.screen, (82, 191, 157), pos.center, max(4, pos.width//2))
            if ("decorations", i) in self.selected_items or self.selected == ("decorations", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(5, pos.width//2), 2)
        start = screen_rect(self._required_doc_value("start")["x"], self._required_doc_value("start")["y"], 18, 26)
        pygame.draw.polygon(self.screen, (245, 245, 245), [start.topleft, (start.left+start.width, start.top+6), (start.left, start.bottom)])
        ex = self._required_doc_value("exit")
        pygame.draw.rect(self.screen, (114, 221, 193), screen_rect(ex["x"], ex["y"], ex["w"], ex["h"]), 2)
        boss = self.doc.get("boss")
        if boss:
            boss_id = boss.get("id", "")
            if boss_id not in self.boss_preview_cache:
                try: self.boss_preview_cache[boss_id] = self.boss_sprite_loader.preview(boss_id, 64)
                except (OSError, pygame.error, RuntimeError): self.boss_preview_cache[boss_id] = None
            sprite = self.boss_preview_cache[boss_id]
            boss_pos = screen_rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
            if sprite is not None: self.screen.blit(sprite, sprite.get_rect(center=boss_pos.center))
            else: pygame.draw.circle(self.screen, (173, 125, 218), boss_pos.center, 20, 3)
        if self.selected:
            selected_bounds = self.object_bounds(*self.selected)
            if selected_bounds and (self.selected[0] == "exit" or self.selected[0] in {"platforms", "hazards"}):
                left = canvas.left + (selected_bounds.left-self.camera_x)*self.zoom
                right = canvas.left + (selected_bounds.right-self.camera_x)*self.zoom
                top = canvas.top + (selected_bounds.top-self.camera_y)*self.zoom
                bottom = canvas.top + (selected_bounds.bottom-self.camera_y)*self.zoom
                handle_points = [(left,top),((left+right)/2,top),(right,top),(right,(top+bottom)/2),
                                 (right,bottom),((left+right)/2,bottom),(left,bottom),(left,(top+bottom)/2)]
                for hx, hy in handle_points:
                    pygame.draw.rect(self.screen, (250,250,250), pygame.Rect(hx-4,hy-4,8,8))
                if self.selected[0] == "platforms":
                    pygame.draw.circle(self.screen, (255, 215, 120), (round((left+right)/2), round(top-20)), 5)
        if self.placement_start and self.placement_end:
            left = canvas.left + (min(self.placement_start[0], self.placement_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.placement_start[1], self.placement_end[1])-self.camera_y)*self.zoom
            width = max(1, abs(self.placement_end[0]-self.placement_start[0])*self.zoom)
            height = max(1, abs(self.placement_end[1]-self.placement_start[1])*self.zoom)
            pygame.draw.rect(self.screen, (255, 255, 255), pygame.Rect(left, top, width, height), 2)
        if self.box_start and self.box_end:
            left = canvas.left + (min(self.box_start[0], self.box_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.box_start[1], self.box_end[1])-self.camera_y)*self.zoom
            width = abs(self.box_end[0]-self.box_start[0])*self.zoom
            height = abs(self.box_end[1]-self.box_start[1])*self.zoom
            pygame.draw.rect(self.screen, (150, 225, 255), pygame.Rect(left, top, width, height), 1)
        if self.show_overlays:
            self.screen.blit(self.small.render("Jump reach · camera viewport · patrol ranges · platform IDs", True, (240, 240, 210)), (canvas.left+8, canvas.top+8))
            cursor_x = canvas.left + (self.cursor_world[0]-self.camera_x)*self.zoom
            cursor_y = canvas.top + (self.cursor_world[1]-self.camera_y)*self.zoom
            pygame.draw.circle(self.screen, (180, 225, 245), (round(cursor_x), round(cursor_y)), max(1, round(200*self.zoom)), 1)
            pygame.draw.rect(self.screen, (180, 225, 245), (round(cursor_x-480*self.zoom), round(cursor_y-270*self.zoom), round(960*self.zoom), round(540*self.zoom)), 1)
            if self.doc.get("boss"):
                arena = next((p for p in reversed(self._required_doc_value("platforms")) if not p.get("one_way")), None)
                if arena:
                    arena_rect = screen_rect(arena["x"], arena["y"], arena["w"], 210)
                    pygame.draw.rect(self.screen, (255, 190, 130), arena_rect, 2)
        if self.show_minimap:
            mini = pygame.Rect(canvas.right-150, canvas.bottom-55, 140, 45)
            pygame.draw.rect(self.screen, (8, 20, 32), mini)
            scale = mini.width / max(1, self._required_doc_value("width"))
            y_scale = mini.height / max(1, self._required_doc_value("height"))
            for platform in self._required_doc_value("platforms"):
                pygame.draw.rect(self.screen, (210, 150, 120), (mini.x+platform["x"]*scale, mini.y+platform["y"]*y_scale, max(1,platform["w"]*scale), max(1,platform["h"]*y_scale)))
            view = pygame.Rect(mini.x+self.camera_x*scale, mini.y+self.camera_y*y_scale, max(2,canvas.width/self.zoom*scale), max(2,canvas.height/self.zoom*y_scale))
            pygame.draw.rect(self.screen, (240, 240, 240), view, 1)

    def _property_item(self):
        if not self.selected: return None
        key, index = self.selected
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            return devices[index] if index < len(devices) else None
        if key == "surface_profile":
            return self.doc.get("surface_profile")
        if isinstance(self.doc.get(key), list):
            return self.doc.get(key, [])[index] if index < len(self.doc.get(key, [])) else None
        return self.doc.get(key)

    def _reference_options(self, key: str, field: str) -> tuple[str, ...]:
        platforms = tuple(str(item.get("id")) for item in self.doc.get("platforms", [])
                          if isinstance(item, dict) and item.get("id"))
        devices = tuple(str(item.get("id")) for item in self.doc.get("puzzle_devices", [])
                        if isinstance(item, dict) and item.get("id"))
        objects = tuple(str(item.get("id")) for item in self.doc.get("movable_objects", [])
                        if isinstance(item, dict) and item.get("id"))
        if key == "enemies" and field == "platform":
            return platforms
        if key == "movable_fields" and field == "controller_id":
            return devices
        if key == "ecosystem_fields" and field == "source_id":
            return ("none", *devices)
        if key == "movable_fields" and field == "object_ids":
            return objects
        if key in {"movable_fields", "current_zones"} and field == "requires":
            return devices
        if key == "puzzle_devices" and field == "requires":
            return (*(item for item in devices if not self.selected or item != self._property_item().get("id")), *(f"object:{item}" for item in objects))
        return ()

    def _toggle_reference_option(self, field: str, option: str) -> None:
        if not self.selected:
            return
        key, _ = self.selected
        item = self._property_item()
        if not isinstance(item, dict):
            return
        current = item.get(field, [])
        if not isinstance(current, list):
            current = []
        if field == "object_ids":
            updated = [value for value in current if isinstance(value, str)]
            if option in updated:
                updated.remove(option)
            else:
                updated.append(option)
        else:
            updated = [dict(value) for value in current if isinstance(value, dict)]
            existing = next((entry for entry in updated if entry.get("id") == option), None)
            if existing is not None:
                updated.remove(existing)
            else:
                state: object = 1 if option.startswith("object:") else True
                updated.append({"id": option, "state": state})
        self.snapshot()
        item[field] = updated
        self.message = f"Updated {field} references"

    def _inspector_specs(self) -> list[tuple[str, str, object, str, tuple[str, ...]]]:
        enum_values = {
            "objective": ("reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"),
            "objective.target": ("badge", "powerup", "either"),
            "boss": ("none", *sorted(BOSS_IDS)),
            "id": tuple(sorted(BOSS_IDS)),
            "type": tuple(sorted(ENEMY_TYPES)),
            "power_up": ("sea-berry", "golden-krill", "bubble-shell", "double-shot"),
            "theme.style": ("coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"),
        }
        specs: list[tuple[str, str, object, str, tuple[str, ...]]] = []
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if not isinstance(item, dict): return specs
            for field, value in item.items():
                if field == "id" and key != "boss": continue
                kind, options = "text", ()
                reference_options = self._reference_options(key, field)
                if reference_options and field in {"object_ids", "requires"}:
                    kind, options = "refs", reference_options
                if isinstance(value, bool): kind = "bool"
                elif isinstance(value, (int, float)): kind = "number"
                elif key == "echo_surfaces" and field == "material":
                    kind, options = "enum", ("stone", "hollow", "absorbing")
                elif key == "ecosystem_fields" and field == "type":
                    kind, options = "enum", ("attract", "repel", "flee_light", "lure")
                elif key == "ecosystem_fields" and field == "falloff":
                    kind, options = "enum", ("linear", "smoothstep", "constant")
                elif field == "type": kind, options = "enum", enum_values["type"]
                elif field == "kind":
                    options = (("spikes", "vent") if key == "hazards" else
                               ("powerup", "life", "checkpoint", "badge") if key == "collectibles" else
                               tuple(_decoration_kinds()))
                    kind = "enum"
                elif field == "power_up": kind, options = "enum", enum_values["power_up"]
                elif field == "platform": kind, options = "enum", tuple(p["id"] for p in self._required_doc_value("platforms"))
                elif key == "movable_fields" and field == "controller_id":
                    kind, options = "enum", tuple(device["id"] for device in self.doc.get("puzzle_devices", []))
                elif key == "ecosystem_fields" and field == "source_id":
                    kind, options = "enum", ("none", *(device["id"] for device in self.doc.get("puzzle_devices", [])))
                elif field == "id" and key == "boss": kind, options = "enum", enum_values["id"]
                elif field in {"terrain", "trim", "accent", "detail"}: kind = "color"
                if key == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "movable_fields" and field in {"object_ids", "requires"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "ecosystem_fields" and field in {"center", "targets", "when"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "surface_profile" and field == "holes":
                    value = json.dumps(value, separators=(",", ":"))
                if key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                specs.append((field, field.replace("_", " ").title(), value, kind, options))
            return specs
        objective = self.doc.get("objective", {"type": "reach_exit"})
        specs.extend([
            ("name", "Name", self.doc.get("name", ""), "text", ()),
            ("author", "Author", self.doc.get("author", ""), "text", ()),
            ("description", "Description", self.doc.get("description", ""), "text", ()),
            ("width", "Width", self.doc.get("width", 4800), "number", ()),
            ("height", "Height", self.doc.get("height", 840), "number", ()),
            ("realm", "Realm", self.doc.get("realm", ""), "text", ()),
            ("objective", "Objective", objective.get("type", "reach_exit"), "enum", enum_values["objective"]),
        ])
        if self.doc.get("light_network") is not None:
            specs.append((
                "light_network", "Light Network (JSON)",
                json.dumps(self.doc.get("light_network", {}), separators=(",", ":")), "text", (),
            ))
        if objective.get("type") == "collect_n":
            specs.extend([
                ("objective.count", "Objective count", objective.get("count", 1), "number", ()),
                ("objective.target", "Objective target", objective.get("target", "either"), "enum", enum_values["objective.target"]),
            ])
        specs.append(("boss", "Boss", (self.doc.get("boss") or {}).get("id", "none"), "enum", enum_values["boss"]))
        for group, fields in (("background", ("top", "bottom")), ("theme", ("terrain", "trim", "accent", "detail"))):
            for field in fields:
                name = f"{group}.{field}"
                specs.append((name, name.replace(".", " ").title(), self.doc.get(group, {}).get(field, ""), "color", ()))
        specs.append(("theme.style", "Theme style", self._required_doc_value("theme").get("style", "coral"), "enum", enum_values["theme.style"]))
        authored = self.doc.get("authored_puzzle")
        if isinstance(authored, dict):
            for section in ("settings", "module_constants"):
                values = authored.get(section, {})
                if not isinstance(values, dict):
                    continue
                for setting_name, setting_value in sorted(values.items()):
                    field = f"authored_puzzle.{section}.{setting_name}"
                    label = f"{section[:-1].title()}: {setting_name}"
                    if isinstance(setting_value, bool):
                        kind = "bool"
                        display_value = setting_value
                    elif isinstance(setting_value, (int, float)):
                        kind = "number"
                        display_value = setting_value
                    elif isinstance(setting_value, (dict, list)):
                        kind = "text"
                        display_value = json.dumps(setting_value, separators=(",", ":"), sort_keys=True)
                    else:
                        kind = "text"
                        display_value = setting_value
                    specs.append((field, label, display_value, kind, ()))
        return specs

    def _set_inspector_value(self, field: str, value: object) -> None:
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if isinstance(item, dict):
                if key == "ecosystem_fields" and field == "source_id" and value == "none":
                    item[field] = None
                elif key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    try:
                        parsed = value if isinstance(value, list) else json.loads(str(value))
                    except (TypeError, json.JSONDecodeError):
                        self.message = "Dependencies must be a valid JSON array"
                        return
                    if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                        self.message = "Dependencies must be a JSON array of objects"
                        return
                    item[field] = parsed
                else:
                    item[field] = value
            return
        if field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.setdefault("authored_puzzle", {})
            authored.setdefault(section, {})[name] = value
        elif field.startswith("background.") or field.startswith("theme."):
            group, name = field.split(".", 1)
            self._required_doc_value(group)[name] = value
        elif field == "objective":
            previous = self.doc.get("objective", {})
            self.doc["objective"] = {"type": value}
            if value == "collect_n":
                self.doc.get("objective", {}).update({"count": previous.get("count", 1), "target": previous.get("target", "either")})
        elif field == "objective.count":
            self.doc.setdefault("objective", {})["count"] = int(value)
        elif field == "objective.target":
            self.doc.setdefault("objective", {})["target"] = value
        elif field == "boss":
            self.doc["boss"] = None if value == "none" else {"id": value}
        else:
            self.doc[field] = value

    def _inspector_step(self, field: str) -> float:
        if field in {"width", "height", "x", "y", "w", "h"}: return 10.0
        if field == "angle": return math.radians(5)
        if field == "scale": return 0.1
        return 1.0

    def _apply_inspector_value(self, field: str, value: object) -> None:
        previous_message = self.message
        if not self.selected and field == "light_network":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Light network must be valid JSON"
                return
            if not isinstance(parsed, dict):
                self.message = "Light network must be a JSON object"
                return
            value = parsed
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            self.message = "Authored puzzle devices are preserved read-only; use Convert to editable device."
            return
        if self.selected and self.selected[0] == "surface_profile" and field == "holes":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Surface openings must be valid JSON"
                return
            if not isinstance(parsed, list) or any(not isinstance(hole, dict) for hole in parsed):
                self.message = "Surface openings must be an array of opening objects"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{field} must be valid JSON"
                return
            if field == "bounds" and (not isinstance(parsed, list) or len(parsed) != 4):
                self.message = "Bounds must be [min_x,max_x,min_y,max_y]"
                return
            if field == "stops" and (not isinstance(parsed, list) or any(not isinstance(stop, list) or len(stop) != 2 for stop in parsed)):
                self.message = "Stops must be an array of [x,y] pairs"
                return
            if field == "field_response_tags" and (not isinstance(parsed, list) or any(not isinstance(tag, str) or not tag.strip() for tag in parsed)):
                self.message = "Field response tags must be an array of non-empty strings"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_fields" and field in {"object_ids", "requires"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{'Object IDs' if field == 'object_ids' else 'Field activation dependencies'} must be a valid JSON array"
                return
            if field == "object_ids":
                if not isinstance(parsed, list) or any(not isinstance(item, str) or not item.strip() for item in parsed):
                    self.message = "Object IDs must be an array of non-empty strings"
                    return
            elif not isinstance(parsed, list) or any(
                not isinstance(item, dict)
                or not isinstance(item.get("id"), str) or not item["id"].strip()
                or type(item.get("state", True)) not in (bool, int)
                for item in parsed
            ):
                self.message = 'Field activation dependencies must be an array of {"id","state"} objects'
                return
            value = parsed
        if self.selected and self.selected[0] in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Dependencies must be a valid JSON array"
                return
            if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                self.message = "Dependencies must be a JSON array of objects"
                return
            value = parsed
        self.snapshot()
        self._set_inspector_value(field, value)
        if self.message == previous_message:
            self.message = f"Updated {field}"

    def _adjust_inspector_number(self, field: str, delta: float) -> None:
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row is None: return
        value = float(row["value"]) + delta
        if field in {"width", "height", "w", "h", "objective.count"}: value = max(10 if field != "objective.count" else 1, value)
        if field == "scale": value = max(0.1, min(5.0, value))
        if field == "angle": value = max(-math.pi, min(math.pi, value))
        if field == "width": value = min(20000, value)
        if field == "height": value = min(2000, value)
        if field in {"x", "y"}: value = max(0, value)
        cast_value = int(round(value)) if isinstance(row["value"], int) else value
        self._apply_inspector_value(field, cast_value)

    def _open_inspector_popup(self, field: str, options: tuple[str, ...], kind: str) -> None:
        value = next((row["value"] for row in self.inspector_rows if row["field"] == field), None)
        self.inspector_popup = {"field": field, "options": options, "kind": kind,
                                "index": options.index(str(value)) if str(value) in options else 0, "scroll": 0}
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row:
            control = row["control"]
            self.inspector_popup_rect = pygame.Rect(control.x, control.bottom+2, max(120, control.width), min(180, max(1, len(options))*23+8))
        else:
            self.inspector_popup_rect = None

    def _choose_inspector_popup(self, index: int) -> None:
        if not self.inspector_popup: return
        options = self.inspector_popup["options"]
        if 0 <= index < len(options):
            if self.inspector_popup["kind"] == "refs":
                self._toggle_reference_option(self.inspector_popup["field"], options[index])
            else:
                self._apply_inspector_value(self.inspector_popup["field"], options[index])
        self.inspector_popup = None
        self.inspector_popup_rect = None

    def _handle_inspector_click(self, pos: tuple[int, int]) -> bool:
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            if rect.collidepoint(pos):
                if self.inspector_popup["kind"] == "color":
                    col = max(1, rect.width//26)
                    index = ((pos[1]-rect.y-4)//24)*col + (pos[0]-rect.x-4)//24
                else:
                    index = self.inspector_popup.get("scroll", 0) + (pos[1]-rect.y-4)//23
                self._choose_inspector_popup(index)
                return True
            self.inspector_popup = None
            self.inspector_popup_rect = None
        for index, row in enumerate(self.inspector_rows):
            if row["rect"].collidepoint(pos):
                self.inspector_focus_index = index
                field, kind = row["field"], row["kind"]
                if kind == "bool":
                    self._apply_inspector_value(field, not bool(row["value"]))
                elif kind == "enum":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "refs":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "color":
                    self._open_inspector_popup(field, ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8"), "color")
                elif kind == "number":
                    if row["minus"].collidepoint(pos): self._adjust_inspector_number(field, -self._inspector_step(field))
                    elif row["plus"].collidepoint(pos): self._adjust_inspector_number(field, self._inspector_step(field))
                    else:
                        self.inspector_drag = (field, pos[0], float(row["value"]))
                        self.inspector_drag_snapshotted = False
                else:
                    self.dialog = "property" if self.selected else "level"
                    self.dialog_text = f"{field}={row['value']}"
                return True
        return False

    def _activate_inspector_focus(self) -> None:
        row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
        if row is None: return
        if row["kind"] == "bool": self._apply_inspector_value(row["field"], not bool(row["value"]))
        elif row["kind"] in {"enum", "color", "refs"}:
            options = row["options"] if row["kind"] in {"enum", "refs"} else ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8")
            self._open_inspector_popup(row["field"], options, row["kind"])
        elif row["kind"] == "number":
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"
        else:
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"

    def _move_inspector_focus(self, delta: int) -> None:
        specs = self._inspector_specs()
        if not specs: self.inspector_focus_index = None; return
        if self.inspector_focus_index is None:
            self.inspector_focus_index = 0
        else:
            self.inspector_focus_index = (self.inspector_focus_index+delta) % len(specs)
        visible_height = max(0, self.screen.get_height()-330-158)
        top = self.inspector_focus_index*24
        if top < self.inspector_scroll: self.inspector_scroll = top
        elif top+24 > self.inspector_scroll+visible_height: self.inspector_scroll = max(0,top+24-visible_height)

    def reorder_draw_order(self, key: str, source_index: int, destination_index: int) -> None:
        if not isinstance(self.doc.get(key), list): return
        items = self.doc.get(key, [])
        if not (0 <= source_index < len(items) and 0 <= destination_index < len(items)) or source_index == destination_index: return
        self.snapshot()
        item = items.pop(source_index)
        if source_index < destination_index: destination_index -= 1
        destination_index = max(0,min(destination_index,len(items)))
        items.insert(destination_index, item)
        self.selected = (key, destination_index)
        self.selected_items = {self.selected}
        self.message = f"Reordered {key[:-1]} draw order"

    def _layer_items(self) -> list[tuple[str, int, dict]]:
        return [(key, index, obj) for key in ("platforms", "hazards", "decorations", "enemies", "collectibles")
                for index, obj in enumerate(self.doc.get(key, []))]

    def _move_layer_focus(self, delta: int) -> bool:
        items = self._layer_items()
        if not items:
            self.layer_focus_index = None
            self.layer_scroll = 0
            return False
        current = self.layer_focus_index
        self.layer_focus_index = 0 if current is None else (current + delta) % len(items)
        visible = max(1, (min(300, self.screen.get_height()-STATUS-120)-40)//24)
        if self.layer_focus_index < self.layer_scroll:
            self.layer_scroll = self.layer_focus_index
        elif self.layer_focus_index >= self.layer_scroll + visible:
            self.layer_scroll = self.layer_focus_index - visible + 1
        return True

    def _activate_layer_focus(self) -> bool:
        items = self._layer_items()
        if self.layer_focus_index is None or not 0 <= self.layer_focus_index < len(items):
            return False
        key, index, _ = items[self.layer_focus_index]
        self.selected = (key, index)
        self.selected_items = {self.selected}
        self.message = f"Selected {key[:-1]} from draw order"
        return True

    def _draw_layer_panel(self, sw: int, sh: int) -> None:
        self.layer_rows = []
        if not self.layer_panel_open: return
        rect = pygame.Rect(sw-INSPECTOR-210, 100, 200, min(300, sh-STATUS-120))
        pygame.draw.rect(self.screen, (18,30,47), rect, border_radius=6)
        pygame.draw.rect(self.screen, (128,191,205), rect, 1, border_radius=6)
        self.screen.blit(self.small.render("Draw order · ↑/↓ focus · Enter select · Esc close",True,(245,248,250)),(rect.x+8,rect.y+8))
        items = self._layer_items()
        visible = max(1,(rect.height-40)//24)
        self.layer_scroll = max(0,min(self.layer_scroll,max(0,len(items)-visible)))
        for row_index,(key,index,obj) in enumerate(items[self.layer_scroll:self.layer_scroll+visible]):
            y = rect.y+32+row_index*24
            row = pygame.Rect(rect.x+6,y,rect.width-12,22)
            absolute_index = self.layer_scroll + row_index
            if self.selected == (key,index): pygame.draw.rect(self.screen,(54,105,130),row,border_radius=3)
            elif self.layer_drag == (key,index): pygame.draw.rect(self.screen,(79,115,93),row,border_radius=3)
            if self.layer_focus_index == absolute_index:
                pygame.draw.rect(self.screen,(255,220,135),row,2,border_radius=3)
            label = str(obj.get("id",obj.get("kind",obj.get("type",key[:-1]))))
            self.screen.blit(self.small.render(f"{key[:-1]} · {label}"[:25],True,(225,233,238)),(row.x+5,row.y+4))
            self.layer_rows.append((row,key,index))
            if self.layer_drop_index == row_index and self.layer_drag:
                pygame.draw.line(self.screen,(255,220,135),(row.x,row.y),(row.right,row.y),2)
        if not items: self.screen.blit(self.small.render("No drawable objects",True,(190,205,215)),(rect.x+8,rect.y+40))

    def _draw_inspector(self, sw: int, sh: int) -> None:
        x = sw - INSPECTOR + 14
        self.boss_fix_rect = None
        self.inspector_rows = []
        self.screen.blit(self.font.render("Properties", True, (240, 244, 247)), (x, 56))
        self.screen.blit(self.small.render(self.doc.get("name", "Untitled"), True, (191, 213, 226)), (x, 84))
        self.screen.blit(self.small.render(f"World: {self._required_doc_value("width")} × {self._required_doc_value("height")}", True, (191, 213, 226)), (x, 104))
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            badge = self.small.render("PRESERVED · READ ONLY  |  Ctrl+E: convert simple device", True, (255, 205, 125))
            self.screen.blit(badge, (x, 132))
        if len(self.selected_items) > 1:
            self.screen.blit(self.small.render(f"{len(self.selected_items)} objects selected", True, (255, 220, 135)), (x, 132))
            actions = (("Align L", "left"), ("Align R", "right"), ("Align T", "top"),
                       ("Align B", "bottom"), ("Center X", "center-x"), ("Center Y", "center-y"),
                       ("Dist X", "dist-x"), ("Dist Y", "dist-y"))
            for index, (label, action) in enumerate(actions):
                row, col = divmod(index, 2)
                rect = pygame.Rect(x + col*108, 158 + row*30, 100, 24)
                pygame.draw.rect(self.screen, (49, 83, 105), rect, border_radius=4)
                self.screen.blit(self.small.render(label, True, (245, 248, 250)), (rect.x+8, rect.y+5))
        else:
            if self.selected:
                key, index = self.selected
                self.screen.blit(self.small.render(f"Selected: {key} {index+1}", True, (255, 220, 135)), (x, 132))
            else:
                self.screen.blit(self.small.render("Level properties · Ctrl+L", True, (255, 220, 135)), (x, 132))
            specs = self._inspector_specs()
            row_height = 24
            clip_rect = pygame.Rect(x, 158, INSPECTOR-28, max(0, sh-330-158))
            old_clip = self.screen.get_clip()
            self.screen.set_clip(clip_rect)
            for n, (field, label, value, kind, options) in enumerate(specs):
                y = 158+n*row_height-self.inspector_scroll
                if y < 158-row_height or y > sh-330: continue
                rect = pygame.Rect(x, y, INSPECTOR-28, 22)
                control = pygame.Rect(x+94, y+2, INSPECTOR-28-98, 18)
                selected = self.inspector_focus_index == n
                pygame.draw.rect(self.screen, (44, 66, 84) if selected else (38, 55, 73), rect, border_radius=3)
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label[:13], True, (210, 221, 229)), (x+5, y+4))
                minus = pygame.Rect(control.x, control.y, 18, 18)
                plus = pygame.Rect(control.right-18, control.y, 18, 18)
                if kind == "number":
                    pygame.draw.rect(self.screen, (62, 91, 112), minus, border_radius=3)
                    pygame.draw.rect(self.screen, (62, 91, 112), plus, border_radius=3)
                    self.screen.blit(self.small.render("−", True, (245,245,245)), (minus.x+5, minus.y+2))
                    self.screen.blit(self.small.render("+", True, (245,245,245)), (plus.x+5, plus.y+2))
                    text = f"{value:.2f}" if isinstance(value, float) else str(value)
                    self.screen.blit(self.small.render(text[:8], True, (250, 230, 170)), (minus.right+5, control.y+2))
                elif kind == "bool":
                    box = pygame.Rect(control.x+3, control.y+2, 14, 14)
                    pygame.draw.rect(self.screen, (225, 230, 232), box, 1, border_radius=2)
                    if value: pygame.draw.line(self.screen, (130, 225, 175), box.topleft, box.bottomright, 2)
                    self.screen.blit(self.small.render("On" if value else "Off", True, (235,240,245)), (box.right+7, control.y+2))
                elif kind == "enum":
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:12], True, (245, 235, 190)), (control.x+5, control.y+2))
                    self.screen.blit(self.small.render("▾", True, (220,230,240)), (control.right-14, control.y+1))
                elif kind == "color":
                    colour_rect = pygame.Rect(control.x+3, control.y+2, 24, 14)
                    try: pygame.draw.rect(self.screen, pygame.Color(str(value)), colour_rect)
                    except ValueError: pygame.draw.rect(self.screen, (120,120,120), colour_rect)
                    pygame.draw.rect(self.screen, (220,230,235), colour_rect, 1)
                    self.screen.blit(self.small.render(str(value)[:9], True, (235,240,245)), (colour_rect.right+5, control.y+2))
                else:
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:13], True, (245, 235, 190)), (control.x+5, control.y+2))
                self.inspector_rows.append({"rect": rect, "control": control, "minus": minus,
                                            "plus": plus, "field": field, "label": label,
                                            "kind": kind, "options": options, "value": value,
                                            "index": n})
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 1, border_radius=3)
            self.screen.set_clip(old_clip)
        if self.validation_visible:
            issues = validate_level(self.doc)
            y = max(450, sh - 270)
            self.screen.blit(self.font.render("Validation", True, (240, 244, 247)), (x, y))
            self.validation_fix_rect = None
            self.validation_fix_action = None
            start_problem = any(issue.severity == "error" and issue.object_id == "start"
                                and "supports the start position" in issue.message for issue in issues)
            selected_enemies = self.doc.get("enemies", [])
            enemy_problem = (
                self.selected is not None and self.selected[0] == "enemies"
                and 0 <= self.selected[1] < len(selected_enemies)
                and any(issue.severity == "error" and issue.object_id == selected_enemies[self.selected[1]].get("id")
                        and "references missing platform" in issue.message for issue in issues)
            )
            if start_problem or enemy_problem:
                self.validation_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                self.validation_fix_action = "start" if start_problem else "enemy"
                pygame.draw.rect(self.screen, (62, 112, 101), self.validation_fix_rect, border_radius=4)
                caption = "Fix start" if start_problem else "Attach enemy"
                self.screen.blit(self.small.render(caption, True, (250, 250, 245)),
                                 (self.validation_fix_rect.x+6, self.validation_fix_rect.y+5))
            if self.doc.get("boss") and any(
                issue.severity == "error" and (
                    "boss arena rule" in issue.message or "last non-one-way arena platform" in issue.message
                ) for issue in issues
            ):
                self.boss_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                pygame.draw.rect(self.screen, (62, 112, 101), self.boss_fix_rect, border_radius=4)
                self.screen.blit(self.small.render("Fix boss arena", True, (250, 250, 245)),
                                 (self.boss_fix_rect.x+6, self.boss_fix_rect.y+5))
            for i, issue in enumerate(issues[:8]):
                colour = (255, 150, 150) if issue.severity == "error" else (255, 220, 135)
                self.screen.blit(self.small.render(f"{'!' if issue.severity == 'error' else '△'} {str(issue)[:29]}", True, colour), (x, y+25+i*18))
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            pygame.draw.rect(self.screen, (17, 29, 43), rect, border_radius=4)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=4)
            if self.inspector_popup["kind"] == "color":
                for i, colour in enumerate(self.inspector_popup["options"]):
                    col, row = i%4, i//4
                    swatch = pygame.Rect(rect.x+6+col*28, rect.y+6+row*24, 22, 18)
                    pygame.draw.rect(self.screen, pygame.Color(colour), swatch)
                    if i == self.inspector_popup["index"]: pygame.draw.rect(self.screen, (255,255,255), swatch, 2)
            else:
                options = self.inspector_popup["options"]
                visible = max(1, (rect.height-8)//23)
                scroll = self.inspector_popup.get("scroll", 0)
                selected_refs: set[str] = set()
                if self.inspector_popup["kind"] == "refs" and self.selected:
                    current_item = self._property_item()
                    current_values = current_item.get(self.inspector_popup["field"], []) if isinstance(current_item, dict) else []
                    if self.inspector_popup["field"] == "object_ids":
                        selected_refs = {str(value) for value in current_values if isinstance(value, str)}
                    else:
                        selected_refs = {str(value.get("id")) for value in current_values
                                         if isinstance(value, dict) and value.get("id")}
                for i, option in enumerate(options[scroll:scroll+visible]):
                    row_y = rect.y+4+i*23
                    if scroll+i == self.inspector_popup["index"]:
                        pygame.draw.rect(self.screen, (54,105,130), (rect.x+3,row_y,rect.width-6,22), border_radius=3)
                    prefix = "✓ " if option in selected_refs else "  "
                    self.screen.blit(self.small.render((prefix + str(option))[:20], True, (242,247,250)), (rect.x+8,row_y+4))

    def reorder_selection(self, direction: str) -> bool:
        """Reorder selected objects within their own draw-order collections."""
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        grouped: dict[str, set[int]] = {}
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                grouped.setdefault(key, set()).add(index)
        if not grouped or direction not in {"front", "back", "forward", "backward"}:
            return False

        changes: dict[str, tuple[list[dict], set[int]]] = {}
        changed = False
        for key, indices in grouped.items():
            items = self.doc.get(key, [])
            reordered_items = list(items)
            selected_indices = set(indices)
            if direction in {"front", "back"}:
                moving = [items[index] for index in sorted(indices)]
                remaining = [item for index, item in enumerate(items) if index not in indices]
                if direction == "front":
                    reordered_items = remaining + moving
                    new_indices = set(range(len(remaining), len(items)))
                else:
                    reordered_items = moving + remaining
                    new_indices = set(range(len(moving)))
            elif direction == "forward":
                for index in range(len(reordered_items)-2, -1, -1):
                    if index in selected_indices and index+1 not in selected_indices:
                        reordered_items[index], reordered_items[index+1] = reordered_items[index+1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index+1)
                new_indices = selected_indices
            else:
                for index in range(1, len(reordered_items)):
                    if index in selected_indices and index-1 not in selected_indices:
                        reordered_items[index], reordered_items[index-1] = reordered_items[index-1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index-1)
                new_indices = selected_indices

            changed = changed or any(before is not after for before, after in zip(items, reordered_items))
            changes[key] = (reordered_items, new_indices)

        if not changed:
            return False
        self.snapshot()
        reordered: set[tuple[str, int]] = set()
        for key, (items, indices) in changes.items():
            self.doc.setdefault(key, [])[:] = items
            reordered.update((key, index) for index in indices)
        self.selected_items = reordered
        self.selected = min(reordered) if reordered else None
        self.message = {
            "front": "Moved selection to front",
            "back": "Moved selection to back",
            "forward": "Moved selection forward",
            "backward": "Moved selection backward",
        }[direction]
        return True

    def _context_actions(self) -> tuple[tuple[str, str], ...]:
        return (
            ("Duplicate", "duplicate"), ("Delete", "delete"),
            ("Bring to front", "front"), ("Send to back", "back"),
            ("Move forward", "forward"), ("Move backward", "backward"),
            ("Properties…", "properties"),
        )

    def _activate_context_item(self, index: int) -> None:
        actions = tuple(action for _, action in self._context_actions())
        if index < 0 or index >= len(actions): return
        action = actions[index]
        self.context_open = False
        if action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "properties": self.open_property_dialog()
        elif action in {"front", "back", "forward", "backward"}:
            self.reorder_selection(action)

    def _load_ui_scale(self) -> float:
        try:
            value = float(json.loads(self.settings_path.read_text(encoding="utf-8")).get("ui_scale", 1.0))
            return max(0.75, min(1.25, value))
        except (OSError, ValueError, TypeError, AttributeError):
            return 1.0

    def set_ui_scale(self, value: float) -> None:
        self.ui_scale = max(0.75, min(1.25, round(value, 2)))
        self.font = pygame.font.Font(None, round(22*self.ui_scale))
        self.small = pygame.font.Font(None, round(17*self.ui_scale))
        self.icon_cache.clear()
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.settings_path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"ui_scale": self.ui_scale}), encoding="utf-8")
            temporary.replace(self.settings_path)
        except OSError as error:
            self.message = f"Could not save UI scale: {error}"

    def _menu_definitions(self) -> dict[str, tuple[tuple[str, str], ...]]:
        return {
            "File": (("New", "new"), ("Open…", "open"), ("Save", "save"), ("Save As…", "save-as"), ("Import authored level…", "import"), ("Quit", "quit")),
            "Edit": (("Undo", "undo"), ("Redo", "redo"), ("Copy", "copy"), ("Cut", "cut"), ("Paste", "paste"), ("Duplicate", "duplicate"), ("Delete", "delete"), ("Select all", "select-all")),
            "View": (("Toggle grid", "grid"), ("Toggle snap", "snap"), ("Toggle overlays", "overlays"), ("Toggle mini-map", "minimap"), ("Validation panel", "validation")),
            "Level": (("Level properties…", "properties"), ("Jump to start", "home"), ("Jump to exit", "end")),
            "Play": (("Play-test", "play"), ("Play-test from cursor", "play-cursor")),
            "Help": (("Keyboard shortcuts", "help"),),
        }

    def _activate_menu_item(self, action: str) -> None:
        self.menu_open = None
        if action == "new": self._request_action("new")
        elif action == "open": self.open_dialog()
        elif action == "save": self.save()
        elif action == "save-as": self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
        elif action == "import": self.import_index = 0; self.dialog, self.dialog_text = "import", ""
        elif action == "quit": self._request_action("quit")
        elif action == "undo" and self.undo: self.redo.append(copy.deepcopy(self.doc)); self.doc = self.undo.pop(); self.dirty = True
        elif action == "redo" and self.redo: self.undo.append(copy.deepcopy(self.doc)); self.doc = self.redo.pop(); self.dirty = True
        elif action == "copy": self.copy_selection()
        elif action == "cut": self.copy_selection(); self.delete_selection()
        elif action == "paste": self.paste_selection()
        elif action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "select-all": self.select_all()
        elif action == "grid": self.show_grid = not self.show_grid
        elif action == "snap": self.snap = not self.snap
        elif action == "overlays": self.show_overlays = not self.show_overlays
        elif action == "minimap": self.show_minimap = not self.show_minimap
        elif action == "validation": self.validation_visible = not self.validation_visible
        elif action == "properties": self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
        elif action == "home": self.camera_x = max(0, self._required_doc_value("start")["x"]-200); self.camera_y = max(0, self._required_doc_value("start")["y"]-150)
        elif action == "end": self.camera_x = max(0, self._required_doc_value("exit")["x"]-200); self.camera_y = max(0, self._required_doc_value("exit")["y"]-150)
        elif action == "play": self.playtest()
        elif action == "play-cursor": self.playtest(from_cursor=True)
        elif action == "help": self.help_open = True

    def _draw_help(self, sw: int, sh: int) -> None:
        lines = (
            "EDITOR SHORTCUTS",
            "Ctrl+N New   Ctrl+O Open   Ctrl+S Save   Ctrl+Shift+S Save As",
            "Ctrl+I Import   Ctrl+Z/Y Undo/Redo   Ctrl+C/X/V Copy/Cut/Paste   Ctrl+D Duplicate",
            "Ctrl+A Select all   Delete Remove   Arrows Nudge · Shift=10× · Alt=1px",
            "G Grid   Shift+G Grid size   S Snap   +/-/0 Zoom   Wheel zooms to cursor",
            "Home Start   End Exit   I/J/K/L Cursor   Enter Place   Tab/Shift+Tab Cycle objects",
            "1–8 Palette groups   [ ] Cycle items   Ctrl+K Search palette   P Edit string property",
            "Shift-click multi-select   Drag empty canvas box-selects   Drag handles resizes",
            "Drag platforms/hazards/exit to size   Drag rotate knob (Shift = free angle)",
            "F5 Play-test   Shift+F5 cursor/checkpoint   F6 Validation   F7 Overlays   F8 Mini-map   F9 Draw order (↑/↓, Enter, Esc)",
            "Shift+A Align left   Shift+D Distribute horizontally   Inspector has more align actions",
            "PageUp/PageDown move selection in draw order · Right-click offers front/back/step actions",
            "Ctrl+Tab focuses inspector · Tab cycles fields · Arrows adjust · Space toggles · Enter selects",
            "F10 or Alt+letter opens menus · ↑/↓ navigate · Enter activate · Esc close",
            "Ctrl+Plus/Minus changes UI scale (saved); Ctrl+0 resets it",
            "F1 or ? Close this help   Esc Clear selection / return from test",
        )
        panel = pygame.Rect(60, 55, min(1120, sw - 120), min(590, sh - 90))
        pygame.draw.rect(self.screen, (18, 30, 47), panel, border_radius=10)
        pygame.draw.rect(self.screen, (128, 191, 205), panel, 2, border_radius=10)
        for index, line in enumerate(lines):
            self.screen.blit(self.small.render(line, True, (242, 247, 250)), (panel.x + 22, panel.y + 18 + index * 34))

    def _draw_level_thumbnail(self, filename: str, rect: pygame.Rect) -> None:
        cached = self.browser_thumbnail_cache.get(filename)
        if cached:
            surface, name, description = cached
            self.screen.blit(surface, rect)
            pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
            self.screen.blit(self.small.render(name[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
            self.screen.blit(self.small.render(description[:38],True,(195,210,220)),(rect.x,rect.bottom+23))
            return
        try:
            directory = Path(__file__).resolve().parents[2] / "custom_levels"
            doc = load_level(directory / filename)
        except (OSError, ValueError, TypeError, KeyError) as error:
            pygame.draw.rect(self.screen, (16, 25, 38), rect, border_radius=5)
            self.screen.blit(self.small.render(f"Preview unavailable: {str(error)[:28]}", True, (255,170,150)), (rect.x+8,rect.y+8))
            return
        surface = pygame.Surface(rect.size)
        try:
            top = pygame.Color(doc.get("background", {}).get("top", "#0b7189"))
            bottom = pygame.Color(doc.get("background", {}).get("bottom", "#43c6ac"))
        except ValueError:
            top, bottom = pygame.Color("#0b7189"), pygame.Color("#43c6ac")
        for y in range(rect.height):
            t = y/max(1,rect.height-1)
            colour = tuple(round(top[i]*(1-t)+bottom[i]*t) for i in range(3))
            pygame.draw.line(surface, colour, (0,y), (rect.width,y))
        margin = 8
        scale = min((rect.width-2*margin)/max(1,doc["width"]), (rect.height-2*margin)/max(1,doc["height"]))
        world_w, world_h = doc["width"]*scale, doc["height"]*scale
        ox, oy = (rect.width-world_w)/2, (rect.height-world_h)/2
        def box(x: float, y: float, w: float, h: float) -> pygame.Rect:
            return pygame.Rect(round(ox+x*scale),round(oy+y*scale),max(1,round(w*scale)),max(1,round(h*scale)))
        try: terrain = pygame.Color(doc.get("theme",{}).get("terrain","#a94f54"))
        except ValueError: terrain = pygame.Color("#a94f54")
        for platform in doc.get("platforms",[]): pygame.draw.rect(surface,terrain,box(platform["x"],platform["y"],platform["w"],platform["h"]))
        for hazard in doc.get("hazards",[]): pygame.draw.rect(surface,(235,100,100),box(hazard["x"],hazard["y"],hazard["w"],hazard["h"]))
        for enemy in doc.get("enemies",[]): pygame.draw.circle(surface,(235,145,120),box(enemy["x"],enemy["y"],24,24).center,max(2,round(5*scale)))
        for item in doc.get("collectibles",[]): pygame.draw.circle(surface,(255,220,120),box(item["x"],item["y"],18,18).center,max(2,round(4*scale)))
        exit_box = doc["exit"]
        pygame.draw.rect(surface,(110,245,190),box(exit_box["x"],exit_box["y"],exit_box["w"],exit_box["h"]),1)
        start = doc["start"]
        pygame.draw.circle(surface,(130,210,255),box(start["x"],start["y"],12,12).center,max(2,round(4*scale)))
        self.browser_thumbnail_cache[filename] = (surface.copy(), doc.get("name",filename), doc.get("description",""))
        self.screen.blit(surface,rect)
        pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
        self.screen.blit(self.small.render(doc.get("name",filename)[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
        self.screen.blit(self.small.render(doc.get("description","")[:38],True,(195,210,220)),(rect.x,rect.bottom+23))

    def _draw_dialog(self, sw: int, sh: int) -> None:
        height = 430 if self.dialog == "import" else 360 if self.dialog == "open" else 340 if self.dialog in {"recover", "delete_references"} else 180 if self.dialog in {"unsaved", "rename", "delete_confirm"} else 150
        rect = pygame.Rect(sw//2-250, sh//2-height//2, 500, height)
        pygame.draw.rect(self.screen, (23, 35, 51), rect, border_radius=8)
        pygame.draw.rect(self.screen, (128, 191, 205), rect, 2, border_radius=8)
        heading = "Recover autosave · ↑/↓ choose · Enter recover · Esc skip" if self.dialog == "recover" else (
            "Open custom level · ↑/↓ choose · Enter open · type a filename" if self.dialog == "open" else (
            "Unsaved changes · S Save · D Discard · C Cancel" if self.dialog == "unsaved" else
            "Rename selected level · Enter confirms" if self.dialog == "rename" else
            "Delete selected level? Type yes and press Enter" if self.dialog == "delete_confirm" else
            "Referenced objects · D detach and delete · C cancel" if self.dialog == "delete_references" else
            "Delete this recovery copy? Type yes and press Enter" if self.dialog == "recovery_delete_confirm" else
            "Remove recovery copies older than 30 days? Type yes" if self.dialog == "recovery_cleanup_confirm" else
            "Import campaign level number (1–21)" if self.dialog == "import" else
            "Edit property as field=value" if self.dialog == "property" else
            "Edit level property as field=value" if self.dialog == "level" else
            "Save as · enter filename"
        ))
        self.screen.blit(self.font.render(heading, True, (245,245,245)), (rect.x+18, rect.y+16))
        if self.dialog == "import":
            summaries = self._campaign_import_summaries()
            visible_start = max(0, min(self.import_index - 8, 20))
            for row, index in enumerate(range(visible_start, min(21, visible_start + 16))):
                item = summaries[index]
                colour = (255, 225, 145) if index == self.import_index else (210, 225, 235)
                marker = "› " if index == self.import_index else "  "
                line = f"{marker}{index + 1:02d}. {item['realm']} · {item['name']}"
                row_rect = pygame.Rect(rect.x+18, rect.y+44+row*16, rect.width-36, 16)
                if index == self.import_index:
                    pygame.draw.rect(self.screen, (95, 145, 170), row_rect, 1, border_radius=2)
                self.screen.blit(self.small.render(line[:62], True, colour), (rect.x+22, rect.y+48+row*16))
            selected = summaries[self.import_index]
            self.screen.blit(self.small.render(f"Preserved: {selected['preserved'][:62]}", True, (255, 205, 130)), (rect.x+22, rect.bottom-74))
            self.screen.blit(self.small.render(f"Editable now: {selected['editable'][:62]}", True, (155, 225, 195)), (rect.x+22, rect.bottom-56))
        elif self.dialog == "open":
            for visible_index, name in enumerate(self.browser_entries[self.browser_scroll:self.browser_scroll+10]):
                index = self.browser_scroll+visible_index
                colour = (255, 220, 135) if index == self.browser_index else (210, 221, 229)
                self.screen.blit(self.small.render(name[:35], True, colour), (rect.x+22, rect.y+52+visible_index*22))
            if self.browser_entries:
                self._draw_level_thumbnail(self.browser_entries[self.browser_index], pygame.Rect(rect.x+270,rect.y+52,210,145))
            if not self.browser_entries:
                self.screen.blit(self.small.render("No saved levels yet. Type a new filename below to open by name.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
        elif self.dialog == "delete_references":
            for index, dependent in enumerate(self.pending_delete_dependents[:8]):
                self.screen.blit(self.small.render(dependent[:62], True, (255, 210, 145)),
                                 (rect.x+22, rect.y+52+index*22))
        elif self.dialog == "recover":
            for index, candidate in enumerate(self.recovery_candidates[:8]):
                colour = (255, 220, 135) if index == self.recovery_index else (210, 221, 229)
                self.screen.blit(self.small.render(candidate.name[:58], True, colour), (rect.x+22, rect.y+52+index*24))
            if not self.recovery_candidates:
                self.screen.blit(self.small.render("No recovery files were found.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
            self.screen.blit(self.small.render("Delete removes one · C cleans copies older than 30 days",True,(190,205,215)),(rect.x+22,rect.y+265))
        input_modes = {"save", "open", "rename", "delete_confirm", "recovery_delete_confirm", "recovery_cleanup_confirm", "property", "level", "property_text", "level_text"}
        if self.dialog in input_modes:
            input_rect = pygame.Rect(rect.x+18, rect.bottom-54, rect.width-36, 36)
            pygame.draw.rect(self.screen, (10, 18, 29), input_rect, border_radius=4)
            pygame.draw.rect(self.screen, (255, 218, 92), input_rect, 2, border_radius=4)
            label = f"{self.dialog_field}: " if self.dialog in {"property_text", "level_text"} else ""
            prefix = self.font.render(label, True, (180, 205, 220))
            self.screen.blit(prefix, (rect.x+26, rect.bottom-46))
            start, end = self._dialog_selection()
            text_surface = self.font.render(self.dialog_text, True, (255,255,255))
            if end > start:
                left = self.font.size(self.dialog_text[:start])[0]
                width = max(2, self.font.size(self.dialog_text[start:end])[0])
                pygame.draw.rect(self.screen, (55, 105, 145), (rect.x+26+prefix.get_width()+left, rect.bottom-46, width, 22))
            self.screen.blit(text_surface, (rect.x+26+prefix.get_width(), rect.bottom-46))
            caret_x = rect.x+26+prefix.get_width()+self.font.size(self.dialog_text[:self.dialog_cursor])[0]
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, rect.bottom-48), (caret_x, rect.bottom-28), 2)
        if self.dialog in {"property_text", "level_text"}:
            hint = "Ctrl+A select · Ctrl+C/X/V copy/cut/paste · Shift+arrows select · Tab changes level field"
            self.screen.blit(self.small.render(hint, True, (175, 205, 220)), (rect.x+20, rect.bottom-78))

    def handle(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.mod & pygame.KMOD_CTRL and event.key == pygame.K_o:
                self.open_dialog()
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focus_index is None:
                self.space_pan_held = True
                return
        if event.type == pygame.QUIT:
            if self.dirty: self._request_action("quit")
            else: self.running = False
        elif self.dialog and event.type == pygame.KEYDOWN:
            if self.dialog == "delete_references":
                if event.key == pygame.K_d:
                    self._delete_selection_now(self.pending_delete_targets, detach=True)
                elif event.key in (pygame.K_c, pygame.K_ESCAPE):
                    self.pending_delete_targets.clear()
                    self.pending_delete_dependents.clear()
                    self.dialog = ""
                return
            if self.dialog == "unsaved":
                if event.key == pygame.K_s: self._resolve_unsaved("s")
                elif event.key == pygame.K_d: self._resolve_unsaved("d")
                elif event.key in (pygame.K_c, pygame.K_ESCAPE): self._resolve_unsaved("c")
                return
            if self.dialog == "open" and event.key == pygame.K_F2 and self.browser_entries:
                self.dialog = "rename"
                self.dialog_text = self.browser_entries[self.browser_index]
                return
            if self.dialog == "open" and event.key == pygame.K_DELETE and self.browser_entries:
                self.dialog = "delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_DELETE and self.recovery_candidates:
                self.dialog = "recovery_delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_c:
                self.dialog = "recovery_cleanup_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "import" and event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                self.import_index = (self.import_index + delta) % 21
            elif self.dialog in {"property_text", "level_text"} and self._dialog_key(event):
                return
            elif event.key == pygame.K_ESCAPE:
                self.dialog = ""
                self.dialog_field = ""
                self.dialog_anchor = None
                pygame.key.stop_text_input()
                if self.save_then_continue: self.save_then_continue = False; self.pending_action = None
            elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.dialog_text = ""
            elif self.dialog == "open" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.browser_entries:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.browser_index = (self.browser_index + delta) % len(self.browser_entries)
                    self.browser_scroll = max(0,min(self.browser_scroll,self.browser_index))
                    if self.browser_index >= self.browser_scroll+10: self.browser_scroll = self.browser_index-9
            elif self.dialog == "recover" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.recovery_candidates:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.recovery_index = (self.recovery_index + delta) % len(self.recovery_candidates)
            elif event.key == pygame.K_RETURN: self.finish_dialog()
            elif event.key == pygame.K_BACKSPACE: self.dialog_text = self.dialog_text[:-1]
            elif event.unicode and event.unicode.isprintable() and self.dialog not in {"property_text", "level_text"}:
                self.dialog_text += event.unicode
                self.dialog_cursor = len(self.dialog_text)
            return
        elif event.type == pygame.TEXTINPUT and self.dialog in {"property_text", "level_text"}:
            self._dialog_insert_text(event.text)
            return
        elif event.type == pygame.TEXTINPUT and self.palette_search_focus:
            self.palette_search += event.text
            entries = self.filtered_palette()
            self.palette_focus_tool = entries[0][1] if entries else None
            return
        elif event.type == pygame.KEYDOWN:
            mods = getattr(event, "mod", pygame.key.get_mods())
            if self.inspector_popup:
                options = self.inspector_popup["options"]
                if event.key == pygame.K_ESCAPE:
                    self.inspector_popup = None; self.inspector_popup_rect = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                    self.inspector_popup["index"] = (self.inspector_popup["index"]+delta) % max(1,len(options))
                    if self.inspector_popup["kind"] in {"enum", "refs"}:
                        visible = max(1,(self.inspector_popup_rect.height-8)//23)
                        index = self.inspector_popup["index"]
                        scroll = self.inspector_popup.get("scroll",0)
                        if index < scroll: self.inspector_popup["scroll"] = index
                        elif index >= scroll+visible: self.inspector_popup["scroll"] = index-visible+1
                elif event.key == pygame.K_RETURN: self._choose_inspector_popup(self.inspector_popup["index"])
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_TAB:
                self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1)
                return
            if self.inspector_focus_index is not None:
                row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
                if event.key == pygame.K_ESCAPE: self.inspector_focus_index = None; return
                if event.key == pygame.K_TAB:
                    self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1); return
                if row and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key == pygame.K_LEFT else 1
                    if row["kind"] == "number": self._adjust_inspector_number(row["field"],delta*self._inspector_step(row["field"]))
                    elif row["kind"] == "enum" and row["options"]:
                        current = str(row["value"]); index = row["options"].index(current) if current in row["options"] else 0
                        self._apply_inspector_value(row["field"],row["options"][(index+delta)%len(row["options"])])
                    return
                if row and event.key == pygame.K_SPACE and row["kind"] == "bool":
                    self._apply_inspector_value(row["field"],not bool(row["value"])); return
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self._activate_inspector_focus(); return
            if self.context_open:
                if event.key == pygame.K_ESCAPE: self.context_open = False
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.context_index = (self.context_index + (-1 if event.key == pygame.K_UP else 1)) % len(self._context_actions())
                elif event.key == pygame.K_RETURN: self._activate_context_item(self.context_index)
                return
            if self.menu_open:
                items = self._menu_definitions()[self.menu_open]
                if event.key == pygame.K_ESCAPE: self.menu_open = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.menu_index = (self.menu_index + (-1 if event.key == pygame.K_UP else 1)) % len(items)
                elif event.key == pygame.K_RETURN: self._activate_menu_item(items[self.menu_index][1])
                return
            if self.layer_panel_open:
                if event.key == pygame.K_ESCAPE:
                    self.layer_panel_open = False
                    self.layer_focus_index = None
                    return
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    self._move_layer_focus(-1 if event.key == pygame.K_UP else 1)
                    return
                if event.key == pygame.K_RETURN:
                    self._activate_layer_focus()
                    return
            if event.key == pygame.K_F10:
                self.menu_open = "File" if self.menu_open is None else None
                self.menu_index = 0
                return
            if mods & pygame.KMOD_ALT:
                menu_key = {pygame.K_f: "File", pygame.K_e: "Edit", pygame.K_v: "View", pygame.K_l: "Level", pygame.K_p: "Play", pygame.K_h: "Help"}.get(event.key)
                if menu_key:
                    self.menu_open = menu_key
                    self.menu_index = 0
                    return
            if self.palette_search_focus:
                if event.key == pygame.K_ESCAPE:
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.key == pygame.K_RETURN:
                    entries = self.filtered_palette()
                    if entries:
                        self.tool = entries[0][1]
                        self.palette_focus_tool = self.tool
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.palette_search = ""
                elif event.key == pygame.K_BACKSPACE: self.palette_search = self.palette_search[:-1]
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_s and mods & pygame.KMOD_SHIFT:
                self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.set_ui_scale(self.ui_scale+0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_MINUS: self.set_ui_scale(self.ui_scale-0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_0: self.set_ui_scale(1.0)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_s: self.save()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_o: self.open_dialog()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_i:
                self.import_index = 0
                self.dialog = "import"
                self.dialog_text = ""
                pygame.key.stop_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_n:
                self._request_action("new")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_l:
                self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_k:
                self.palette_search_focus = True
                self.inspector_focus_index = None
                pygame.key.start_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_z and self.undo:
                self.redo.append(copy.deepcopy(self.doc)); self.doc = self.undo.pop(); self.dirty = True
            elif (mods & pygame.KMOD_CTRL and event.key == pygame.K_y or
                  mods & pygame.KMOD_CTRL and mods & pygame.KMOD_SHIFT and event.key == pygame.K_z) and self.redo:
                self.undo.append(copy.deepcopy(self.doc)); self.doc = self.redo.pop(); self.dirty = True
            elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_a:
                self.select_all()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_c:
                self.copy_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_x:
                self.copy_selection(); self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_v:
                self.paste_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_d:
                self.duplicate_selection()
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_UP, pygame.K_DOWN) and self.selected:
                delta = -1 if event.key == pygame.K_UP else 1
                destination = self.selected[1] + delta if delta < 0 else self.selected[1] + 2
                self.reorder_draw_order(self.selected[0], self.selected[1], destination)
            elif event.key in (pygame.K_i, pygame.K_j, pygame.K_k, pygame.K_l):
                step = self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_j else step if event.key == pygame.K_l else 0
                dy = -step if event.key == pygame.K_i else step if event.key == pygame.K_k else 0
                cursor_x = max(0.0, min(float(self._required_doc_value("width")), self.cursor_world[0] + dx))
                cursor_y = max(0.0, min(float(self._required_doc_value("height")), self.cursor_world[1] + dy))
                self.cursor_world = (cursor_x, cursor_y)
                canvas = pygame.Rect(SIDEBAR, 42, self.screen.get_width()-SIDEBAR-INSPECTOR, self.screen.get_height()-STATUS-42)
                screen_x = SIDEBAR + (cursor_x-self.camera_x)*self.zoom
                screen_y = 42 + (cursor_y-self.camera_y)*self.zoom
                if screen_x < canvas.left+32: self.camera_x = max(0.0, cursor_x-32/self.zoom)
                elif screen_x > canvas.right-32: self.camera_x = min(self._required_doc_value("width"), cursor_x-(canvas.width-32)/self.zoom)
                if screen_y < canvas.top+32: self.camera_y = max(0.0, cursor_y-32/self.zoom)
                elif screen_y > canvas.bottom-32: self.camera_y = min(self._required_doc_value("height"), cursor_y-(canvas.height-32)/self.zoom)
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                step = 1 if mods & pygame.KMOD_ALT else self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_LEFT else step if event.key == pygame.K_RIGHT else 0
                dy = -step if event.key == pygame.K_UP else step if event.key == pygame.K_DOWN else 0
                self.nudge_selection(dx, dy)
            elif event.key == pygame.K_PAGEUP:
                self.reorder_selection("forward")
            elif event.key == pygame.K_PAGEDOWN:
                self.reorder_selection("backward")
            elif event.key == pygame.K_TAB:
                self.cycle_selection(reverse=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_RETURN:
                self.place(self.cursor_world)
            elif event.key == pygame.K_s and not (mods & pygame.KMOD_CTRL):
                self.snap = not self.snap
            elif event.key == pygame.K_HOME:
                self.camera_x = max(0, self._required_doc_value("start")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("start")["y"] - 150)
            elif event.key == pygame.K_END:
                self.camera_x = max(0, self._required_doc_value("exit")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("exit")["y"] - 150)
            elif event.key == pygame.K_p and self.selected:
                self.open_property_dialog()
            elif event.key == pygame.K_g and mods & pygame.KMOD_SHIFT:
                self.grid = {10: 20, 20: 40, 40: 80, 80: 10}[self.grid]
            elif event.key == pygame.K_g: self.show_grid = not self.show_grid
            elif event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.zoom = min(2.0, self.zoom * 1.15)
            elif event.key == pygame.K_MINUS: self.zoom = max(.25, self.zoom / 1.15)
            elif event.key == pygame.K_0: self.zoom = 1.0
            elif event.key == pygame.K_F1 or event.unicode == "?": self.help_open = not self.help_open
            elif event.key == pygame.K_F5: self.playtest(from_cursor=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_F6: self.validation_visible = not self.validation_visible
            elif event.key == pygame.K_F7: self.show_overlays = not self.show_overlays
            elif event.key == pygame.K_F8: self.show_minimap = not self.show_minimap
            elif event.key == pygame.K_F9:
                self.layer_panel_open = not self.layer_panel_open
                if self.layer_panel_open:
                    self.palette_search_focus = False
                    self.inspector_focus_index = None
                    self.layer_focus_index = 0 if self._layer_items() else None
                else:
                    self.layer_focus_index = None
            elif pygame.K_1 <= event.key <= pygame.K_8:
                self.palette_group = event.key - pygame.K_1
                self.palette_scroll = 0
                entries = self.filtered_palette()
                self.palette_focus_tool = entries[0][1] if entries else None
                if self.palette_focus_tool: self.tool = self.palette_focus_tool
            elif event.key == pygame.K_LEFTBRACKET:
                self._cycle_palette_tool(-1)
            elif event.key == pygame.K_RIGHTBRACKET:
                self._cycle_palette_tool(1)
            elif event.key == pygame.K_a and mods & pygame.KMOD_SHIFT: self.align_selection("left")
            elif event.key == pygame.K_d and mods & pygame.KMOD_SHIFT: self.distribute_selection("x")
            elif event.key == pygame.K_ESCAPE:
                self.selected = None
                self.selected_items.clear()
        elif event.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x < SIDEBAR:
                max_scroll = max(0, len(self.filtered_palette()) * 27 - (self.screen.get_height() - STATUS - 110))
                self.palette_scroll = max(0, min(max_scroll, self.palette_scroll - event.y * 54))
            elif self.layer_panel_open and pygame.Rect(self.screen.get_width()-INSPECTOR-210,100,200,min(300,self.screen.get_height()-STATUS-120)).collidepoint((mouse_x,mouse_y)):
                count = sum(len(self.doc.get(key,[])) for key in ("platforms","hazards","decorations","enemies","collectibles"))
                visible = max(1,(min(300,self.screen.get_height()-STATUS-120)-40)//24)
                self.layer_scroll = max(0,min(max(0,count-visible),self.layer_scroll-event.y))
            elif mouse_x >= self.screen.get_width()-INSPECTOR and mouse_y >= 150:
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint((mouse_x,mouse_y)) and self.inspector_popup["kind"] == "enum":
                    visible = max(1, (self.inspector_popup_rect.height-8)//23)
                    maximum = max(0, len(self.inspector_popup["options"])-visible)
                    self.inspector_popup["scroll"] = max(0, min(maximum, self.inspector_popup.get("scroll",0)-event.y))
                else:
                    visible_height = max(0, self.screen.get_height()-330-158)
                    maximum = max(0, len(self._inspector_specs())*24-visible_height)
                    self.inspector_scroll = max(0, min(maximum, self.inspector_scroll-event.y*30))
            elif pygame.key.get_mods() & pygame.KMOD_CTRL:
                self.camera_x = max(0, self.camera_x - event.y * 80)
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT:
                self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.y * 80))
            else:
                anchor_x = self.camera_x + (mouse_x - SIDEBAR) / self.zoom
                anchor_y = self.camera_y + (mouse_y - 42) / self.zoom
                self.zoom = max(.25, min(2.0, self.zoom * (1.12 if event.y > 0 else .89)))
                self.camera_x = max(0, anchor_x - (mouse_x - SIDEBAR) / self.zoom)
                self.camera_y = max(0, anchor_y - (mouse_y - 42) / self.zoom)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.space_pan_held and SIDEBAR <= event.pos[0] < self.screen.get_width() - INSPECTOR and event.pos[1] >= 42:
                self.drag_start = event.pos
                return
            if event.button == 1 and self.layer_panel_open:
                for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                    if row_rect.collidepoint(event.pos):
                        self.layer_focus_index = self.layer_scroll + row_index
                        self.layer_drag = (key,index)
                        self.layer_drop_index = row_index
                        self.layer_drop_target = (key,index)
                        return
            if event.button == 1 and self.inspector_popup and self.inspector_popup_rect and not self.inspector_popup_rect.collidepoint(event.pos):
                self.inspector_popup = None
                self.inspector_popup_rect = None
            if event.button == 1 and not (event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73):
                if self.palette_search_focus:
                    pygame.key.stop_text_input()
                self.palette_search_focus = False
            if event.button == 1 and self.context_open:
                x, y = self.context_pos
                context_height = len(self._context_actions()) * 25 + 8
                rect = pygame.Rect(min(self.screen.get_width()-170, x), min(self.screen.get_height()-context_height-6, y), 160, context_height)
                if rect.collidepoint(event.pos):
                    self.context_index = max(0, min(len(self._context_actions())-1, (event.pos[1]-rect.y-4)//25))
                    self._activate_context_item(self.context_index)
                    return
                self.context_open = False
            if event.button == 1 and self.menu_open:
                menu_x = {"File":12,"Edit":70,"View":126,"Level":188,"Play":254,"Help":312}[self.menu_open]-5
                menu_rect = pygame.Rect(menu_x, 42, 190, len(self._menu_definitions()[self.menu_open])*25+8)
                top_menu = event.pos[1] < 42 and any(x-5 <= event.pos[0] <= x+50 for x in (12,70,126,188,254,312))
                if not top_menu and not menu_rect.collidepoint(event.pos): self.menu_open = None
            if event.button == 3:
                self.context_open = False
            if event.button == 3 and SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                target = self.hit_test(self.world_pos(event.pos))
                self.selected = target
                self.selected_items = {target} if target else set()
                if target:
                    self.context_open = True
                    self.context_pos = event.pos
                    self.context_index = 0
                return
            if event.button == 1 and event.pos[1] < 42:
                menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
                clicked = next((name for name, x in menu_positions.items() if x-5 <= event.pos[0] <= x+50), None)
                if clicked:
                    self.menu_open = None if self.menu_open == clicked else clicked
                    self.menu_index = 0
            elif event.button == 1 and self.menu_open and 42 <= event.pos[1] < 42+len(self._menu_definitions()[self.menu_open])*25+8 and {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]-5 <= event.pos[0] <= {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]+185:
                index = (event.pos[1]-46)//25
                items = self._menu_definitions()[self.menu_open]
                if 0 <= index < len(items): self._activate_menu_item(items[index][1])
            elif event.button == 1 and event.pos[0] >= self.screen.get_width()-INSPECTOR:
                x = self.screen.get_width()-INSPECTOR+14
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint(event.pos):
                    self._handle_inspector_click(event.pos)
                    return
                if self.boss_fix_rect and self.boss_fix_rect.collidepoint(event.pos):
                    self.fix_boss_arena()
                elif getattr(self, "validation_fix_rect", None) and self.validation_fix_rect.collidepoint(event.pos):
                    if self.validation_fix_action == "start":
                        self.fix_start_onto_platform()
                    elif self.validation_fix_action == "enemy":
                        self.fix_enemy_platform()
                elif len(self.selected_items) > 1 and 158 <= event.pos[1] < 278:
                    actions = ("left", "right", "top", "bottom", "center-x", "center-y", "dist-x", "dist-y")
                    index = (event.pos[1]-158)//30*2 + (1 if event.pos[0] >= x+108 else 0)
                    if 0 <= index < len(actions):
                        action = actions[index]
                        self.distribute_selection(action[-1] if action.startswith("dist-") else "x") if action.startswith("dist-") else self.align_selection(action)
                elif self.validation_visible and event.pos[1] >= max(450, self.screen.get_height()-270):
                    issue_index = (event.pos[1] - max(450, self.screen.get_height()-270) - 25) // 18
                    issues = validate_level(self.doc)
                    if 0 <= issue_index < min(8, len(issues)):
                        issue = issues[issue_index]
                        self.selected = self._selection_for_issue(issue.object_id)
                        self.selected_items = {self.selected} if self.selected else set()
                        bounds = self.object_bounds(*self.selected) if self.selected else None
                        if bounds:
                            self.camera_x = max(0, bounds.centerx - 250)
                            self.camera_y = max(0, bounds.centery - 180)
                else:
                    self._handle_inspector_click(event.pos)
            elif event.button == 1:
                if event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73:
                    self.palette_search_focus = True
                    self.palette_scroll = 0
                elif event.pos[0] < SIDEBAR and event.pos[1] >= 100:
                    self.palette_search_focus = False
                    self.hovered_tool = None
                    idx = (event.pos[1] - 104 + self.palette_scroll) // 27
                    entries = self.filtered_palette()
                    if 0 <= idx < len(entries):
                        self.tool = entries[idx][1]
                        self.palette_focus_tool = self.tool
                elif SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                    self.palette_search_focus = False
                    if self.show_minimap:
                        mini = pygame.Rect(self.screen.get_width()-INSPECTOR-150, self.screen.get_height()-STATUS-55, 140, 45)
                        if mini.collidepoint(event.pos):
                            self.camera_x = max(0, min(self._required_doc_value("width"), (event.pos[0]-mini.x)/mini.width*self._required_doc_value("width")))
                            self.camera_y = max(0, min(self._required_doc_value("height"), (event.pos[1]-mini.y)/mini.height*self._required_doc_value("height")))
                            return
                    world = self.world_pos(event.pos)
                    self.cursor_world = world
                    if self.tool == "pan":
                        self.drag_start = event.pos
                    elif self.tool == "erase":
                        target = self.hit_test(world)
                        self.selected = target
                        self.selected_items = {target} if target else set()
                        self.delete_selection()
                    elif self.tool in {"platform", "one_way", "slope", "spikes", "vent", "exit"}:
                        self.placement_start = world
                        self.placement_end = world
                    elif self.tool == "select":
                        self.palette_search_focus = False
                        handle = self.resize_handle_at(event.pos) if self.selected else None
                        if handle and self.selected:
                            bounds = self.object_bounds(*self.selected)
                            self.resize_state = (self.selected, handle, bounds.copy(), world)
                            self.resize_snapshotted = False
                            self.drag_world = None
                            return
                        target = self.hit_test(world)
                        mods = pygame.key.get_mods()
                        if mods & pygame.KMOD_SHIFT and target:
                            if target in self.selected_items:
                                self.selected_items.remove(target)
                            else:
                                self.selected_items.add(target)
                            self.selected = target if target in self.selected_items else (next(iter(self.selected_items)) if self.selected_items else None)
                        else:
                            self.selected = target
                            self.selected_items = {target} if target else set()
                        if self.selected:
                            self.drag_world = world
                            self.box_start = self.box_end = None
                        else:
                            self.box_start = world
                            self.box_end = world
                    else:
                        self.place(world)
            elif event.button == 2:
                self.drag_start = event.pos
        elif event.type == pygame.MOUSEMOTION and self.layer_drag:
            self.layer_drop_index = None
            self.layer_drop_target = None
            for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                if row_rect.collidepoint(event.pos):
                    self.layer_drop_index = row_index
                    self.layer_drop_target = (key,index)
                    break
        elif event.type == pygame.MOUSEMOTION and self.inspector_drag:
            field, start_x, original = self.inspector_drag
            delta = round((event.pos[0]-start_x)/5)
            if delta:
                value = original + delta*self._inspector_step(field)
                if field in {"width","height","w","h","objective.count"}: value = max(1 if field == "objective.count" else 10, value)
                if field == "scale": value = max(0.1, min(5.0, value))
                if field == "angle": value = max(-math.pi, min(math.pi, value))
                if field == "width": value = min(20000, value)
                if field == "height": value = min(2000, value)
                if field in {"x","y"}: value = max(0, value)
                row = next((item for item in self.inspector_rows if item["field"] == field), None)
                if row and isinstance(row["value"], int): value = int(round(value))
                if not self.inspector_drag_snapshotted:
                    self.snapshot()
                    self.inspector_drag_snapshotted = True
                self._set_inspector_value(field, value)
                self.dirty = True
        elif event.type == pygame.MOUSEMOTION and self.drag_start:
            self.camera_x = max(0, self.camera_x - event.rel[0] / self.zoom)
            self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.rel[1] / self.zoom))
        elif event.type == pygame.MOUSEMOTION and self.resize_state:
            self._apply_resize(self.world_pos(event.pos))
        elif event.type == pygame.MOUSEMOTION and self.box_start:
            self.box_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and self.placement_start:
            self.placement_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and event.pos[0] < SIDEBAR:
            idx = (event.pos[1] - 104 + self.palette_scroll) // 27
            entries = self.filtered_palette()
            self.hovered_tool = entries[idx][1] if 0 <= idx < len(entries) else None
            self.hover_started = pygame.time.get_ticks()
        elif event.type == pygame.MOUSEMOTION:
            self.hovered_tool = None
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button in (1, 2): self.drag_start = None
            if event.button == 1 and self.layer_drag:
                source_key, source_index = self.layer_drag
                if self.layer_drop_target and self.layer_drop_target[0] == source_key:
                    self.reorder_draw_order(source_key,source_index,self.layer_drop_target[1])
                self.layer_drag = None
                self.layer_drop_index = None
                self.layer_drop_target = None
            if event.button == 1 and self.inspector_drag:
                self.inspector_drag = None
                self.inspector_drag_snapshotted = False
            if event.button == 1 and self.resize_state:
                self.resize_state = None
                self.resize_snapshotted = False
            if event.button == 1 and self.placement_start:
                self.placement_end = self.world_pos(event.pos)
                self.place_rectangle(self.placement_start, self.placement_end)
                self.placement_start = self.placement_end = None
            if event.button == 1 and self.box_start:
                self.box_end = self.world_pos(event.pos)
                left, right = sorted((self.box_start[0], self.box_end[0]))
                top, bottom = sorted((self.box_start[1], self.box_end[1]))
                box = pygame.Rect(left, top, right-left or 1, bottom-top or 1)
                found = set()
                for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
                    for index, _ in enumerate(self.doc.get(key, [])):
                        bounds = self.object_bounds(key, index)
                        if bounds and bounds.colliderect(box): found.add((key, index))
                for key in ("start", "exit", "boss"):
                    bounds = self.object_bounds(key, 0)
                    if bounds and bounds.colliderect(box): found.add((key, 0))
                self.selected_items = found
                self.selected = next(iter(found)) if found else None
                self.box_start = self.box_end = None
            if event.button == 1 and self.drag_world and self.selected:
                now = self.world_pos(event.pos)
                dx, dy = now[0]-self.drag_world[0], now[1]-self.drag_world[1]
                targets = set(self.selected_items) or {self.selected}
                if dx or dy:
                    self.snapshot()
                    for key, index in targets:
                        if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                            item = self.doc.get(key, [])[index]
                            item["x"] += dx
                            item["y"] += dy
                            if key == "movable_objects":
                                item["bounds"] = [
                                    float(item["bounds"][0]) + dx, float(item["bounds"][1]) + dx,
                                    float(item["bounds"][2]) + dy, float(item["bounds"][3]) + dy,
                                ]
                                item["stops"] = [[float(stop[0]) + dx, float(stop[1]) + dy] for stop in item.get("stops", [])]
                        elif key in ("start", "exit"):
                            self._required_doc_value(key)["x"] += dx
                            self._required_doc_value(key)["y"] += dy
                self.drag_world = None

    def _capture_editor_error(self, details: str) -> None:
        """Persist diagnostics and show a recoverable error screen instead of exiting."""
        self.fatal_error = details
        directory = self._recovery_directory()
        try:
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / "editor-errors.log").open("a", encoding="utf-8") as log:
                log.write("\n" + "=" * 72 + "\n" + details + "\n")
        except OSError:
            pass
        try:
            self._write_recovery_copy()
        except (OSError, ValueError, TypeError):
            pass

    def _draw_error_screen(self) -> None:
        self.screen.fill((24, 30, 42))
        title = self.font.render("The editor encountered an unexpected error", True, (255, 190, 130))
        self.screen.blit(title, (32, 32))
        lines = [
            "Your window is still open. A recovery copy was attempted.",
            "Press C to copy diagnostic details, or Q / close to exit.",
            *self.fatal_error.splitlines()[-18:],
        ]
        for index, line in enumerate(lines):
            surface = self.small.render(line[:150], True, (220, 226, 236))
            self.screen.blit(surface, (32, 78 + index * 22))
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            try:
                dt = self.clock.tick(60) / 1000.0
                if self.fatal_error is not None:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or (
                            event.type == pygame.KEYDOWN and event.key in (pygame.K_q, pygame.K_ESCAPE)
                        ):
                            self.running = False
                        elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                            try:
                                pygame.scrap.init()
                                pygame.scrap.put(pygame.SCRAP_TEXT, self.fatal_error.encode("utf-8"))
                            except pygame.error:
                                pass
                    self._draw_error_screen()
                    continue
                self.autosave_elapsed += dt
                if self.autosave_elapsed >= 60.0 and self.dirty:
                    try:
                        self._write_recovery_copy()
                        self.message = f"Autosaved recovery for {self.doc.get('name', 'Untitled')}"
                    except (OSError, ValueError) as error:
                        self.message = f"Autosave failed: {error}"
                    self.autosave_elapsed = 0.0
                for event in pygame.event.get():
                    self.handle(event)
                if self.dirty:
                    pygame.display.set_caption("Orca Adventure — Level Editor *")
                else:
                    pygame.display.set_caption("Orca Adventure — Level Editor")
                self.draw()
            except Exception:
                self._capture_editor_error(traceback.format_exc())
        pygame.quit()


def main(path: str | None = None) -> None:
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    Editor(path).run()


if __name__ == "__main__":
    main()def new_document() -> dict:
    """Compatibility wrapper around the window-independent document factory."""
    return model_new_document()


class Editor:
    def __init__(self, path: str | None = None, *, create_window: bool = True) -> None:
        """Create editor state; create_window=False keeps construction headless."""
        self._init_state(path)
        if create_window:
            self._init_window()

    def _init_state(self, path: str | None = None) -> None:
        """Initialise document and interaction state without opening a display."""
        if not pygame.font.get_init():
            pygame.font.init()
        self.screen = None
        self.clock = None
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 17)
        self.settings_path = self._recovery_directory() / ".editor-settings.json"
        self.ui_scale = self._load_ui_scale()
        if self.ui_scale != 1.0:
            self.font = pygame.font.Font(None, round(22 * self.ui_scale))
            self.small = pygame.font.Font(None, round(17 * self.ui_scale))
        self.model = EditorModel(normalize_document(load_level(path) if path else new_document()))
        self.path = Path(path) if path else None
        self.tool = "select"
        self.palette_scroll = 0
        self.icon_cache: dict[str, pygame.Surface] = {}
        self.enemy_preview_cache: dict[str, pygame.Surface | None] = {}
        self.boss_preview_cache: dict[str, pygame.Surface | None] = {}
        from ..enemy_sprites import EnemySpriteSheets
        from ..boss_sprites import BossSpriteSheets
        self.enemy_sprite_loader = EnemySpriteSheets()
        self.boss_sprite_loader = BossSpriteSheets()
        self.clipboard: list[tuple[str, dict]] = []
        self.palette_group = 0
        self.palette_focus_tool: str | None = None
        self.palette_search = ""
        self.palette_search_focus = False
        self.hovered_tool: str | None = None
        self.hover_started = 0
        self.camera_x = 0.0
        self.camera_y = 0.0
        self.zoom = 1.0
        self.grid = GRID
        self.snap = True
        self.show_grid = True
        self.selected: tuple[str, int] | None = None
        self.selected_items: set[tuple[str, int]] = set()
        self.drag_start: tuple[int, int] | None = None
        self.space_pan_held = False
        self.drag_world: tuple[float, float] | None = None
        self.box_start: tuple[float, float] | None = None
        self.box_end: tuple[float, float] | None = None
        self.placement_start: tuple[float, float] | None = None
        self.placement_end: tuple[float, float] | None = None
        self.resize_state: tuple[tuple[str, int], str, pygame.Rect, tuple[float, float]] | None = None
        self.resize_snapshotted = False
        self.show_overlays = False
        self.show_minimap = False
        self.inspector_scroll = 0
        self.inspector_rows: list[dict] = []
        self.inspector_focus_index: int | None = None
        self.inspector_popup: dict | None = None
        self.inspector_popup_rect: pygame.Rect | None = None
        self.pending_delete_targets: set[tuple[str, int]] = set()
        self.pending_delete_dependents: list[str] = []
        self.inspector_drag: tuple[str, int, float] | None = None
        self.inspector_drag_snapshotted = False
        self.history = EditorHistory(limit=250)
        self.undo = self.history.undo
        self.redo = self.history.redo
        self.dirty = False
        self.dialog = ""
        self.dialog_text = ""
        self.dialog_cursor = 0
        self.dialog_anchor: int | None = None
        self.dialog_field = ""
        self.import_index = 0
        self.pending_action: tuple[str, str | None] | None = None
        self.save_then_continue = False
        self.browser_entries: list[str] = []
        self.browser_index = 0
        self.browser_scroll = 0
        self.browser_thumbnail_cache: dict[str, tuple[pygame.Surface, str, str]] = {}
        self.message = "Ctrl+S save · Ctrl+O open · F1 help"
        self.cursor_world = (80.0, 432.0)
        self.help_open = False
        self.menu_open: str | None = None
        self.menu_index = 0
        self.context_open = False
        self.context_pos = (0, 0)
        self.context_index = 0
        self.layer_panel_open = False
        self.layer_focus_index: int | None = None
        self.layer_rows: list[tuple[pygame.Rect, str, int]] = []
        self.layer_drag: tuple[str, int] | None = None
        self.layer_drop_index: int | None = None
        self.layer_drop_target: tuple[str, int] | None = None
        self.layer_scroll = 0
        self.validation_visible = True
        self.boss_fix_rect: pygame.Rect | None = None
        self.autosave_elapsed = 0.0
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(self.path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0
        if self.recovery_candidates:
            self.dialog = "recover"
        self.fatal_error: str | None = None
        self.running = True


    def _init_window(self) -> None:
        """Create the interactive Pygame window and frame clock."""
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Orca Adventure — Level Editor")
        self.clock = pygame.time.Clock()

    @property
    def doc(self) -> dict:
        return self.model.document

    @doc.setter
    def doc(self, value: dict) -> None:
        self.model.document = value

    @property
    def selected(self):
        return self.model.selected

    @selected.setter
    def selected(self, value) -> None:
        self.model.selected = value

    @property
    def selected_items(self) -> set[tuple[str, int]]:
        return self.model.selected_items

    @selected_items.setter
    def selected_items(self, value: set[tuple[str, int]]) -> None:
        self.model.selected_items = value
    def _required_doc_value(self, key: str):
        """Return a required editor document field or raise a readable file error.

        Required editor fields are width, height, start, exit, platforms,
        background, and theme. Optional collections are accessed with .get()
        and are supplied by normalize_document() when absent.
        """
        if key not in self.doc:
            from ..custom_level import LevelFileError
            raise LevelFileError(f"Required level field {key!r} is missing")
        return self.doc[key]

    def _document_errors(self) -> list:
        return [issue for issue in validate_level(self.doc) if issue.severity == "error"]

    def _draw_document_error_screen(self, errors: list) -> None:
        """Show validation feedback without rendering malformed document values."""
        self.screen.fill((24, 30, 42))
        title = self.font.render("This level needs repair before it can be edited", True, (255, 190, 130))
        self.screen.blit(title, (28, 28))
        self.screen.blit(
            self.small.render("Open another file with Ctrl+O, or close the editor.", True, (205, 218, 230)),
            (28, 58),
        )
        for index, issue in enumerate(errors[:24]):
            line = self.small.render(f"• {issue.message}"[:145], True, (235, 220, 205))
            self.screen.blit(line, (32, 92 + index * 21))
        if len(errors) > 24:
            extra = self.small.render(f"…and {len(errors) - 24} more validation errors", True, (205, 218, 230))
            self.screen.blit(extra, (32, 92 + 24 * 21))
        pygame.display.flip()

    def _recovery_directory(self) -> Path:
        return Path(__file__).resolve().parents[2] / "custom_levels"

    def _recovery_path_for(self, document_path: Path | None) -> Path:
        if document_path is None:
            label = "untitled"
            token = self.recovery_session_id
        else:
            label = "".join(char.lower() if char.isalnum() else "-" for char in document_path.stem)
            label = "-".join(part for part in label.split("-") if part)[:32] or "level"
            identity = str(document_path.resolve()).encode("utf-8")
            token = hashlib.sha256(identity).hexdigest()[:12]
        return self._recovery_directory() / f".{label}-{token}.autosave.json"

    def _find_recovery_files(self) -> list[Path]:
        directory = self._recovery_directory()
        try:
            return sorted(directory.glob("*.autosave.json"), key=lambda item: item.stat().st_mtime, reverse=True)
        except OSError:
            return []

    def _write_recovery_copy(self) -> None:
        recovery = copy.deepcopy(self.doc)
        recovery["__editor_recovery__"] = {
            "source": str(self.path.resolve()) if self.path is not None else "",
            "saved_at": int(time.time()),
        }
        save_level(self.recovery_path, recovery)

    def cleanup_recovery_files(self, max_age_days: int = 30) -> list[Path]:
        cutoff = time.time() - max_age_days*86400
        removed: list[Path] = []
        for candidate in self._find_recovery_files():
            try:
                if candidate.stat().st_mtime < cutoff:
                    candidate.unlink(missing_ok=True)
                    removed.append(candidate)
            except OSError:
                continue
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
        self.message = f"Cleaned {len(removed)} recovery copy/copies older than {max_age_days} days"
        return removed

    def recover_selected(self) -> bool:
        candidates = self._find_recovery_files()
        if not candidates:
            self.message = "No autosave recovery files were found."
            return False
        self.recovery_index = max(0, min(self.recovery_index, len(candidates) - 1))
        candidate = candidates[self.recovery_index]
        recovered = load_level(candidate)
        metadata = recovered.pop("__editor_recovery__", {})
        source = metadata.get("source", "") if isinstance(metadata, dict) else ""
        source_path = Path(source) if source else None
        self.path = (
            source_path if source_path is not None and source_path.name.endswith(".orcalevel.json")
            and source_path.exists() else None
        )
        self.doc = recovered
        self.recovery_path = candidate
        self.recovery_candidates = candidates
        self.dirty = True
        self.message = f"Recovered {candidate.name}; save to replace its source file or use Save As"
        return True

    def _reset_recovery_for_document(self, document_path: Path | None) -> None:
        self.recovery_session_id = uuid.uuid4().hex[:12]
        self.recovery_path = self._recovery_path_for(document_path)
        self.recovery_candidates = self._find_recovery_files()
        self.recovery_index = 0

    def snapshot(self) -> None:
        self.history.push(self.doc)
        self.dirty = True

    def palette_icon(self, tool: str) -> pygame.Surface:
        if tool not in self.icon_cache:
            preview = None
            try:
                if tool in ENEMY_TYPES: preview = self.enemy_sprite_loader.preview(tool, 40)
                elif tool.startswith("boss:"): preview = self.boss_sprite_loader.preview(tool.split(":", 1)[1], 40)
            except (OSError, pygame.error, RuntimeError):
                preview = None
            self.icon_cache[tool] = preview if preview is not None else make_icon(tool, round(40*self.ui_scale))
        icon = self.icon_cache[tool]
        if icon.get_width() != round(40*self.ui_scale):
            icon = pygame.transform.smoothscale(icon, (round(40*self.ui_scale), round(40*self.ui_scale)))
        return icon

    def filtered_palette(self) -> list[tuple[str, str]]:
        groups = [
            {"select", "pan", "erase"}, {"platform", "one_way", "slope"},
            {"spikes", "vent"}, set(ENEMY_TYPES),
            {"sea-berry", "golden-krill", "bubble-shell", "double-shot", "life", "checkpoint", "badge"},
            set(), {"start", "exit"}, set(),
        ]
        group = groups[self.palette_group]
        if self.palette_group == 5:
            entries = [entry for entry in PALETTE if entry[1].startswith("decoration:")]
        elif self.palette_group == 7:
            mechanics = {"puzzle_device", "magnetic_field", "movable_object", "movable_stop", "current_zone", "ecosystem_field", "surface_profile", "surface_opening"}
            entries = [entry for entry in PALETTE if entry[1].startswith("boss:") or entry[1] in mechanics]
        else:
            entries = [entry for entry in PALETTE if entry[1] in group]
        query = self.palette_search.casefold().strip()
        return [entry for entry in entries if not query or query in entry[0].casefold() or query in entry[1].casefold()]


    def _cycle_palette_tool(self, direction: int) -> bool:
        """Select the previous/next item in the active palette group."""
        entries = self.filtered_palette()
        if not entries:
            self.palette_focus_tool = None
            return False
        tools = [tool for _, tool in entries]
        current = self.tool if self.tool in tools else self.palette_focus_tool
        index = tools.index(current) if current in tools else (-1 if direction > 0 else 0)
        index = (index + (1 if direction > 0 else -1)) % len(tools)
        self.tool = tools[index]
        self.palette_focus_tool = self.tool
        row_height = 27
        visible_rows = max(1, (self.screen.get_height() - STATUS - 110) // row_height)
        row_top = index * row_height
        if row_top < self.palette_scroll:
            self.palette_scroll = row_top
        elif row_top >= self.palette_scroll + visible_rows * row_height:
            self.palette_scroll = row_top - (visible_rows - 1) * row_height
        return True

    def world_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        mods = pygame.key.get_mods()
        bypass_snap = bool(mods & pygame.KMOD_ALT)
        if self.resize_state and self.resize_state[1] == "rotate" and mods & pygame.KMOD_SHIFT:
            bypass_snap = True
        return geometry.world_position(
            pos, zoom=self.zoom, camera_x=self.camera_x, camera_y=self.camera_y,
            sidebar=SIDEBAR, topbar=42, grid=self.grid, snap=self.snap,
            bypass_snap=bypass_snap,
        )
    def _perform_pending_action(self) -> None:
        if not self.pending_action: return
        action, payload = self.pending_action
        self.pending_action = None
        if action == "new":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.doc = normalize_document(new_document())
            self.path = None
            self._reset_recovery_for_document(None)
            self.selected = None
            self.selected_items.clear()
            self.undo.clear()
            self.redo.clear()
            self.dirty = False
            self.message = "New level"
        elif action == "open" and payload:
            try:
                loaded = load_level(Path(payload))
            except (OSError, ValueError, TypeError, KeyError) as error:
                self.message = f"Could not open level: {error}"
            else:
                try: self.recovery_path.unlink(missing_ok=True)
                except OSError: pass
                self.doc = loaded
                self.path = Path(payload)
                self._reset_recovery_for_document(self.path)
                self.selected = None
                self.selected_items.clear()
                self.undo.clear()
                self.redo.clear()
                self.dirty = False
                self.message = f"Opened {self.path.name}"
        elif action == "quit":
            try: self.recovery_path.unlink(missing_ok=True)
            except OSError: pass
            self.running = False
        self.dialog = ""

    def _request_action(self, action: str, payload: str | None = None) -> None:
        if self.dirty:
            self.pending_action = (action, payload)
            self.dialog = "unsaved"
            self.dialog_text = "S Save · D Discard · C Cancel"
        else:
            self.pending_action = (action, payload)
            self._perform_pending_action()

    def _resolve_unsaved(self, choice: str) -> None:
        if choice == "c":
            self.pending_action = None
            self.dialog = ""
            return
        if choice == "d":
            self._perform_pending_action()
            return
        if choice == "s":
            if self.path is None:
                self.save_then_continue = True
                self.dialog = "save"
                self.dialog_text = "my-level.orcalevel.json"
            else:
                try:
                    save_level(self.path, self.doc)
                    self.recovery_path.unlink(missing_ok=True)
                except (OSError, ValueError) as error:
                    self.message = f"Could not save before continuing: {error}"
                    return
                self.dirty = False
                self._perform_pending_action()

    def save(self) -> None:
        if self.path is None:
            self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            return
        save_level(self.path, self.doc)
        self.browser_thumbnail_cache.pop(self.path.name, None)
        self.recovery_path.unlink(missing_ok=True)
        self.dirty = False
        self.message = f"Saved {self.path.name}"
        if self.pending_action and self.save_then_continue:
            self.save_then_continue = False
            self._perform_pending_action()

    def open_dialog(self) -> None:
        directory = Path(__file__).resolve().parents[2] / "custom_levels"
        directory.mkdir(parents=True, exist_ok=True)
        self.browser_entries = sorted(path.name for path in directory.glob("*.orcalevel.json"))
        self.browser_index = 0
        self.browser_scroll = 0
        self.dialog, self.dialog_text = "open", ""

    @lru_cache(maxsize=1)
    def _campaign_import_summaries(self) -> list[dict[str, str]]:
        """Describe all importable campaign levels and mechanic handling."""
        summaries = []
        for number in range(1, 22):
            document = from_campaign_level(create_campaign_level(number))
            authored = document.get("authored_puzzle", {})
            devices = authored.get("devices", []) if isinstance(authored, dict) else []
            source = document.get("campaign_mechanics", {})
            source_modules = source.get("source_modules", []) if isinstance(source, dict) else []
            preserved = f"{len(devices)} authored puzzle devices; {len(source_modules)} inert source modules (not executed)"
            editable = (
                f"{len(document.get('platforms', []))} platforms, "
                f"{len(document.get('enemies', []))} enemies, "
                f"{len(document.get('hazards', []))} hazards, "
                f"{len(document.get('collectibles', []))} collectibles"
            )
            summaries.append({
                "name": str(document.get("name", f"Level {number}")),
                "realm": str(document.get("realm", "unknown")),
                "preserved": preserved,
                "editable": editable,
            })
        return summaries

    def finish_dialog(self) -> None:
        mode = self.dialog
        value = self.dialog_text.strip()
        if not value and mode == "open" and self.browser_entries:
            value = self.browser_entries[self.browser_index]
        if not value and mode not in {"recover", "property_text", "level_text", "import"}:
            self.dialog = ""
            return
        try:
            if mode == "recover":
                self.recover_selected()
            elif mode == "property":
                self._apply_property(value)
            elif mode == "property_text":
                if not self.selected or not self.dialog_field:
                    raise ValueError("Select an object before editing a text property.")
                key, index = self.selected
                item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
                if not isinstance(item, dict) or not isinstance(item.get(self.dialog_field), str):
                    raise ValueError("The selected text property is no longer available.")
                self.snapshot()
                item[self.dialog_field] = value
                self.message = f"Updated {self.dialog_field}"
            elif mode == "level":
                self._apply_level_property(value)
            elif mode == "level_text":
                if self.dialog_field not in {"name", "author", "description", "realm"}:
                    raise ValueError("Unknown level text field.")
                self.snapshot()
                self.doc[self.dialog_field] = value
                self.message = f"Updated level {self.dialog_field}"
            elif mode == "import":
                number = self.import_index + 1
                self.snapshot()
                self.doc = normalize_document(from_campaign_level(create_campaign_level(number)))
                self.path = None
                self._reset_recovery_for_document(None)
                self.selected = None
                self.selected_items.clear()
                self.message = f"Imported level {number}; original mechanics source preserved"
            elif mode == "rename":
                if Path(value).name != value or "/" in value or "\\" in value: raise ValueError("Use a filename without folder paths.")
                name = value if value.endswith(".orcalevel.json") else value + ".orcalevel.json"
                directory = Path(__file__).resolve().parents[2] / "custom_levels"
                source = directory / self.browser_entries[self.browser_index]
                destination = directory / name
                if destination.exists() and destination != source: raise ValueError("That filename already exists.")
                source.rename(destination)
                self.browser_thumbnail_cache.pop(source.name, None)
                self.browser_entries[self.browser_index] = name
                if self.path == source: self.path = destination
                self.message = f"Renamed to {name}"
            elif mode == "recovery_cleanup_confirm":
                if value.lower().startswith("y"): self.cleanup_recovery_files(30)
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "recovery_delete_confirm":
                if value.lower().startswith("y") and self.recovery_candidates:
                    target = self.recovery_candidates[self.recovery_index]
                    target.unlink(missing_ok=True)
                    self.recovery_candidates = self._find_recovery_files()
                    self.recovery_index = max(0,min(self.recovery_index,len(self.recovery_candidates)-1))
                    self.message = f"Deleted recovery copy {target.name}"
                self.dialog = "recover" if self.recovery_candidates else ""
                return
            elif mode == "delete_confirm":
                if value.lower().startswith("y") and self.browser_entries:
                    directory = Path(__file__).resolve().parents[2] / "custom_levels"
                    target = directory / self.browser_entries[self.browser_index]
                    target.unlink(missing_ok=True)
                    self.browser_thumbnail_cache.pop(target.name, None)
                    if self.path == target: self.path = None
                    self.browser_entries.pop(self.browser_index)
                    self.browser_index = max(0, min(self.browser_index, len(self.browser_entries)-1))
                    self.message = f"Deleted {target.name}"
            else:
                name = value
                if Path(name).name != name or "/" in name or "\\" in name or name in {".", ".."}:
                    raise ValueError("Use a filename without folder paths.")
                if not name.endswith(".orcalevel.json"):
                    name += ".orcalevel.json"
                path = Path(__file__).resolve().parents[2] / "custom_levels" / name
                if mode == "save":
                    save_level(path, self.doc)
                    self.browser_thumbnail_cache.pop(path.name, None)
                    self.recovery_path.unlink(missing_ok=True)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.dirty = False
                    self.message = f"Saved {path.name}"
                    if self.pending_action and self.save_then_continue:
                        self.save_then_continue = False
                        self._perform_pending_action()
                elif mode == "open":
                    if self.dirty:
                        self.pending_action = ("open", str(path))
                        self.dialog = "unsaved"
                        self.dialog_text = "S Save · D Discard · C Cancel"
                        return
                    self.doc = load_level(path)
                    self.path = path
                    self._reset_recovery_for_document(path)
                    self.selected = None
                    self.selected_items.clear()
                    self.undo.clear()
                    self.redo.clear()
                    self.dirty = False
                    self.message = f"Opened {path.name}"
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.message = str(exc)
        self.dialog = ""
        self.dialog_field = ""
        self.dialog_anchor = None
        pygame.key.stop_text_input()

    def _apply_property(self, expression: str) -> None:
        if not self.selected or "=" not in expression:
            raise ValueError("Property format is field=value; select an object first.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key)
        if not isinstance(item, dict) or field not in item:
            raise ValueError(f"{field!r} is not editable on this selection.")
        original = item[field]
        if key == "current_zones" and field == "requires":
            value = json.loads(raw)
            if not isinstance(value, list):
                raise ValueError("Current zone requirements must be a JSON array.")
        elif key == "ecosystem_fields" and field in {"center", "targets", "when"}:
            value = json.loads(raw)
            if field == "center" and (not isinstance(value, list) or len(value) != 2):
                raise ValueError("Field center must be a JSON pair [x, y].")
            if field == "targets" and not isinstance(value, list):
                raise ValueError("Field targets must be a JSON array.")
        elif isinstance(original, bool):
            if raw.lower() not in {"true", "false"}:
                raise ValueError("Boolean properties accept true or false.")
            value = raw.lower() == "true"
        elif isinstance(original, float):
            value = float(raw)
        elif isinstance(original, int):
            value = int(raw)
        else:
            value = raw
        self.snapshot()
        item[field] = value
        self.message = f"Updated {field}"

    def _apply_level_property(self, expression: str) -> None:
        if "=" not in expression:
            raise ValueError("Level property format is field=value.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        if field in {"name", "author", "description", "realm"}:
            value = raw
            self.snapshot()
            self.doc[field] = value
        elif field in {"width", "height"}:
            value = int(raw)
            self.snapshot()
            self.doc[field] = value
        elif field == "objective":
            parts = raw.split(":")
            if parts[0] not in {"reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"}:
                raise ValueError("Unknown objective type.")
            value = {"type": parts[0]}
            if parts[0] == "collect_n":
                if len(parts) != 3: raise ValueError("Use collect_n:COUNT:badge|powerup|either")
                value.update({"count": int(parts[1]), "target": parts[2]})
            self.snapshot()
            self.doc[field] = value
        elif field == "boss":
            self.snapshot()
            self.doc["boss"] = None if raw.lower() in {"", "none"} else {"id": raw}
        elif field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.get("authored_puzzle", {})
            values = authored.get(section, {})
            if not isinstance(values, dict) or name not in values:
                raise ValueError(f"{field!r} is not present in the imported mechanic data.")
            original = values[name]
            if isinstance(original, bool):
                if raw.lower() not in {"true", "false"}:
                    raise ValueError("Boolean mechanic settings accept true or false.")
                value = raw.lower() == "true"
            elif isinstance(original, int) and not isinstance(original, bool):
                value = int(raw)
            elif isinstance(original, float):
                value = float(raw)
            elif isinstance(original, (dict, list)):
                value = json.loads(raw)
                if isinstance(original, dict) and not isinstance(value, dict):
                    raise ValueError("This mechanic setting must remain a JSON object.")
                if isinstance(original, list) and not isinstance(value, list):
                    raise ValueError("This mechanic setting must remain a JSON array.")
            else:
                value = raw
            self.snapshot()
            values[name] = value
        elif field.startswith("background.") and field.split(".", 1)[1] in {"top", "bottom"}:
            colour = raw.strip()
            if not colour.startswith("#") or len(colour) not in {4, 7}: raise ValueError("Use a hex colour such as #0b7189.")
            pygame.Color(colour)
            self.snapshot()
            self._required_doc_value("background")[field.split(".", 1)[1]] = colour
        elif field.startswith("theme.") and field.split(".", 1)[1] in {"terrain", "trim", "accent", "detail", "style"}:
            subfield = field.split(".", 1)[1]
            if subfield == "style" and raw not in {"coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"}:
                raise ValueError("Unknown theme style.")
            if subfield != "style":
                if not raw.startswith("#") or len(raw) not in {4, 7}: raise ValueError("Use a hex colour such as #a94f54.")
                pygame.Color(raw)
            self.snapshot()
            self._required_doc_value("theme")[subfield] = raw
        else:
            raise ValueError("Editable fields: name, author, description, realm, width, height, objective, boss, background.top/bottom, theme.terrain/trim/accent/detail/style.")
        self.message = f"Updated level {field}"

    def playtest(self, *, from_cursor: bool = False) -> None:
        """Run the real Game and Renderer in this window without touching campaign stores."""
        issues = validate_level(self.doc)
        errors = [issue for issue in issues if issue.severity == "error"]
        if errors:
            first = errors[0]
            self.message = f"Play-test blocked: {first.message}"
            self.selected = self._selection_for_issue(first.object_id)
            self.selected_items = {self.selected} if self.selected else set()
            return
        from ..config import WINDOW_HEIGHT, WINDOW_WIDTH, TARGET_FPS
        from ..game import Game
        from ..renderer import Renderer

        try:
            world = to_campaign_level(self.doc)
            game = Game(
                custom_level=world,
                custom_objective=self.doc.get("objective", {"type": "reach_exit"}),
            )
        except (ValueError, TypeError, KeyError) as error:
            self.message = f"Play-test could not start: {error}"
            return

        if from_cursor:
            position = self.cursor_world
            if self.selected and self.selected[0] == "collectibles":
                item = self.doc.get("collectibles", [])[self.selected[1]]
                if item.get("kind") == "checkpoint":
                    position = (float(item["x"]), float(item["y"]))
            game.player.x, game.player.y = position
            game.player.vx = game.player.vy = 0.0
            game.camera.follow(game.player, game.partner)

        editor_window_size = self.screen.get_size()
        logical = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        renderer = Renderer()
        clock = pygame.time.Clock()
        game.input.release_all()
        self.message = "Play-test · Esc returns to editor"
        playing = True
        while playing and self.running and not game.level_complete:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    playing = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        playing = False
                    else:
                        game.input.press_key(pygame.key.name(event.key))
                elif event.type == pygame.KEYUP:
                    game.input.release_key(pygame.key.name(event.key))
                elif event.type == pygame.WINDOWFOCUSLOST:
                    game.input.release_all()
            dt = min(clock.tick(TARGET_FPS) / 1000.0, 1.0 / 15.0)
            if playing:
                game.update(dt)
                renderer.draw(logical, game)
                self.screen = pygame.display.get_surface() or self.screen
                window_size = self.screen.get_size()
                scaled = pygame.transform.smoothscale(logical, window_size)
                self.screen.blit(scaled, (0, 0))
                pygame.display.flip()
        game.stop()
        self.screen = pygame.display.set_mode(editor_window_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.message = (
            "Play-test complete · campaign progress was not changed"
            if game.level_complete else "Returned from play-test · editor state restored"
        )

    def fix_boss_arena(self) -> bool:
        """Widen the last solid platform, or create one, for the selected boss."""
        boss = self.doc.get("boss")
        if not isinstance(boss, dict):
            self.message = "Choose a supported boss before fixing its arena."
            return False
        definition = BOSS_DEFINITIONS.get(boss.get("id"))
        if definition is None:
            self.message = "The selected boss has no supported arena definition."
            return False
        required_width = float(definition.width) + 40.0
        if required_width > float(self._required_doc_value("width")):
            self.message = "The world is too narrow for this boss arena."
            return False
        platform = next((item for item in reversed(self._required_doc_value("platforms"))
                         if not item.get("one_way", False)), None)
        if platform is not None and float(platform.get("w", 0)) > float(definition.width):
            self.message = "The boss arena platform is already wide enough."
            return False
        self.snapshot()
        if platform is None:
            platform = {
                "id": self._unique_id("platform"),
                "x": max(0.0, min(
                    float(self._required_doc_value("width")) - required_width,
                    float(self._required_doc_value("exit")["x"]) - required_width,
                )),
                "y": min(480.0, float(self._required_doc_value("height")) - 80.0),
                "w": required_width, "h": 80.0,
                "one_way": False, "angle": 0.0,
            }
            self._required_doc_value("platforms").append(platform)
        else:
            platform["w"] = required_width
            platform["x"] = max(0.0, min(
                float(platform["x"]), float(self._required_doc_value("width")) - required_width
            ))
        self.message = f"Boss arena fixed: last solid platform is now {required_width:g} px wide"
        return True

    def fix_start_onto_platform(self) -> bool:
        """Move the start marker onto the nearest solid platform."""
        platforms = [item for item in self._required_doc_value("platforms")
                     if not item.get("one_way", False) and float(item.get("w", 0)) > 66]
        if not platforms:
            self.message = "Add a solid platform wide enough for the player first."
            return False
        start = self._required_doc_value("start")
        platform = min(platforms, key=lambda item: abs(
            (float(item["x"]) + float(item["w"]) / 2) - float(start["x"])
        ))
        self.snapshot()
        margin = 33.0
        start["x"] = max(float(platform["x"]) + margin,
                         min(float(start["x"]), float(platform["x"]) + float(platform["w"]) - margin))
        start["y"] = float(platform["y"]) - 48.0
        self.selected = ("start", 0)
        self.selected_items = {self.selected}
        self.message = f"Moved player start onto {platform.get('id', 'nearest platform')}"
        return True

    def fix_enemy_platform(self) -> bool:
        """Attach the selected enemy to the nearest authored platform."""
        if not self.selected or self.selected[0] != "enemies":
            self.message = "Select an enemy with a missing platform reference first."
            return False
        enemies = self.doc.get("enemies", [])
        if not 0 <= self.selected[1] < len(enemies):
            return False
        platforms = self._required_doc_value("platforms")
        if not platforms:
            self.message = "Add a platform before attaching an enemy."
            return False
        enemy = enemies[self.selected[1]]
        ex, ey = float(enemy.get("x", 0)), float(enemy.get("y", 0))
        platform = min(platforms, key=lambda item: math.hypot(
            float(item["x"]) + float(item["w"]) / 2 - ex,
            float(item["y"]) - ey,
        ))
        self.snapshot()
        enemy["platform"] = platform["id"]
        self.message = f"Attached {enemy.get('id', 'enemy')} to {platform['id']}"
        return True

    def _selection_for_issue(self, object_id: str | None) -> tuple[str, int] | None:
        if not object_id:
            return None
        for key in (
            "platforms", "hazards", "enemies", "collectibles", "puzzle_devices",
            "movable_objects", "movable_fields", "ecosystem_fields", "current_zones",
            "echo_surfaces", "decorations",
        ):
            for index, item in enumerate(self.doc.get(key, [])):
                if item.get("id") == object_id:
                    return key, index
        # Decorations historically have no persisted IDs; validation uses a
        # stable one-based synthetic ID so their warnings remain actionable.
        if object_id.startswith("decoration-"):
            try:
                index = int(object_id.removeprefix("decoration-")) - 1
            except ValueError:
                index = -1
            if 0 <= index < len(self.doc.get("decorations", [])):
                return "decorations", index
        if object_id == "start":
            return "start", 0
        if object_id == "exit":
            return "exit", 0
        if self.doc.get("boss") and object_id == self.doc.get("boss").get("id"):
            return "boss", 0
        return None

    def select_all(self) -> None:
        candidates = [(key, index) for key in ("platforms", "hazards", "enemies", "collectibles", "decorations")
                      for index in range(len(self.doc.get(key, [])))]
        self.selected_items = set(candidates)
        self.selected = candidates[0] if candidates else None
        self.message = f"Selected {len(candidates)} objects"

    def _selected_reference_ids(self, targets: set[tuple[str, int]]) -> set[str]:
        ids: set[str] = set()
        for key, index in targets:
            items = self.doc.get(key)
            if isinstance(items, list) and 0 <= index < len(items):
                object_id = items[index].get("id") if isinstance(items[index], dict) else None
                if isinstance(object_id, str):
                    ids.add(object_id)
            elif key == "boss" and self.doc.get("boss"):
                boss_id = self.doc["boss"].get("id")
                if isinstance(boss_id, str):
                    ids.add(boss_id)
        return ids

    def _reference_dependents(self, target_ids: set[str]) -> list[str]:
        references: list[str] = []
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        scalar_reference_keys = {"platform", "controller_id", "source_id", "object_id", "deviceId"}
        list_reference_keys = {"object_ids"}
        dependency_keys = {"requires"}

        def visit(value: object, path: str = "", parent_key: str = "") -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    child_path = f"{path}.{key}" if path else key
                    if key in scalar_reference_keys and isinstance(child, str) and child in reference_ids:
                        references.append(child_path)
                    elif key in list_reference_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, str) and entry in reference_ids:
                                references.append(f"{child_path}[{index}]")
                    elif key in dependency_keys and isinstance(child, list):
                        for index, entry in enumerate(child):
                            if isinstance(entry, dict) and entry.get("id") in reference_ids:
                                references.append(f"{child_path}[{index}].id")
                    visit(child, child_path, key)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    visit(child, f"{path}[{index}]", parent_key)

        for key, value in self.doc.items():
            if key not in {"platforms", "hazards", "enemies", "collectibles", "decorations",
                           "puzzle_devices", "movable_objects", "movable_fields", "current_zones",
                           "ecosystem_fields", "light_network"}:
                continue
            visit(value, key)
        return sorted(set(references))

    def _detach_references(self, target_ids: set[str]) -> None:
        platforms = self.doc.get("platforms", [])
        fallback = next((item.get("id") for item in platforms
                         if isinstance(item, dict) and item.get("id") not in target_ids), "")
        reference_ids = target_ids | {f"object:{item}" for item in target_ids}
        for enemy in self.doc.get("enemies", []):
            if isinstance(enemy, dict) and enemy.get("platform") in target_ids:
                if fallback:
                    enemy["platform"] = fallback
                else:
                    enemy["__detach_for_delete__"] = True
        self.doc["enemies"] = [
            enemy for enemy in self.doc.get("enemies", [])
            if not enemy.pop("__detach_for_delete__", False)
        ]
        remaining_devices = [
            item.get("id") for item in self.doc.get("puzzle_devices", [])
            if isinstance(item, dict) and item.get("id") not in target_ids
        ]
        retained_fields = []
        for item in self.doc.get("movable_fields", []):
            if not isinstance(item, dict):
                continue
            if item.get("controller_id") in target_ids:
                if not remaining_devices:
                    continue
                item["controller_id"] = remaining_devices[0]
            if isinstance(item.get("object_ids"), list):
                item["object_ids"] = [value for value in item["object_ids"] if value not in target_ids]
                if not item["object_ids"]:
                    continue
            if isinstance(item.get("requires"), list):
                item["requires"] = [
                    requirement for requirement in item["requires"]
                    if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                ]
            retained_fields.append(item)
        self.doc["movable_fields"] = retained_fields
        for collection in ("current_zones", "puzzle_devices", "ecosystem_fields"):
            for item in self.doc.get(collection, []):
                if not isinstance(item, dict):
                    continue
                if item.get("source_id") in target_ids:
                    item["source_id"] = None
                if isinstance(item.get("requires"), list):
                    item["requires"] = [
                        requirement for requirement in item["requires"]
                        if not isinstance(requirement, dict) or requirement.get("id") not in reference_ids
                    ]
        network = self.doc.get("light_network")
        if isinstance(network, dict):
            for section in ("sources", "mirrors", "receivers"):
                network[section] = [
                    item for item in network.get(section, [])
                    if not isinstance(item, dict) or item.get("deviceId") not in target_ids
                ]
            network["obstacles"] = [
                item for item in network.get("obstacles", [])
                if not isinstance(item, dict) or item.get("object_id") not in target_ids
            ]

    def _delete_selection_now(self, targets: set[tuple[str, int]], *, detach: bool = False) -> None:
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            return
        target_ids = self._selected_reference_ids(targets)
        self.snapshot()
        if detach:
            self._detach_references(target_ids)
        if remove_boss:
            self.doc["boss"] = None
        removed_platforms = {self.doc.get(key, [])[index].get("id")
                             for key, index in removable if key == "platforms"}
        for key in {key for key, _ in removable}:
            for _, index in sorted((item for item in removable if item[0] == key),
                                   key=lambda item: item[1], reverse=True):
                self.doc.get(key, []).pop(index)
        if removed_platforms and not detach:
            fallback = self._required_doc_value("platforms")[0]["id"] if self._required_doc_value("platforms") else ""
            for enemy in self.doc.get("enemies", []):
                if enemy.get("platform") in removed_platforms:
                    enemy["platform"] = fallback
        self.message = f"Deleted {len(removable) + int(remove_boss)} object(s)" + (" and detached references" if detach else "")
        self.selected = None
        self.selected_items.clear()
        self.pending_delete_targets.clear()
        self.pending_delete_dependents.clear()
        self.dialog = ""

    def delete_selection(self) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        remove_boss = ("boss", 0) in targets and self.doc.get("boss") is not None
        if not removable and not remove_boss:
            if self.selected:
                self.message = "Start and exit markers cannot be deleted; move or replace them"
            return
        target_ids = self._selected_reference_ids(targets)
        dependents = self._reference_dependents(target_ids)
        if dependents:
            self.pending_delete_targets = targets
            self.pending_delete_dependents = dependents
            self.dialog = "delete_references"
            self.dialog_text = "D detach references and delete · C cancel"
            self.message = "Referenced by: " + ", ".join(dependents[:6])
            return
        self._delete_selection_now(targets)

    def copy_selection(self) -> None:
        self.clipboard = []
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                self.clipboard.append((key, copy.deepcopy(self.doc.get(key, [])[index])))
        if self.clipboard:
            self.message = f"Copied {len(self.clipboard)} object(s)"

    def paste_selection(self) -> None:
        if not self.clipboard:
            return
        self.snapshot()
        self.selected_items.clear()
        for key, original in self.clipboard:
            item = copy.deepcopy(original)
            item["x"] = float(item.get("x", 0)) + self.grid
            item["y"] = float(item.get("y", 0)) + self.grid
            if "id" in item:
                prefix = {"platforms": "platform", "hazards": "hazard",
                          "enemies": "enemy", "collectibles": "collectible"}.get(key, "item")
                item["id"] = self._unique_id(prefix)
            if key == "enemies" and self._required_doc_value("platforms"):
                item["platform"] = min(self._required_doc_value("platforms"), key=lambda p: abs(p["x"] - item["x"]))["id"]
            self.doc.setdefault(key, []).append(item)
            self.selected = (key, len(self.doc.get(key, [])) - 1)
            self.selected_items.add(self.selected)
        self.message = f"Pasted {len(self.selected_items)} object(s)"

    def duplicate_selection(self) -> None:
        self.copy_selection()
        self.paste_selection()

    def _unique_id(self, prefix: str) -> str:
        return self.model.unique_id(prefix)

    def nudge_selection(self, dx: float, dy: float) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        if not targets:
            return
        self.snapshot()
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                item = self.doc.get(key, [])[index]
                item["x"] = float(item.get("x", 0)) + dx
                item["y"] = float(item.get("y", 0)) + dy
            elif key in ("start", "exit"):
                self._required_doc_value(key)["x"] += dx
                self._required_doc_value(key)["y"] += dy

    def cycle_selection(self, *, reverse: bool = False) -> None:
        objects = []
        for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
            objects.extend((key, index, item.get("x", 0)) for index, item in enumerate(self.doc.get(key, [])))
        objects.sort(key=lambda item: item[2])
        if not objects:
            self.selected = None
            return
        current = next((i for i, item in enumerate(objects)
                        if self.selected == (item[0], item[1])), -1)
        current = (current + (-1 if reverse else 1)) % len(objects)
        self.selected = objects[current][:2]
        self.selected_items = {self.selected}

    def _begin_text_dialog(self, mode: str, value: str, field: str = "") -> None:
        self.dialog = mode
        self.dialog_text = value
        self.dialog_field = field
        self.dialog_cursor = len(value)
        self.dialog_anchor = None
        pygame.key.start_text_input()

    def _dialog_selection(self) -> tuple[int, int]:
        if self.dialog_anchor is None:
            return self.dialog_cursor, self.dialog_cursor
        return min(self.dialog_cursor, self.dialog_anchor), max(self.dialog_cursor, self.dialog_anchor)

    def _dialog_insert_text(self, value: str) -> None:
        if not value:
            return
        start, end = self._dialog_selection()
        self.dialog_text = self.dialog_text[:start] + value + self.dialog_text[end:]
        self.dialog_cursor = start + len(value)
        self.dialog_anchor = None

    def _dialog_delete_selection(self) -> bool:
        start, end = self._dialog_selection()
        if start == end:
            return False
        self.dialog_text = self.dialog_text[:start] + self.dialog_text[end:]
        self.dialog_cursor = start
        self.dialog_anchor = None
        return True

    def _dialog_clipboard(self, *, write: bool = False) -> str:
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            if write:
                start, end = self._dialog_selection()
                value = self.dialog_text[start:end]
                pygame.scrap.put(pygame.SCRAP_TEXT, value.encode("utf-8") + b"\\0")
                return value
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if isinstance(raw, bytes):
                return raw.split(b"\\0", 1)[0].decode("utf-8", errors="replace")
        except (pygame.error, AttributeError, OSError):
            return ""
        return ""

    def _dialog_key(self, event: pygame.event.Event) -> bool:
        mods = event.mod
        shift = bool(mods & pygame.KMOD_SHIFT)
        control = bool(mods & pygame.KMOD_CTRL)
        if control and event.key == pygame.K_a:
            self.dialog_anchor = 0
            self.dialog_cursor = len(self.dialog_text)
        elif control and event.key == pygame.K_c:
            self._dialog_clipboard(write=True)
        elif control and event.key == pygame.K_x:
            self._dialog_clipboard(write=True)
            self._dialog_delete_selection()
        elif control and event.key == pygame.K_v:
            self._dialog_insert_text(self._dialog_clipboard())
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_HOME, pygame.K_END):
            if self.dialog_anchor is None and shift:
                self.dialog_anchor = self.dialog_cursor
            if event.key == pygame.K_LEFT:
                self.dialog_cursor = max(0, self.dialog_cursor - (1 if shift or self.dialog_cursor == 0 else 1))
            elif event.key == pygame.K_RIGHT:
                self.dialog_cursor = min(len(self.dialog_text), self.dialog_cursor + 1)
            elif event.key == pygame.K_HOME:
                self.dialog_cursor = 0
            else:
                self.dialog_cursor = len(self.dialog_text)
            if not shift:
                self.dialog_anchor = None
        elif event.key == pygame.K_BACKSPACE:
            if not self._dialog_delete_selection() and self.dialog_cursor:
                self.dialog_text = self.dialog_text[:self.dialog_cursor-1] + self.dialog_text[self.dialog_cursor:]
                self.dialog_cursor -= 1
        elif event.key == pygame.K_DELETE:
            if not self._dialog_delete_selection() and self.dialog_cursor < len(self.dialog_text):
                self.dialog_text = self.dialog_text[:self.dialog_cursor] + self.dialog_text[self.dialog_cursor+1:]
        elif event.key == pygame.K_TAB and self.dialog in {"level_text"}:
            fields = ("name", "author", "description", "realm")
            index = (fields.index(self.dialog_field) + (-1 if shift else 1)) % len(fields)
            self.dialog_field = fields[index]
            self.dialog_text = str(self.doc.get(self.dialog_field, ""))
            self.dialog_cursor = len(self.dialog_text)
            self.dialog_anchor = None
        else:
            return False
        return True

    def open_property_dialog(self) -> None:
        key, index = self.selected
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if not isinstance(item, dict):
            return
        field = "id" if key == "boss" else next(
            (name for name in ("label", "name", "description", "kind", "type", "id")
             if isinstance(item.get(name), str)),
            next((name for name in ("x", "y", "w", "h", "angle", "scale", "kind", "type", "one_way")
                  if name in item), None),
        )
        if field:
            if isinstance(item.get(field), str):
                self._begin_text_dialog("property_text", str(item[field]), field)
            else:
                self.dialog = "property"
                self.dialog_text = f"{field}="

    def place(self, world: tuple[float, float]) -> None:
        x, y = world
        tool = self.tool
        if tool in {"pan", "erase"}:
            return
        if tool in ENEMY_TYPES and not self._required_doc_value("platforms"):
            self.message = "Add a platform before placing an enemy"
            return
        if tool == "select":
            self.selected = self.hit_test(world)
            self.selected_items = {self.selected} if self.selected else set()
            return
        self.snapshot()
        if tool in ("platform", "one_way", "slope"):
            pid = self._unique_id("platform")
            self._required_doc_value("platforms").append({
                "id": pid, "x": x, "y": y, "w": 180, "h": 20,
                "one_way": tool != "platform", "angle": 0.18 if tool == "slope" else 0.0,
            })
            self.selected = ("platforms", len(self._required_doc_value("platforms")) - 1)
        elif tool in ("spikes", "vent"):
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"),
                "kind": tool, "x": x, "y": y, "w": 70, "h": 24 if tool == "spikes" else 60})
            self.selected = ("hazards", len(self.doc.get("hazards", [])) - 1)
        elif tool in ENEMY_TYPES:
            platforms = self._required_doc_value("platforms")
            host = min(platforms, key=lambda p: abs((p["x"] + p["w"]/2) - x))
            self.doc.get("enemies", []).append({"id": self._unique_id("enemy"),
                "type": tool, "x": x, "y": y, "platform": host["id"]})
            self.selected = ("enemies", len(self.doc.get("enemies", [])) - 1)
        elif tool == "magnetic_field":
            devices = self.doc.setdefault("puzzle_devices", [])
            objects = self.doc.setdefault("movable_objects", [])
            if not devices:
                devices.append({"id": self._unique_id("device"), "label": "Magnetic controller", "x": x, "y": y, "initial_state": True, "required": False, "interaction_radius": 112, "requires": []})
            if not objects:
                oid = self._unique_id("movable")
                objects.append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.doc.setdefault("movable_fields", []).append({"id": self._unique_id("field"), "controller_id": devices[0]["id"], "x": x, "y": y, "radius": 180, "strength": 120, "object_ids": [objects[0]["id"]], "stop_radius": 18, "requires": []})
            self.selected = ("movable_fields", len(self.doc.get("movable_fields", [])) - 1)
        elif tool == "movable_object":
            oid = self._unique_id("movable")
            self.doc.setdefault("movable_objects", []).append({"id": oid, "x": x, "y": y, "w": 48, "h": 48, "bounds": [max(0, x-160), x+160, max(0, y-80), y+80], "stops": [], "snap_radius": 34, "field_response_tags": ["attractible", "repellible"]})
            self.selected = ("movable_objects", len(self.doc.get("movable_objects", []))-1)
        elif tool == "movable_stop":
            if not self.selected or self.selected[0] != "movable_objects":
                self.message = "Select a movable object, then click to add a stop"
                return
            obj = self.doc.get("movable_objects", [])[self.selected[1]]
            stops = obj.setdefault("stops", [])
            nearby = next((index for index, stop in enumerate(stops)
                           if len(stop) == 2 and math.hypot(float(stop[0])-x, float(stop[1])-y) <= 14), None)
            if nearby is not None:
                stop = stops.pop(nearby)
                if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                    stops.insert(0, stop)
                    self.message = f"Moved stop {nearby+1} to the start of the route"
                else:
                    self.message = f"Removed stop {nearby+1}"
            else:
                stops.append([float(x), float(y)])
                self.message = f"Added stop {len(stops)} to {obj['id']}"
        elif tool == "current_zone":
            self.doc.setdefault("current_zones", []).append({"id": self._unique_id("current"), "x": x-90, "y": y-50, "w": 180, "h": 100, "flow_x": 80.0, "flow_y": 0.0, "requires": []})
            self.selected = ("current_zones", len(self.doc.get("current_zones", []))-1)
        elif tool == "ecosystem_field":
            self.doc.setdefault("ecosystem_fields", []).append({"id": self._unique_id("eco-field"), "type": "attract", "center": [x, y], "radius": 160.0, "strength": 100.0, "falloff": "linear", "targets": ["attractible"], "enabled": True})
            self.selected = ("ecosystem_fields", len(self.doc.get("ecosystem_fields", []))-1)
        elif tool == "surface_profile":
            self.doc["surface_profile"] = {"waterline_y": y, "holes": []}
            self.selected = ("surface_profile", 0)
        elif tool == "surface_opening":
            profile = self.doc.setdefault("surface_profile", {"waterline_y": y, "holes": []})
            profile.setdefault("holes", []).append({"id": self._unique_id("opening"), "x": x-24, "y": y-8, "w": 48, "h": 16})
            self.selected = ("surface_profile", 0)
        elif tool == "puzzle_device":
            self.doc.setdefault("puzzle_devices", []).append({
                "id": self._unique_id("device"), "label": "Puzzle device",
                "x": x, "y": y, "initial_state": False, "required": True,
                "interaction_radius": 112, "requires": [],
            })
            self.selected = ("puzzle_devices", len(self.doc.get("puzzle_devices", [])) - 1)
        elif tool.startswith("boss:"):
            self.doc["boss"] = {"id": tool.split(":", 1)[1]}
            self.selected = ("boss", 0)
        elif tool in ("start", "exit"):
            self.doc[tool] = ({"x": x, "y": y} if tool == "start"
                              else {"x": x, "y": y, "w": 70, "h": 90})
            self.selected = (tool, 0)
        elif tool in ("sea-berry", "golden-krill", "bubble-shell", "double-shot"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": "powerup", "power_up": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool in ("life", "checkpoint", "badge"):
            self.doc.get("collectibles", []).append({"id": self._unique_id("collectible"),
                "kind": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc.get("collectibles", [])) - 1)
        elif tool.startswith("decoration:"):
            kind = tool.split(":", 1)[1]
            self.doc.get("decorations", []).append({"kind": kind, "x": x, "y": y, "scale": 1.0})
            self.selected = ("decorations", len(self.doc.get("decorations", [])) - 1)
        if self.selected is not None:
            self.selected_items = {self.selected}

    def resize_handle_at(self, pos: tuple[int, int]) -> str | None:
        if not self.selected: return None
        key, index = self.selected
        bounds = self.object_bounds(key, index)
        if not bounds or not (key == "exit" or key in {"platforms", "hazards"}): return None
        left = SIDEBAR + (bounds.left-self.camera_x)*self.zoom
        right = SIDEBAR + (bounds.right-self.camera_x)*self.zoom
        top = 42 + (bounds.top-self.camera_y)*self.zoom
        bottom = 42 + (bounds.bottom-self.camera_y)*self.zoom
        points = {
            "nw": (left, top), "n": ((left+right)/2, top), "ne": (right, top),
            "e": (right, (top+bottom)/2), "se": (right, bottom),
            "s": ((left+right)/2, bottom), "sw": (left, bottom), "w": (left, (top+bottom)/2),
        }
        if key == "platforms":
            points["rotate"] = ((left+right)/2, top-20)
        return next((name for name, point in points.items()
                     if abs(pos[0]-point[0]) <= 7 and abs(pos[1]-point[1]) <= 7), None)

    def _apply_resize(self, world: tuple[float, float]) -> None:
        if not self.resize_state: return
        (key, index), handle, original, origin = self.resize_state
        dx, dy = world[0]-origin[0], world[1]-origin[1]
        if not (dx or dy): return
        if not self.resize_snapshotted:
            self.snapshot()
            self.resize_snapshotted = True
        item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
        if handle == "rotate":
            centre = (original.x+original.width/2, original.y+original.height/2)
            start_angle = math.atan2(origin[1]-centre[1], origin[0]-centre[0])
            current_angle = math.atan2(world[1]-centre[1], world[0]-centre[0])
            angle = float(item.get("angle", 0.0)) + current_angle - start_angle
            if not (pygame.key.get_mods() & pygame.KMOD_SHIFT):
                angle = round(angle / math.radians(5)) * math.radians(5)
            item["angle"] = angle
            return
        left, top, width, height = original.x, original.y, original.width, original.height
        if "w" in handle: left += dx; width -= dx
        if "e" in handle: width += dx
        if "n" in handle: top += dy; height -= dy
        if "s" in handle: height += dy
        if width < self.grid:
            if "w" in handle: left -= self.grid-width
            width = self.grid
        if height < self.grid:
            if "n" in handle: top -= self.grid-height
            height = self.grid
        item.update({"x": left, "y": top, "w": width, "h": height})

    def object_bounds(self, key: str, index: int) -> pygame.Rect | None:
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            if index >= len(devices): return None
            item = devices[index]
        elif key in {"movable_fields", "ecosystem_fields"}:
            fields = self.doc.get(key, [])
            if index >= len(fields): return None
            item = fields[index]
            radius = float(item.get("radius", 0))
            cx, cy = item.get("center", (item.get("x", 0), item.get("y", 0)))
            return pygame.Rect(round(float(cx) - radius), round(float(cy) - radius),
                               max(1, round(radius * 2)), max(1, round(radius * 2)))
        elif key == "echo_surfaces":
            surfaces = self.doc.get("echo_surfaces", [])
            if index >= len(surfaces): return None
            item = surfaces[index]
            return pygame.Rect(round(float(item["x"])), round(float(item["y"])),
                               max(1, round(float(item["w"]))), max(1, round(float(item["h"]))))
        elif key == "movable_objects":
            objects = self.doc.get("movable_objects", [])
            if index >= len(objects): return None
            item = objects[index]
            return pygame.Rect(
                round(float(item["x"]) - float(item.get("w", 32)) / 2),
                round(float(item["y"]) - float(item.get("h", 32)) / 2),
                max(1, round(float(item.get("w", 32)))),
                max(1, round(float(item.get("h", 32)))),
            )
        elif isinstance(self.doc.get(key), list):
            if index >= len(self.doc.get(key, [])): return None
            item = self.doc.get(key, [])[index]
        elif key in ("start", "exit"): item = self._required_doc_value(key)
        elif key == "boss" and self.doc.get("boss"):
            return pygame.Rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
        else: return None
        width = item.get("w", 32 if key == "enemies" else 24)
        height = item.get("h", 24)
        if key == "decorations": width = height = 48 * item.get("scale", 1.0)
        return pygame.Rect(item["x"], item["y"], max(1, width), max(1, height))

    def align_selection(self, mode: str) -> None:
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        targets = [target for target in targets if target[0] != "boss"]
        bounds = [(target, self.object_bounds(*target)) for target in targets]
        bounds = [(target, rect) for target, rect in bounds if rect]
        if len(bounds) < 2: self.message = "Select at least two objects to align"; return
        self.snapshot()
        lefts, rights = [r.left for _, r in bounds], [r.right for _, r in bounds]
        tops, bottoms = [r.top for _, r in bounds], [r.bottom for _, r in bounds]
        for (key, index), rect in bounds:
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            if mode == "left": item["x"] = min(lefts)
            elif mode == "right": item["x"] = max(rights) - rect.width
            elif mode == "top": item["y"] = min(tops)
            elif mode == "bottom": item["y"] = max(bottoms) - rect.height
            elif mode == "center-x": item["x"] = (min(lefts)+max(rights))/2 - rect.width/2
            elif mode == "center-y": item["y"] = (min(tops)+max(bottoms))/2 - rect.height/2
        self.message = f"Aligned selection: {mode}"

    def distribute_selection(self, axis: str = "x") -> None:
        targets = [target for target in (self.selected_items or ({self.selected} if self.selected else set()))
                   if target[0] != "boss" and self.object_bounds(*target) is not None]
        targets.sort(key=lambda target: self.object_bounds(*target).centerx if axis == "x" else self.object_bounds(*target).centery)
        if len(targets) < 3: self.message = "Select at least three objects to distribute"; return
        rects = [self.object_bounds(*target) for target in targets]
        if any(rect is None for rect in rects): return
        self.snapshot()
        first = rects[0].centerx if axis == "x" else rects[0].centery
        last = rects[-1].centerx if axis == "x" else rects[-1].centery
        step = (last-first)/(len(rects)-1)
        for i, (key, index) in enumerate(targets[1:-1], 1):
            item = self.doc.get(key, [])[index] if isinstance(self.doc.get(key), list) else self.doc.get(key, {})
            extent = rects[i].width if axis == "x" else rects[i].height
            item["x" if axis == "x" else "y"] = first + step*i - extent/2
        self.message = "Distributed selection horizontally" if axis == "x" else "Distributed selection vertically"

    def place_rectangle(self, start: tuple[float, float], end: tuple[float, float]) -> None:
        left, right = sorted((start[0], end[0]))
        top, bottom = sorted((start[1], end[1]))
        width, height = max(self.grid, right-left), max(self.grid, bottom-top)
        self.snapshot()
        if self.tool in {"platform", "one_way", "slope"}:
            self._required_doc_value("platforms").append({"id": self._unique_id("platform"), "x": left, "y": top,
                "w": width, "h": height, "one_way": self.tool != "platform",
                "angle": 0.18 if self.tool == "slope" else 0.0})
            self.selected = ("platforms", len(self._required_doc_value("platforms"))-1)
        elif self.tool in {"spikes", "vent"}:
            self.doc.get("hazards", []).append({"id": self._unique_id("hazard"), "kind": self.tool,
                "x": left, "y": top, "w": width, "h": height})
            self.selected = ("hazards", len(self.doc.get("hazards", []))-1)
        elif self.tool == "exit":
            self.doc["exit"] = {"x": left, "y": top, "w": width, "h": height}
            self.selected = ("exit", 0)
        self.selected_items = {self.selected} if self.selected else set()

    def hit_test(self, point: tuple[float, float]) -> tuple[str, int] | None:
        if self._document_errors():
            return None
        x, y = point
        movable_fields = self.doc.get("movable_fields", [])
        for i in range(len(movable_fields) - 1, -1, -1):
            item = movable_fields[i]
            if math.hypot(x - float(item.get("x", 0)), y - float(item.get("y", 0))) <= 14:
                return "movable_fields", i
        current_zones = self.doc.get("current_zones", [])
        for i in range(len(current_zones) - 1, -1, -1):
            item = current_zones[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return "current_zones", i
        echo_surfaces = self.doc.get("echo_surfaces", [])
        for i in range(len(echo_surfaces) - 1, -1, -1):
            item = echo_surfaces[i]
            if (float(item["x"]) <= x <= float(item["x"]) + float(item["w"])
                    and float(item["y"]) <= y <= float(item["y"]) + float(item["h"])):
                return "echo_surfaces", i
        ecosystem_fields = self.doc.get("ecosystem_fields", [])
        for i in range(len(ecosystem_fields) - 1, -1, -1):
            item = ecosystem_fields[i]
            centre = item.get("center", (0, 0))
            if math.hypot(x - float(centre[0]), y - float(centre[1])) <= 14:
                return "ecosystem_fields", i
        movable_objects = self.doc.get("movable_objects", [])
        for i in range(len(movable_objects) - 1, -1, -1):
            item = movable_objects[i]
            if abs(x - float(item.get("x", 0))) <= max(16, float(item.get("w", 32)) / 2) and abs(y - float(item.get("y", 0))) <= max(16, float(item.get("h", 32)) / 2):
                return "movable_objects", i
        authored_devices = self.doc.get("authored_puzzle", {}).get("devices", [])
        for i in range(len(authored_devices) - 1, -1, -1):
            device = authored_devices[i]
            if abs(x - float(device.get("x", 0))) <= 14 and abs(y - float(device.get("y", 0))) <= 14:
                return "authored_puzzle_devices", i
        for key in ("puzzle_devices", "collectibles", "enemies", "hazards", "platforms"):
            items = self.doc.get(key, [])
            for i in range(len(items) - 1, -1, -1):
                obj = items[i]
                ox, oy = obj["x"], obj["y"]
                w, h = obj.get("w", 38), obj.get("h", 28)
                if ox <= x <= ox + w and oy <= y <= oy + h:
                    return key, i
        if abs(x - self._required_doc_value("start")["x"]) < 24 and abs(y - self._required_doc_value("start")["y"]) < 24:
            return "start", 0
        exit_box = self._required_doc_value("exit")
        if exit_box["x"] <= x <= exit_box["x"] + exit_box["w"] and exit_box["y"] <= y <= exit_box["y"] + exit_box["h"]:
            return "exit", 0
        if self.doc.get("boss") and max(0, self._required_doc_value("width")-100) <= x <= self._required_doc_value("width")-52 and 400 <= y <= 448:
            return "boss", 0
        for i in range(len(self.doc.get("decorations", [])) - 1, -1, -1):
            item = self.doc.get("decorations", [])[i]
            extent = 24 * item.get("scale", 1)
            if abs(x - item["x"]) < extent and abs(y - item["y"]) < extent:
                return "decorations", i
        return None

    def draw(self) -> None:
        errors = self._document_errors()
        if errors:
            self._draw_document_error_screen(errors)
            return
        self.screen.fill((15, 27, 43))
        sw, sh = self.screen.get_size()
        canvas = pygame.Rect(SIDEBAR, 42, sw - SIDEBAR - INSPECTOR, sh - STATUS - 42)
        pygame.draw.rect(self.screen, (19, 51, 70), canvas)
        pygame.draw.rect(self.screen, (35, 44, 58), (0, 0, sw, 42))
        menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
        for name, x in menu_positions.items():
            active = self.menu_open == name
            if active: pygame.draw.rect(self.screen, (54, 105, 130), (x-5, 7, 54, 28), border_radius=4)
            self.screen.blit(self.font.render(name, True, (235, 242, 247)), (x, 13))
        pygame.draw.rect(self.screen, (27, 37, 52), (0, 42, SIDEBAR, sh - STATUS - 42))
        pygame.draw.rect(self.screen, (27, 37, 52), (sw - INSPECTOR, 42, INSPECTOR, sh - STATUS - 42))
        search_rect = pygame.Rect(8, 48, SIDEBAR - 16, 25)
        pygame.draw.rect(self.screen, (10, 18, 29), search_rect, border_radius=4)
        pygame.draw.rect(
            self.screen, (255, 218, 92) if self.palette_search_focus else (76, 105, 126),
            search_rect, 2 if self.palette_search_focus else 1, border_radius=4,
        )
        search_label = self.palette_search or ("Type to filter…" if self.palette_search_focus else "Search palette…")
        search_surface = self.small.render(search_label[:24], True, (245, 248, 250))
        self.screen.blit(search_surface, (14, 54))
        if self.palette_search_focus:
            caret_x = min(search_rect.right - 5, 16 + search_surface.get_width())
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, 53), (caret_x, 68), 2)
        group_names = ("Select", "Terrain", "Hazards", "Enemies", "Items", "Decor", "Markers", "Boss")
        self.screen.blit(self.small.render(f"{self.palette_group + 1}/8 {group_names[self.palette_group]} · 1–8 groups", True, (160, 205, 220)), (10, 78))
        self.screen.set_clip(pygame.Rect(0, 100, SIDEBAR, sh - STATUS - 100))
        palette_entries = self.filtered_palette()
        for i, (label, tool) in enumerate(palette_entries):
            y = 104 + i * 27 - self.palette_scroll
            if y < 46 or y > sh - STATUS - 24:
                continue
            active = tool == self.tool
            rect = pygame.Rect(8, y, SIDEBAR - 16, 24)
            pygame.draw.rect(self.screen, (54, 105, 130) if active else (38, 55, 73), rect, border_radius=4)
            if tool == self.palette_focus_tool:
                pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=4)
            icon = self.palette_icon(tool)
            self.screen.blit(pygame.transform.smoothscale(icon, (round(22*self.ui_scale), round(22*self.ui_scale))), (10, y + 1))
            self.screen.blit(self.small.render(label, True, (245, 248, 250)), (38, y + 5))
        self.screen.set_clip(None)
        if self.hovered_tool and pygame.time.get_ticks()-self.hover_started >= 500:
            label = next((name for name, tool in PALETTE if tool == self.hovered_tool), self.hovered_tool)
            mouse_x, mouse_y = pygame.mouse.get_pos()
            tip = self.small.render(f"{label} · {self.hovered_tool}", True, (245, 248, 250))
            tip_rect = tip.get_rect(topleft=(min(sw-220, mouse_x+12), min(sh-40, mouse_y+12)))
            pygame.draw.rect(self.screen, (12, 22, 36), tip_rect.inflate(12, 8), border_radius=4)
            self.screen.blit(tip, tip_rect)
        self._draw_world(canvas)
        self._draw_inspector(sw, sh)
        self._draw_layer_panel(sw, sh)
        issues = validate_level(self.doc)
        errors = sum(i.severity == "error" for i in issues)
        warnings = sum(i.severity == "warning" for i in issues)
        status = f"{self.message}    Zoom {self.zoom:.1f}×    Grid {self.grid}    Errors {errors} / Warnings {warnings}"
        pygame.draw.rect(self.screen, (10, 17, 28), (0, sh - STATUS, sw, STATUS))
        self.screen.blit(self.small.render(status[:180], True, (215, 225, 233)), (10, sh - STATUS + 7))
        if self.dialog:
            self._draw_dialog(sw, sh)
        if self.help_open:
            self._draw_help(sw, sh)
        if self.context_open:
            actions = self._context_actions()
            x, y = self.context_pos
            context_height = len(actions) * 25 + 8
            rect = pygame.Rect(min(sw-170, x), min(sh-context_height-6, y), 160, context_height)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(actions):
                row_y = rect.y+4+index*25
                if index == self.context_index:
                    focus_rect = pygame.Rect(rect.x+4, row_y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, row_y+5))
        if self.menu_open:
            items = self._menu_definitions()[self.menu_open]
            menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
            rect = pygame.Rect(menu_positions[self.menu_open]-5, 42, 190, len(items)*25+8)
            pygame.draw.rect(self.screen, (20, 33, 50), rect, border_radius=5)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=5)
            for index, (label, _) in enumerate(items):
                y = rect.y+4+index*25
                if index == self.menu_index:
                    focus_rect = pygame.Rect(rect.x+4, y, rect.width-8, 23)
                    pygame.draw.rect(self.screen, (54, 105, 130), focus_rect, border_radius=3)
                    pygame.draw.rect(self.screen, (255, 220, 135), focus_rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label, True, (242, 247, 250)), (rect.x+10, y+5))
        pygame.display.flip()

    def _draw_world(self, canvas: pygame.Rect) -> None:
        top = pygame.Color(self._required_doc_value("background")["top"])
        bottom = pygame.Color(self._required_doc_value("background")["bottom"])
        for y in range(canvas.height):
            t = y / max(1, canvas.height)
            colour = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3))
            pygame.draw.line(self.screen, colour, (canvas.left, canvas.top+y), (canvas.right, canvas.top+y))
        def screen_rect(x, y, w, h):
            return pygame.Rect(round(canvas.left + (x-self.camera_x)*self.zoom),
                               round(canvas.top + (y-self.camera_y)*self.zoom),
                               max(1, round(w*self.zoom)), max(1, round(h*self.zoom)))
        if self.show_grid and self.zoom >= .35:
            step = max(10, self.grid)
            first = int(self.camera_x // step) * step
            for x in range(first, int(self.camera_x + canvas.width/self.zoom) + step, step):
                sx = round(canvas.left + (x-self.camera_x)*self.zoom)
                pygame.draw.line(self.screen, (55, 94, 108), (sx, canvas.top), (sx, canvas.bottom), 1)
            first_y = int(self.camera_y // step) * step
            for y in range(first_y, int(self.camera_y + canvas.height/self.zoom) + step, step):
                sy = round(canvas.top + (y-self.camera_y)*self.zoom)
                if canvas.top <= sy <= canvas.bottom:
                    pygame.draw.line(self.screen, (55, 94, 108), (canvas.left, sy), (canvas.right, sy), 1)
        for i, p in enumerate(self._required_doc_value("platforms")):
            rect = screen_rect(p["x"], p["y"], p["w"], p["h"])
            colour = (185, 102, 91) if not p.get("one_way") else (237, 177, 108)
            angle = float(p.get("angle", 0.0))
            if abs(angle) > 0.001:
                cx, cy = rect.center
                half_w, half_h = rect.width/2, rect.height/2
                corners = [(-half_w,-half_h),(half_w,-half_h),(half_w,half_h),(-half_w,half_h)]
                points = [(round(cx+dx*math.cos(angle)-dy*math.sin(angle)),
                           round(cy+dx*math.sin(angle)+dy*math.cos(angle))) for dx,dy in corners]
                pygame.draw.polygon(self.screen, colour, points)
            else:
                pygame.draw.rect(self.screen, colour, rect, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(p["id"], True, (245, 240, 200)), (rect.x+4, rect.y-15))
            if self.selected == ("platforms", i) or ("platforms", i) in self.selected_items:
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, h in enumerate(self.doc.get("hazards", [])):
            rect = screen_rect(h["x"], h["y"], h["w"], h["h"])
            pygame.draw.rect(self.screen, (240, 91, 93), rect)
            if self.selected == ("hazards", i) or ("hazards", i) in self.selected_items: pygame.draw.rect(self.screen, (255,255,255), rect, 2)
        for i, e in enumerate(self.doc.get("enemies", [])):
            rect = screen_rect(e["x"], e["y"], 32, 24)
            if e["type"] not in self.enemy_preview_cache:
                try: self.enemy_preview_cache[e["type"]] = self.enemy_sprite_loader.preview(e["type"], 36)
                except (OSError, pygame.error, RuntimeError): self.enemy_preview_cache[e["type"]] = None
            sprite = self.enemy_preview_cache[e["type"]]
            if sprite is not None:
                self.screen.blit(sprite, sprite.get_rect(center=rect.center))
            else:
                pygame.draw.ellipse(self.screen, (226, 124, 111), rect)
                self.screen.blit(self.small.render(e["type"][:3], True, (20, 25, 30)), rect.topleft)
            if ("enemies", i) in self.selected_items or self.selected == ("enemies", i): pygame.draw.ellipse(self.screen, (255,255,255), rect, 2)
            if self.show_overlays:
                host = next((platform for platform in self._required_doc_value("platforms") if platform["id"] == e.get("platform")), None)
                if host:
                    y_line = rect.centery
                    pygame.draw.line(self.screen, (255, 235, 155), (round(canvas.left+(host["x"]-self.camera_x)*self.zoom), y_line), (round(canvas.left+(host["x"]+host["w"]-self.camera_x)*self.zoom), y_line), 1)
        for i, item in enumerate(self.doc.get("movable_objects", [])):
            pos = screen_rect(float(item["x"]) - float(item.get("w", 32)) / 2,
                              float(item["y"]) - float(item.get("h", 32)) / 2,
                              float(item.get("w", 32)), float(item.get("h", 32)))
            pygame.draw.rect(self.screen, (183, 142, 235), pos, border_radius=5)
            pygame.draw.rect(self.screen, (238, 224, 255), pos, 2, border_radius=5)
            for stop in item.get("stops", []):
                if len(stop) == 2:
                    stop_pos = screen_rect(float(stop[0]) - 4, float(stop[1]) - 4, 8, 8)
                    pygame.draw.circle(self.screen, (226, 190, 255), stop_pos.center, max(3, stop_pos.width // 2), 1)
                    pygame.draw.line(self.screen, (161, 130, 205), pos.center, stop_pos.center, 1)
            if ("movable_objects", i) in self.selected_items or self.selected == ("movable_objects", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=6)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(item.get("id", "movable"))[:18], True, (230, 210, 255)), (pos.right + 3, pos.top))
        for i, field in enumerate(self.doc.get("movable_fields", [])):
            centre = screen_rect(float(field["x"]) - 4, float(field["y"]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (183, 132, 255), centre, radius, 1)
            pygame.draw.circle(self.screen, (225, 203, 255), centre, max(4, round(5 * self.zoom)), 2)
            if ("movable_fields", i) in self.selected_items or self.selected == ("movable_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, zone in enumerate(self.doc.get("current_zones", [])):
            rect = screen_rect(float(zone["x"]), float(zone["y"]), float(zone["w"]), float(zone["h"]))
            pygame.draw.rect(self.screen, (82, 170, 230), rect, 2, border_radius=4)
            if ("current_zones", i) in self.selected_items or self.selected == ("current_zones", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=4)
            if self.show_overlays:
                self.screen.blit(self.small.render(str(zone.get("id", "current"))[:18], True, (170, 220, 255)), (rect.x + 3, rect.y + 3))
        profile = self.doc.get("surface_profile")
        if isinstance(profile, dict):
            waterline = screen_rect(0, float(profile.get("waterline_y", 0)), float(self._required_doc_value("width")), 2)
            pygame.draw.line(self.screen, (95, 220, 235), waterline.topleft, waterline.topright, 2)
            for hole in profile.get("holes", []):
                opening = screen_rect(float(hole.get("x", 0)), float(hole.get("y", 0)), float(hole.get("w", 0)), float(hole.get("h", 0)))
                pygame.draw.rect(self.screen, (255, 220, 130), opening, 2)
                if self.show_overlays:
                    self.screen.blit(self.small.render(str(hole.get("id", "opening")), True, (255, 220, 130)), opening.topleft)
        for i, surface in enumerate(self.doc.get("echo_surfaces", [])):
            rect = screen_rect(float(surface["x"]), float(surface["y"]), float(surface["w"]), float(surface["h"]))
            pygame.draw.rect(self.screen, (180, 155, 225), rect, 2)
            if ("echo_surfaces", i) in self.selected_items or self.selected == ("echo_surfaces", i):
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, field in enumerate(self.doc.get("ecosystem_fields", [])):
            centre = screen_rect(float(field["center"][0]) - 4, float(field["center"][1]) - 4, 8, 8).center
            radius = max(2, round(float(field.get("radius", 0)) * self.zoom))
            pygame.draw.circle(self.screen, (95, 220, 195), centre, radius, 1)
            pygame.draw.circle(self.screen, (180, 255, 232), centre, max(4, round(5 * self.zoom)), 2)
            if ("ecosystem_fields", i) in self.selected_items or self.selected == ("ecosystem_fields", i):
                pygame.draw.circle(self.screen, (255, 255, 255), centre, max(8, round(9 * self.zoom)), 2)
        for i, device in enumerate(self.doc.get("puzzle_devices", [])):
            pos = screen_rect(device["x"] - 10, device["y"] - 10, 20, 20)
            pygame.draw.circle(self.screen, (104, 221, 235), pos.center, max(6, pos.width // 2), 3)
            pygame.draw.circle(self.screen, (235, 248, 255), pos.center, max(2, pos.width // 5))
            if ("puzzle_devices", i) in self.selected_items or self.selected == ("puzzle_devices", i):
                pygame.draw.circle(self.screen, (255, 255, 255), pos.center, max(9, pos.width // 2 + 3), 2)
            if self.show_overlays:
                self.screen.blit(self.small.render(device.get("label", device["id"])[:18], True, (205, 240, 250)), (pos.right + 3, pos.top))
        # Imported campaign devices use a distinct amber marker: these are
        # editable authored inventory records, not generic runtime switches.
        for i, device in enumerate(self.doc.get("authored_puzzle", {}).get("devices", [])):
            pos = screen_rect(float(device.get("x", 0)) - 9, float(device.get("y", 0)) - 9, 18, 18)
            pygame.draw.rect(self.screen, (238, 174, 76), pos, 2, border_radius=3)
            pygame.draw.circle(self.screen, (255, 224, 160), pos.center, max(2, pos.width // 5))
            if ("authored_puzzle_devices", i) in self.selected_items or self.selected == ("authored_puzzle_devices", i):
                pygame.draw.rect(self.screen, (255, 255, 255), pos.inflate(8, 8), 2, border_radius=4)
            if self.show_overlays:
                label = device.get("label", device.get("id", "device"))
                self.screen.blit(self.small.render(str(label)[:18], True, (255, 215, 150)), (pos.right + 3, pos.top))
        for i, c in enumerate(self.doc.get("collectibles", [])):
            pos = screen_rect(c["x"], c["y"], 24, 24)
            pygame.draw.circle(self.screen, (255, 218, 112), pos.center, max(5, pos.width//2))
            if ("collectibles", i) in self.selected_items or self.selected == ("collectibles", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(6, pos.width//2), 2)
        for i, d in enumerate(self.doc.get("decorations", [])):
            pos = screen_rect(d["x"], d["y"], 18, 24)
            pygame.draw.circle(self.screen, (82, 191, 157), pos.center, max(4, pos.width//2))
            if ("decorations", i) in self.selected_items or self.selected == ("decorations", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(5, pos.width//2), 2)
        start = screen_rect(self._required_doc_value("start")["x"], self._required_doc_value("start")["y"], 18, 26)
        pygame.draw.polygon(self.screen, (245, 245, 245), [start.topleft, (start.left+start.width, start.top+6), (start.left, start.bottom)])
        ex = self._required_doc_value("exit")
        pygame.draw.rect(self.screen, (114, 221, 193), screen_rect(ex["x"], ex["y"], ex["w"], ex["h"]), 2)
        boss = self.doc.get("boss")
        if boss:
            boss_id = boss.get("id", "")
            if boss_id not in self.boss_preview_cache:
                try: self.boss_preview_cache[boss_id] = self.boss_sprite_loader.preview(boss_id, 64)
                except (OSError, pygame.error, RuntimeError): self.boss_preview_cache[boss_id] = None
            sprite = self.boss_preview_cache[boss_id]
            boss_pos = screen_rect(max(0, self._required_doc_value("width")-100), 400, 48, 48)
            if sprite is not None: self.screen.blit(sprite, sprite.get_rect(center=boss_pos.center))
            else: pygame.draw.circle(self.screen, (173, 125, 218), boss_pos.center, 20, 3)
        if self.selected:
            selected_bounds = self.object_bounds(*self.selected)
            if selected_bounds and (self.selected[0] == "exit" or self.selected[0] in {"platforms", "hazards"}):
                left = canvas.left + (selected_bounds.left-self.camera_x)*self.zoom
                right = canvas.left + (selected_bounds.right-self.camera_x)*self.zoom
                top = canvas.top + (selected_bounds.top-self.camera_y)*self.zoom
                bottom = canvas.top + (selected_bounds.bottom-self.camera_y)*self.zoom
                handle_points = [(left,top),((left+right)/2,top),(right,top),(right,(top+bottom)/2),
                                 (right,bottom),((left+right)/2,bottom),(left,bottom),(left,(top+bottom)/2)]
                for hx, hy in handle_points:
                    pygame.draw.rect(self.screen, (250,250,250), pygame.Rect(hx-4,hy-4,8,8))
                if self.selected[0] == "platforms":
                    pygame.draw.circle(self.screen, (255, 215, 120), (round((left+right)/2), round(top-20)), 5)
        if self.placement_start and self.placement_end:
            left = canvas.left + (min(self.placement_start[0], self.placement_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.placement_start[1], self.placement_end[1])-self.camera_y)*self.zoom
            width = max(1, abs(self.placement_end[0]-self.placement_start[0])*self.zoom)
            height = max(1, abs(self.placement_end[1]-self.placement_start[1])*self.zoom)
            pygame.draw.rect(self.screen, (255, 255, 255), pygame.Rect(left, top, width, height), 2)
        if self.box_start and self.box_end:
            left = canvas.left + (min(self.box_start[0], self.box_end[0])-self.camera_x)*self.zoom
            top = canvas.top + (min(self.box_start[1], self.box_end[1])-self.camera_y)*self.zoom
            width = abs(self.box_end[0]-self.box_start[0])*self.zoom
            height = abs(self.box_end[1]-self.box_start[1])*self.zoom
            pygame.draw.rect(self.screen, (150, 225, 255), pygame.Rect(left, top, width, height), 1)
        if self.show_overlays:
            self.screen.blit(self.small.render("Jump reach · camera viewport · patrol ranges · platform IDs", True, (240, 240, 210)), (canvas.left+8, canvas.top+8))
            cursor_x = canvas.left + (self.cursor_world[0]-self.camera_x)*self.zoom
            cursor_y = canvas.top + (self.cursor_world[1]-self.camera_y)*self.zoom
            pygame.draw.circle(self.screen, (180, 225, 245), (round(cursor_x), round(cursor_y)), max(1, round(200*self.zoom)), 1)
            pygame.draw.rect(self.screen, (180, 225, 245), (round(cursor_x-480*self.zoom), round(cursor_y-270*self.zoom), round(960*self.zoom), round(540*self.zoom)), 1)
            if self.doc.get("boss"):
                arena = next((p for p in reversed(self._required_doc_value("platforms")) if not p.get("one_way")), None)
                if arena:
                    arena_rect = screen_rect(arena["x"], arena["y"], arena["w"], 210)
                    pygame.draw.rect(self.screen, (255, 190, 130), arena_rect, 2)
        if self.show_minimap:
            mini = pygame.Rect(canvas.right-150, canvas.bottom-55, 140, 45)
            pygame.draw.rect(self.screen, (8, 20, 32), mini)
            scale = mini.width / max(1, self._required_doc_value("width"))
            y_scale = mini.height / max(1, self._required_doc_value("height"))
            for platform in self._required_doc_value("platforms"):
                pygame.draw.rect(self.screen, (210, 150, 120), (mini.x+platform["x"]*scale, mini.y+platform["y"]*y_scale, max(1,platform["w"]*scale), max(1,platform["h"]*y_scale)))
            view = pygame.Rect(mini.x+self.camera_x*scale, mini.y+self.camera_y*y_scale, max(2,canvas.width/self.zoom*scale), max(2,canvas.height/self.zoom*y_scale))
            pygame.draw.rect(self.screen, (240, 240, 240), view, 1)

    def _property_item(self):
        if not self.selected: return None
        key, index = self.selected
        if key == "authored_puzzle_devices":
            devices = self.doc.get("authored_puzzle", {}).get("devices", [])
            return devices[index] if index < len(devices) else None
        if key == "surface_profile":
            return self.doc.get("surface_profile")
        if isinstance(self.doc.get(key), list):
            return self.doc.get(key, [])[index] if index < len(self.doc.get(key, [])) else None
        return self.doc.get(key)

    def _reference_options(self, key: str, field: str) -> tuple[str, ...]:
        platforms = tuple(str(item.get("id")) for item in self.doc.get("platforms", [])
                          if isinstance(item, dict) and item.get("id"))
        devices = tuple(str(item.get("id")) for item in self.doc.get("puzzle_devices", [])
                        if isinstance(item, dict) and item.get("id"))
        objects = tuple(str(item.get("id")) for item in self.doc.get("movable_objects", [])
                        if isinstance(item, dict) and item.get("id"))
        if key == "enemies" and field == "platform":
            return platforms
        if key == "movable_fields" and field == "controller_id":
            return devices
        if key == "ecosystem_fields" and field == "source_id":
            return ("none", *devices)
        if key == "movable_fields" and field == "object_ids":
            return objects
        if key in {"movable_fields", "current_zones"} and field == "requires":
            return devices
        if key == "puzzle_devices" and field == "requires":
            return (*(item for item in devices if not self.selected or item != self._property_item().get("id")), *(f"object:{item}" for item in objects))
        return ()

    def _toggle_reference_option(self, field: str, option: str) -> None:
        if not self.selected:
            return
        key, _ = self.selected
        item = self._property_item()
        if not isinstance(item, dict):
            return
        current = item.get(field, [])
        if not isinstance(current, list):
            current = []
        if field == "object_ids":
            updated = [value for value in current if isinstance(value, str)]
            if option in updated:
                updated.remove(option)
            else:
                updated.append(option)
        else:
            updated = [dict(value) for value in current if isinstance(value, dict)]
            existing = next((entry for entry in updated if entry.get("id") == option), None)
            if existing is not None:
                updated.remove(existing)
            else:
                state: object = 1 if option.startswith("object:") else True
                updated.append({"id": option, "state": state})
        self.snapshot()
        item[field] = updated
        self.message = f"Updated {field} references"

    def _inspector_specs(self) -> list[tuple[str, str, object, str, tuple[str, ...]]]:
        enum_values = {
            "objective": ("reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"),
            "objective.target": ("badge", "powerup", "either"),
            "boss": ("none", *sorted(BOSS_IDS)),
            "id": tuple(sorted(BOSS_IDS)),
            "type": tuple(sorted(ENEMY_TYPES)),
            "power_up": ("sea-berry", "golden-krill", "bubble-shell", "double-shot"),
            "theme.style": ("coral", "ruins", "trench", "kelp", "arctic", "hadal", "nordic"),
        }
        specs: list[tuple[str, str, object, str, tuple[str, ...]]] = []
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if not isinstance(item, dict): return specs
            for field, value in item.items():
                if field == "id" and key != "boss": continue
                kind, options = "text", ()
                reference_options = self._reference_options(key, field)
                if reference_options and field in {"object_ids", "requires"}:
                    kind, options = "refs", reference_options
                if isinstance(value, bool): kind = "bool"
                elif isinstance(value, (int, float)): kind = "number"
                elif key == "echo_surfaces" and field == "material":
                    kind, options = "enum", ("stone", "hollow", "absorbing")
                elif key == "ecosystem_fields" and field == "type":
                    kind, options = "enum", ("attract", "repel", "flee_light", "lure")
                elif key == "ecosystem_fields" and field == "falloff":
                    kind, options = "enum", ("linear", "smoothstep", "constant")
                elif field == "type": kind, options = "enum", enum_values["type"]
                elif field == "kind":
                    options = (("spikes", "vent") if key == "hazards" else
                               ("powerup", "life", "checkpoint", "badge") if key == "collectibles" else
                               tuple(_decoration_kinds()))
                    kind = "enum"
                elif field == "power_up": kind, options = "enum", enum_values["power_up"]
                elif field == "platform": kind, options = "enum", tuple(p["id"] for p in self._required_doc_value("platforms"))
                elif key == "movable_fields" and field == "controller_id":
                    kind, options = "enum", tuple(device["id"] for device in self.doc.get("puzzle_devices", []))
                elif key == "ecosystem_fields" and field == "source_id":
                    kind, options = "enum", ("none", *(device["id"] for device in self.doc.get("puzzle_devices", [])))
                elif field == "id" and key == "boss": kind, options = "enum", enum_values["id"]
                elif field in {"terrain", "trim", "accent", "detail"}: kind = "color"
                if key == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "movable_fields" and field in {"object_ids", "requires"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "current_zones" and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                if key == "ecosystem_fields" and field in {"center", "targets", "when"}:
                    value = json.dumps(value, separators=(",", ":"))
                if key == "surface_profile" and field == "holes":
                    value = json.dumps(value, separators=(",", ":"))
                if key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    value = json.dumps(value, separators=(",", ":"))
                specs.append((field, field.replace("_", " ").title(), value, kind, options))
            return specs
        objective = self.doc.get("objective", {"type": "reach_exit"})
        specs.extend([
            ("name", "Name", self.doc.get("name", ""), "text", ()),
            ("author", "Author", self.doc.get("author", ""), "text", ()),
            ("description", "Description", self.doc.get("description", ""), "text", ()),
            ("width", "Width", self.doc.get("width", 4800), "number", ()),
            ("height", "Height", self.doc.get("height", 840), "number", ()),
            ("realm", "Realm", self.doc.get("realm", ""), "text", ()),
            ("objective", "Objective", objective.get("type", "reach_exit"), "enum", enum_values["objective"]),
        ])
        if self.doc.get("light_network") is not None:
            specs.append((
                "light_network", "Light Network (JSON)",
                json.dumps(self.doc.get("light_network", {}), separators=(",", ":")), "text", (),
            ))
        if objective.get("type") == "collect_n":
            specs.extend([
                ("objective.count", "Objective count", objective.get("count", 1), "number", ()),
                ("objective.target", "Objective target", objective.get("target", "either"), "enum", enum_values["objective.target"]),
            ])
        specs.append(("boss", "Boss", (self.doc.get("boss") or {}).get("id", "none"), "enum", enum_values["boss"]))
        for group, fields in (("background", ("top", "bottom")), ("theme", ("terrain", "trim", "accent", "detail"))):
            for field in fields:
                name = f"{group}.{field}"
                specs.append((name, name.replace(".", " ").title(), self.doc.get(group, {}).get(field, ""), "color", ()))
        specs.append(("theme.style", "Theme style", self._required_doc_value("theme").get("style", "coral"), "enum", enum_values["theme.style"]))
        authored = self.doc.get("authored_puzzle")
        if isinstance(authored, dict):
            for section in ("settings", "module_constants"):
                values = authored.get(section, {})
                if not isinstance(values, dict):
                    continue
                for setting_name, setting_value in sorted(values.items()):
                    field = f"authored_puzzle.{section}.{setting_name}"
                    label = f"{section[:-1].title()}: {setting_name}"
                    if isinstance(setting_value, bool):
                        kind = "bool"
                        display_value = setting_value
                    elif isinstance(setting_value, (int, float)):
                        kind = "number"
                        display_value = setting_value
                    elif isinstance(setting_value, (dict, list)):
                        kind = "text"
                        display_value = json.dumps(setting_value, separators=(",", ":"), sort_keys=True)
                    else:
                        kind = "text"
                        display_value = setting_value
                    specs.append((field, label, display_value, kind, ()))
        return specs

    def _set_inspector_value(self, field: str, value: object) -> None:
        if self.selected:
            key, _ = self.selected
            item = self._property_item()
            if isinstance(item, dict):
                if key == "ecosystem_fields" and field == "source_id" and value == "none":
                    item[field] = None
                elif key in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
                    try:
                        parsed = value if isinstance(value, list) else json.loads(str(value))
                    except (TypeError, json.JSONDecodeError):
                        self.message = "Dependencies must be a valid JSON array"
                        return
                    if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                        self.message = "Dependencies must be a JSON array of objects"
                        return
                    item[field] = parsed
                else:
                    item[field] = value
            return
        if field.startswith("authored_puzzle.settings.") or field.startswith("authored_puzzle.module_constants."):
            _, section, name = field.split(".", 2)
            authored = self.doc.setdefault("authored_puzzle", {})
            authored.setdefault(section, {})[name] = value
        elif field.startswith("background.") or field.startswith("theme."):
            group, name = field.split(".", 1)
            self._required_doc_value(group)[name] = value
        elif field == "objective":
            previous = self.doc.get("objective", {})
            self.doc["objective"] = {"type": value}
            if value == "collect_n":
                self.doc.get("objective", {}).update({"count": previous.get("count", 1), "target": previous.get("target", "either")})
        elif field == "objective.count":
            self.doc.setdefault("objective", {})["count"] = int(value)
        elif field == "objective.target":
            self.doc.setdefault("objective", {})["target"] = value
        elif field == "boss":
            self.doc["boss"] = None if value == "none" else {"id": value}
        else:
            self.doc[field] = value

    def _inspector_step(self, field: str) -> float:
        if field in {"width", "height", "x", "y", "w", "h"}: return 10.0
        if field == "angle": return math.radians(5)
        if field == "scale": return 0.1
        return 1.0

    def _apply_inspector_value(self, field: str, value: object) -> None:
        previous_message = self.message
        if not self.selected and field == "light_network":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Light network must be valid JSON"
                return
            if not isinstance(parsed, dict):
                self.message = "Light network must be a JSON object"
                return
            value = parsed
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            self.message = "Authored puzzle devices are preserved read-only; use Convert to editable device."
            return
        if self.selected and self.selected[0] == "surface_profile" and field == "holes":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Surface openings must be valid JSON"
                return
            if not isinstance(parsed, list) or any(not isinstance(hole, dict) for hole in parsed):
                self.message = "Surface openings must be an array of opening objects"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_objects" and field in {"bounds", "stops", "field_response_tags"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{field} must be valid JSON"
                return
            if field == "bounds" and (not isinstance(parsed, list) or len(parsed) != 4):
                self.message = "Bounds must be [min_x,max_x,min_y,max_y]"
                return
            if field == "stops" and (not isinstance(parsed, list) or any(not isinstance(stop, list) or len(stop) != 2 for stop in parsed)):
                self.message = "Stops must be an array of [x,y] pairs"
                return
            if field == "field_response_tags" and (not isinstance(parsed, list) or any(not isinstance(tag, str) or not tag.strip() for tag in parsed)):
                self.message = "Field response tags must be an array of non-empty strings"
                return
            value = parsed
        if self.selected and self.selected[0] == "movable_fields" and field in {"object_ids", "requires"}:
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = f"{'Object IDs' if field == 'object_ids' else 'Field activation dependencies'} must be a valid JSON array"
                return
            if field == "object_ids":
                if not isinstance(parsed, list) or any(not isinstance(item, str) or not item.strip() for item in parsed):
                    self.message = "Object IDs must be an array of non-empty strings"
                    return
            elif not isinstance(parsed, list) or any(
                not isinstance(item, dict)
                or not isinstance(item.get("id"), str) or not item["id"].strip()
                or type(item.get("state", True)) not in (bool, int)
                for item in parsed
            ):
                self.message = 'Field activation dependencies must be an array of {"id","state"} objects'
                return
            value = parsed
        if self.selected and self.selected[0] in {"puzzle_devices", "authored_puzzle_devices"} and field == "requires":
            try:
                parsed = json.loads(str(value))
            except (TypeError, json.JSONDecodeError):
                self.message = "Dependencies must be a valid JSON array"
                return
            if not isinstance(parsed, list) or any(not isinstance(entry, dict) for entry in parsed):
                self.message = "Dependencies must be a JSON array of objects"
                return
            value = parsed
        self.snapshot()
        self._set_inspector_value(field, value)
        if self.message == previous_message:
            self.message = f"Updated {field}"

    def _adjust_inspector_number(self, field: str, delta: float) -> None:
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row is None: return
        value = float(row["value"]) + delta
        if field in {"width", "height", "w", "h", "objective.count"}: value = max(10 if field != "objective.count" else 1, value)
        if field == "scale": value = max(0.1, min(5.0, value))
        if field == "angle": value = max(-math.pi, min(math.pi, value))
        if field == "width": value = min(20000, value)
        if field == "height": value = min(2000, value)
        if field in {"x", "y"}: value = max(0, value)
        cast_value = int(round(value)) if isinstance(row["value"], int) else value
        self._apply_inspector_value(field, cast_value)

    def _open_inspector_popup(self, field: str, options: tuple[str, ...], kind: str) -> None:
        value = next((row["value"] for row in self.inspector_rows if row["field"] == field), None)
        self.inspector_popup = {"field": field, "options": options, "kind": kind,
                                "index": options.index(str(value)) if str(value) in options else 0, "scroll": 0}
        row = next((item for item in self.inspector_rows if item["field"] == field), None)
        if row:
            control = row["control"]
            self.inspector_popup_rect = pygame.Rect(control.x, control.bottom+2, max(120, control.width), min(180, max(1, len(options))*23+8))
        else:
            self.inspector_popup_rect = None

    def _choose_inspector_popup(self, index: int) -> None:
        if not self.inspector_popup: return
        options = self.inspector_popup["options"]
        if 0 <= index < len(options):
            if self.inspector_popup["kind"] == "refs":
                self._toggle_reference_option(self.inspector_popup["field"], options[index])
            else:
                self._apply_inspector_value(self.inspector_popup["field"], options[index])
        self.inspector_popup = None
        self.inspector_popup_rect = None

    def _handle_inspector_click(self, pos: tuple[int, int]) -> bool:
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            if rect.collidepoint(pos):
                if self.inspector_popup["kind"] == "color":
                    col = max(1, rect.width//26)
                    index = ((pos[1]-rect.y-4)//24)*col + (pos[0]-rect.x-4)//24
                else:
                    index = self.inspector_popup.get("scroll", 0) + (pos[1]-rect.y-4)//23
                self._choose_inspector_popup(index)
                return True
            self.inspector_popup = None
            self.inspector_popup_rect = None
        for index, row in enumerate(self.inspector_rows):
            if row["rect"].collidepoint(pos):
                self.inspector_focus_index = index
                field, kind = row["field"], row["kind"]
                if kind == "bool":
                    self._apply_inspector_value(field, not bool(row["value"]))
                elif kind == "enum":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "refs":
                    self._open_inspector_popup(field, row["options"], kind)
                elif kind == "color":
                    self._open_inspector_popup(field, ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8"), "color")
                elif kind == "number":
                    if row["minus"].collidepoint(pos): self._adjust_inspector_number(field, -self._inspector_step(field))
                    elif row["plus"].collidepoint(pos): self._adjust_inspector_number(field, self._inspector_step(field))
                    else:
                        self.inspector_drag = (field, pos[0], float(row["value"]))
                        self.inspector_drag_snapshotted = False
                else:
                    self.dialog = "property" if self.selected else "level"
                    self.dialog_text = f"{field}={row['value']}"
                return True
        return False

    def _activate_inspector_focus(self) -> None:
        row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
        if row is None: return
        if row["kind"] == "bool": self._apply_inspector_value(row["field"], not bool(row["value"]))
        elif row["kind"] in {"enum", "color", "refs"}:
            options = row["options"] if row["kind"] in {"enum", "refs"} else ("#0b7189", "#43c6ac", "#a94f54", "#ffb36b", "#ff6f91", "#ffe0a8", "#ffffff", "#202b3c", "#4d7894", "#70b59a", "#c77d5d", "#8c75b8")
            self._open_inspector_popup(row["field"], options, row["kind"])
        elif row["kind"] == "number":
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"
        else:
            self.dialog = "property" if self.selected else "level"
            self.dialog_text = f"{row['field']}={row['value']}"

    def _move_inspector_focus(self, delta: int) -> None:
        specs = self._inspector_specs()
        if not specs: self.inspector_focus_index = None; return
        if self.inspector_focus_index is None:
            self.inspector_focus_index = 0
        else:
            self.inspector_focus_index = (self.inspector_focus_index+delta) % len(specs)
        visible_height = max(0, self.screen.get_height()-330-158)
        top = self.inspector_focus_index*24
        if top < self.inspector_scroll: self.inspector_scroll = top
        elif top+24 > self.inspector_scroll+visible_height: self.inspector_scroll = max(0,top+24-visible_height)

    def reorder_draw_order(self, key: str, source_index: int, destination_index: int) -> None:
        if not isinstance(self.doc.get(key), list): return
        items = self.doc.get(key, [])
        if not (0 <= source_index < len(items) and 0 <= destination_index < len(items)) or source_index == destination_index: return
        self.snapshot()
        item = items.pop(source_index)
        if source_index < destination_index: destination_index -= 1
        destination_index = max(0,min(destination_index,len(items)))
        items.insert(destination_index, item)
        self.selected = (key, destination_index)
        self.selected_items = {self.selected}
        self.message = f"Reordered {key[:-1]} draw order"

    def _layer_items(self) -> list[tuple[str, int, dict]]:
        return [(key, index, obj) for key in ("platforms", "hazards", "decorations", "enemies", "collectibles")
                for index, obj in enumerate(self.doc.get(key, []))]

    def _move_layer_focus(self, delta: int) -> bool:
        items = self._layer_items()
        if not items:
            self.layer_focus_index = None
            self.layer_scroll = 0
            return False
        current = self.layer_focus_index
        self.layer_focus_index = 0 if current is None else (current + delta) % len(items)
        visible = max(1, (min(300, self.screen.get_height()-STATUS-120)-40)//24)
        if self.layer_focus_index < self.layer_scroll:
            self.layer_scroll = self.layer_focus_index
        elif self.layer_focus_index >= self.layer_scroll + visible:
            self.layer_scroll = self.layer_focus_index - visible + 1
        return True

    def _activate_layer_focus(self) -> bool:
        items = self._layer_items()
        if self.layer_focus_index is None or not 0 <= self.layer_focus_index < len(items):
            return False
        key, index, _ = items[self.layer_focus_index]
        self.selected = (key, index)
        self.selected_items = {self.selected}
        self.message = f"Selected {key[:-1]} from draw order"
        return True

    def _draw_layer_panel(self, sw: int, sh: int) -> None:
        self.layer_rows = []
        if not self.layer_panel_open: return
        rect = pygame.Rect(sw-INSPECTOR-210, 100, 200, min(300, sh-STATUS-120))
        pygame.draw.rect(self.screen, (18,30,47), rect, border_radius=6)
        pygame.draw.rect(self.screen, (128,191,205), rect, 1, border_radius=6)
        self.screen.blit(self.small.render("Draw order · ↑/↓ focus · Enter select · Esc close",True,(245,248,250)),(rect.x+8,rect.y+8))
        items = self._layer_items()
        visible = max(1,(rect.height-40)//24)
        self.layer_scroll = max(0,min(self.layer_scroll,max(0,len(items)-visible)))
        for row_index,(key,index,obj) in enumerate(items[self.layer_scroll:self.layer_scroll+visible]):
            y = rect.y+32+row_index*24
            row = pygame.Rect(rect.x+6,y,rect.width-12,22)
            absolute_index = self.layer_scroll + row_index
            if self.selected == (key,index): pygame.draw.rect(self.screen,(54,105,130),row,border_radius=3)
            elif self.layer_drag == (key,index): pygame.draw.rect(self.screen,(79,115,93),row,border_radius=3)
            if self.layer_focus_index == absolute_index:
                pygame.draw.rect(self.screen,(255,220,135),row,2,border_radius=3)
            label = str(obj.get("id",obj.get("kind",obj.get("type",key[:-1]))))
            self.screen.blit(self.small.render(f"{key[:-1]} · {label}"[:25],True,(225,233,238)),(row.x+5,row.y+4))
            self.layer_rows.append((row,key,index))
            if self.layer_drop_index == row_index and self.layer_drag:
                pygame.draw.line(self.screen,(255,220,135),(row.x,row.y),(row.right,row.y),2)
        if not items: self.screen.blit(self.small.render("No drawable objects",True,(190,205,215)),(rect.x+8,rect.y+40))

    def _draw_inspector(self, sw: int, sh: int) -> None:
        x = sw - INSPECTOR + 14
        self.boss_fix_rect = None
        self.inspector_rows = []
        self.screen.blit(self.font.render("Properties", True, (240, 244, 247)), (x, 56))
        self.screen.blit(self.small.render(self.doc.get("name", "Untitled"), True, (191, 213, 226)), (x, 84))
        self.screen.blit(self.small.render(f"World: {self._required_doc_value("width")} × {self._required_doc_value("height")}", True, (191, 213, 226)), (x, 104))
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            badge = self.small.render("PRESERVED · READ ONLY  |  Ctrl+E: convert simple device", True, (255, 205, 125))
            self.screen.blit(badge, (x, 132))
        if len(self.selected_items) > 1:
            self.screen.blit(self.small.render(f"{len(self.selected_items)} objects selected", True, (255, 220, 135)), (x, 132))
            actions = (("Align L", "left"), ("Align R", "right"), ("Align T", "top"),
                       ("Align B", "bottom"), ("Center X", "center-x"), ("Center Y", "center-y"),
                       ("Dist X", "dist-x"), ("Dist Y", "dist-y"))
            for index, (label, action) in enumerate(actions):
                row, col = divmod(index, 2)
                rect = pygame.Rect(x + col*108, 158 + row*30, 100, 24)
                pygame.draw.rect(self.screen, (49, 83, 105), rect, border_radius=4)
                self.screen.blit(self.small.render(label, True, (245, 248, 250)), (rect.x+8, rect.y+5))
        else:
            if self.selected:
                key, index = self.selected
                self.screen.blit(self.small.render(f"Selected: {key} {index+1}", True, (255, 220, 135)), (x, 132))
            else:
                self.screen.blit(self.small.render("Level properties · Ctrl+L", True, (255, 220, 135)), (x, 132))
            specs = self._inspector_specs()
            row_height = 24
            clip_rect = pygame.Rect(x, 158, INSPECTOR-28, max(0, sh-330-158))
            old_clip = self.screen.get_clip()
            self.screen.set_clip(clip_rect)
            for n, (field, label, value, kind, options) in enumerate(specs):
                y = 158+n*row_height-self.inspector_scroll
                if y < 158-row_height or y > sh-330: continue
                rect = pygame.Rect(x, y, INSPECTOR-28, 22)
                control = pygame.Rect(x+94, y+2, INSPECTOR-28-98, 18)
                selected = self.inspector_focus_index == n
                pygame.draw.rect(self.screen, (44, 66, 84) if selected else (38, 55, 73), rect, border_radius=3)
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=3)
                self.screen.blit(self.small.render(label[:13], True, (210, 221, 229)), (x+5, y+4))
                minus = pygame.Rect(control.x, control.y, 18, 18)
                plus = pygame.Rect(control.right-18, control.y, 18, 18)
                if kind == "number":
                    pygame.draw.rect(self.screen, (62, 91, 112), minus, border_radius=3)
                    pygame.draw.rect(self.screen, (62, 91, 112), plus, border_radius=3)
                    self.screen.blit(self.small.render("−", True, (245,245,245)), (minus.x+5, minus.y+2))
                    self.screen.blit(self.small.render("+", True, (245,245,245)), (plus.x+5, plus.y+2))
                    text = f"{value:.2f}" if isinstance(value, float) else str(value)
                    self.screen.blit(self.small.render(text[:8], True, (250, 230, 170)), (minus.right+5, control.y+2))
                elif kind == "bool":
                    box = pygame.Rect(control.x+3, control.y+2, 14, 14)
                    pygame.draw.rect(self.screen, (225, 230, 232), box, 1, border_radius=2)
                    if value: pygame.draw.line(self.screen, (130, 225, 175), box.topleft, box.bottomright, 2)
                    self.screen.blit(self.small.render("On" if value else "Off", True, (235,240,245)), (box.right+7, control.y+2))
                elif kind == "enum":
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:12], True, (245, 235, 190)), (control.x+5, control.y+2))
                    self.screen.blit(self.small.render("▾", True, (220,230,240)), (control.right-14, control.y+1))
                elif kind == "color":
                    colour_rect = pygame.Rect(control.x+3, control.y+2, 24, 14)
                    try: pygame.draw.rect(self.screen, pygame.Color(str(value)), colour_rect)
                    except ValueError: pygame.draw.rect(self.screen, (120,120,120), colour_rect)
                    pygame.draw.rect(self.screen, (220,230,235), colour_rect, 1)
                    self.screen.blit(self.small.render(str(value)[:9], True, (235,240,245)), (colour_rect.right+5, control.y+2))
                else:
                    pygame.draw.rect(self.screen, (54, 82, 103), control, border_radius=3)
                    self.screen.blit(self.small.render(str(value)[:13], True, (245, 235, 190)), (control.x+5, control.y+2))
                self.inspector_rows.append({"rect": rect, "control": control, "minus": minus,
                                            "plus": plus, "field": field, "label": label,
                                            "kind": kind, "options": options, "value": value,
                                            "index": n})
                if selected:
                    pygame.draw.rect(self.screen, (255, 220, 135), rect, 1, border_radius=3)
            self.screen.set_clip(old_clip)
        if self.validation_visible:
            issues = validate_level(self.doc)
            y = max(450, sh - 270)
            self.screen.blit(self.font.render("Validation", True, (240, 244, 247)), (x, y))
            self.validation_fix_rect = None
            self.validation_fix_action = None
            start_problem = any(issue.severity == "error" and issue.object_id == "start"
                                and "supports the start position" in issue.message for issue in issues)
            selected_enemies = self.doc.get("enemies", [])
            enemy_problem = (
                self.selected is not None and self.selected[0] == "enemies"
                and 0 <= self.selected[1] < len(selected_enemies)
                and any(issue.severity == "error" and issue.object_id == selected_enemies[self.selected[1]].get("id")
                        and "references missing platform" in issue.message for issue in issues)
            )
            if start_problem or enemy_problem:
                self.validation_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                self.validation_fix_action = "start" if start_problem else "enemy"
                pygame.draw.rect(self.screen, (62, 112, 101), self.validation_fix_rect, border_radius=4)
                caption = "Fix start" if start_problem else "Attach enemy"
                self.screen.blit(self.small.render(caption, True, (250, 250, 245)),
                                 (self.validation_fix_rect.x+6, self.validation_fix_rect.y+5))
            if self.doc.get("boss") and any(
                issue.severity == "error" and (
                    "boss arena rule" in issue.message or "last non-one-way arena platform" in issue.message
                ) for issue in issues
            ):
                self.boss_fix_rect = pygame.Rect(x+116, y-2, 112, 22)
                pygame.draw.rect(self.screen, (62, 112, 101), self.boss_fix_rect, border_radius=4)
                self.screen.blit(self.small.render("Fix boss arena", True, (250, 250, 245)),
                                 (self.boss_fix_rect.x+6, self.boss_fix_rect.y+5))
            for i, issue in enumerate(issues[:8]):
                colour = (255, 150, 150) if issue.severity == "error" else (255, 220, 135)
                self.screen.blit(self.small.render(f"{'!' if issue.severity == 'error' else '△'} {str(issue)[:29]}", True, colour), (x, y+25+i*18))
        if self.inspector_popup and self.inspector_popup_rect:
            rect = self.inspector_popup_rect
            pygame.draw.rect(self.screen, (17, 29, 43), rect, border_radius=4)
            pygame.draw.rect(self.screen, (128, 191, 205), rect, 1, border_radius=4)
            if self.inspector_popup["kind"] == "color":
                for i, colour in enumerate(self.inspector_popup["options"]):
                    col, row = i%4, i//4
                    swatch = pygame.Rect(rect.x+6+col*28, rect.y+6+row*24, 22, 18)
                    pygame.draw.rect(self.screen, pygame.Color(colour), swatch)
                    if i == self.inspector_popup["index"]: pygame.draw.rect(self.screen, (255,255,255), swatch, 2)
            else:
                options = self.inspector_popup["options"]
                visible = max(1, (rect.height-8)//23)
                scroll = self.inspector_popup.get("scroll", 0)
                selected_refs: set[str] = set()
                if self.inspector_popup["kind"] == "refs" and self.selected:
                    current_item = self._property_item()
                    current_values = current_item.get(self.inspector_popup["field"], []) if isinstance(current_item, dict) else []
                    if self.inspector_popup["field"] == "object_ids":
                        selected_refs = {str(value) for value in current_values if isinstance(value, str)}
                    else:
                        selected_refs = {str(value.get("id")) for value in current_values
                                         if isinstance(value, dict) and value.get("id")}
                for i, option in enumerate(options[scroll:scroll+visible]):
                    row_y = rect.y+4+i*23
                    if scroll+i == self.inspector_popup["index"]:
                        pygame.draw.rect(self.screen, (54,105,130), (rect.x+3,row_y,rect.width-6,22), border_radius=3)
                    prefix = "✓ " if option in selected_refs else "  "
                    self.screen.blit(self.small.render((prefix + str(option))[:20], True, (242,247,250)), (rect.x+8,row_y+4))

    def reorder_selection(self, direction: str) -> bool:
        """Reorder selected objects within their own draw-order collections."""
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        grouped: dict[str, set[int]] = {}
        for key, index in targets:
            if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                grouped.setdefault(key, set()).add(index)
        if not grouped or direction not in {"front", "back", "forward", "backward"}:
            return False

        changes: dict[str, tuple[list[dict], set[int]]] = {}
        changed = False
        for key, indices in grouped.items():
            items = self.doc.get(key, [])
            reordered_items = list(items)
            selected_indices = set(indices)
            if direction in {"front", "back"}:
                moving = [items[index] for index in sorted(indices)]
                remaining = [item for index, item in enumerate(items) if index not in indices]
                if direction == "front":
                    reordered_items = remaining + moving
                    new_indices = set(range(len(remaining), len(items)))
                else:
                    reordered_items = moving + remaining
                    new_indices = set(range(len(moving)))
            elif direction == "forward":
                for index in range(len(reordered_items)-2, -1, -1):
                    if index in selected_indices and index+1 not in selected_indices:
                        reordered_items[index], reordered_items[index+1] = reordered_items[index+1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index+1)
                new_indices = selected_indices
            else:
                for index in range(1, len(reordered_items)):
                    if index in selected_indices and index-1 not in selected_indices:
                        reordered_items[index], reordered_items[index-1] = reordered_items[index-1], reordered_items[index]
                        selected_indices.remove(index)
                        selected_indices.add(index-1)
                new_indices = selected_indices

            changed = changed or any(before is not after for before, after in zip(items, reordered_items))
            changes[key] = (reordered_items, new_indices)

        if not changed:
            return False
        self.snapshot()
        reordered: set[tuple[str, int]] = set()
        for key, (items, indices) in changes.items():
            self.doc.setdefault(key, [])[:] = items
            reordered.update((key, index) for index in indices)
        self.selected_items = reordered
        self.selected = min(reordered) if reordered else None
        self.message = {
            "front": "Moved selection to front",
            "back": "Moved selection to back",
            "forward": "Moved selection forward",
            "backward": "Moved selection backward",
        }[direction]
        return True

    def _context_actions(self) -> tuple[tuple[str, str], ...]:
        return (
            ("Duplicate", "duplicate"), ("Delete", "delete"),
            ("Bring to front", "front"), ("Send to back", "back"),
            ("Move forward", "forward"), ("Move backward", "backward"),
            ("Properties…", "properties"),
        )

    def _activate_context_item(self, index: int) -> None:
        actions = tuple(action for _, action in self._context_actions())
        if index < 0 or index >= len(actions): return
        action = actions[index]
        self.context_open = False
        if action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "properties": self.open_property_dialog()
        elif action in {"front", "back", "forward", "backward"}:
            self.reorder_selection(action)

    def _load_ui_scale(self) -> float:
        try:
            value = float(json.loads(self.settings_path.read_text(encoding="utf-8")).get("ui_scale", 1.0))
            return max(0.75, min(1.25, value))
        except (OSError, ValueError, TypeError, AttributeError):
            return 1.0

    def set_ui_scale(self, value: float) -> None:
        self.ui_scale = max(0.75, min(1.25, round(value, 2)))
        self.font = pygame.font.Font(None, round(22*self.ui_scale))
        self.small = pygame.font.Font(None, round(17*self.ui_scale))
        self.icon_cache.clear()
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.settings_path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"ui_scale": self.ui_scale}), encoding="utf-8")
            temporary.replace(self.settings_path)
        except OSError as error:
            self.message = f"Could not save UI scale: {error}"

    def _menu_definitions(self) -> dict[str, tuple[tuple[str, str], ...]]:
        return {
            "File": (("New", "new"), ("Open…", "open"), ("Save", "save"), ("Save As…", "save-as"), ("Import authored level…", "import"), ("Quit", "quit")),
            "Edit": (("Undo", "undo"), ("Redo", "redo"), ("Copy", "copy"), ("Cut", "cut"), ("Paste", "paste"), ("Duplicate", "duplicate"), ("Delete", "delete"), ("Select all", "select-all")),
            "View": (("Toggle grid", "grid"), ("Toggle snap", "snap"), ("Toggle overlays", "overlays"), ("Toggle mini-map", "minimap"), ("Validation panel", "validation")),
            "Level": (("Level properties…", "properties"), ("Jump to start", "home"), ("Jump to exit", "end")),
            "Play": (("Play-test", "play"), ("Play-test from cursor", "play-cursor")),
            "Help": (("Keyboard shortcuts", "help"),),
        }

    def _activate_menu_item(self, action: str) -> None:
        self.menu_open = None
        if action == "new": self._request_action("new")
        elif action == "open": self.open_dialog()
        elif action == "save": self.save()
        elif action == "save-as": self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
        elif action == "import": self.import_index = 0; self.dialog, self.dialog_text = "import", ""
        elif action == "quit": self._request_action("quit")
        elif action == "undo" and self.undo: self.redo.append(copy.deepcopy(self.doc)); self.doc = self.undo.pop(); self.dirty = True
        elif action == "redo" and self.redo: self.undo.append(copy.deepcopy(self.doc)); self.doc = self.redo.pop(); self.dirty = True
        elif action == "copy": self.copy_selection()
        elif action == "cut": self.copy_selection(); self.delete_selection()
        elif action == "paste": self.paste_selection()
        elif action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "select-all": self.select_all()
        elif action == "grid": self.show_grid = not self.show_grid
        elif action == "snap": self.snap = not self.snap
        elif action == "overlays": self.show_overlays = not self.show_overlays
        elif action == "minimap": self.show_minimap = not self.show_minimap
        elif action == "validation": self.validation_visible = not self.validation_visible
        elif action == "properties": self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
        elif action == "home": self.camera_x = max(0, self._required_doc_value("start")["x"]-200); self.camera_y = max(0, self._required_doc_value("start")["y"]-150)
        elif action == "end": self.camera_x = max(0, self._required_doc_value("exit")["x"]-200); self.camera_y = max(0, self._required_doc_value("exit")["y"]-150)
        elif action == "play": self.playtest()
        elif action == "play-cursor": self.playtest(from_cursor=True)
        elif action == "help": self.help_open = True

    def _draw_help(self, sw: int, sh: int) -> None:
        lines = (
            "EDITOR SHORTCUTS",
            "Ctrl+N New   Ctrl+O Open   Ctrl+S Save   Ctrl+Shift+S Save As",
            "Ctrl+I Import   Ctrl+Z/Y Undo/Redo   Ctrl+C/X/V Copy/Cut/Paste   Ctrl+D Duplicate",
            "Ctrl+A Select all   Delete Remove   Arrows Nudge · Shift=10× · Alt=1px",
            "G Grid   Shift+G Grid size   S Snap   +/-/0 Zoom   Wheel zooms to cursor",
            "Home Start   End Exit   I/J/K/L Cursor   Enter Place   Tab/Shift+Tab Cycle objects",
            "1–8 Palette groups   [ ] Cycle items   Ctrl+K Search palette   P Edit string property",
            "Shift-click multi-select   Drag empty canvas box-selects   Drag handles resizes",
            "Drag platforms/hazards/exit to size   Drag rotate knob (Shift = free angle)",
            "F5 Play-test   Shift+F5 cursor/checkpoint   F6 Validation   F7 Overlays   F8 Mini-map   F9 Draw order (↑/↓, Enter, Esc)",
            "Shift+A Align left   Shift+D Distribute horizontally   Inspector has more align actions",
            "PageUp/PageDown move selection in draw order · Right-click offers front/back/step actions",
            "Ctrl+Tab focuses inspector · Tab cycles fields · Arrows adjust · Space toggles · Enter selects",
            "F10 or Alt+letter opens menus · ↑/↓ navigate · Enter activate · Esc close",
            "Ctrl+Plus/Minus changes UI scale (saved); Ctrl+0 resets it",
            "F1 or ? Close this help   Esc Clear selection / return from test",
        )
        panel = pygame.Rect(60, 55, min(1120, sw - 120), min(590, sh - 90))
        pygame.draw.rect(self.screen, (18, 30, 47), panel, border_radius=10)
        pygame.draw.rect(self.screen, (128, 191, 205), panel, 2, border_radius=10)
        for index, line in enumerate(lines):
            self.screen.blit(self.small.render(line, True, (242, 247, 250)), (panel.x + 22, panel.y + 18 + index * 34))

    def _draw_level_thumbnail(self, filename: str, rect: pygame.Rect) -> None:
        cached = self.browser_thumbnail_cache.get(filename)
        if cached:
            surface, name, description = cached
            self.screen.blit(surface, rect)
            pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
            self.screen.blit(self.small.render(name[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
            self.screen.blit(self.small.render(description[:38],True,(195,210,220)),(rect.x,rect.bottom+23))
            return
        try:
            directory = Path(__file__).resolve().parents[2] / "custom_levels"
            doc = load_level(directory / filename)
        except (OSError, ValueError, TypeError, KeyError) as error:
            pygame.draw.rect(self.screen, (16, 25, 38), rect, border_radius=5)
            self.screen.blit(self.small.render(f"Preview unavailable: {str(error)[:28]}", True, (255,170,150)), (rect.x+8,rect.y+8))
            return
        surface = pygame.Surface(rect.size)
        try:
            top = pygame.Color(doc.get("background", {}).get("top", "#0b7189"))
            bottom = pygame.Color(doc.get("background", {}).get("bottom", "#43c6ac"))
        except ValueError:
            top, bottom = pygame.Color("#0b7189"), pygame.Color("#43c6ac")
        for y in range(rect.height):
            t = y/max(1,rect.height-1)
            colour = tuple(round(top[i]*(1-t)+bottom[i]*t) for i in range(3))
            pygame.draw.line(surface, colour, (0,y), (rect.width,y))
        margin = 8
        scale = min((rect.width-2*margin)/max(1,doc["width"]), (rect.height-2*margin)/max(1,doc["height"]))
        world_w, world_h = doc["width"]*scale, doc["height"]*scale
        ox, oy = (rect.width-world_w)/2, (rect.height-world_h)/2
        def box(x: float, y: float, w: float, h: float) -> pygame.Rect:
            return pygame.Rect(round(ox+x*scale),round(oy+y*scale),max(1,round(w*scale)),max(1,round(h*scale)))
        try: terrain = pygame.Color(doc.get("theme",{}).get("terrain","#a94f54"))
        except ValueError: terrain = pygame.Color("#a94f54")
        for platform in doc.get("platforms",[]): pygame.draw.rect(surface,terrain,box(platform["x"],platform["y"],platform["w"],platform["h"]))
        for hazard in doc.get("hazards",[]): pygame.draw.rect(surface,(235,100,100),box(hazard["x"],hazard["y"],hazard["w"],hazard["h"]))
        for enemy in doc.get("enemies",[]): pygame.draw.circle(surface,(235,145,120),box(enemy["x"],enemy["y"],24,24).center,max(2,round(5*scale)))
        for item in doc.get("collectibles",[]): pygame.draw.circle(surface,(255,220,120),box(item["x"],item["y"],18,18).center,max(2,round(4*scale)))
        exit_box = doc["exit"]
        pygame.draw.rect(surface,(110,245,190),box(exit_box["x"],exit_box["y"],exit_box["w"],exit_box["h"]),1)
        start = doc["start"]
        pygame.draw.circle(surface,(130,210,255),box(start["x"],start["y"],12,12).center,max(2,round(4*scale)))
        self.browser_thumbnail_cache[filename] = (surface.copy(), doc.get("name",filename), doc.get("description",""))
        self.screen.blit(surface,rect)
        pygame.draw.rect(self.screen,(128,191,205),rect,1,border_radius=5)
        self.screen.blit(self.small.render(doc.get("name",filename)[:28],True,(245,248,250)),(rect.x,rect.bottom+5))
        self.screen.blit(self.small.render(doc.get("description","")[:38],True,(195,210,220)),(rect.x,rect.bottom+23))

    def _draw_dialog(self, sw: int, sh: int) -> None:
        height = 430 if self.dialog == "import" else 360 if self.dialog == "open" else 340 if self.dialog in {"recover", "delete_references"} else 180 if self.dialog in {"unsaved", "rename", "delete_confirm"} else 150
        rect = pygame.Rect(sw//2-250, sh//2-height//2, 500, height)
        pygame.draw.rect(self.screen, (23, 35, 51), rect, border_radius=8)
        pygame.draw.rect(self.screen, (128, 191, 205), rect, 2, border_radius=8)
        heading = "Recover autosave · ↑/↓ choose · Enter recover · Esc skip" if self.dialog == "recover" else (
            "Open custom level · ↑/↓ choose · Enter open · type a filename" if self.dialog == "open" else (
            "Unsaved changes · S Save · D Discard · C Cancel" if self.dialog == "unsaved" else
            "Rename selected level · Enter confirms" if self.dialog == "rename" else
            "Delete selected level? Type yes and press Enter" if self.dialog == "delete_confirm" else
            "Referenced objects · D detach and delete · C cancel" if self.dialog == "delete_references" else
            "Delete this recovery copy? Type yes and press Enter" if self.dialog == "recovery_delete_confirm" else
            "Remove recovery copies older than 30 days? Type yes" if self.dialog == "recovery_cleanup_confirm" else
            "Import campaign level number (1–21)" if self.dialog == "import" else
            "Edit property as field=value" if self.dialog == "property" else
            "Edit level property as field=value" if self.dialog == "level" else
            "Save as · enter filename"
        ))
        self.screen.blit(self.font.render(heading, True, (245,245,245)), (rect.x+18, rect.y+16))
        if self.dialog == "import":
            summaries = self._campaign_import_summaries()
            visible_start = max(0, min(self.import_index - 8, 20))
            for row, index in enumerate(range(visible_start, min(21, visible_start + 16))):
                item = summaries[index]
                colour = (255, 225, 145) if index == self.import_index else (210, 225, 235)
                marker = "› " if index == self.import_index else "  "
                line = f"{marker}{index + 1:02d}. {item['realm']} · {item['name']}"
                row_rect = pygame.Rect(rect.x+18, rect.y+44+row*16, rect.width-36, 16)
                if index == self.import_index:
                    pygame.draw.rect(self.screen, (95, 145, 170), row_rect, 1, border_radius=2)
                self.screen.blit(self.small.render(line[:62], True, colour), (rect.x+22, rect.y+48+row*16))
            selected = summaries[self.import_index]
            self.screen.blit(self.small.render(f"Preserved: {selected['preserved'][:62]}", True, (255, 205, 130)), (rect.x+22, rect.bottom-74))
            self.screen.blit(self.small.render(f"Editable now: {selected['editable'][:62]}", True, (155, 225, 195)), (rect.x+22, rect.bottom-56))
        elif self.dialog == "open":
            for visible_index, name in enumerate(self.browser_entries[self.browser_scroll:self.browser_scroll+10]):
                index = self.browser_scroll+visible_index
                colour = (255, 220, 135) if index == self.browser_index else (210, 221, 229)
                self.screen.blit(self.small.render(name[:35], True, colour), (rect.x+22, rect.y+52+visible_index*22))
            if self.browser_entries:
                self._draw_level_thumbnail(self.browser_entries[self.browser_index], pygame.Rect(rect.x+270,rect.y+52,210,145))
            if not self.browser_entries:
                self.screen.blit(self.small.render("No saved levels yet. Type a new filename below to open by name.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
        elif self.dialog == "delete_references":
            for index, dependent in enumerate(self.pending_delete_dependents[:8]):
                self.screen.blit(self.small.render(dependent[:62], True, (255, 210, 145)),
                                 (rect.x+22, rect.y+52+index*22))
        elif self.dialog == "recover":
            for index, candidate in enumerate(self.recovery_candidates[:8]):
                colour = (255, 220, 135) if index == self.recovery_index else (210, 221, 229)
                self.screen.blit(self.small.render(candidate.name[:58], True, colour), (rect.x+22, rect.y+52+index*24))
            if not self.recovery_candidates:
                self.screen.blit(self.small.render("No recovery files were found.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
            self.screen.blit(self.small.render("Delete removes one · C cleans copies older than 30 days",True,(190,205,215)),(rect.x+22,rect.y+265))
        input_modes = {"save", "open", "rename", "delete_confirm", "recovery_delete_confirm", "recovery_cleanup_confirm", "property", "level", "property_text", "level_text"}
        if self.dialog in input_modes:
            input_rect = pygame.Rect(rect.x+18, rect.bottom-54, rect.width-36, 36)
            pygame.draw.rect(self.screen, (10, 18, 29), input_rect, border_radius=4)
            pygame.draw.rect(self.screen, (255, 218, 92), input_rect, 2, border_radius=4)
            label = f"{self.dialog_field}: " if self.dialog in {"property_text", "level_text"} else ""
            prefix = self.font.render(label, True, (180, 205, 220))
            self.screen.blit(prefix, (rect.x+26, rect.bottom-46))
            start, end = self._dialog_selection()
            text_surface = self.font.render(self.dialog_text, True, (255,255,255))
            if end > start:
                left = self.font.size(self.dialog_text[:start])[0]
                width = max(2, self.font.size(self.dialog_text[start:end])[0])
                pygame.draw.rect(self.screen, (55, 105, 145), (rect.x+26+prefix.get_width()+left, rect.bottom-46, width, 22))
            self.screen.blit(text_surface, (rect.x+26+prefix.get_width(), rect.bottom-46))
            caret_x = rect.x+26+prefix.get_width()+self.font.size(self.dialog_text[:self.dialog_cursor])[0]
            pygame.draw.line(self.screen, (255, 238, 170), (caret_x, rect.bottom-48), (caret_x, rect.bottom-28), 2)
        if self.dialog in {"property_text", "level_text"}:
            hint = "Ctrl+A select · Ctrl+C/X/V copy/cut/paste · Shift+arrows select · Tab changes level field"
            self.screen.blit(self.small.render(hint, True, (175, 205, 220)), (rect.x+20, rect.bottom-78))

    def handle(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.mod & pygame.KMOD_CTRL and event.key == pygame.K_o:
                self.open_dialog()
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focus_index is None:
                self.space_pan_held = True
                return
        if event.type == pygame.QUIT:
            if self.dirty: self._request_action("quit")
            else: self.running = False
        elif self.dialog and event.type == pygame.KEYDOWN:
            if self.dialog == "delete_references":
                if event.key == pygame.K_d:
                    self._delete_selection_now(self.pending_delete_targets, detach=True)
                elif event.key in (pygame.K_c, pygame.K_ESCAPE):
                    self.pending_delete_targets.clear()
                    self.pending_delete_dependents.clear()
                    self.dialog = ""
                return
            if self.dialog == "unsaved":
                if event.key == pygame.K_s: self._resolve_unsaved("s")
                elif event.key == pygame.K_d: self._resolve_unsaved("d")
                elif event.key in (pygame.K_c, pygame.K_ESCAPE): self._resolve_unsaved("c")
                return
            if self.dialog == "open" and event.key == pygame.K_F2 and self.browser_entries:
                self.dialog = "rename"
                self.dialog_text = self.browser_entries[self.browser_index]
                return
            if self.dialog == "open" and event.key == pygame.K_DELETE and self.browser_entries:
                self.dialog = "delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_DELETE and self.recovery_candidates:
                self.dialog = "recovery_delete_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "recover" and event.key == pygame.K_c:
                self.dialog = "recovery_cleanup_confirm"
                self.dialog_text = "no"
                return
            if self.dialog == "import" and event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                self.import_index = (self.import_index + delta) % 21
            elif self.dialog in {"property_text", "level_text"} and self._dialog_key(event):
                return
            elif event.key == pygame.K_ESCAPE:
                self.dialog = ""
                self.dialog_field = ""
                self.dialog_anchor = None
                pygame.key.stop_text_input()
                if self.save_then_continue: self.save_then_continue = False; self.pending_action = None
            elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.dialog_text = ""
            elif self.dialog == "open" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.browser_entries:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.browser_index = (self.browser_index + delta) % len(self.browser_entries)
                    self.browser_scroll = max(0,min(self.browser_scroll,self.browser_index))
                    if self.browser_index >= self.browser_scroll+10: self.browser_scroll = self.browser_index-9
            elif self.dialog == "recover" and event.key in (pygame.K_UP, pygame.K_DOWN):
                if self.recovery_candidates:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.recovery_index = (self.recovery_index + delta) % len(self.recovery_candidates)
            elif event.key == pygame.K_RETURN: self.finish_dialog()
            elif event.key == pygame.K_BACKSPACE: self.dialog_text = self.dialog_text[:-1]
            elif event.unicode and event.unicode.isprintable() and self.dialog not in {"property_text", "level_text"}:
                self.dialog_text += event.unicode
                self.dialog_cursor = len(self.dialog_text)
            return
        elif event.type == pygame.TEXTINPUT and self.dialog in {"property_text", "level_text"}:
            self._dialog_insert_text(event.text)
            return
        elif event.type == pygame.TEXTINPUT and self.palette_search_focus:
            self.palette_search += event.text
            entries = self.filtered_palette()
            self.palette_focus_tool = entries[0][1] if entries else None
            return
        elif event.type == pygame.KEYDOWN:
            mods = getattr(event, "mod", pygame.key.get_mods())
            if self.inspector_popup:
                options = self.inspector_popup["options"]
                if event.key == pygame.K_ESCAPE:
                    self.inspector_popup = None; self.inspector_popup_rect = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                    self.inspector_popup["index"] = (self.inspector_popup["index"]+delta) % max(1,len(options))
                    if self.inspector_popup["kind"] in {"enum", "refs"}:
                        visible = max(1,(self.inspector_popup_rect.height-8)//23)
                        index = self.inspector_popup["index"]
                        scroll = self.inspector_popup.get("scroll",0)
                        if index < scroll: self.inspector_popup["scroll"] = index
                        elif index >= scroll+visible: self.inspector_popup["scroll"] = index-visible+1
                elif event.key == pygame.K_RETURN: self._choose_inspector_popup(self.inspector_popup["index"])
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_TAB:
                self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1)
                return
            if self.inspector_focus_index is not None:
                row = next((item for item in self.inspector_rows if item["index"] == self.inspector_focus_index), None)
                if event.key == pygame.K_ESCAPE: self.inspector_focus_index = None; return
                if event.key == pygame.K_TAB:
                    self._move_inspector_focus(-1 if mods & pygame.KMOD_SHIFT else 1); return
                if row and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    delta = -1 if event.key == pygame.K_LEFT else 1
                    if row["kind"] == "number": self._adjust_inspector_number(row["field"],delta*self._inspector_step(row["field"]))
                    elif row["kind"] == "enum" and row["options"]:
                        current = str(row["value"]); index = row["options"].index(current) if current in row["options"] else 0
                        self._apply_inspector_value(row["field"],row["options"][(index+delta)%len(row["options"])])
                    return
                if row and event.key == pygame.K_SPACE and row["kind"] == "bool":
                    self._apply_inspector_value(row["field"],not bool(row["value"])); return
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self._activate_inspector_focus(); return
            if self.context_open:
                if event.key == pygame.K_ESCAPE: self.context_open = False
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.context_index = (self.context_index + (-1 if event.key == pygame.K_UP else 1)) % len(self._context_actions())
                elif event.key == pygame.K_RETURN: self._activate_context_item(self.context_index)
                return
            if self.menu_open:
                items = self._menu_definitions()[self.menu_open]
                if event.key == pygame.K_ESCAPE: self.menu_open = None
                elif event.key in (pygame.K_UP, pygame.K_DOWN): self.menu_index = (self.menu_index + (-1 if event.key == pygame.K_UP else 1)) % len(items)
                elif event.key == pygame.K_RETURN: self._activate_menu_item(items[self.menu_index][1])
                return
            if self.layer_panel_open:
                if event.key == pygame.K_ESCAPE:
                    self.layer_panel_open = False
                    self.layer_focus_index = None
                    return
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    self._move_layer_focus(-1 if event.key == pygame.K_UP else 1)
                    return
                if event.key == pygame.K_RETURN:
                    self._activate_layer_focus()
                    return
            if event.key == pygame.K_F10:
                self.menu_open = "File" if self.menu_open is None else None
                self.menu_index = 0
                return
            if mods & pygame.KMOD_ALT:
                menu_key = {pygame.K_f: "File", pygame.K_e: "Edit", pygame.K_v: "View", pygame.K_l: "Level", pygame.K_p: "Play", pygame.K_h: "Help"}.get(event.key)
                if menu_key:
                    self.menu_open = menu_key
                    self.menu_index = 0
                    return
            if self.palette_search_focus:
                if event.key == pygame.K_ESCAPE:
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.key == pygame.K_RETURN:
                    entries = self.filtered_palette()
                    if entries:
                        self.tool = entries[0][1]
                        self.palette_focus_tool = self.tool
                    self.palette_search_focus = False
                    pygame.key.stop_text_input()
                elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.palette_search = ""
                elif event.key == pygame.K_BACKSPACE: self.palette_search = self.palette_search[:-1]
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_s and mods & pygame.KMOD_SHIFT:
                self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.set_ui_scale(self.ui_scale+0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_MINUS: self.set_ui_scale(self.ui_scale-0.1)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_0: self.set_ui_scale(1.0)
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_s: self.save()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_o: self.open_dialog()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_i:
                self.import_index = 0
                self.dialog = "import"
                self.dialog_text = ""
                pygame.key.stop_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_n:
                self._request_action("new")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_l:
                self._begin_text_dialog("level_text", str(self.doc.get("name", "")), "name")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_k:
                self.palette_search_focus = True
                self.inspector_focus_index = None
                pygame.key.start_text_input()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_z and self.undo:
                self.redo.append(copy.deepcopy(self.doc)); self.doc = self.undo.pop(); self.dirty = True
            elif (mods & pygame.KMOD_CTRL and event.key == pygame.K_y or
                  mods & pygame.KMOD_CTRL and mods & pygame.KMOD_SHIFT and event.key == pygame.K_z) and self.redo:
                self.undo.append(copy.deepcopy(self.doc)); self.doc = self.redo.pop(); self.dirty = True
            elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_a:
                self.select_all()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_c:
                self.copy_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_x:
                self.copy_selection(); self.delete_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_v:
                self.paste_selection()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_d:
                self.duplicate_selection()
            elif mods & pygame.KMOD_CTRL and event.key in (pygame.K_UP, pygame.K_DOWN) and self.selected:
                delta = -1 if event.key == pygame.K_UP else 1
                destination = self.selected[1] + delta if delta < 0 else self.selected[1] + 2
                self.reorder_draw_order(self.selected[0], self.selected[1], destination)
            elif event.key in (pygame.K_i, pygame.K_j, pygame.K_k, pygame.K_l):
                step = self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_j else step if event.key == pygame.K_l else 0
                dy = -step if event.key == pygame.K_i else step if event.key == pygame.K_k else 0
                cursor_x = max(0.0, min(float(self._required_doc_value("width")), self.cursor_world[0] + dx))
                cursor_y = max(0.0, min(float(self._required_doc_value("height")), self.cursor_world[1] + dy))
                self.cursor_world = (cursor_x, cursor_y)
                canvas = pygame.Rect(SIDEBAR, 42, self.screen.get_width()-SIDEBAR-INSPECTOR, self.screen.get_height()-STATUS-42)
                screen_x = SIDEBAR + (cursor_x-self.camera_x)*self.zoom
                screen_y = 42 + (cursor_y-self.camera_y)*self.zoom
                if screen_x < canvas.left+32: self.camera_x = max(0.0, cursor_x-32/self.zoom)
                elif screen_x > canvas.right-32: self.camera_x = min(self._required_doc_value("width"), cursor_x-(canvas.width-32)/self.zoom)
                if screen_y < canvas.top+32: self.camera_y = max(0.0, cursor_y-32/self.zoom)
                elif screen_y > canvas.bottom-32: self.camera_y = min(self._required_doc_value("height"), cursor_y-(canvas.height-32)/self.zoom)
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                step = 1 if mods & pygame.KMOD_ALT else self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_LEFT else step if event.key == pygame.K_RIGHT else 0
                dy = -step if event.key == pygame.K_UP else step if event.key == pygame.K_DOWN else 0
                self.nudge_selection(dx, dy)
            elif event.key == pygame.K_PAGEUP:
                self.reorder_selection("forward")
            elif event.key == pygame.K_PAGEDOWN:
                self.reorder_selection("backward")
            elif event.key == pygame.K_TAB:
                self.cycle_selection(reverse=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_RETURN:
                self.place(self.cursor_world)
            elif event.key == pygame.K_s and not (mods & pygame.KMOD_CTRL):
                self.snap = not self.snap
            elif event.key == pygame.K_HOME:
                self.camera_x = max(0, self._required_doc_value("start")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("start")["y"] - 150)
            elif event.key == pygame.K_END:
                self.camera_x = max(0, self._required_doc_value("exit")["x"] - 200)
                self.camera_y = max(0, self._required_doc_value("exit")["y"] - 150)
            elif event.key == pygame.K_p and self.selected:
                self.open_property_dialog()
            elif event.key == pygame.K_g and mods & pygame.KMOD_SHIFT:
                self.grid = {10: 20, 20: 40, 40: 80, 80: 10}[self.grid]
            elif event.key == pygame.K_g: self.show_grid = not self.show_grid
            elif event.key in (pygame.K_EQUALS, pygame.K_PLUS): self.zoom = min(2.0, self.zoom * 1.15)
            elif event.key == pygame.K_MINUS: self.zoom = max(.25, self.zoom / 1.15)
            elif event.key == pygame.K_0: self.zoom = 1.0
            elif event.key == pygame.K_F1 or event.unicode == "?": self.help_open = not self.help_open
            elif event.key == pygame.K_F5: self.playtest(from_cursor=bool(mods & pygame.KMOD_SHIFT))
            elif event.key == pygame.K_F6: self.validation_visible = not self.validation_visible
            elif event.key == pygame.K_F7: self.show_overlays = not self.show_overlays
            elif event.key == pygame.K_F8: self.show_minimap = not self.show_minimap
            elif event.key == pygame.K_F9:
                self.layer_panel_open = not self.layer_panel_open
                if self.layer_panel_open:
                    self.palette_search_focus = False
                    self.inspector_focus_index = None
                    self.layer_focus_index = 0 if self._layer_items() else None
                else:
                    self.layer_focus_index = None
            elif pygame.K_1 <= event.key <= pygame.K_8:
                self.palette_group = event.key - pygame.K_1
                self.palette_scroll = 0
                entries = self.filtered_palette()
                self.palette_focus_tool = entries[0][1] if entries else None
                if self.palette_focus_tool: self.tool = self.palette_focus_tool
            elif event.key == pygame.K_LEFTBRACKET:
                self._cycle_palette_tool(-1)
            elif event.key == pygame.K_RIGHTBRACKET:
                self._cycle_palette_tool(1)
            elif event.key == pygame.K_a and mods & pygame.KMOD_SHIFT: self.align_selection("left")
            elif event.key == pygame.K_d and mods & pygame.KMOD_SHIFT: self.distribute_selection("x")
            elif event.key == pygame.K_ESCAPE:
                self.selected = None
                self.selected_items.clear()
        elif event.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x < SIDEBAR:
                max_scroll = max(0, len(self.filtered_palette()) * 27 - (self.screen.get_height() - STATUS - 110))
                self.palette_scroll = max(0, min(max_scroll, self.palette_scroll - event.y * 54))
            elif self.layer_panel_open and pygame.Rect(self.screen.get_width()-INSPECTOR-210,100,200,min(300,self.screen.get_height()-STATUS-120)).collidepoint((mouse_x,mouse_y)):
                count = sum(len(self.doc.get(key,[])) for key in ("platforms","hazards","decorations","enemies","collectibles"))
                visible = max(1,(min(300,self.screen.get_height()-STATUS-120)-40)//24)
                self.layer_scroll = max(0,min(max(0,count-visible),self.layer_scroll-event.y))
            elif mouse_x >= self.screen.get_width()-INSPECTOR and mouse_y >= 150:
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint((mouse_x,mouse_y)) and self.inspector_popup["kind"] == "enum":
                    visible = max(1, (self.inspector_popup_rect.height-8)//23)
                    maximum = max(0, len(self.inspector_popup["options"])-visible)
                    self.inspector_popup["scroll"] = max(0, min(maximum, self.inspector_popup.get("scroll",0)-event.y))
                else:
                    visible_height = max(0, self.screen.get_height()-330-158)
                    maximum = max(0, len(self._inspector_specs())*24-visible_height)
                    self.inspector_scroll = max(0, min(maximum, self.inspector_scroll-event.y*30))
            elif pygame.key.get_mods() & pygame.KMOD_CTRL:
                self.camera_x = max(0, self.camera_x - event.y * 80)
            elif pygame.key.get_mods() & pygame.KMOD_SHIFT:
                self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.y * 80))
            else:
                anchor_x = self.camera_x + (mouse_x - SIDEBAR) / self.zoom
                anchor_y = self.camera_y + (mouse_y - 42) / self.zoom
                self.zoom = max(.25, min(2.0, self.zoom * (1.12 if event.y > 0 else .89)))
                self.camera_x = max(0, anchor_x - (mouse_x - SIDEBAR) / self.zoom)
                self.camera_y = max(0, anchor_y - (mouse_y - 42) / self.zoom)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.space_pan_held and SIDEBAR <= event.pos[0] < self.screen.get_width() - INSPECTOR and event.pos[1] >= 42:
                self.drag_start = event.pos
                return
            if event.button == 1 and self.layer_panel_open:
                for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                    if row_rect.collidepoint(event.pos):
                        self.layer_focus_index = self.layer_scroll + row_index
                        self.layer_drag = (key,index)
                        self.layer_drop_index = row_index
                        self.layer_drop_target = (key,index)
                        return
            if event.button == 1 and self.inspector_popup and self.inspector_popup_rect and not self.inspector_popup_rect.collidepoint(event.pos):
                self.inspector_popup = None
                self.inspector_popup_rect = None
            if event.button == 1 and not (event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73):
                if self.palette_search_focus:
                    pygame.key.stop_text_input()
                self.palette_search_focus = False
            if event.button == 1 and self.context_open:
                x, y = self.context_pos
                context_height = len(self._context_actions()) * 25 + 8
                rect = pygame.Rect(min(self.screen.get_width()-170, x), min(self.screen.get_height()-context_height-6, y), 160, context_height)
                if rect.collidepoint(event.pos):
                    self.context_index = max(0, min(len(self._context_actions())-1, (event.pos[1]-rect.y-4)//25))
                    self._activate_context_item(self.context_index)
                    return
                self.context_open = False
            if event.button == 1 and self.menu_open:
                menu_x = {"File":12,"Edit":70,"View":126,"Level":188,"Play":254,"Help":312}[self.menu_open]-5
                menu_rect = pygame.Rect(menu_x, 42, 190, len(self._menu_definitions()[self.menu_open])*25+8)
                top_menu = event.pos[1] < 42 and any(x-5 <= event.pos[0] <= x+50 for x in (12,70,126,188,254,312))
                if not top_menu and not menu_rect.collidepoint(event.pos): self.menu_open = None
            if event.button == 3:
                self.context_open = False
            if event.button == 3 and SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                target = self.hit_test(self.world_pos(event.pos))
                self.selected = target
                self.selected_items = {target} if target else set()
                if target:
                    self.context_open = True
                    self.context_pos = event.pos
                    self.context_index = 0
                return
            if event.button == 1 and event.pos[1] < 42:
                menu_positions = {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}
                clicked = next((name for name, x in menu_positions.items() if x-5 <= event.pos[0] <= x+50), None)
                if clicked:
                    self.menu_open = None if self.menu_open == clicked else clicked
                    self.menu_index = 0
            elif event.button == 1 and self.menu_open and 42 <= event.pos[1] < 42+len(self._menu_definitions()[self.menu_open])*25+8 and {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]-5 <= event.pos[0] <= {"File": 12, "Edit": 70, "View": 126, "Level": 188, "Play": 254, "Help": 312}[self.menu_open]+185:
                index = (event.pos[1]-46)//25
                items = self._menu_definitions()[self.menu_open]
                if 0 <= index < len(items): self._activate_menu_item(items[index][1])
            elif event.button == 1 and event.pos[0] >= self.screen.get_width()-INSPECTOR:
                x = self.screen.get_width()-INSPECTOR+14
                if self.inspector_popup and self.inspector_popup_rect and self.inspector_popup_rect.collidepoint(event.pos):
                    self._handle_inspector_click(event.pos)
                    return
                if self.boss_fix_rect and self.boss_fix_rect.collidepoint(event.pos):
                    self.fix_boss_arena()
                elif getattr(self, "validation_fix_rect", None) and self.validation_fix_rect.collidepoint(event.pos):
                    if self.validation_fix_action == "start":
                        self.fix_start_onto_platform()
                    elif self.validation_fix_action == "enemy":
                        self.fix_enemy_platform()
                elif len(self.selected_items) > 1 and 158 <= event.pos[1] < 278:
                    actions = ("left", "right", "top", "bottom", "center-x", "center-y", "dist-x", "dist-y")
                    index = (event.pos[1]-158)//30*2 + (1 if event.pos[0] >= x+108 else 0)
                    if 0 <= index < len(actions):
                        action = actions[index]
                        self.distribute_selection(action[-1] if action.startswith("dist-") else "x") if action.startswith("dist-") else self.align_selection(action)
                elif self.validation_visible and event.pos[1] >= max(450, self.screen.get_height()-270):
                    issue_index = (event.pos[1] - max(450, self.screen.get_height()-270) - 25) // 18
                    issues = validate_level(self.doc)
                    if 0 <= issue_index < min(8, len(issues)):
                        issue = issues[issue_index]
                        self.selected = self._selection_for_issue(issue.object_id)
                        self.selected_items = {self.selected} if self.selected else set()
                        bounds = self.object_bounds(*self.selected) if self.selected else None
                        if bounds:
                            self.camera_x = max(0, bounds.centerx - 250)
                            self.camera_y = max(0, bounds.centery - 180)
                else:
                    self._handle_inspector_click(event.pos)
            elif event.button == 1:
                if event.pos[0] < SIDEBAR and 48 <= event.pos[1] <= 73:
                    self.palette_search_focus = True
                    self.palette_scroll = 0
                elif event.pos[0] < SIDEBAR and event.pos[1] >= 100:
                    self.palette_search_focus = False
                    self.hovered_tool = None
                    idx = (event.pos[1] - 104 + self.palette_scroll) // 27
                    entries = self.filtered_palette()
                    if 0 <= idx < len(entries):
                        self.tool = entries[idx][1]
                        self.palette_focus_tool = self.tool
                elif SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                    self.palette_search_focus = False
                    if self.show_minimap:
                        mini = pygame.Rect(self.screen.get_width()-INSPECTOR-150, self.screen.get_height()-STATUS-55, 140, 45)
                        if mini.collidepoint(event.pos):
                            self.camera_x = max(0, min(self._required_doc_value("width"), (event.pos[0]-mini.x)/mini.width*self._required_doc_value("width")))
                            self.camera_y = max(0, min(self._required_doc_value("height"), (event.pos[1]-mini.y)/mini.height*self._required_doc_value("height")))
                            return
                    world = self.world_pos(event.pos)
                    self.cursor_world = world
                    if self.tool == "pan":
                        self.drag_start = event.pos
                    elif self.tool == "erase":
                        target = self.hit_test(world)
                        self.selected = target
                        self.selected_items = {target} if target else set()
                        self.delete_selection()
                    elif self.tool in {"platform", "one_way", "slope", "spikes", "vent", "exit"}:
                        self.placement_start = world
                        self.placement_end = world
                    elif self.tool == "select":
                        self.palette_search_focus = False
                        handle = self.resize_handle_at(event.pos) if self.selected else None
                        if handle and self.selected:
                            bounds = self.object_bounds(*self.selected)
                            self.resize_state = (self.selected, handle, bounds.copy(), world)
                            self.resize_snapshotted = False
                            self.drag_world = None
                            return
                        target = self.hit_test(world)
                        mods = pygame.key.get_mods()
                        if mods & pygame.KMOD_SHIFT and target:
                            if target in self.selected_items:
                                self.selected_items.remove(target)
                            else:
                                self.selected_items.add(target)
                            self.selected = target if target in self.selected_items else (next(iter(self.selected_items)) if self.selected_items else None)
                        else:
                            self.selected = target
                            self.selected_items = {target} if target else set()
                        if self.selected:
                            self.drag_world = world
                            self.box_start = self.box_end = None
                        else:
                            self.box_start = world
                            self.box_end = world
                    else:
                        self.place(world)
            elif event.button == 2:
                self.drag_start = event.pos
        elif event.type == pygame.MOUSEMOTION and self.layer_drag:
            self.layer_drop_index = None
            self.layer_drop_target = None
            for row_index, (row_rect,key,index) in enumerate(self.layer_rows):
                if row_rect.collidepoint(event.pos):
                    self.layer_drop_index = row_index
                    self.layer_drop_target = (key,index)
                    break
        elif event.type == pygame.MOUSEMOTION and self.inspector_drag:
            field, start_x, original = self.inspector_drag
            delta = round((event.pos[0]-start_x)/5)
            if delta:
                value = original + delta*self._inspector_step(field)
                if field in {"width","height","w","h","objective.count"}: value = max(1 if field == "objective.count" else 10, value)
                if field == "scale": value = max(0.1, min(5.0, value))
                if field == "angle": value = max(-math.pi, min(math.pi, value))
                if field == "width": value = min(20000, value)
                if field == "height": value = min(2000, value)
                if field in {"x","y"}: value = max(0, value)
                row = next((item for item in self.inspector_rows if item["field"] == field), None)
                if row and isinstance(row["value"], int): value = int(round(value))
                if not self.inspector_drag_snapshotted:
                    self.snapshot()
                    self.inspector_drag_snapshotted = True
                self._set_inspector_value(field, value)
                self.dirty = True
        elif event.type == pygame.MOUSEMOTION and self.drag_start:
            self.camera_x = max(0, self.camera_x - event.rel[0] / self.zoom)
            self.camera_y = max(0, min(self._required_doc_value("height"), self.camera_y - event.rel[1] / self.zoom))
        elif event.type == pygame.MOUSEMOTION and self.resize_state:
            self._apply_resize(self.world_pos(event.pos))
        elif event.type == pygame.MOUSEMOTION and self.box_start:
            self.box_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and self.placement_start:
            self.placement_end = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEMOTION and event.pos[0] < SIDEBAR:
            idx = (event.pos[1] - 104 + self.palette_scroll) // 27
            entries = self.filtered_palette()
            self.hovered_tool = entries[idx][1] if 0 <= idx < len(entries) else None
            self.hover_started = pygame.time.get_ticks()
        elif event.type == pygame.MOUSEMOTION:
            self.hovered_tool = None
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button in (1, 2): self.drag_start = None
            if event.button == 1 and self.layer_drag:
                source_key, source_index = self.layer_drag
                if self.layer_drop_target and self.layer_drop_target[0] == source_key:
                    self.reorder_draw_order(source_key,source_index,self.layer_drop_target[1])
                self.layer_drag = None
                self.layer_drop_index = None
                self.layer_drop_target = None
            if event.button == 1 and self.inspector_drag:
                self.inspector_drag = None
                self.inspector_drag_snapshotted = False
            if event.button == 1 and self.resize_state:
                self.resize_state = None
                self.resize_snapshotted = False
            if event.button == 1 and self.placement_start:
                self.placement_end = self.world_pos(event.pos)
                self.place_rectangle(self.placement_start, self.placement_end)
                self.placement_start = self.placement_end = None
            if event.button == 1 and self.box_start:
                self.box_end = self.world_pos(event.pos)
                left, right = sorted((self.box_start[0], self.box_end[0]))
                top, bottom = sorted((self.box_start[1], self.box_end[1]))
                box = pygame.Rect(left, top, right-left or 1, bottom-top or 1)
                found = set()
                for key in ("platforms", "hazards", "enemies", "collectibles", "decorations"):
                    for index, _ in enumerate(self.doc.get(key, [])):
                        bounds = self.object_bounds(key, index)
                        if bounds and bounds.colliderect(box): found.add((key, index))
                for key in ("start", "exit", "boss"):
                    bounds = self.object_bounds(key, 0)
                    if bounds and bounds.colliderect(box): found.add((key, 0))
                self.selected_items = found
                self.selected = next(iter(found)) if found else None
                self.box_start = self.box_end = None
            if event.button == 1 and self.drag_world and self.selected:
                now = self.world_pos(event.pos)
                dx, dy = now[0]-self.drag_world[0], now[1]-self.drag_world[1]
                targets = set(self.selected_items) or {self.selected}
                if dx or dy:
                    self.snapshot()
                    for key, index in targets:
                        if isinstance(self.doc.get(key), list) and 0 <= index < len(self.doc.get(key, [])):
                            item = self.doc.get(key, [])[index]
                            item["x"] += dx
                            item["y"] += dy
                            if key == "movable_objects":
                                item["bounds"] = [
                                    float(item["bounds"][0]) + dx, float(item["bounds"][1]) + dx,
                                    float(item["bounds"][2]) + dy, float(item["bounds"][3]) + dy,
                                ]
                                item["stops"] = [[float(stop[0]) + dx, float(stop[1]) + dy] for stop in item.get("stops", [])]
                        elif key in ("start", "exit"):
                            self._required_doc_value(key)["x"] += dx
                            self._required_doc_value(key)["y"] += dy
                self.drag_world = None

    def _capture_editor_error(self, details: str) -> None:
        """Persist diagnostics and show a recoverable error screen instead of exiting."""
        self.fatal_error = details
        directory = self._recovery_directory()
        try:
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / "editor-errors.log").open("a", encoding="utf-8") as log:
                log.write("\n" + "=" * 72 + "\n" + details + "\n")
        except OSError:
            pass
        try:
            self._write_recovery_copy()
        except (OSError, ValueError, TypeError):
            pass

    def _draw_error_screen(self) -> None:
        self.screen.fill((24, 30, 42))
        title = self.font.render("The editor encountered an unexpected error", True, (255, 190, 130))
        self.screen.blit(title, (32, 32))
        lines = [
            "Your window is still open. A recovery copy was attempted.",
            "Press C to copy diagnostic details, or Q / close to exit.",
            *self.fatal_error.splitlines()[-18:],
        ]
        for index, line in enumerate(lines):
            surface = self.small.render(line[:150], True, (220, 226, 236))
            self.screen.blit(surface, (32, 78 + index * 22))
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            try:
                dt = self.clock.tick(60) / 1000.0
                if self.fatal_error is not None:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or (
                            event.type == pygame.KEYDOWN and event.key in (pygame.K_q, pygame.K_ESCAPE)
                        ):
                            self.running = False
                        elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                            try:
                                pygame.scrap.init()
                                pygame.scrap.put(pygame.SCRAP_TEXT, self.fatal_error.encode("utf-8"))
                            except pygame.error:
                                pass
                    self._draw_error_screen()
                    continue
                self.autosave_elapsed += dt
                if self.autosave_elapsed >= 60.0 and self.dirty:
                    try:
                        self._write_recovery_copy()
                        self.message = f"Autosaved recovery for {self.doc.get('name', 'Untitled')}"
                    except (OSError, ValueError) as error:
                        self.message = f"Autosave failed: {error}"
                    self.autosave_elapsed = 0.0
                for event in pygame.event.get():
                    self.handle(event)
                if self.dirty:
                    pygame.display.set_caption("Orca Adventure — Level Editor *")
                else:
                    pygame.display.set_caption("Orca Adventure — Level Editor")
                self.draw()
            except Exception:
                self._capture_editor_error(traceback.format_exc())
        pygame.quit()


def main(path: str | None = None) -> None:
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    Editor(path).run()


if __name__ == "__main__":
    main()
