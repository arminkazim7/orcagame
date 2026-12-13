from __future__ import annotations

from pathlib import Path

import pytest

from orca_game.custom_level import (
    dumps_level,
    from_campaign_level,
    loads_level,
    to_campaign_level,
    validate_level,
)
from orca_game.game import Game
from orca_game.world import create_campaign_level


@pytest.mark.parametrize("source_kind", ["examples", "campaign"])
def test_real_editor_and_custom_runtime_smoke(make_editor, source_kind: str) -> None:
    """Exercise the real window/draw path and custom runtime without a physical display."""
    from orca_game.custom_level import load_level

    root = Path(__file__).resolve().parents[1]
    if source_kind == "examples":
        documents = [
            load_level(str(path))
            for path in sorted((root / "examples").glob("*.orcalevel.json"))
        ]
    else:
        documents = [
            from_campaign_level(create_campaign_level(number))
            for number in range(1, 22)
        ]

    assert documents, f"no {source_kind} fixtures found"
    editor = make_editor()
    try:
        for document in documents:
            editor.doc = document
            editor.draw()
            editor.draw()
            for position in ((0, 0), (80, 432), (480, 480), (2400, 420), (4700, 480)):
                editor.hit_test(position)

            errors = [
                issue for issue in validate_level(document)
                if issue.severity == "error"
            ]
            assert not errors, [issue.message for issue in errors]

            restored = loads_level(dumps_level(document))
            assert restored == document
            game = Game(
                custom_level=to_campaign_level(restored),
                custom_objective=restored.get("objective", {"type": "reach_exit"}),
            )
            for _ in range(60):
                game.update(1 / 60)
    finally:
        editor.running = False



def test_every_palette_tool_can_be_placed_and_saved(make_editor, tmp_path) -> None:
    """Exercise every palette entry, then verify the resulting document survives save/load."""
    from orca_game.editor.app import PALETTE, new_document
    from orca_game.custom_level import load_level

    editor = make_editor()
    document = new_document()
    # Magnetic fields require both references to exist before the tool is used.
    document["puzzle_devices"].append({
        "id": "test-device", "label": "Test device", "x": 200, "y": 300,
        "initial_state": False, "required": True, "interaction_radius": 112,
        "requires": [],
    })
    document["movable_objects"] = [{
        "id": "test-object", "x": 260, "y": 300, "w": 32, "h": 32,
    }]
    editor.doc = document

    no_op_tools = {"pan", "erase", "select"}
    for index, (_, tool) in enumerate(PALETTE):
        before = dumps_level(editor.doc)
        editor.tool = tool
        editor.place((300 + index * 3, 320))
        after = dumps_level(editor.doc)
        if tool in no_op_tools:
            assert after == before, f"{tool} unexpectedly changed the document"
        else:
            assert after != before, f"{tool} did not add or update an authored item"

    save_path = tmp_path / "palette-smoke.orcalevel.json"
    editor.path = save_path
    editor.save()
    assert load_level(str(save_path)) == editor.doc


def test_editor_error_guard_logs_details_and_attempts_recovery(make_editor, tmp_path) -> None:
    editor = make_editor()
    recovery_attempts = []
    editor._recovery_directory = lambda: tmp_path
    editor._write_recovery_copy = lambda: recovery_attempts.append(True)

    details = "Traceback (most recent call last):\\nRuntimeError: simulated editor failure"
    editor._capture_editor_error(details)

    assert editor.fatal_error == details
    assert (tmp_path / "editor-errors.log").read_text(encoding="utf-8").endswith(details + "\\n")
    assert recovery_attempts == [True]
