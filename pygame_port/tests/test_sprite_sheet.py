import pytest

from orca_game.models import Player
from orca_game.sprite_sheet import STATE_ROWS, animation_state


def test_sprite_rows_match_original_orca_sheet_layout():
    assert STATE_ROWS == {
        "idle": 0,
        "swim": 1,
        "swimUp": 2,
        "swimDown": 3,
        "attack": 4,
        "hurt": 5,
        "victory": 6,
    }


@pytest.mark.parametrize(
    ("player", "shooting", "expected"),
    [
        (Player(), False, "idle"),
        (Player(vx=30), False, "swim"),
        (Player(vy=-40), False, "swimUp"),
        (Player(vy=40), False, "swimDown"),
        (Player(vx=40), True, "attack"),
        (Player(invulnerability_ms=100), False, "hurt"),
    ],
)
def test_orca_animation_state_tracks_movement(player, shooting, expected):
    assert animation_state(player, shooting=shooting) == expected
