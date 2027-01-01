"""Bounded snapshot undo/redo history with no Pygame dependency.

Requirements: OG-EDITOR-REQ-007, OG-EDITOR-REQ-017.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EditorHistory:
    """Snapshot history; the configured limit preserves the editor's 250-step contract."""

    limit: int = 250
    undo: list[dict[str, Any]] = field(default_factory=list)
    redo: list[dict[str, Any]] = field(default_factory=list)

    def push(self, document: dict[str, Any]) -> None:
        self.undo.append(copy.deepcopy(document))
        if len(self.undo) > self.limit:
            del self.undo[:len(self.undo) - self.limit]
        self.redo.clear()

    def undo_document(self, current: dict[str, Any]) -> dict[str, Any] | None:
        if not self.undo:
            return None
        self.redo.append(copy.deepcopy(current))
        return self.undo.pop()

    def redo_document(self, current: dict[str, Any]) -> dict[str, Any] | None:
        if not self.redo:
            return None
        self.undo.append(copy.deepcopy(current))
        if len(self.undo) > self.limit:
            del self.undo[:len(self.undo) - self.limit]
        return self.redo.pop()

    def clear(self) -> None:
        self.undo.clear()
        self.redo.clear()
