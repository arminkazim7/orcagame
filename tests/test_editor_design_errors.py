"""Design-time validation errors must not lock the editor (review item R-07).

Requirements referenced by this module: OG-EDITOR-REQ-005, OG-EDITOR-REQ-008.
"""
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

def test_inspector_rejects_non_finite_numeric_edits_without_mutation_or_history(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc["platforms"] = [{
            "id": "platform-a", "x": 240.0, "y": 300.0,
            "w": 160.0, "h": 20.0, "one_way": False, "angle": 0.0,
        }]
        editor.selected = ("platforms", 0)
        editor.selected_items = {editor.selected}
        undo_count = len(editor.history.undo)
        for invalid in ("1e9999", 10**10000):
            editor._apply_inspector_value("x", invalid)
            assert editor.doc["platforms"][0]["x"] == 240.0
            assert len(editor.history.undo) == undo_count
            assert not editor.dirty
            assert "finite" in editor.message or "numeric" in editor.message
    finally:
        editor.running = False

