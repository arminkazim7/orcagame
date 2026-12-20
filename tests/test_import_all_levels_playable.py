"""Every authored campaign level must import, validate and run in the custom runtime (review item R-09)."""
from __future__ import annotations

import pytest

from orca_game.custom_level import from_campaign_level, to_campaign_level, validate_level
from orca_game.game import Game
from orca_game.world import create_campaign_level


@pytest.mark.parametrize("number", range(1, 22))
def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
    document = from_campaign_level(create_campaign_level(number))
    errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
    assert not errors, (number, errors)
    game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])
    for _ in range(30):
        game.update(1 / 60)
