from __future__ import annotations

import pygame

from orca_game.app import (
    DEV_SHORTCUTS_ENV,
    _development_shortcut_target,
    _development_shortcuts_enabled,
)


def test_progression_development_shortcuts_are_disabled_by_default():
    assert _development_shortcuts_enabled({}, platform="linux") is False
    campaign = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F1, mod=0)
    echo = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b, mod=pygame.KMOD_CTRL)

    assert _development_shortcut_target(
        campaign, custom_mode=False, enabled=False,
    ) is None
    assert _development_shortcut_target(
        echo, custom_mode=False, enabled=False,
    ) is None


def test_progression_development_shortcuts_require_explicit_desktop_opt_in():
    for value in ("1", " true ", "YES", "On"):
        environment = {DEV_SHORTCUTS_ENV: value}
        assert _development_shortcuts_enabled(environment, platform="linux") is True

    campaign = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F1, mod=0)
    echo = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b, mod=pygame.KMOD_CTRL)
    assert _development_shortcut_target(
        campaign, custom_mode=False, enabled=True,
    ) == ("campaign", 1)
    assert _development_shortcut_target(
        echo, custom_mode=False, enabled=True,
    ) == ("echo", 1)


def test_progression_development_shortcuts_are_rejected_in_browser_and_custom_runs():
    environment = {DEV_SHORTCUTS_ENV: "1"}
    assert _development_shortcuts_enabled(environment, platform="emscripten") is False

    campaign = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F1, mod=0)
    echo = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b, mod=pygame.KMOD_CTRL)
    assert _development_shortcut_target(
        campaign, custom_mode=True, enabled=True,
    ) is None
    assert _development_shortcut_target(
        echo, custom_mode=True, enabled=True,
    ) is None


def test_progression_shortcuts_require_keydown_and_correct_echo_modifier():
    key_up = pygame.event.Event(pygame.KEYUP, key=pygame.K_F1, mod=0)
    unmodified_echo = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b, mod=0)

    assert _development_shortcut_target(
        key_up, custom_mode=False, enabled=True,
    ) is None
    assert _development_shortcut_target(
        unmodified_echo, custom_mode=False, enabled=True,
    ) is None
