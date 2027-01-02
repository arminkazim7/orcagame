"""Regression tests for the desktop/browser keyboard shortcuts.

Requirements referenced by this module: OG-APP-002, OG-APP-007, OG-UI-003, OG-APP-008.
"""

import pygame

from orca_game.app import LEVEL_KEYS


def test_function_keys_select_first_seven_playable_levels():
    first_seven = {
        pygame.K_F1: 1,
        pygame.K_F2: 2,
        pygame.K_F3: 3,
        pygame.K_F4: 4,
        pygame.K_F5: 5,
        pygame.K_F6: 6,
        pygame.K_F7: 7,
    }
    assert {key: LEVEL_KEYS[key] for key in first_seven} == first_seven



def test_menu_keydown_is_not_routed_to_newly_started_game():
    from orca_game.app import _routes_gameplay_keydown

    event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
    game = object()
    assert not _routes_gameplay_keydown(event, "title", "playing", game)
    assert _routes_gameplay_keydown(event, "playing", "playing", game)
    assert not _routes_gameplay_keydown(event, "playing", "options", game)



def test_game_bindings_are_reconfigured_only_when_mapping_changes():
    from orca_game.app import _configure_game_bindings
    from orca_game.controls import InputState

    class FakeGame:
        input = InputState()
        partner_input = InputState()

    game = FakeGame()
    bindings = {
        "player1": dict(game.input.bindings),
        "player2": dict(game.partner_input.bindings),
    }
    game.input.press_key("a")

    _configure_game_bindings(game, bindings)

    # Reapplying an unchanged mapping must not clear held input.
    assert "a" in game.input.held_keys

    bindings["player1"]["left"] = "j"
    _configure_game_bindings(game, bindings)

    assert game.input.bindings["left"] == "j"
    assert not game.input.held_keys


def test_level_shortcut_table_covers_every_supported_function_key():
    from orca_game.app import LEVEL_KEYS

    assert set(LEVEL_KEYS.values()) == set(range(1, 22))
    assert len(LEVEL_KEYS) == len(LEVEL_KEYS.values())


def test_echo_shortcut_table_covers_every_echo_stage():
    from orca_game.app import ECHO_KEYS

    assert set(ECHO_KEYS.values()) == set(range(1, 8))
    assert len(ECHO_KEYS) == 7


def test_solo_character_shortcut_respects_remapped_keys_and_catalogue():
    from orca_game.app import solo_character_shortcut
    from orca_game.presentation import CHARACTERS
    from orca_game.controls import InputState

    class FakeGame:
        partner = None
        input = InputState()

        def __init__(self):
            self.selected = None

        def select_character(self, character):
            self.selected = character

    game = FakeGame()
    digit = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1, mod=0)
    assert solo_character_shortcut(digit, game) == CHARACTERS[0]
    game.input.configure_bindings({**game.input.bindings, "shoot": "1"})
    assert solo_character_shortcut(digit, game) is None


def test_level_argument_parser_is_shared_and_rejects_missing_path():
    import pytest
    from orca_game.app import parse_level_argument

    assert parse_level_argument([]) is None
    assert parse_level_argument(["--level", "custom.orcalevel.json"]) == "custom.orcalevel.json"
    with pytest.raises(SystemExit, match="Usage: py main.py --level"):
        parse_level_argument(["--level"])


def test_app_timing_constants_match_shared_game_frame_clamp():
    from orca_game.config import AUTOSAVE_INTERVAL_SECONDS, MAX_FRAME_DELTA_SECONDS

    assert AUTOSAVE_INTERVAL_SECONDS == 1.0
    assert MAX_FRAME_DELTA_SECONDS == 1.0 / 15.0


def test_narration_signature_is_stable_until_relevant_state_changes():
    from orca_game.app import _narration_signature

    class FakePresentation:
        mode = "playing"
        save_notice = ""
        profile_name = "Ocean Explorer"
        profile_title = "Ocean Explorer"
        selected_level = 1
        custom_level_index = 0
        orcalord_notice_pending = False
        options = {"screen_reader": True}

    class FakeWorld:
        number = 1

    class FakeGame:
        status_message = "Find the pearl."
        score = 0
        deaths = 0
        level_complete = False
        world = FakeWorld()

    presentation, game = FakePresentation(), FakeGame()
    first = _narration_signature(presentation, game)
    assert _narration_signature(presentation, game) == first
    game.score = 500
    assert _narration_signature(presentation, game) != first


def test_shade_actions_are_remappable_for_both_players():
    from orca_game.controls import InputState
    from orca_game.save_data import DEFAULT_CONTROL_BINDINGS

    player_one = InputState()
    player_two = InputState()
    player_one.configure_bindings(DEFAULT_CONTROL_BINDINGS["player1"])
    player_two.configure_bindings(DEFAULT_CONTROL_BINDINGS["player2"])

    assert player_one.action_for_key("r") == "shade_record"
    assert player_one.action_for_key("t") == "shade_play"
    assert player_two.action_for_key("keypad /") == "shade_record"
    assert player_two.action_for_key("keypad 5") == "shade_play"

    player_one.configure_bindings({**player_one.bindings, "shade_record": "g", "shade_play": "h"})
    assert player_one.action_for_key("g") == "shade_record"
    assert player_one.action_for_key("h") == "shade_play"
    assert player_one.action_for_key("r") is None


def test_development_shortcuts_require_desktop_opt_in_and_reject_custom_runs():
    from orca_game.app import (
        DEV_SHORTCUTS_ENV,
        _development_shortcuts_enabled,
        _development_shortcut_target,
        _function_key_code,
    )

    assert _development_shortcuts_enabled({}, platform="linux") is False
    assert _development_shortcuts_enabled(
        {DEV_SHORTCUTS_ENV: "1"}, platform="linux",
    ) is True
    assert _development_shortcuts_enabled(
        {DEV_SHORTCUTS_ENV: "true"}, platform="emscripten",
    ) is False

    event = pygame.event.Event(pygame.KEYDOWN, key=_function_key_code(21), mod=0)
    assert _development_shortcut_target(
        event, custom_mode=False, enabled=True,
    ) == ("campaign", 21)
    assert _development_shortcut_target(
        event, custom_mode=True, enabled=True,
    ) is None
