"""Requirements referenced by this module: OG-APP-003, OG-APP-004, OG-APP-006, OG-PERSIST-002, OG-PERSIST-004, OG-APP-008."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from orca_game.app import _restore_campaign_resume
from orca_game.presentation import Presentation
from orca_game.resume_data import snapshot_game


def test_campaign_resume_restores_run_and_applies_current_profile():
    pygame.init()
    source = Presentation()
    source.profile_name = "Reef Pilot"
    source.profile_title = "Echo Seeker"
    source.profile_palette = "twilight"
    source.trail_style = "bubbles"
    source.victory_effect = "bubbles"
    source.options["high_contrast"] = True
    original = source.begin(level=4)
    original.player.x = 612.5
    original.score = 2750
    original.deaths = 2
    snapshot = snapshot_game(original)

    target = Presentation()
    target.profile_name = "Current Explorer"
    target.profile_title = "Tide Keeper"
    target.profile_palette = "sunset"
    target.trail_style = "sparkles"
    target.victory_effect = "confetti"
    target.options["large_text"] = True

    restored = _restore_campaign_resume(snapshot, target)

    assert restored.world.number == 4
    assert restored.player.x == 612.5
    assert restored.score == 2750
    assert restored.deaths == 2
    assert restored.profile_name == "Current Explorer"
    assert restored.profile_title == "Tide Keeper"
    assert restored.profile_palette == "sunset"
    assert restored.trail_style == "sparkles"
    assert restored.victory_effect == "confetti"
    assert restored.accessibility["large_text"] is True
    assert restored.accessibility["palette"] == target.palette
    assert target.mode == "playing"
    assert target._last_deaths == restored.deaths
    pygame.quit()


def test_profile_application_copies_current_identity_and_accessibility():
    from types import SimpleNamespace

    from orca_game.app import _apply_presentation_profile

    presentation = Presentation()
    presentation.profile_name = "Current Explorer"
    presentation.profile_title = "Tide Keeper"
    presentation.profile_palette = "sunset"
    presentation.trail_style = "sparkles"
    presentation.victory_effect = "confetti"
    presentation.options["large_text"] = True
    game = SimpleNamespace()

    _apply_presentation_profile(game, presentation)

    assert game.profile_name == "Current Explorer"
    assert game.profile_title == "Tide Keeper"
    assert game.profile_palette == "sunset"
    assert game.trail_style == "sparkles"
    assert game.victory_effect == "confetti"
    assert game.accessibility["large_text"] is True
    assert game.accessibility["palette"] == presentation.palette



def test_campaign_snapshot_builder_restores_game_without_presentation_state():
    import pygame

    from orca_game.app import _build_campaign_game

    pygame.init()
    source = Presentation()
    original = source.begin(level=6)
    original.player.x = 1432.5
    original.score = 1800
    original.deaths = 1
    snapshot = snapshot_game(original)

    restored = _build_campaign_game(snapshot)

    assert restored.world.number == 6
    assert restored.player.x == 1432.5
    assert restored.score == 1800
    assert restored.deaths == 1
    assert not hasattr(restored, "profile_name")
    pygame.quit()
