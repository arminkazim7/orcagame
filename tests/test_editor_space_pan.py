"""Requirements referenced by this module: OG-EDITOR-REQ-003."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from orca_game.editor.app import Editor


def test_space_left_drag_pans_canvas_and_releases_cleanly(monkeypatch) -> None:
    pygame.init()
    editor = Editor()
    editor.dialog = ""
    try:
        monkeypatch.setattr(pygame.mouse, "get_pos", lambda: (400, 180))
        editor.handle(pygame.event.Event(pygame.KEYDOWN, {
            "key": pygame.K_SPACE, "mod": 0,
        }))
        assert editor.space_pan_held is True
        editor.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
            "button": 1, "pos": (400, 180),
        }))
        assert editor.drag_start == (400, 180)

        editor.handle(pygame.event.Event(pygame.MOUSEMOTION, {
            "pos": (350, 180), "rel": (-50, 0), "buttons": (1, 0, 0),
        }))
        assert editor.camera_x > 0

        editor.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, {
            "button": 1, "pos": (350, 180),
        }))
        assert editor.drag_start is None

        editor.handle(pygame.event.Event(pygame.KEYUP, {"key": pygame.K_SPACE}))
        assert editor.space_pan_held is False
    finally:
        pygame.quit()
