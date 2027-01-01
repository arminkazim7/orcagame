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
