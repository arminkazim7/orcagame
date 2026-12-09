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


def test_presentation_progress_round_trips_profile_options_and_unlocks():
    pygame.init()
    source = Presentation()
    source.profile_name = "Reef Pilot"
    source.character_index = 3
    source.difficulty_index = 1
    source.options["high_contrast"] = True
    source.completed_levels.update({1, 2, 21})
    source.echo_cleared.update(range(1, 8))
    source.convergence_complete = True
    source.records["21"] = {"best_score": 9000, "completions": 1}

    target = Presentation()
    target.restore_progress(source.export_progress())
    assert target.profile_name == "Reef Pilot"
    assert target.character == "fox"
    assert target.difficulty == "hard"
    assert target.options["high_contrast"] is True
    assert target.completed_levels == {1, 2, 21}
    assert target.echo_cleared == {1, 4, 7}
    assert target.convergence_complete is True
    assert target.records["21"]["best_score"] == 9000
    pygame.quit()


def test_completed_campaign_and_echo_stages_are_recorded_once_per_victory():
    pygame.init()
    ui = Presentation()
    game = ui.begin(level=1)
    game.score = 1250
    game.level_complete = True
    ui.observe(game)
    assert ui.completed_levels == {1}
    assert ui.records["1"] == {"best_score": 1250, "completions": 1}

    ui.mode = "playing"
    echo = ui.begin(bonus=3)
    echo.level_complete = True
    ui.observe(echo)
    assert ui.echo_cleared == {3}
    pygame.quit()


def test_interrupted_campaign_stage_can_be_restored_and_resumed():
    pygame.init()
    source = Presentation()
    source.begin(level=14)
    saved = source.export_progress()

    restored = Presentation()
    restored.restore_progress(saved)
    assert restored.active_run == {"kind": "campaign", "stage": 14}
    restored_game = restored.resume_interrupted_stage()
    assert restored_game is not None
    assert restored_game.world.number == 14
    assert restored.mode == "playing"
    pygame.quit()


def test_title_r_resumes_echo_stage_and_victory_clears_resume_slot():
    pygame.init()
    ui = Presentation()
    ui.begin(bonus=8)
    saved = ui.export_progress()
    restored = Presentation()
    restored.restore_progress(saved)
    game = restored.handle_event(key(pygame.K_r))
    assert game is not None
    assert game.is_convergence and game.bonus_stage == 8

    game.level_complete = True
    restored.observe(game)
    assert restored.active_run is None
    pygame.quit()
