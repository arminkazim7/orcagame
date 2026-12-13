from __future__ import annotations

import pygame

from orca_game.editor.app import Editor
from orca_game.editor.commands import EditorHistory
from orca_game.editor.geometry import (
    handle_at,
    hit_test,
    object_bounds,
    resize_handle_points,
    world_position,
)
from orca_game.editor.model import EditorModel, new_document, next_object_id
from orca_game.editor.validation_panel import issue_is_error, issue_label, visible_issues
from orca_game.editor.widgets import clamp_ui_scale, visible_window


def test_model_document_selection_and_ids_are_independent():
    first = new_document()
    second = new_document()
    first["start"]["x"] = 120
    assert second["start"]["x"] == 80
    first["platforms"].append({"id": "platform-2"})
    assert next_object_id(first, "platform") == "platform-3"

    model = EditorModel(first)
    model.select(("platforms", 0))
    model.select(("hazards", 0), additive=True)
    assert model.selected_items == {("platforms", 0), ("hazards", 0)}
    model.clear_selection()
    assert model.selected is None
    assert not model.selected_items


def test_history_preserves_deep_snapshots_redo_and_250_step_limit():
    history = EditorHistory(limit=250)
    for index in range(251):
        history.push({"index": index, "nested": {"value": index}})
    assert len(history.undo) == 250
    restored = history.undo_document({"index": 251})
    assert restored == {"index": 250, "nested": {"value": 250}}
    restored["nested"]["value"] = -1
    assert history.redo_document(restored) == {"index": 251}
    assert len(history.undo) <= 250


def test_geometry_snaps_world_positions_and_resolves_reverse_draw_order():
    assert world_position(
        (210, 142), zoom=1, camera_x=0, camera_y=0,
        sidebar=190, topbar=42, grid=20,
    ) == (20, 100)
    assert world_position(
        (213, 147), zoom=1, camera_x=0, camera_y=0,
        sidebar=190, topbar=42, grid=20, bypass_snap=True,
    ) == (23, 105)

    document = new_document()
    document["platforms"] = [
        {"x": 10, "y": 10, "w": 80, "h": 30},
        {"x": 20, "y": 20, "w": 80, "h": 30},
    ]
    assert hit_test(document, (30, 25)) == ("platforms", 1)
    assert object_bounds(document, "platforms", 0).size == (80, 30)


def test_resize_handles_are_computed_without_display():
    rect = pygame.Rect(10, 20, 100, 60)
    points = resize_handle_points(
        rect, key="platforms", camera_x=0, camera_y=0,
        zoom=1, sidebar=190, topbar=42,
    )
    assert points["nw"] == (200, 62)
    assert handle_at(points, (200, 62)) == "nw"
    assert "rotate" in points


def test_validation_and_widget_helpers_are_pure():
    class Issue:
        severity = "error"

        def __str__(self):
            return "Missing start platform"

    issue = Issue()
    assert visible_issues([issue] * 10) == [issue] * 8
    assert issue_is_error(issue)
    assert issue_label(issue).startswith("! ")
    assert clamp_ui_scale(1.7) == 1.25
    assert clamp_ui_scale(0.2) == 0.75
    assert visible_window(20, 15, 5) == (11, 16)


def test_editor_can_be_constructed_without_opening_a_window(monkeypatch):
    def fail_set_mode(*args, **kwargs):
        raise AssertionError("headless editor attempted to create a display")

    monkeypatch.setattr(pygame.display, "set_mode", fail_set_mode)
    editor = Editor(create_window=False)
    assert editor.screen is None
    assert editor.clock is None
    assert editor.doc["format"] == "orca-level"
    assert editor.history.limit == 250
