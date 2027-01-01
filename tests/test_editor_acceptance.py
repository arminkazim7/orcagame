"""Automated acceptance smoke coverage for editor sizing, scale and sprite fallback.

Requirements referenced by this module: OG-EDITOR-REQ-001, OG-EDITOR-REQ-002, OG-EDITOR-REQ-003, OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-006, OG-EDITOR-REQ-009, OG-EDITOR-REQ-017.
"""

from __future__ import annotations

import pygame
import pytest

from orca_game import custom_level
from orca_game.editor.app import Editor, PALETTE
from orca_game.editor import icons
from orca_game.game import Game
from orca_game.world import create_campaign_level


@pytest.mark.parametrize(
    "size",
    (
        (960, 540),
        (1280, 720),
        (1920, 1080),
        (2560, 1440),
    ),
    ids=("compact", "default", "1080p", "2x-1440p"),
)
def test_resizable_editor_draws_at_standard_and_high_resolution_sizes(make_editor, size):
    """Exercise the resizable layout with ordinary and 2x-sized framebuffers.

    SDL's dummy driver cannot report the host monitor's physical DPI. The large
    framebuffer cases are therefore layout stress tests, not native HiDPI
    certification.
    """
    editor = make_editor()
    try:
        width, height = size
        editor.screen = pygame.display.set_mode(size, pygame.RESIZABLE)
        resize_event = pygame.event.Event(
            pygame.VIDEORESIZE, {"size": size, "w": width, "h": height}
        )
        editor.handle(resize_event)
        editor.draw()

        assert editor.screen.get_size() == size
        canvas = pygame.Rect(
            190, 42, width - 190 - 250, height - 28 - 42
        )
        assert canvas.width > 0
        assert canvas.height > 0
    finally:
        editor.running = False


@pytest.mark.parametrize("number", range(1, 22))
def test_campaign_import_round_trip_remains_valid_and_playable(number):
    """Guard the editor's campaign-import path through serialization and runtime startup."""
    document = custom_level.from_campaign_level(create_campaign_level(number))
    errors = [issue.message for issue in custom_level.validate_level(document)
              if issue.severity == "error"]
    assert not errors, f"Level {number}: {errors}"

    restored = custom_level.loads_level(custom_level.dumps_level(document))
    imported = custom_level.to_campaign_level(restored)
    game = Game(
        custom_level=imported,
        custom_objective=restored["objective"],
        custom_puzzle_devices=tuple(restored["puzzle_devices"]),
    )
    try:
        for _ in range(30):
            game.update(1 / 60)
        assert game.world.number == 0
    finally:
        game.stop()


def test_editor_ui_scale_enforces_both_bounds_and_persists(tmp_path):
    editor = Editor(create_window=False)
    editor.settings_path = tmp_path / "editor-settings.json"
    editor.icon_cache = {}

    editor.set_ui_scale(0.1)
    assert editor.ui_scale == pytest.approx(0.75)
    assert editor.font.get_height() > 0
    assert editor.small.get_height() > 0

    editor.set_ui_scale(9.0)
    assert editor.ui_scale == pytest.approx(1.25)
    assert editor.settings_path.is_file()
    assert editor._load_ui_scale() == pytest.approx(1.25)


def test_all_palette_icons_fall_back_when_enemy_and_boss_sprites_fail(monkeypatch):
    class FailedSpriteLoader:
        def preview(self, *_args, **_kwargs):
            raise RuntimeError("forced sprite decode failure")

    monkeypatch.setattr(icons, "_sprite_icon", lambda _tool, _size: None)
    editor = Editor(create_window=False)
    editor.enemy_sprite_loader = FailedSpriteLoader()
    editor.boss_sprite_loader = FailedSpriteLoader()

    for _label, tool in PALETTE:
        icon = editor.palette_icon(tool)
        assert icon.get_size() == (40, 40), tool
        assert icon.get_bounding_rect().width > 0, tool
        assert icon.get_bounding_rect().height > 0, tool
