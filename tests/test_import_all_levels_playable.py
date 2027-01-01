"""Every authored campaign level must import, validate and run in the custom runtime (review item R-09).

Requirements referenced by this module: OG-WORLD-001, OG-CUSTOM-005, OG-CUSTOM-006, OG-L05-001, OG-L06-001, OG-L07-001, OG-L08-001, OG-L09-001, OG-L10-001, OG-L11-001, OG-L12-001, OG-L13-001, OG-L14-001, OG-L15-001, OG-L16-001, OG-L17-001, OG-L18-001, OG-L19-001, OG-L20-001, OG-L21-001.
"""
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
