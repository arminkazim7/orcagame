"""Requirements referenced by this module: OG-EDITOR-REQ-003, OG-EDITOR-REQ-011, OG-EDITOR-REQ-017."""

from __future__ import annotations

import pygame

from orca_game.custom_level import dumps_level, load_level, to_campaign_level, validate_level
from orca_game.editor.app import new_document
from orca_game.game import Game


def _key(editor, key: int, mod: int = 0) -> None:
    editor.handle(pygame.event.Event(
        pygame.KEYDOWN, {"key": key, "mod": mod, "unicode": ""},
    ))


def _text(editor, value: str) -> None:
    editor.handle(pygame.event.Event(pygame.TEXTINPUT, {"text": value}))


def _choose_tool_by_keyboard(editor, query: str) -> None:
    _key(editor, pygame.K_k, pygame.KMOD_CTRL)
    _key(editor, pygame.K_a, pygame.KMOD_CTRL)
    _text(editor, query)
    _key(editor, pygame.K_RETURN)



class _RecordingNarrator:
    def __init__(self):
        self.messages = []

    def speak(self, message: str) -> None:
        self.messages.append(message)

    def set_enabled(self, enabled: bool) -> None:
        pass

    def close(self) -> None:
        pass


def test_standalone_editor_announces_palette_menu_inspector_and_selection(make_editor) -> None:
    editor = make_editor()
    try:
        narrator = _RecordingNarrator()
        editor.narrator = narrator
        editor.narration_enabled = True

        _key(editor, pygame.K_F10)
        _key(editor, pygame.K_DOWN)
        assert any("File menu" in message for message in narrator.messages)
        assert any("Open" in message for message in narrator.messages)

        _key(editor, pygame.K_ESCAPE)
        _key(editor, pygame.K_k, pygame.KMOD_CTRL)
        _text(editor, "enemy")
        _key(editor, pygame.K_RETURN)
        assert any("Palette search" in message for message in narrator.messages)
        assert any("Palette." in message for message in narrator.messages)
        from orca_game.enemy_sprites import ENEMY_TYPES
        assert editor.tool in ENEMY_TYPES

        _key(editor, pygame.K_TAB, pygame.KMOD_CTRL)
        assert any("Inspector." in message for message in narrator.messages)
        _key(editor, pygame.K_ESCAPE)

        editor.doc["decorations"] = [{
            "id": "focus-coral", "kind": "coral", "x": 400, "y": 350, "scale": 1.0,
        }]
        _key(editor, pygame.K_a, pygame.KMOD_CTRL)
        assert any("Canvas selection." in message for message in narrator.messages)
    finally:
        editor.running = False


def test_native_text_dialog_supports_selection_and_empty_metadata(make_editor) -> None:
    editor = make_editor()
    try:
        editor._begin_text_dialog("level_text", "Old Reef", "name")
        _key(editor, pygame.K_a, pygame.KMOD_CTRL)
        _text(editor, "New Reef")
        _key(editor, pygame.K_TAB)
        assert editor.dialog_field == "author"
        _text(editor, "Ocean Lab")
        editor.finish_dialog()
        assert editor.doc["name"] == "New Reef"
        assert editor.doc["author"] == "Ocean Lab"

        editor._begin_text_dialog("level_text", "Ocean Lab", "author")
        _key(editor, pygame.K_a, pygame.KMOD_CTRL)
        _key(editor, pygame.K_BACKSPACE)
        editor.finish_dialog()
        assert editor.doc["author"] == ""
    finally:
        editor.running = False


