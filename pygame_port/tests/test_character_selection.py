import pytest

from orca_game.game import Game
from orca_game.sprites import SUPPORTED_CHARACTERS, animation_state
from orca_game.models import Player


def test_game_can_select_each_character_with_original_art():
    game = Game()

    for character in SUPPORTED_CHARACTERS:
        game.select_character(character)
        assert game.player.character_type == character


def test_unknown_character_selection_is_rejected_without_changing_player():
    game = Game()
    with pytest.raises(ValueError, match="Unknown character"):
        game.select_character("dolphin")
    assert game.player.character_type == "orca"


def test_character_sheets_have_correct_motion_rows():
    assert animation_state(Player(vy=-40), "raccoon") == "jump"
    assert animation_state(Player(vy=40), "octopus") == "fall"
    assert animation_state(Player(vy=-40), "orca") == "swimUp"
    assert animation_state(Player(vy=40), "orca") == "swimDown"
