"""Headless tests for the editor's extracted architecture modules.

Requirements referenced by this module: OG-EDITOR-REQ-001, OG-EDITOR-REQ-005, OG-EDITOR-REQ-007, OG-EDITOR-REQ-009, OG-EDITOR-REQ-017.
"""

import pygame

from orca_game.editor.app import Editor
from orca_game.editor.commands import EditorHistory
from orca_game.editor.geometry import (
    handle_at, hit_test, object_bounds, resize_handle_points, snap_value,
    world_position,
)
from orca_game.editor.model import EditorModel, new_document, next_object_id
from orca_game.editor.validation_panel import issue_is_error, issue_label, visible_issues
from orca_game.editor.widgets import clamp_ui_scale, visible_window


def test_editor_state_can_be_constructed_without_a_display():
    pygame.display.quit()
    editor = Editor(create_window=False)
    assert editor.screen is None
    assert editor.clock is None
    assert editor.doc["name"] == "Untitled Reef"
    assert not pygame.display.get_init()


def test_model_tracks_document_selection_and_stable_ids():
    document = new_document()
    model = EditorModel(document)
    assert next_object_id(document, "platform") == "platform-3"
    model.select(("platforms", 0))
    model.select(("platforms", 1), additive=True)
    assert model.selected == ("platforms", 1)
    assert model.selected_items == {("platforms", 0), ("platforms", 1)}
    model.select(("platforms", 0), additive=True)
    assert model.selected_items == {("platforms", 1)}
    assert model.unique_id("platform") == "platform-3"


def test_history_preserves_at_least_250_undo_steps_and_redo():
    history = EditorHistory(limit=250)
    for index in range(300):
        history.push({"value": index})
    assert len(history.undo) == 250
    restored = history.undo_document({"value": 300})
    assert restored == {"value": 299}
    assert len(history.redo) == 1
    assert history.redo_document(restored) == {"value": 300}


def test_geometry_helpers_are_display_independent():
    assert snap_value(29, 20) == 20
    assert snap_value(29, 20, enabled=False) == 29
    assert world_position(
        (210, 142), zoom=1, camera_x=0, camera_y=0,
        sidebar=190, topbar=42, grid=20,
    ) == (20, 100)
    document = new_document()
    assert hit_test(document, (20, 500)) == ("platforms", 0)
    bounds = object_bounds(document, "platforms", 0)
    assert bounds == pygame.Rect(0, 480, 760, 80)
    handles = resize_handle_points(
        bounds, key="platforms", camera_x=0, camera_y=0,
        zoom=1, sidebar=190, topbar=42,
    )
    assert handle_at(handles, (190, 562)) == "w"


def test_validation_and_widget_helpers_are_pure():
    class Issue:
        severity = "error"
        def __str__(self):
            return "Missing platform"
    issue = Issue()
    assert visible_issues([issue], 1) == [issue]
    assert issue_is_error(issue)
    assert issue_label(issue).startswith("!")
    assert clamp_ui_scale(1.7) == 1.25
    assert visible_window(20, 12, 5) == (8, 13)


def test_editor_shell_is_small_and_controller_methods_are_extracted():
    import inspect
    from pathlib import Path

    app_path = Path(inspect.getsourcefile(Editor))
    assert len(app_path.read_text(encoding="utf-8").splitlines()) < 1000
    assert Editor.draw.__module__.endswith(".rendering")
    assert Editor._draw_inspector.__module__.endswith(".inspector")
    assert Editor._draw_dialog.__module__.endswith(".dialogs")
    assert Editor._activate_menu_item.__module__.endswith(".menus")
    assert Editor.place.__module__.endswith(".editing")
    assert Editor._editor_focus_announcement.__module__.endswith(".accessibility")
    assert Editor.handle.__module__.endswith(".events")
    assert Editor._handle_event.__module__.endswith(".events")
    assert Editor._recovery_path_for.__module__.endswith(".recovery")
    assert Editor.filtered_palette.__module__.endswith(".palette")
    assert Editor.run.__module__.endswith(".lifecycle")
