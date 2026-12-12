"""Mouse-and-keyboard level editor shell for custom Orca levels."""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pygame

from ..custom_level import (
    BOSS_IDS, ENEMY_TYPES, FORMAT, VERSION, from_campaign_level, load_level, save_level, to_campaign_level, validate_level,
)
from ..world import create_campaign_level
from .icons import make_icon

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
    ("Select / Move", "select"), ("Platform", "platform"),
    ("One-way platform", "one_way"), ("Slope", "slope"),
    ("Spikes", "spikes"), ("Vent hazard", "vent"),
    *[(f"Enemy: {kind}", kind) for kind in sorted(ENEMY_TYPES)],
    ("Power-up: Sea berry", "sea-berry"),
    ("Power-up: Golden krill", "golden-krill"),
    ("Power-up: Bubble shell", "bubble-shell"),
    ("Power-up: Double shot", "double-shot"),
    ("Extra life", "life"), ("Checkpoint", "checkpoint"), ("Badge", "badge"),
    ("Player start", "start"), ("Exit zone", "exit"),
    *[(f"Boss: {boss}", f"boss:{boss}") for boss in sorted(BOSS_IDS)],
    *[(f"Decoration: {kind}", f"decoration:{kind}") for kind in _decoration_kinds()],
]


def new_document() -> dict:
    return {
        "format": FORMAT, "version": VERSION, "name": "Untitled Reef",
        "author": "", "description": "", "realm": "coral-coast",
        "width": 4800, "height": 840, "start": {"x": 80, "y": 432},
        "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
        "background": {"top": "#0b7189", "bottom": "#43c6ac"},
        "theme": {"terrain": "#a94f54", "trim": "#ffb36b",
                  "accent": "#ff6f91", "detail": "#ffe0a8", "style": "coral"},
        "objective": {"type": "reach_exit"}, "boss": None,
        "platforms": [{"id": "platform-1", "x": 0, "y": 480, "w": 760, "h": 80,
                       "one_way": False, "angle": 0.0},
                      {"id": "platform-2", "x": 4500, "y": 480, "w": 300, "h": 80,
                       "one_way": False, "angle": 0.0}],
        "hazards": [], "decorations": [], "enemies": [], "collectibles": [],
    }


