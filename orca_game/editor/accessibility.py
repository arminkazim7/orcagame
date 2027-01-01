"""Narration and accessible focus feedback for the standalone editor.

Requirements: OG-EDITOR-REQ-011, OG-EDITOR-REQ-017.
"""
from __future__ import annotations

from .shared import *  # noqa: F401,F403


class EditorAccessibilityMixin:
    def _load_editor_settings(self) -> dict:
        try:
            value = json.loads(self.settings_path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def _save_editor_settings(self) -> None:
        self.editor_settings["screen_reader"] = self.narration_enabled
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.settings_path.with_suffix(".tmp")
            temporary.write_text(json.dumps(self.editor_settings), encoding="utf-8")
            temporary.replace(self.settings_path)
        except OSError as error:
            self.message = f"Could not save accessibility settings: {error}"

    def set_narration_enabled(self, enabled: bool) -> None:
        self.narration_enabled = bool(enabled)
        self.narrator.set_enabled(self.narration_enabled)
        self._save_editor_settings()
        self.narrator.speak(
            "Editor spoken feedback enabled. Focus changes are announced."
            if self.narration_enabled else "Editor spoken feedback disabled."
        )

    def _editor_focus_announcement(self) -> str:
        if self.dialog:
            labels = {
                "open": "Open level file", "save": "Save level file",
                "recover": "Recover autosaved level", "import": "Import campaign level",
                "property": "Edit property", "property_text": "Edit property text",
                "level": "Edit level properties", "level_text": "Edit level text",
                "unsaved": "Unsaved changes confirmation",
            }
            return labels.get(self.dialog, f"{self.dialog.replace('_', ' ').title()} dialog")
        if self.inspector_popup:
            options = self.inspector_popup.get("options", [])
            index = self.inspector_popup.get("index", 0)
            value = options[index] if options and 0 <= index < len(options) else "no option"
            return f"Inspector choice. {self.inspector_popup.get('field', 'Property')}. {value}. Option {index + 1} of {len(options)}."
        if self.menu_open:
            items = self._menu_definitions().get(self.menu_open, ())
            if items:
                index = max(0, min(len(items) - 1, self.menu_index))
                return f"{self.menu_open} menu. {items[index][0]}. Item {index + 1} of {len(items)}."
            return f"{self.menu_open} menu"
        if self.context_open:
            actions = self._context_actions()
            if actions:
                index = max(0, min(len(actions) - 1, self.context_index))
                return f"Object context menu. {actions[index][0]}. Item {index + 1} of {len(actions)}."
            return "Object context menu"
        if self.layer_panel_open:
            items = self._layer_items()
            if self.layer_focus_index is not None and 0 <= self.layer_focus_index < len(items):
                key, index, item = items[self.layer_focus_index]
                name = item.get("id") or item.get("kind") or key[:-1]
                return f"Draw order. {name}. {key[:-1]} {index + 1} of {len(items)}."
            return f"Draw order panel. {len(items)} objects."
        if self.inspector_focus_index is not None:
            row = next((item for item in self.inspector_rows if item.get("index") == self.inspector_focus_index), None)
            if row:
                return f"Inspector. {row.get('label', row.get('field', 'Property'))}. {row.get('value', '')}. {row.get('kind', 'value')}."
            specs = self._inspector_specs()
            if 0 <= self.inspector_focus_index < len(specs):
                spec = specs[self.inspector_focus_index]
                return f"Inspector. {spec[1]}. {spec[2]}."
            return "Inspector"
        if self.palette_search_focus:
            return "Palette search field."
        if self.selected:
            key, index = self.selected
            items = self.doc.get(key, [])
            item = items[index] if isinstance(items, list) and 0 <= index < len(items) else {}
            name = item.get("id") or item.get("kind") or item.get("name") or key.replace("_", " ")
            count = len(self.selected_items) if self.selected_items else 1
            position = f"Item {index + 1} of {len(items)}. " if isinstance(items, list) and 0 <= index < len(items) else ""
            return f"Canvas selection. {position}{name}. {key.replace('_', ' ')}. {count} object{'s' if count != 1 else ''} selected."
        if self.palette_focus_tool:
            label = next((name for name, tool in PALETTE if tool == self.palette_focus_tool), self.palette_focus_tool)
            return f"Palette. {label}. Selected tool {self.palette_focus_tool}."
        return "Level canvas. No object selected."

    def _announce_editor_focus(self) -> None:
        if getattr(self, "narration_enabled", False) and hasattr(self, "narrator"):
            self.narrator.speak(self._editor_focus_announcement())
