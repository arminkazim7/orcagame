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
