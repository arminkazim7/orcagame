from __future__ import annotations

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")


@pytest.fixture
def make_editor():
    """Construct the real editor against SDL's headless video driver."""
    import pygame
    from orca_game.editor.app import Editor

    pygame.init()

    def factory(path=None):
        return Editor(path)

    yield factory
    pygame.display.quit()
    pygame.quit()
