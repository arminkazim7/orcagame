"""Regression tests for editor dialog text and clipboard behavior.

Requirements: OG-EDITOR-REQ-018.
"""

from __future__ import annotations

import pygame

from orca_game.editor.app import Editor


def test_dialog_clipboard_uses_nul_terminated_utf8(monkeypatch) -> None:
    editor = Editor.__new__(Editor)
    editor.dialog_text = "reef 🐟"
    editor.dialog_cursor = len(editor.dialog_text)
    editor.dialog_anchor = 0

    written: dict[str, object] = {}
    monkeypatch.setattr(pygame.scrap, "get_init", lambda: True)
    monkeypatch.setattr(
        pygame.scrap, "put",
        lambda kind, payload: written.update(kind=kind, payload=payload),
    )
    monkeypatch.setattr(
        pygame.scrap, "get",
        lambda kind: "reef 🐟".encode("utf-8") + b"\0",
    )

    assert editor._dialog_clipboard(write=True) == "reef 🐟"
    assert written["kind"] == pygame.SCRAP_TEXT
    assert written["payload"] == "reef 🐟".encode("utf-8") + b"\0"
    assert editor._dialog_clipboard() == "reef 🐟"
