"""Regression tests for the desktop/browser keyboard shortcuts."""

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
