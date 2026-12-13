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
