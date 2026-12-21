import pygame

from orca_game.presentation import Presentation


def key(keycode):
    return pygame.event.Event(pygame.KEYDOWN, key=keycode, mod=0, unicode="")


def test_custom_levels_can_be_opened_from_title_and_return_to_title():
    pygame.init()
    ui = Presentation()
    ui.handle_event(key(pygame.K_u))
    assert ui.mode == "custom_levels"
    assert ui.custom_levels_return_mode == "title"
    ui.handle_event(key(pygame.K_ESCAPE))
    assert ui.mode == "title"
    pygame.quit()


def test_custom_levels_can_be_opened_from_atlas_and_return_to_atlas():
    pygame.init()
    ui = Presentation()
    ui.mode = "atlas"
    ui.handle_event(key(pygame.K_u))
    assert ui.mode == "custom_levels"
    assert ui.custom_levels_return_mode == "atlas"
    ui.handle_event(key(pygame.K_ESCAPE))
    assert ui.mode == "atlas"
    pygame.quit()


def test_custom_level_picker_selects_valid_entry_and_rejects_invalid_entry():
    pygame.init()
    ui = Presentation()
    ui.set_custom_level_entries([
        {"path": "/tmp/first.orcalevel.json", "name": "First Reef", "author": "A", "valid": True, "status": "Ready", "detail": "Validated"},
        {"path": "/tmp/broken.orcalevel.json", "name": "Broken", "author": "B", "valid": False, "status": "Invalid", "detail": "Bad JSON"},
    ])
    ui.open_custom_levels("title")
    ui.handle_event(key(pygame.K_RETURN))
    assert ui.pending_custom_level_path == "/tmp/first.orcalevel.json"
    ui.pending_custom_level_path = None
    ui.handle_event(key(pygame.K_DOWN))
    assert ui.custom_level_index == 1
    ui.handle_event(key(pygame.K_RETURN))
    assert ui.pending_custom_level_path is None
    assert "Bad JSON" in ui.save_notice
    pygame.quit()


def test_custom_run_returns_to_catalog_from_pause_and_victory():
    pygame.init()
    ui = Presentation()
    ui.custom_run_active = True
    ui.mode = "pause"
    ui.handle_event(key(pygame.K_m))
    assert ui.mode == "custom_levels"
    ui.mode = "victory"
    ui.handle_event(key(pygame.K_RETURN))
    assert ui.mode == "custom_levels"
    pygame.quit()


def test_custom_level_catalog_screen_draws_empty_and_populated_states():
    pygame.init()
    ui = Presentation()
    ui.open_custom_levels()
    screen = pygame.Surface((960, 540))
    ui.draw(screen)
    ui.set_custom_level_entries([
        {"path": "/tmp/reef.orcalevel.json", "name": "Reef Run", "author": "Designer", "valid": True, "status": "Ready", "detail": "Validated"}
    ])
    ui.draw(screen)
    pygame.quit()


def test_atlas_footer_mouse_target_opens_custom_levels():
    pygame.init()
    ui = Presentation()
    ui.mode = "atlas"
    ui.handle_event(pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, button=1, pos=(480, 520),
    ))
    assert ui.mode == "custom_levels"
    assert ui.custom_levels_return_mode == "atlas"
    pygame.quit()


def test_custom_run_returns_to_catalog_from_pointer_pause_and_recovery():
    pygame.init()
    ui = Presentation()
    ui.custom_run_active = True
    click_menu = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, button=1, pos=(480, 420),
    )

    ui.mode = "pause"
    ui.handle_event(click_menu)
    assert ui.mode == "custom_levels"

    ui.mode = "recovery"
    ui.handle_event(click_menu)
    assert ui.mode == "custom_levels"
    pygame.quit()



def test_custom_run_recovery_keyboard_returns_to_catalog():
    pygame.init()
    ui = Presentation()
    ui.custom_run_active = True
    ui.mode = "recovery"

    ui.handle_event(key(pygame.K_m))

    assert ui.mode == "custom_levels"
    pygame.quit()


def test_campaign_recovery_keyboard_still_returns_to_title():
    pygame.init()
    ui = Presentation()
    ui.custom_run_active = False
    ui.mode = "recovery"

    ui.handle_event(key(pygame.K_m))

    assert ui.mode == "title"
    pygame.quit()
