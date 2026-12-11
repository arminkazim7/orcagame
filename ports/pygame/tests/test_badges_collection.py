"""Regression coverage for the campaign badge collection screen."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from orca_game.presentation import Presentation


def key(value):
    return pygame.event.Event(pygame.KEYDOWN, key=value, mod=0, unicode="")


def test_badge_collection_opens_from_title_and_reports_earned_count():
    pygame.init()
    ui = Presentation()
    ui.badges.update({1, 4, 21})

    ui.handle_event(key(pygame.K_b))

    assert ui.mode == "badges"
    assert "3 of 21 campaign badges earned" in ui.narration_text()
    ui.handle_event(key(pygame.K_ESCAPE))
    assert ui.mode == "title"
    pygame.quit()


def test_badge_collection_draws_earned_and_locked_states():
    pygame.init()
    ui = Presentation()
    ui.mode = "badges"
    ui.badges.update({1, 21})
    screen = pygame.Surface((960, 540))
    screen.fill((5, 37, 67))

    ui.draw(screen)

    assert screen.get_at((300, 154))[:3] == (18, 68, 78)
    assert screen.get_at((595, 154))[:3] == (19, 34, 48)
    pygame.quit()


def test_badge_collection_is_reachable_by_title_menu_mouse_click():
    pygame.init()
    ui = Presentation()
    actions = dict(ui.title_button_rects())
    ui.handle_event(pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, button=1, pos=actions["badges"].center
    ))
    assert ui.mode == "badges"
    pygame.quit()