def test_p_key_edits_string_property_without_field_value_syntax(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc["decorations"] = [{
            "id": "reef-prop", "kind": "coral", "x": 400, "y": 350, "scale": 1.0,
        }]
        editor.selected = ("decorations", 0)
        editor.open_property_dialog()
        assert editor.dialog == "property_text"
        assert editor.dialog_field == "kind"
        _key(editor, pygame.K_a, pygame.KMOD_CTRL)
        _text(editor, "seaweed")
        editor.finish_dialog()
        assert editor.doc["decorations"][0]["kind"] == "seaweed"
    finally:
        editor.running = False


def test_import_picker_lists_campaign_levels_and_uses_keyboard_selection(make_editor) -> None:
    editor = make_editor()
    try:
        editor.dialog = "import"
        editor.import_index = 0
        summaries = editor._campaign_import_summaries()
        assert len(summaries) == 21
        assert all({"realm", "name", "preserved", "editable"} <= item.keys() for item in summaries)
        _key(editor, pygame.K_DOWN)
        assert editor.import_index == 1
        editor.finish_dialog()
        assert editor.doc["name"] == summaries[1]["name"]
        assert editor.doc["realm"] == summaries[1]["realm"]
        assert "campaign_provenance" in editor.doc
        assert "campaign_mechanics" not in editor.doc
    finally:
        editor.running = False


def test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics(make_editor, tmp_path) -> None:
    editor = make_editor()
    try:
        editor.doc = new_document()
        _key(editor, pygame.K_8)
        _choose_tool_by_keyboard(editor, "movable object")
        _key(editor, pygame.K_RETURN)
        assert len(editor.doc["movable_objects"]) == 1

        _choose_tool_by_keyboard(editor, "movable stop")
        for key in (pygame.K_l, pygame.K_l, pygame.K_i):
            _key(editor, key)
        _key(editor, pygame.K_RETURN)
        for key in (pygame.K_l, pygame.K_l, pygame.K_k):
            _key(editor, key)
        _key(editor, pygame.K_RETURN)
        assert len(editor.doc["movable_objects"][0]["stops"]) == 2

        _choose_tool_by_keyboard(editor, "magnetic field")
        _key(editor, pygame.K_RETURN)
        _choose_tool_by_keyboard(editor, "current zone")
        for key in (pygame.K_l, pygame.K_l, pygame.K_l):
            _key(editor, key)
        _key(editor, pygame.K_RETURN)
        _choose_tool_by_keyboard(editor, "surface profile")
        for key in (pygame.K_i, pygame.K_i):
            _key(editor, key)
        _key(editor, pygame.K_RETURN)

        errors = [issue.message for issue in validate_level(editor.doc) if issue.severity == "error"]
        assert not errors, errors
        path = tmp_path / "keyboard-only.orcalevel.json"
        editor.path = path
        _key(editor, pygame.K_s, pygame.KMOD_CTRL)
        restored = load_level(str(path))
        assert restored == editor.doc
        game = Game(custom_level=to_campaign_level(restored), custom_objective=restored["objective"])
        for _ in range(10):
            game.update(1 / 60)
        game.stop()
    finally:
        editor.running = False


def test_keyboard_cursor_and_space_pan_paths_are_available(make_editor) -> None:
    editor = make_editor()
    try:
        before = editor.cursor_world
        _key(editor, pygame.K_l)
        assert editor.cursor_world[0] == before[0] + editor.grid
        _key(editor, pygame.K_i)
        assert editor.cursor_world[1] == before[1] - editor.grid
        editor.camera_x = editor.camera_y = 100.0
        pygame.mouse.set_pos((500, 300))
        _key(editor, pygame.K_SPACE)
        assert editor.space_pan_held
        editor.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
            "pos": (500, 300), "button": 1,
        }))
        assert editor.drag_start == (500, 300)
        editor.handle(pygame.event.Event(pygame.MOUSEMOTION, {
            "pos": (520, 315), "rel": (20, 15), "buttons": (1, 0, 0),
        }))
        assert editor.camera_x < 100 and editor.camera_y < 100
        editor.handle(pygame.event.Event(pygame.KEYUP, {"key": pygame.K_SPACE}))
        assert not editor.space_pan_held
    finally:
        editor.running = False
