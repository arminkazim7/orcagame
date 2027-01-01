"""Editor menus, context actions and display-scale settings.

Requirements: OG-EDITOR-REQ-003, OG-EDITOR-REQ-008, OG-EDITOR-REQ-010.
"""
from __future__ import annotations

# Shared editor state remains on Editor; these mixins isolate cohesive workflows.
from .shared import *  # noqa: F401,F403


class EditorMenusMixin:
    def _context_actions(self) -> tuple[tuple[str, str], ...]:
        actions = (
            ("Duplicate", "duplicate"), ("Delete", "delete"),
            ("Bring to front", "front"), ("Send to back", "back"),
            ("Move forward", "forward"), ("Move backward", "backward"),
            ("Properties…", "properties"),
        )
        if self.selected and self.selected[0] == "authored_puzzle_devices":
            actions += (("Convert to editable device", "convert-device"),)
        return actions

    def _activate_context_item(self, index: int) -> None:
        actions = tuple(action for _, action in self._context_actions())
        if index < 0 or index >= len(actions): return
        action = actions[index]
        self.context_open = False
        if action == "duplicate": self.duplicate_selection()
        elif action == "delete": self.delete_selection()
        elif action == "properties": self.open_property_dialog()
        elif action == "convert-device": self.convert_authored_device()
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
        if hasattr(self, "editor_settings"):
            self.editor_settings["ui_scale"] = self.ui_scale
        self.font = pygame.font.Font(None, round(22*self.ui_scale))
        self.small = pygame.font.Font(None, round(17*self.ui_scale))
        self.icon_cache.clear()
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.settings_path.with_suffix(".tmp")
            settings = getattr(self, "editor_settings", {"screen_reader": getattr(self, "narration_enabled", False)})
            settings["ui_scale"] = self.ui_scale
            temporary.write_text(json.dumps(settings), encoding="utf-8")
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
        elif action == "undo":
            restored = self.history.undo_document(self.doc)
            if restored is not None:
                self.doc = restored
                self.dirty = True
        elif action == "redo":
            restored = self.history.redo_document(self.doc)
            if restored is not None:
                self.doc = restored
                self.dirty = True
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
