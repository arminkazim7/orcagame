import pygame

from orca_game.presentation import Presentation


def key(keycode):
    return pygame.event.Event(pygame.KEYDOWN, key=keycode)


def test_title_to_world_to_stage_starts_campaign():
    pygame.init()
    ui = Presentation()
    assert ui.mode == "title"
    ui.handle_event(key(pygame.K_RETURN))
    assert ui.mode == "worlds"
    ui.handle_event(key(pygame.K_RETURN))
    assert ui.mode == "stages"
    game = ui.handle_event(key(pygame.K_RETURN))
    assert game is not None
    assert game.world.number == 1
    assert ui.mode == "playing"
    pygame.quit()


def test_echo_realm_switch_selects_echo_stage():
    pygame.init()
    ui = Presentation()
    ui.mode = "worlds"
    ui.handle_event(key(pygame.K_TAB))
    ui.handle_event(key(pygame.K_RETURN))
    game = ui.handle_event(key(pygame.K_RIGHT))
    assert game is None
    game = ui.handle_event(key(pygame.K_RETURN))
    assert game is not None
    assert game.is_bonus and game.bonus_stage == 2
    pygame.quit()


def test_profile_and_accessibility_preferences_are_applied_to_game():
    pygame.init()
    ui = Presentation()
    ui.mode = "character"
    ui.handle_event(key(pygame.K_RIGHT))
    ui.profile_name = "Reef Pilot"
    ui.options["high_contrast"] = True
    ui.options["large_text"] = True
    game = ui.begin(level=1)
    assert game.player.character_type == ui.character
    assert game.profile_name == "Reef Pilot"
    assert game.accessibility["high_contrast"] is True
    assert game.accessibility["large_text"] is True
    pygame.quit()


def test_options_return_to_the_screen_that_opened_them():
    pygame.init()
    ui = Presentation()
    ui.mode = "pause"
    ui.handle_event(key(pygame.K_o))
    assert ui.mode == "options"
    ui.handle_event(key(pygame.K_ESCAPE))
    assert ui.mode == "pause"
    pygame.quit()