class Editor:
    def __init__(self, path: str | None = None) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Orca Adventure — Level Editor")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 17)
        self.doc = load_level(path) if path else new_document()
        self.path = Path(path) if path else None
        self.tool = "select"
        self.palette_scroll = 0
        self.palette_query = ""
        self.palette_search_active = False
        self.icon_cache: dict[str, pygame.Surface] = {}
        self.clipboard: list[tuple[str, dict]] = []
        self.palette_group = 0
        self.camera_x = 0.0
        self.zoom = 1.0
        self.grid = GRID
        self.snap = True
        self.show_grid = True
        self.selected: tuple[str, int] | None = None
        self.selected_items: set[tuple[str, int]] = set()
        self.drag_start: tuple[int, int] | None = None
        self.drag_world: tuple[float, float] | None = None
        self.drag_mode = "move"
        self.box_start_world: tuple[float, float] | None = None
        self.box_start_screen: tuple[int, int] | None = None
        self.box_current_screen: tuple[int, int] | None = None
        self.creation_start_world: tuple[float, float] | None = None
        self.creation_current_world: tuple[float, float] | None = None
        self.undo: list[dict] = []
        self.redo: list[dict] = []
        self.dirty = False
        self.dialog = ""
        self.dialog_text = ""
        self.browser_entries: list[str] = []
        self.browser_index = 0
        self.pending_action: tuple[str, object | None] | None = None
        self.pending_cancel_dialog = ""
        self.palette_focus_index = 0
        self.message = "Ctrl+S save · Ctrl+O open · F1 help"
        self.cursor_world = (80.0, 432.0)
        self.help_open = False
        self.validation_visible = True
        self.autosave_elapsed = 0.0
        self.level_dir = Path(__file__).resolve().parents[2] / "custom_levels"
        self.level_dir.mkdir(parents=True, exist_ok=True)
        self.recovery_candidates = sorted(self.level_dir.glob("*.autosave.json"))
        self.recovery_index = 0
        self.recovery_source: Path | None = None
        if self.recovery_candidates and path is None:
            self.dialog = "recover"
        self.running = True

    def snapshot(self) -> None:
        self.undo.append(copy.deepcopy(self.doc))
        if len(self.undo) > 250:
            self.undo.pop(0)
        self.redo.clear()
        self.dirty = True

    def world_pos(self, pos: tuple[int, int], *, snap: bool = True) -> tuple[float, float]:
        x = (pos[0] - SIDEBAR) / self.zoom + self.camera_x
        y = (pos[1] - 42) / self.zoom
        if snap and self.snap:
            x = round(x / self.grid) * self.grid
            y = round(y / self.grid) * self.grid
        return x, y

    def _autosave_path(self) -> Path:
        if self.path is not None:
            stem = self.path.name.removesuffix(".orcalevel.json")
        else:
            stem = self.doc.get("name", "level")
        slug = "".join(char.lower() if char.isalnum() else "-" for char in str(stem))
        slug = "-".join(part for part in slug.split("-") if part)[:48] or "level"
        return self.level_dir / f"{slug}.autosave.json"

    def _clear_autosave(self) -> None:
        for candidate in (self._autosave_path(), self.recovery_source):
            if candidate is not None:
                try:
                    candidate.unlink(missing_ok=True)
                except OSError:
                    pass
        self.recovery_source = None

    def _write_autosave(self) -> None:
        if not self.dirty:
            return
        try:
            save_level(self._autosave_path(), self.doc)
            self.message = "Autosaved recovery copy"
        except (OSError, ValueError) as error:
            self.message = f"Autosave failed: {error}"

    def _perform_action(self, action: str, value: object | None = None) -> None:
        if action == "new":
            self.dialog = ""
            self._clear_autosave()
            self.snapshot()
            self.doc = new_document()
            self.path = None
            self.selected = None
            self.selected_items.clear()
            self.undo.clear()
            self.redo.clear()
            self.dirty = False
            self.message = "New level"
        elif action == "open":
            self.open_dialog()
        elif action == "import":
            self.dialog, self.dialog_text = "import", "1"
        elif action == "open_file" and isinstance(value, Path):
            loaded_document = load_level(value)
            self._clear_autosave()
            self.doc = loaded_document
            self.path = value
            self.dialog = ""
            self.selected = None
            self.selected_items.clear()
            self.undo.clear()
            self.redo.clear()
            self.dirty = False
            self.message = f"Opened {value.name}"
        elif action == "quit":
            self.dialog = ""
            self._clear_autosave()
            self.running = False

    def _request_action(self, action: str, value: object | None = None) -> None:
        if action == "open":
            self._perform_action(action, value)
        elif self.dirty:
            self.pending_action = (action, value)
            self.pending_cancel_dialog = "open" if action == "open_file" else ""
            self.dialog = "dirty"
            self.dialog_text = ""
        else:
            self._perform_action(action, value)

    def _finish_pending_action(self) -> None:
        pending = self.pending_action
        self.pending_action = None
        if pending:
            self._perform_action(*pending)

    def save(self) -> None:
        if self.path is None:
            self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            return
        save_level(self.path, self.doc)
        self._clear_autosave()
        self.dirty = False
        self.message = f"Saved {self.path.name}"
        self._finish_pending_action()

    def open_dialog(self) -> None:
        self.level_dir.mkdir(parents=True, exist_ok=True)
        self.browser_entries = sorted(path.name for path in self.level_dir.glob("*.orcalevel.json"))
        self.browser_index = min(self.browser_index, max(0, len(self.browser_entries)-1))
        self.dialog, self.dialog_text = "open", ""

    def finish_dialog(self) -> None:
        mode = self.dialog
        value = self.dialog_text.strip()
        if mode in {"open", "recover"} and not value:
            entries = self.browser_entries if mode == "open" else [path.name for path in self.recovery_candidates]
            if entries:
                index = self.browser_index if mode == "open" else self.recovery_index
                value = entries[index]
        if not value and mode not in {"recover"}:
            self.dialog = ""
            return
        try:
            if mode == "recover":
                if not self.recovery_candidates:
                    self.message = "No recovery copies found"
                else:
                    recovery = self.recovery_candidates[self.recovery_index]
                    self.doc = load_level(recovery)
                    self.recovery_source = recovery
                    self.path = None
                    self.dirty = True
                    self.message = f"Recovered {recovery.name}; use Save As to keep it"
            elif mode == "property":
                self._apply_property(value)
            elif mode == "level":
                self._apply_level_property(value)
            elif mode == "import":
                number = int(value)
                if number not in range(1, 22):
                    raise ValueError("Choose an authored campaign level from 1 to 21.")
                self._clear_autosave()
                self.snapshot()
                self.doc = from_campaign_level(create_campaign_level(number))
                self.path = None
                self.selected = None
                self.selected_items.clear()
                self.message = f"Imported campaign level {number}; bespoke mechanics were dropped"
            elif mode in {"save", "open", "rename"}:
                name = Path(value).name
                if name != value or name in {"", ".", ".."}:
                    raise ValueError("Use a filename without directory components.")
                if not name.endswith(".orcalevel.json"):
                    name += ".orcalevel.json"
                path = self.level_dir / name
                if mode == "save":
                    save_level(path, self.doc)
                    self._clear_autosave()
                    self.path = path
                    self.dirty = False
                    self.message = f"Saved {path.name}"
                    had_pending_action = self.pending_action is not None
                    self._finish_pending_action()
                    self.pending_cancel_dialog = ""
                    if had_pending_action:
                        return
                elif mode == "open":
                    self._request_action("open_file", path)
                    if self.dialog != "dirty":
                        self.dialog = ""
                    return
                elif mode == "rename":
                    if self.browser_entries and self.browser_index < len(self.browser_entries):
                        old_path = self.level_dir / self.browser_entries[self.browser_index]
                        if old_path.exists():
                            if path.exists() and path != old_path:
                                raise ValueError(f"{path.name} already exists.")
                            old_path.rename(path)
                            if self.path == old_path: self.path = path
                            self.message = f"Renamed to {path.name}"
            elif mode == "delete_confirm":
                if value.lower() in {"y", "yes"} and self.browser_entries:
                    path = self.level_dir / self.browser_entries[self.browser_index]
                    path.unlink(missing_ok=True)
                    if self.path == path:
                        self.path = None
                        self.dirty = True
                    self.message = f"Deleted {path.name}"
                    self.browser_entries = sorted(item.name for item in self.level_dir.glob("*.orcalevel.json"))
                    self.browser_index = min(self.browser_index, max(0, len(self.browser_entries)-1))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.message = str(exc)
        self.dialog = ""

    def _apply_property(self, expression: str) -> None:
        if not self.selected or "=" not in expression:
            raise ValueError("Property format is field=value; select an object first.")
        field, raw = (part.strip() for part in expression.split("=", 1))
        key, index = self.selected
        item = self.doc[key][index] if key in self.doc and isinstance(self.doc[key], list) else self.doc.get(key)
        if not isinstance(item, dict) or field not in item:
            raise ValueError(f"{field!r} is not editable on this selection.")
        original = item[field]
        if isinstance(original, bool):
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
            self.snapshot()
            self.doc[field] = raw
        elif field in {"width", "height"}:
            self.snapshot()
            self.doc[field] = int(raw)
        elif field == "objective":
            if raw not in {"reach_exit", "collect_all_badges", "collect_n", "defeat_boss", "defeat_all_enemies"}:
                raise ValueError("Unknown objective type.")
            self.snapshot()
            self.doc["objective"] = {"type": raw}
        elif field in {"objective.count"}:
            self.snapshot()
            self.doc.setdefault("objective", {})["count"] = int(raw)
        elif field in {"objective.target"}:
            if raw not in {"badge", "powerup", "either"}:
                raise ValueError("Objective target must be badge, powerup or either.")
            self.snapshot()
            self.doc.setdefault("objective", {})["target"] = raw
        elif field.startswith("background.") or field.startswith("theme."):
            group, name = field.split(".", 1)
            if group == "background" and name not in {"top", "bottom"}:
                raise ValueError("Background fields are top and bottom.")
            if group == "theme" and name not in {"terrain", "trim", "accent", "detail", "style"}:
                raise ValueError("Unknown theme field.")
            if name != "style":
                if len(raw) != 7 or not raw.startswith("#"):
                    raise ValueError("Colours must use #RRGGBB.")
                int(raw[1:], 16)
            self.snapshot()
            self.doc.setdefault(group, {})[name] = raw.lower() if name != "style" else raw
        elif field == "boss":
            self.snapshot()
            self.doc["boss"] = None if raw.lower() in {"", "none"} else {"id": raw}
        else:
            raise ValueError("Editable level fields: metadata, dimensions, objective, boss, background and theme.")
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
                item = self.doc["collectibles"][self.selected[1]]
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

    def _selection_for_issue(self, object_id: str | None) -> tuple[str, int] | None:
        if not object_id:
            return None
        for key in ("platforms", "hazards", "enemies", "collectibles"):
            for index, item in enumerate(self.doc.get(key, [])):
                if item.get("id") == object_id:
                    return key, index
        if object_id == "start":
            return "start", 0
        if object_id == "exit":
            return "exit", 0
        return None

    def select_all(self) -> None:
        candidates = [(key, index) for key in ("platforms", "hazards", "enemies", "collectibles", "decorations")
                      for index in range(len(self.doc.get(key, [])))]
        self.selected_items = set(candidates)
        self.selected = candidates[0] if candidates else None
        self.message = f"Selected {len(candidates)} objects"

    def delete_selection(self) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        removable = [(key, index) for key, index in targets
                     if key in self.doc and isinstance(self.doc[key], list)
                     and 0 <= index < len(self.doc[key])]
        if not removable:
            if self.selected:
                self.message = "Start, exit and boss markers cannot be deleted; move or replace them"
            return
        self.snapshot()
        removed_platforms = {self.doc[key][index].get("id") for key, index in removable if key == "platforms"}
        for key in {key for key, _ in removable}:
            for _, index in sorted((item for item in removable if item[0] == key), key=lambda item: item[1], reverse=True):
                self.doc[key].pop(index)
        if removed_platforms:
            fallback = self.doc["platforms"][0]["id"] if self.doc["platforms"] else ""
            for enemy in self.doc["enemies"]:
                if enemy.get("platform") in removed_platforms:
                    enemy["platform"] = fallback
        self.message = f"Deleted {len(removable)} object(s)"
        self.selected = None
        self.selected_items.clear()

    def copy_selection(self) -> None:
        self.clipboard = []
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        for key, index in targets:
            if key in self.doc and isinstance(self.doc[key], list) and 0 <= index < len(self.doc[key]):
                self.clipboard.append((key, copy.deepcopy(self.doc[key][index])))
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
            if key == "enemies" and self.doc["platforms"]:
                item["platform"] = min(self.doc["platforms"], key=lambda p: abs(p["x"] - item["x"]))["id"]
            self.doc[key].append(item)
            self.selected = (key, len(self.doc[key]) - 1)
            self.selected_items.add(self.selected)
        self.message = f"Pasted {len(self.selected_items)} object(s)"

    def duplicate_selection(self) -> None:
        self.copy_selection()
        self.paste_selection()

    def _unique_id(self, prefix: str) -> str:
        used = {str(item.get("id")) for key in ("platforms", "hazards", "enemies", "collectibles")
                for item in self.doc.get(key, [])}
        index = 1
        while f"{prefix}-{index}" in used:
            index += 1
        return f"{prefix}-{index}"

    def nudge_selection(self, dx: float, dy: float) -> None:
        targets = set(self.selected_items) or ({self.selected} if self.selected else set())
        if not targets:
            return
        self.snapshot()
        for key, index in targets:
            if key in self.doc and isinstance(self.doc[key], list) and 0 <= index < len(self.doc[key]):
                item = self.doc[key][index]
                item["x"] = float(item.get("x", 0)) + dx
                item["y"] = float(item.get("y", 0)) + dy
            elif key in ("start", "exit"):
                self.doc[key]["x"] += dx
                self.doc[key]["y"] += dy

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

    def _selection_objects(self) -> list[dict]:
        targets = sorted(self.selected_items or ({self.selected} if self.selected else set()))
        result = []
        for key, index in targets:
            if key in self.doc and isinstance(self.doc[key], list) and 0 <= index < len(self.doc[key]):
                result.append(self.doc[key][index])
        return result

    def align_selection(self, mode: str) -> None:
        objects = self._selection_objects()
        if len(objects) < 2:
            self.message = "Select at least two objects to align"
            return
        bounds = [(obj, float(obj.get("x", 0)), float(obj.get("y", 0)),
                   float(obj.get("w", 32)), float(obj.get("h", 24))) for obj in objects]
        left = min(x for _, x, _, _, _ in bounds)
        right = max(x + w for _, x, _, w, _ in bounds)
        top = min(y for _, _, y, _, _ in bounds)
        bottom = max(y + h for _, _, y, _, h in bounds)
        self.snapshot()
        for obj, x, y, w, h in bounds:
            if mode == "left": obj["x"] = left
            elif mode == "right": obj["x"] = right - w
            elif mode == "top": obj["y"] = top
            elif mode == "bottom": obj["y"] = bottom - h
            elif mode == "center-x": obj["x"] = (left + right - w) / 2
            elif mode == "center-y": obj["y"] = (top + bottom - h) / 2
        self.message = f"Aligned {len(objects)} objects ({mode})"

    def distribute_selection(self, axis: str = "x") -> None:
        objects = self._selection_objects()
        if len(objects) < 3:
            self.message = "Select at least three objects to distribute"
            return
        objects.sort(key=lambda obj: float(obj.get(axis, 0)))
        first = float(objects[0].get(axis, 0))
        last = float(objects[-1].get(axis, 0))
        step = (last - first) / (len(objects) - 1)
        self.snapshot()
        for index, obj in enumerate(objects[1:-1], 1):
            obj[axis] = first + step * index
        self.message = f"Distributed {len(objects)} objects horizontally" if axis == "x" else f"Distributed {len(objects)} objects vertically"

    def resize_selection(self, dx: float, dy: float) -> None:
        if not self.selected:
            return
        key, index = self.selected
        obj = self.doc[key][index] if key in self.doc and isinstance(self.doc[key], list) else self.doc.get(key)
        if not isinstance(obj, dict) or not any(field in obj for field in ("w", "h")):
            return
        self.snapshot()
        if "w" in obj: obj["w"] = max(10.0, float(obj["w"]) + dx)
        if "h" in obj: obj["h"] = max(10.0, float(obj["h"]) + dy)
        self.message = "Resized selection"

    def select_in_world_rect(self, start: tuple[float, float], end: tuple[float, float]) -> None:
        """Select every placeable object intersecting a world-space marquee."""
        left, right = sorted((start[0], end[0]))
        top, bottom = sorted((start[1], end[1]))
        selected: set[tuple[str, int]] = set()
        sizes = {
            "platforms": lambda item: (item.get("w", 0), item.get("h", 0)),
            "hazards": lambda item: (item.get("w", 0), item.get("h", 0)),
            "enemies": lambda item: (32, 24),
            "collectibles": lambda item: (24, 24),
            "decorations": lambda item: (18, 24),
        }
        for key, size in sizes.items():
            for index, item in enumerate(self.doc.get(key, [])):
                width, height = size(item)
                x, y = float(item.get("x", 0)), float(item.get("y", 0))
                if x <= right and x + width >= left and y <= bottom and y + height >= top:
                    selected.add((key, index))
        self.selected_items = selected
        self.selected = min(selected, key=lambda item: (item[0], item[1])) if selected else None
        self.message = f"Selected {len(selected)} object(s)"

    def rotate_selection_to(self, pointer: tuple[float, float]) -> None:
        if not self.selected or self.selected[0] != "platforms":
            return
        key, index = self.selected
        platform = self.doc[key][index]
        center_x = float(platform["x"]) + float(platform["w"]) / 2
        center_y = float(platform["y"]) + float(platform["h"]) / 2
        import math
        angle = math.atan2(pointer[1] - center_y, pointer[0] - center_x) + math.pi / 2
        self.snapshot()
        platform["angle"] = (angle + math.pi) % (2 * math.pi) - math.pi
        self.message = "Rotated platform"

    def open_property_dialog(self) -> None:
        key, index = self.selected
        item = self.doc[key][index] if key in self.doc and isinstance(self.doc[key], list) else self.doc.get(key, {})
        if not isinstance(item, dict):
            return
        field = next((name for name in ("x", "y", "w", "h", "angle", "scale", "kind", "type", "one_way")
                      if name in item), None)
        if field:
            self.dialog = "property"
            self.dialog_text = f"{field}="

    def place_rectangle(self, tool: str, start: tuple[float, float], end: tuple[float, float]) -> None:
        """Create a platform or hazard from a dragged world-space rectangle."""
        x1, x2 = sorted((start[0], end[0]))
        y1, y2 = sorted((start[1], end[1]))
        width, height = x2 - x1, y2 - y1
        if width < 10 and height < 10:
            width, height = ((70, 60) if tool == "vent" else
                             (70, 22) if tool == "spikes" else (180, 20))
        else:
            width, height = max(10, width), max(10, height)
        self.snapshot()
        if tool in ("platform", "one_way", "slope"):
            self.doc["platforms"].append({
                "id": self._unique_id("platform"), "x": x1, "y": y1,
                "w": width, "h": height, "one_way": tool != "platform",
                "angle": 0.18 if tool == "slope" else 0.0,
            })
            self.selected = ("platforms", len(self.doc["platforms"]) - 1)
        elif tool in ("spikes", "vent"):
            self.doc["hazards"].append({
                "id": self._unique_id("hazard"), "kind": tool,
                "x": x1, "y": y1, "w": width, "h": height,
            })
            self.selected = ("hazards", len(self.doc["hazards"]) - 1)
        self.selected_items = {self.selected} if self.selected else set()
        self.message = f"Created {tool} ({round(width)} × {round(height)})"

    def place(self, world: tuple[float, float]) -> None:
        x, y = world
        tool = self.tool
        if tool == "select":
            self.selected = self.hit_test(world)
            self.selected_items = {self.selected} if self.selected else set()
            return
        self.snapshot()
        if tool in ("platform", "one_way", "slope"):
            pid = self._unique_id("platform")
            self.doc["platforms"].append({
                "id": pid, "x": x, "y": y, "w": 180, "h": 20,
                "one_way": tool != "platform", "angle": 0.18 if tool == "slope" else 0.0,
            })
            self.selected = ("platforms", len(self.doc["platforms"]) - 1)
        elif tool in ("spikes", "vent"):
            self.doc["hazards"].append({"id": self._unique_id("hazard"),
                "kind": tool, "x": x, "y": y, "w": 70, "h": 24 if tool == "spikes" else 60})
            self.selected = ("hazards", len(self.doc["hazards"]) - 1)
        elif tool in ENEMY_TYPES:
            platforms = self.doc["platforms"]
            if not platforms:
                self.message = "Add a platform before placing an enemy"
                return
            host = min(platforms, key=lambda p: abs((p["x"] + p["w"]/2) - x))
            self.doc["enemies"].append({"id": self._unique_id("enemy"),
                "type": tool, "x": x, "y": y, "platform": host["id"]})
            self.selected = ("enemies", len(self.doc["enemies"]) - 1)
        elif tool.startswith("boss:"):
            self.doc["boss"] = {"id": tool.split(":", 1)[1]}
            self.selected = ("boss", 0)
        elif tool in ("start", "exit"):
            self.doc[tool] = ({"x": x, "y": y} if tool == "start"
                              else {"x": x, "y": y, "w": 70, "h": 90})
            self.selected = (tool, 0)
        elif tool in ("sea-berry", "golden-krill", "bubble-shell", "double-shot"):
            self.doc["collectibles"].append({"id": self._unique_id("collectible"),
                "kind": "powerup", "power_up": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc["collectibles"]) - 1)
        elif tool in ("life", "checkpoint", "badge"):
            self.doc["collectibles"].append({"id": self._unique_id("collectible"),
                "kind": tool, "x": x, "y": y})
            self.selected = ("collectibles", len(self.doc["collectibles"]) - 1)
        elif tool.startswith("decoration:"):
            kind = tool.split(":", 1)[1]
            self.doc["decorations"].append({"kind": kind, "x": x, "y": y, "scale": 1.0})
            self.selected = ("decorations", len(self.doc["decorations"]) - 1)
        if self.selected is not None:
            self.selected_items = {self.selected}

    def hit_test(self, point: tuple[float, float]) -> tuple[str, int] | None:
        x, y = point
        for key in ("collectibles", "enemies", "hazards", "platforms"):
            for i in range(len(self.doc[key]) - 1, -1, -1):
                obj = self.doc[key][i]
                ox, oy = obj["x"], obj["y"]
                w, h = obj.get("w", 38), obj.get("h", 28)
                if ox <= x <= ox + w and oy <= y <= oy + h:
                    return key, i
        if abs(x - self.doc["start"]["x"]) < 24 and abs(y - self.doc["start"]["y"]) < 24:
            return "start", 0
        exit_box = self.doc["exit"]
        if exit_box["x"] <= x <= exit_box["x"] + exit_box["w"] and exit_box["y"] <= y <= exit_box["y"] + exit_box["h"]:
            return "exit", 0
        for i in range(len(self.doc["decorations"]) - 1, -1, -1):
            item = self.doc["decorations"][i]
            extent = 24 * item.get("scale", 1)
            if abs(x - item["x"]) < extent and abs(y - item["y"]) < extent:
                return "decorations", i
        return None

    def filtered_palette(self) -> list[tuple[str, str]]:
        query = self.palette_query.casefold().strip()
        if not query:
            return PALETTE
        return [(label, tool) for label, tool in PALETTE
                if query in label.casefold() or query in tool.casefold()]

    def draw(self) -> None:
        self.screen.fill((15, 27, 43))
        sw, sh = self.screen.get_size()
        canvas = pygame.Rect(SIDEBAR, 42, sw - SIDEBAR - INSPECTOR, sh - STATUS - 42)
        pygame.draw.rect(self.screen, (19, 51, 70), canvas)
        pygame.draw.rect(self.screen, (35, 44, 58), (0, 0, sw, 42))
        title = self.font.render("FILE   EDIT   VIEW   LEVEL   PLAY   HELP", True, (235, 242, 247))
        self.screen.blit(title, (14, 13))
        pygame.draw.rect(self.screen, (27, 37, 52), (0, 42, SIDEBAR, sh - STATUS - 42))
        pygame.draw.rect(self.screen, (27, 37, 52), (sw - INSPECTOR, 42, INSPECTOR, sh - STATUS - 42))
        search_rect = pygame.Rect(8, 48, SIDEBAR-16, 25)
        pygame.draw.rect(self.screen, (12, 24, 37), search_rect, border_radius=4)
        search_colour = (255, 220, 135) if self.palette_search_active else (160, 183, 197)
        search_text = self.palette_query or "Search palette (/)"
        self.screen.blit(self.small.render(search_text[:23], True, search_colour), (search_rect.x+6, search_rect.y+6))
        self.screen.set_clip(pygame.Rect(0, 76, SIDEBAR, sh - STATUS - 76))
        for i, (label, tool) in enumerate(self.filtered_palette()):
            y = 80 + i * 27 - self.palette_scroll
            if y < 46 or y > sh - STATUS - 24:
                continue
            active = tool == self.tool
            focused = self.palette_search_active and i == self.palette_focus_index
            rect = pygame.Rect(8, y, SIDEBAR - 16, 24)
            pygame.draw.rect(self.screen, (54, 105, 130) if active else (38, 55, 73), rect, border_radius=4)
            if focused: pygame.draw.rect(self.screen, (255, 220, 135), rect, 2, border_radius=4)
            icon = self.icon_cache.get(tool)
            if icon is None:
                icon = make_icon(tool, 40)
                self.icon_cache[tool] = icon
            self.screen.blit(pygame.transform.smoothscale(icon, (22, 22)), (10, y + 1))
            self.screen.blit(self.small.render(label, True, (245, 248, 250)), (38, y + 5))
        self.screen.set_clip(None)
        self._draw_world(canvas)
        self._draw_inspector(sw, sh)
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
        pygame.display.flip()

    def _draw_world(self, canvas: pygame.Rect) -> None:
        top = pygame.Color(self.doc["background"]["top"])
        bottom = pygame.Color(self.doc["background"]["bottom"])
        for y in range(canvas.height):
            t = y / max(1, canvas.height)
            colour = tuple(round(top[i] * (1-t) + bottom[i] * t) for i in range(3))
            pygame.draw.line(self.screen, colour, (canvas.left, canvas.top+y), (canvas.right, canvas.top+y))
        def screen_rect(x, y, w, h):
            return pygame.Rect(round(canvas.left + (x-self.camera_x)*self.zoom),
                               round(canvas.top + y*self.zoom),
                               max(1, round(w*self.zoom)), max(1, round(h*self.zoom)))
        if self.show_grid and self.zoom >= .35:
            step = max(10, self.grid)
            first = int(self.camera_x // step) * step
            for x in range(first, int(self.camera_x + canvas.width/self.zoom) + step, step):
                sx = round(canvas.left + (x-self.camera_x)*self.zoom)
                pygame.draw.line(self.screen, (55, 94, 108), (sx, canvas.top), (sx, canvas.bottom), 1)
            for y in range(0, int(self.doc["height"]), step):
                sy = round(canvas.top + y*self.zoom)
                if canvas.top <= sy <= canvas.bottom:
                    pygame.draw.line(self.screen, (55, 94, 108), (canvas.left, sy), (canvas.right, sy), 1)
        for i, p in enumerate(self.doc["platforms"]):
            rect = screen_rect(p["x"], p["y"], p["w"], p["h"])
            colour = (185, 102, 91) if not p.get("one_way") else (237, 177, 108)
            angle = float(p.get("angle", 0.0))
            if abs(angle) > 1e-5:
                import math
                center = pygame.Vector2(rect.center)
                half_w, half_h = rect.width / 2, rect.height / 2
                corners = [pygame.Vector2(-half_w, -half_h), pygame.Vector2(half_w, -half_h),
                           pygame.Vector2(half_w, half_h), pygame.Vector2(-half_w, half_h)]
                rotated = []
                for corner in corners:
                    corner.rotate_ip(-math.degrees(angle))
                    rotated.append((round(center.x + corner.x), round(center.y + corner.y)))
                pygame.draw.polygon(self.screen, colour, rotated)
                if self.selected == ("platforms", i) or ("platforms", i) in self.selected_items:
                    pygame.draw.polygon(self.screen, (255, 255, 255), rotated, 2)
            else:
                pygame.draw.rect(self.screen, colour, rect, border_radius=4)
                if self.selected == ("platforms", i) or ("platforms", i) in self.selected_items:
                    pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        for i, h in enumerate(self.doc["hazards"]):
            rect = screen_rect(h["x"], h["y"], h["w"], h["h"])
            pygame.draw.rect(self.screen, (240, 91, 93), rect)
            if self.selected == ("hazards", i) or ("hazards", i) in self.selected_items: pygame.draw.rect(self.screen, (255,255,255), rect, 2)
        for i, e in enumerate(self.doc["enemies"]):
            rect = screen_rect(e["x"], e["y"], 32, 24)
            pygame.draw.ellipse(self.screen, (226, 124, 111), rect)
            self.screen.blit(self.small.render(e["type"][:3], True, (20, 25, 30)), rect.topleft)
            if ("enemies", i) in self.selected_items or self.selected == ("enemies", i): pygame.draw.ellipse(self.screen, (255,255,255), rect, 2)
        for i, c in enumerate(self.doc["collectibles"]):
            pos = screen_rect(c["x"], c["y"], 24, 24)
            pygame.draw.circle(self.screen, (255, 218, 112), pos.center, max(5, pos.width//2))
            if ("collectibles", i) in self.selected_items or self.selected == ("collectibles", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(6, pos.width//2), 2)
        for i, d in enumerate(self.doc["decorations"]):
            pos = screen_rect(d["x"], d["y"], 18, 24)
            pygame.draw.circle(self.screen, (82, 191, 157), pos.center, max(4, pos.width//2))
            if ("decorations", i) in self.selected_items or self.selected == ("decorations", i): pygame.draw.circle(self.screen, (255,255,255), pos.center, max(5, pos.width//2), 2)
        cursor = screen_rect(self.cursor_world[0], self.cursor_world[1], 12, 12)
        pygame.draw.circle(self.screen, (255, 245, 180), cursor.center, max(4, round(5*self.zoom)), 1)
        start = screen_rect(self.doc["start"]["x"], self.doc["start"]["y"], 18, 26)
        pygame.draw.polygon(self.screen, (245, 245, 245), [start.topleft, (start.left+start.width, start.top+6), (start.left, start.bottom)])
        ex = self.doc["exit"]
        pygame.draw.rect(self.screen, (114, 221, 193), screen_rect(ex["x"], ex["y"], ex["w"], ex["h"]), 2)
        if self.drag_mode == "create_rect" and self.creation_start_world and self.creation_current_world:
            x1, x2 = sorted((self.creation_start_world[0], self.creation_current_world[0]))
            y1, y2 = sorted((self.creation_start_world[1], self.creation_current_world[1]))
            preview = screen_rect(x1, y1, max(10, x2-x1), max(10, y2-y1))
            pygame.draw.rect(self.screen, (255, 230, 150), preview, 2)
        if self.selected:
            key, index = self.selected
            obj = self.doc[key][index] if key in self.doc and isinstance(self.doc[key], list) else self.doc.get(key)
            if isinstance(obj, dict) and "w" in obj and "h" in obj:
                bounds = screen_rect(obj["x"], obj["y"], obj["w"], obj["h"])
                if key != "platforms" or abs(float(obj.get("angle", 0.0))) < 1e-5:
                    pygame.draw.rect(self.screen, (255, 255, 255), bounds, 2)
                pygame.draw.rect(self.screen, (255, 220, 135), (bounds.right-6, bounds.bottom-6, 12, 12))
                if key == "platforms":
                    rotate_handle = (bounds.centerx, bounds.top - 18)
                    pygame.draw.line(self.screen, (255, 220, 135), (bounds.centerx, bounds.top), rotate_handle, 2)
                    pygame.draw.circle(self.screen, (255, 220, 135), rotate_handle, 6)
        if getattr(self, "box_start_screen", None) and getattr(self, "box_current_screen", None):
            marquee = pygame.Rect(*self.box_start_screen, 1, 1)
            marquee.width = self.box_current_screen[0] - self.box_start_screen[0]
            marquee.height = self.box_current_screen[1] - self.box_start_screen[1]
            marquee.normalize()
            pygame.draw.rect(self.screen, (130, 220, 235), marquee, 1)
        # Mini-map: full level extent and current viewport.
        mini = pygame.Rect(canvas.right-154, canvas.top+12, 142, 52)
        pygame.draw.rect(self.screen, (13, 27, 40), mini, border_radius=4)
        scale = (mini.width-8) / max(1, self.doc["width"])
        for platform in self.doc["platforms"]:
            px = mini.x+4+round(platform["x"]*scale)
            py = mini.y+4+round(platform["y"]/max(1,self.doc["height"])*(mini.height-8))
            pygame.draw.rect(self.screen, (183, 126, 104), (px, py, max(1, round(platform["w"]*scale)), 3))
        view_width = canvas.width / self.zoom
        view = pygame.Rect(mini.x+4+round(self.camera_x*scale), mini.y+4,
                           max(3, round(view_width*scale)), mini.height-8)
        pygame.draw.rect(self.screen, (255, 230, 155), view, 1)

    def _draw_inspector(self, sw: int, sh: int) -> None:
        x = sw - INSPECTOR + 14
        self.screen.blit(self.font.render("Properties", True, (240, 244, 247)), (x, 56))
        self.screen.blit(self.small.render(self.doc.get("name", "Untitled")[:30], True, (191, 213, 226)), (x, 84))
        self.screen.blit(self.small.render(f"World: {self.doc['width']} × {self.doc['height']}", True, (191, 213, 226)), (x, 104))
        y = 132
        self.inspector_rows = []
        if self.selected:
            key, index = self.selected
            obj = self.doc[key][index] if key in self.doc and isinstance(self.doc[key], list) else self.doc.get(key, {})
            self.screen.blit(self.small.render(f"Selected: {key} {index+1}", True, (255, 220, 135)), (x, y))
            y += 24
            editable = ("x", "y", "w", "h", "angle", "scale", "kind", "type", "power_up", "platform", "one_way")
            if key == "boss": editable = ("id",)
            if isinstance(obj, dict):
                for field in editable:
                    if field not in obj: continue
                    rect = pygame.Rect(x, y, INSPECTOR-28, 22)
                    pygame.draw.rect(self.screen, (38, 55, 73), rect, border_radius=3)
                    value = str(obj[field])
                    self.screen.blit(self.small.render(f"{field}: {value[:22]}", True, (220, 230, 238)), (x+5, y+4))
                    self.inspector_rows.append((rect, field))
                    y += 25
            self.screen.blit(self.small.render("Click a field or press P to edit", True, (148, 183, 199)), (x, y+2))
            y += 24
        else:
            self.screen.blit(self.font.render("Level settings", True, (220, 230, 238)), (x, y))
            y += 26
            for field in ("name", "author", "description", "width", "height", "objective", "objective.count", "objective.target", "boss", "background.top", "background.bottom", "theme.terrain", "theme.trim", "theme.accent", "theme.detail", "theme.style"):
                rect = pygame.Rect(x, y, INSPECTOR-28, 22)
                pygame.draw.rect(self.screen, (38, 55, 73), rect, border_radius=3)
                if "." in field:
                    group, name = field.split(".", 1)
                    value = self.doc.get(group, {}).get(name, "")
                else:
                    value = self.doc.get(field, "")
                self.screen.blit(self.small.render(f"{field}: {str(value)[:20]}", True, (220, 230, 238)), (x+5, y+4))
                self.inspector_rows.append((rect, field))
                y += 25
        if self.validation_visible:
            issues = validate_level(self.doc)
            y = max(y+12, sh - min(250, len(issues)*19+42))
            self.screen.blit(self.font.render("Validation", True, (240, 244, 247)), (x, y))
            for i, issue in enumerate(issues[:8]):
                colour = (255, 130, 130) if issue.severity == "error" else (255, 210, 125)
                marker = "!" if issue.severity == "error" else "△"
                self.screen.blit(self.small.render(f"{marker} {str(issue)[:29]}", True, colour), (x, y+24+i*19))

    def _draw_help(self, sw: int, sh: int) -> None:
        lines = (
            "EDITOR SHORTCUTS",
            "Ctrl+N New  Ctrl+O Open  Ctrl+S Save  Ctrl+Shift+S Save As  Ctrl+Q Quit",
            "Ctrl+I Import  Ctrl+Z/Y Undo/Redo  Ctrl+C/X/V Copy/Cut/Paste  Ctrl+D Duplicate",
            "Ctrl+A Select all  Delete Remove  Tab Cycle  Arrows Nudge / move placement cursor",
            "/ Search palette  Up/Down choose tool  Enter arm tool or place at cursor",
            "Drag empty canvas to marquee-select; drag platform/hazard tool to size",
            "Drag selected object to move; lower-right handle resize; platform top handle rotate",
            "Ctrl+Alt+Arrow Align  Ctrl+Shift+H/V Distribute  Alt+Arrow 1px Nudge",
            "G Grid  Shift+G Size  S Snap  +/-/0 Zoom",
            "Browser: Up/Down select  R Rename  Delete Remove  Dirty prompt: S/D/C",
            "Home/End Start/Exit  +/-/0 Zoom  F5 Test  Shift+F5 Cursor  F6 Validate  F1 Help",
        )
        panel = pygame.Rect(90, 110, min(900, sw - 180), min(430, sh - 150))
        pygame.draw.rect(self.screen, (18, 30, 47), panel, border_radius=10)
        pygame.draw.rect(self.screen, (128, 191, 205), panel, 2, border_radius=10)
        for index, line in enumerate(lines):
            self.screen.blit(self.font.render(line, True, (242, 247, 250)), (panel.x + 22, panel.y + 22 + index * 39))

    def _draw_dialog(self, sw: int, sh: int) -> None:
        height = 360 if self.dialog in {"open", "recover"} else 190 if self.dialog in {"dirty", "delete_confirm"} else 150
        rect = pygame.Rect(sw//2-250, sh//2-height//2, 500, height)
        pygame.draw.rect(self.screen, (23, 35, 51), rect, border_radius=8)
        pygame.draw.rect(self.screen, (128, 191, 205), rect, 2, border_radius=8)
        heading = ("Unsaved changes · S Save · D Discard · C Cancel" if self.dialog == "dirty" else
            "Delete selected level? Y confirm · N cancel" if self.dialog == "delete_confirm" else
            "Rename selected level · enter new filename" if self.dialog == "rename" else
            "Recover autosave · ↑/↓ choose · Enter recover · Esc skip" if self.dialog == "recover" else (
            "Open levels · ↑/↓ choose · Enter open · R rename · Delete remove" if self.dialog == "open" else (
            "Import campaign level number (1–21)" if self.dialog == "import" else
            "Edit property as field=value" if self.dialog == "property" else
            "Edit level property as field=value" if self.dialog == "level" else
            "Save as · enter filename"
        )))
        self.screen.blit(self.font.render(heading, True, (245,245,245)), (rect.x+18, rect.y+16))
        if self.dialog == "recover":
            for index, recovery in enumerate(self.recovery_candidates[:10]):
                colour = (255, 220, 135) if index == self.recovery_index else (210, 221, 229)
                self.screen.blit(self.small.render(recovery.name[:48], True, colour), (rect.x+22, rect.y+52+index*22))
        if self.dialog == "open":
            for index, name in enumerate(self.browser_entries[:10]):
                colour = (255, 220, 135) if index == self.browser_index else (210, 221, 229)
                self.screen.blit(self.small.render(name[:48], True, colour), (rect.x+22, rect.y+52+index*22))
            if not self.browser_entries:
                self.screen.blit(self.small.render("No saved levels yet. Type a new filename below to open by name.", True, (190, 205, 215)), (rect.x+22, rect.y+56))
        pygame.draw.rect(self.screen, (10, 18, 29), (rect.x+18, rect.bottom-54, rect.width-36, 36))
        self.screen.blit(self.font.render(self.dialog_text, True, (255,255,255)), (rect.x+26, rect.bottom-46))

    def handle(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self._request_action("quit")
        elif self.dialog and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.dialog = ""
                if self.pending_action:
                    self.pending_action = None
                    self.dialog = self.pending_cancel_dialog
                    self.pending_cancel_dialog = ""
            elif self.dialog == "dirty" and event.key in (pygame.K_s, pygame.K_d, pygame.K_c):
                if event.key == pygame.K_c:
                    self.pending_action = None
                    self.dialog = self.pending_cancel_dialog
                    self.pending_cancel_dialog = ""
                elif event.key == pygame.K_d:
                    pending = self.pending_action
                    self.pending_action = None
                    self.pending_cancel_dialog = ""
                    self.dialog = ""
                    if pending: self._perform_action(*pending)
                else:
                    self.dialog = ""
                    self.save()
            elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_a: self.dialog_text = ""
            elif self.dialog in ("open", "recover") and not self.dialog_text and event.key in (pygame.K_UP, pygame.K_DOWN):
                entries = self.browser_entries if self.dialog == "open" else self.recovery_candidates
                if entries:
                    delta = -1 if event.key == pygame.K_UP else 1
                    if self.dialog == "open": self.browser_index = (self.browser_index + delta) % len(entries)
                    else: self.recovery_index = (self.recovery_index + delta) % len(entries)
            elif self.dialog == "open" and event.key == pygame.K_DELETE and self.browser_entries:
                self.dialog, self.dialog_text = "delete_confirm", ""
            elif self.dialog == "open" and event.key == pygame.K_r and self.browser_entries:
                self.dialog, self.dialog_text = "rename", self.browser_entries[self.browser_index]
            elif self.dialog == "delete_confirm" and event.key == pygame.K_y:
                self.dialog_text = "yes"
                self.finish_dialog()
            elif self.dialog == "delete_confirm" and event.key in (pygame.K_n, pygame.K_ESCAPE):
                self.dialog = ""
            elif event.key == pygame.K_RETURN: self.finish_dialog()
            elif event.key == pygame.K_BACKSPACE: self.dialog_text = self.dialog_text[:-1]
            elif event.unicode and event.unicode.isprintable(): self.dialog_text += event.unicode
            return
        elif event.type == pygame.KEYDOWN:
            mods = pygame.key.get_mods()
            if self.palette_search_active:
                entries = self.filtered_palette()
                if event.key == pygame.K_ESCAPE:
                    self.palette_search_active = False
                elif event.key == pygame.K_RETURN:
                    if entries:
                        self.palette_focus_index = max(0, min(self.palette_focus_index, len(entries)-1))
                        self.tool = entries[self.palette_focus_index][1]
                        self.palette_search_active = False
                        self.message = f"Selected tool: {entries[self.palette_focus_index][0]}"
                elif event.key in (pygame.K_UP, pygame.K_DOWN) and entries:
                    delta = -1 if event.key == pygame.K_UP else 1
                    self.palette_focus_index = (self.palette_focus_index + delta) % len(entries)
                    self.palette_scroll = max(0, self.palette_focus_index * 27 - (self.screen.get_height()-STATUS-110))
                elif event.key == pygame.K_BACKSPACE:
                    self.palette_query = self.palette_query[:-1]
                    self.palette_focus_index = 0
                    self.palette_scroll = 0
                elif event.unicode and event.unicode.isprintable():
                    self.palette_query += event.unicode
                    self.palette_focus_index = 0
                    self.palette_scroll = 0
                return
            if event.unicode == "/" and not (mods & (pygame.KMOD_CTRL | pygame.KMOD_ALT)):
                self.palette_search_active = True
                return
            if mods & pygame.KMOD_CTRL and event.key == pygame.K_s and mods & pygame.KMOD_SHIFT:
                self.dialog, self.dialog_text = "save", "my-level.orcalevel.json"
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_s: self.save()
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_o: self._request_action("open")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_i: self._request_action("import")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_n: self._request_action("new")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_q: self._request_action("quit")
            elif mods & pygame.KMOD_CTRL and event.key == pygame.K_l:
                self.dialog, self.dialog_text = "level", "name=Untitled Reef"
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
            elif mods & pygame.KMOD_CTRL and mods & pygame.KMOD_ALT and event.key == pygame.K_LEFT: self.align_selection("left")
            elif mods & pygame.KMOD_CTRL and mods & pygame.KMOD_ALT and event.key == pygame.K_RIGHT: self.align_selection("right")
            elif mods & pygame.KMOD_CTRL and mods & pygame.KMOD_ALT and event.key == pygame.K_UP: self.align_selection("top")
            elif mods & pygame.KMOD_CTRL and mods & pygame.KMOD_ALT and event.key == pygame.K_DOWN: self.align_selection("bottom")
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN) and self.tool != "select":
                step = 1 if mods & pygame.KMOD_ALT else self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_LEFT else step if event.key == pygame.K_RIGHT else 0
                dy = -step if event.key == pygame.K_UP else step if event.key == pygame.K_DOWN else 0
                self.cursor_world = (
                    max(0, min(self.doc["width"], self.cursor_world[0] + dx)),
                    max(0, min(self.doc["height"], self.cursor_world[1] + dy)),
                )
                self.message = f"Placement cursor: {self.cursor_world[0]:.0f}, {self.cursor_world[1]:.0f}"
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                step = 1 if mods & pygame.KMOD_ALT else self.grid * (10 if mods & pygame.KMOD_SHIFT else 1)
                dx = -step if event.key == pygame.K_LEFT else step if event.key == pygame.K_RIGHT else 0
                dy = -step if event.key == pygame.K_UP else step if event.key == pygame.K_DOWN else 0
                self.nudge_selection(dx, dy)
            elif event.key == pygame.K_TAB:
                self.cycle_selection(reverse=bool(mods & pygame.KMOD_SHIFT))
            elif mods & pygame.KMOD_CTRL and mods & pygame.KMOD_SHIFT and event.key == pygame.K_h: self.distribute_selection("x")
            elif mods & pygame.KMOD_CTRL and mods & pygame.KMOD_SHIFT and event.key == pygame.K_v: self.distribute_selection("y")
            elif event.key == pygame.K_RETURN:
                self.place(self.cursor_world)
            elif event.key == pygame.K_s and not (mods & pygame.KMOD_CTRL):
                self.snap = not self.snap
            elif event.key == pygame.K_HOME:
                self.camera_x = max(0, self.doc["start"]["x"] - 200)
            elif event.key == pygame.K_END:
                self.camera_x = max(0, self.doc["exit"]["x"] - 200)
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
            elif event.key == pygame.K_ESCAPE:
                self.selected = None
                self.selected_items.clear()
        elif event.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x < SIDEBAR:
                max_scroll = max(0, len(self.filtered_palette()) * 27 - (self.screen.get_height() - STATUS - 82))
                self.palette_scroll = max(0, min(max_scroll, self.palette_scroll - event.y * 54))
            elif pygame.key.get_mods() & pygame.KMOD_CTRL:
                self.camera_x = max(0, self.camera_x - event.y * 80)
            else:
                self.zoom = max(.25, min(2.0, self.zoom * (1.12 if event.y > 0 else .89)))
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if event.pos[0] >= self.screen.get_width()-INSPECTOR:
                    for rect, field in getattr(self, "inspector_rows", []):
                        if rect.collidepoint(event.pos):
                            if self.selected:
                                key, index = self.selected
                                obj = self.doc[key][index] if key in self.doc and isinstance(self.doc[key], list) else self.doc.get(key, {})
                                if isinstance(obj, dict) and field in obj:
                                    self.dialog, self.dialog_text = "property", f"{field}="
                            else:
                                self.dialog, self.dialog_text = "level", f"{field}="
                            break
                elif event.pos[0] < SIDEBAR and 48 <= event.pos[1] < 73:
                    self.palette_search_active = True
                elif event.pos[0] < SIDEBAR and event.pos[1] >= 76:
                    idx = (event.pos[1] - 80 + self.palette_scroll) // 27
                    entries = self.filtered_palette()
                    if 0 <= idx < len(entries): self.tool = entries[idx][1]
                elif SIDEBAR <= event.pos[0] < self.screen.get_width()-INSPECTOR and event.pos[1] >= 42:
                    minimap = pygame.Rect(self.screen.get_width()-INSPECTOR-154, 54, 142, 52)
                    if minimap.collidepoint(event.pos):
                        scale = (minimap.width-8) / max(1, self.doc["width"])
                        target_x = (event.pos[0]-minimap.x-4) / max(scale, 0.0001)
                        self.camera_x = max(0, min(self.doc["width"], target_x-((self.screen.get_width()-SIDEBAR-INSPECTOR)/self.zoom)/2))
                        return
                    world = self.world_pos(event.pos)
                    self.cursor_world = world
                    if self.tool == "select":
                        selection_world = self.world_pos(event.pos, snap=False)
                        target = self.hit_test(selection_world)
                        self.drag_mode = "move"
                        if self.selected and self.selected[0] == "platforms":
                            selected_platform = self.doc["platforms"][self.selected[1]]
                            rotate_x = selected_platform["x"] + selected_platform["w"] / 2
                            rotate_y = selected_platform["y"] - 18 / self.zoom
                            if abs(selection_world[0] - rotate_x) <= 12 / self.zoom and abs(selection_world[1] - rotate_y) <= 12 / self.zoom:
                                target = self.selected
                        if target and target[0] in ("platforms", "hazards", "exit"):
                            key, index = target
                            obj = self.doc[key][index] if key in self.doc and isinstance(self.doc[key], list) else self.doc[key]
                            handle_x = obj["x"] + obj.get("w", 0)
                            handle_y = obj["y"] + obj.get("h", 0)
                            if abs(selection_world[0]-handle_x) <= 16/self.zoom and abs(selection_world[1]-handle_y) <= 16/self.zoom:
                                self.drag_mode = "resize"
                        if target and target[0] == "platforms":
                            platform = self.doc["platforms"][target[1]]
                            rotate_x = platform["x"] + platform["w"] / 2
                            rotate_y = platform["y"] - 18 / self.zoom
                            if abs(selection_world[0] - rotate_x) <= 12 / self.zoom and abs(selection_world[1] - rotate_y) <= 12 / self.zoom:
                                self.drag_mode = "rotate"
                        mods = pygame.key.get_mods()
                        if target:
                            if mods & pygame.KMOD_SHIFT:
                                if target in self.selected_items:
                                    self.selected_items.remove(target)
                                else:
                                    self.selected_items.add(target)
                                self.selected = target if target in self.selected_items else (next(iter(self.selected_items)) if self.selected_items else None)
                            else:
                                self.selected = target
                                self.selected_items = {target}
                            if self.selected:
                                self.drag_world = selection_world
                        else:
                            self.selected = None
                            self.selected_items.clear()
                            self.drag_mode = "box"
                            self.box_start_world = selection_world
                            self.box_start_screen = event.pos
                            self.box_current_screen = event.pos
                            self.drag_world = None
                    elif self.tool in ("platform", "one_way", "slope", "spikes", "vent"):
                        self.drag_mode = "create_rect"
                        self.creation_start_world = world
                        self.creation_current_world = world
                    else:
                        self.place(world)
            elif event.button == 2:
                self.drag_start = event.pos
        elif event.type == pygame.MOUSEMOTION:
            if self.drag_start:
                self.camera_x = max(0, self.camera_x - event.rel[0] / self.zoom)
            if self.drag_mode == "box" and self.box_start_screen:
                self.box_current_screen = event.pos
            elif self.drag_mode == "create_rect" and self.creation_start_world:
                self.creation_current_world = self.world_pos(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 2:
                self.drag_start = None
            if event.button == 1 and self.drag_mode == "create_rect" and self.creation_start_world:
                end = self.world_pos(event.pos)
                self.place_rectangle(self.tool, self.creation_start_world, end)
                self.creation_start_world = None
                self.creation_current_world = None
                self.drag_mode = "move"
            elif event.button == 1 and self.drag_mode == "box" and self.box_start_world:
                end = self.world_pos(event.pos, snap=False)
                self.select_in_world_rect(self.box_start_world, end)
                self.box_start_world = None
                self.box_start_screen = None
                self.box_current_screen = None
                self.drag_mode = "move"
            elif event.button == 1 and self.drag_world and self.selected:
                now = self.world_pos(event.pos, snap=False)
                dx, dy = now[0]-self.drag_world[0], now[1]-self.drag_world[1]
                targets = set(self.selected_items) or {self.selected}
                if self.snap and self.drag_mode in ("move", "resize"):
                    dx = round(dx / self.grid) * self.grid
                    dy = round(dy / self.grid) * self.grid
                if dx or dy:
                    if self.drag_mode == "resize" and len(targets) == 1:
                        self.resize_selection(dx, dy)
                    elif self.drag_mode == "rotate" and len(targets) == 1:
                        self.rotate_selection_to(now)
                    else:
                        self.snapshot()
                        for key, index in targets:
                            if key in self.doc and isinstance(self.doc[key], list) and 0 <= index < len(self.doc[key]):
                                self.doc[key][index]["x"] += dx
                                self.doc[key][index]["y"] += dy
                            elif key in ("start", "exit"):
                                self.doc[key]["x"] += dx
                                self.doc[key]["y"] += dy
                self.drag_world = None
                self.drag_mode = "move"

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.autosave_elapsed += dt
            if self.autosave_elapsed >= 60.0 and self.dirty:
                self._write_autosave()
                self.autosave_elapsed = 0.0
            for event in pygame.event.get(): self.handle(event)
            if self.dirty:
                pygame.display.set_caption("Orca Adventure — Level Editor *")
            else:
                pygame.display.set_caption("Orca Adventure — Level Editor")
            self.draw()
        pygame.quit()


def main(path: str | None = None) -> None:
    if path is None and len(sys.argv) > 1:
        path = sys.argv[1]
    Editor(path).run()


if __name__ == "__main__":
    main()
