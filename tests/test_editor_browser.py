"""Browser entry-point and cooperative-loop regressions for the Pygbag editor.

Requirements referenced by this module: OG-EDITOR-REQ-002, OG-EDITOR-REQ-017.
"""

from __future__ import annotations

import asyncio

from main import _editor_requested
from orca_game.editor.app import Editor


def test_desktop_editor_flag_remains_supported():
    assert _editor_requested(["--editor"], browser=False)
    assert not _editor_requested([], browser=False)


def test_browser_editor_can_be_opened_with_query_parameter():
    assert _editor_requested([], "?editor=1", browser=True)
    assert _editor_requested([], "?mode=play&editor=true", browser=True)
    assert not _editor_requested([], "?editor=0", browser=True)
    assert not _editor_requested([], "?mode=editor", browser=True)


def test_browser_query_does_not_change_desktop_default():
    assert not _editor_requested([], "?editor=1", browser=False)


def test_editor_async_loop_yields_to_browser_event_loop(monkeypatch):
    editor = object.__new__(Editor)
    editor.running = True
    frames = []
    shutdown = []
    editor._run_frame = lambda: frames.append("frame")
    editor._shutdown = lambda: shutdown.append("closed")

    async def stop_after_first_yield():
        await asyncio.sleep(0)
        editor.running = False

    async def exercise():
        stopper = asyncio.create_task(stop_after_first_yield())
        await editor.run_async()
        await stopper

    asyncio.run(exercise())

    assert frames
    assert shutdown == ["closed"]
