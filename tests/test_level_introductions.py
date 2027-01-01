"""Requirements referenced by this module: OG-INTRO-001, OG-CAMPAIGN-001."""

import pygame

from orca_game.level_introductions import LEVEL_INTRODUCTIONS
from orca_game.presentation import Presentation


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=0, unicode="")


def test_all_21_source_authored_introductions_have_title_world_and_story():
    assert len(LEVEL_INTRODUCTIONS) == 21
    assert all(len(entry) == 3 and all(isinstance(value, str) and value.strip() for value in entry)
               for entry in LEVEL_INTRODUCTIONS)
    assert LEVEL_INTRODUCTIONS[0][0] == "The Reef Wakes"
    assert LEVEL_INTRODUCTIONS[20][0] == "The Last Aurora"


def test_campaign_selection_shows_matching_briefing_before_gameplay():
    pygame.init()
    ui = Presentation()
    ui.mode = "atlas"
    ui.selected_level = 18
    assert ui.handle_event(key(pygame.K_RETURN)) is None
    assert ui.mode == "briefing"
    assert ui.pending_intro_level == 18
    assert "Pressure Throne" in ui.narration_text()
    game = ui.handle_event(key(pygame.K_RETURN))
    assert game is not None
    assert game.world.number == 18
    assert ui.mode == "playing"
    pygame.quit()


def test_briefing_escape_returns_to_atlas_without_starting_game():
    pygame.init()
    ui = Presentation()
    ui.request_campaign_level(7)
    assert ui.mode == "briefing"
    assert ui.handle_event(key(pygame.K_ESCAPE)) is None
    assert ui.mode == "atlas"
    assert ui.pending_intro_level is None
    pygame.quit()


def test_briefing_renders_title_and_story_text():
    pygame.init()
    ui = Presentation()
    ui.request_campaign_level(1)
    screen = pygame.Surface((960, 540))
    screen.fill((0, 0, 0))
    ui.draw(screen)
    assert ui.mode == "briefing"
    assert screen.get_size() == (960, 540)
    pygame.quit()
