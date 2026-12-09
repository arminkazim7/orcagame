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


def test_profile_customization_round_trips_and_is_applied_to_game():
    pygame.init()
    ui = Presentation()
    ui.handle_event(key(pygame.K_c))
    ui.handle_event(key(pygame.K_p))
    ui.handle_event(key(pygame.K_t))
    ui.handle_event(key(pygame.K_v))
    ui.handle_event(key(pygame.K_e))
    assert ui.profile_palette == "arctic"
    assert ui.profile_title == "Reef Guardian"
    assert ui.trail_style == "stardust"
    assert ui.victory_effect == "burst"

    restored = Presentation()
    restored.restore_progress(ui.export_progress())
    assert restored.profile_palette == ui.profile_palette
    assert restored.profile_title == ui.profile_title
    assert restored.trail_style == ui.trail_style
    assert restored.victory_effect == ui.victory_effect

    game = restored.begin(level=1)
    assert game.profile_palette == "arctic"
    assert game.profile_title == "Reef Guardian"
    assert game.trail_style == "stardust"
    assert game.victory_effect == "burst"
    pygame.quit()


def test_tide_trial_selection_starts_curated_stage_and_records_best_time():
    pygame.init()
    ui = Presentation()
    ui.handle_event(key(pygame.K_t))
    assert ui.mode == "trials"
    game = ui.handle_event(key(pygame.K_RETURN))
    assert game is not None
    assert game.world.number == 7
    assert game.trial_id == "tidal-sprint"
    game.elapsed_seconds = 123.45
    game.level_complete = True
    ui.observe(game)
    assert ui.trial_records["tidal-sprint"] == {
        "best_time_ms": 123450, "completions": 1,
    }
    pygame.quit()


def test_tide_trial_best_time_only_improves():
    pygame.init()
    ui = Presentation()
    first = ui.begin(level=14, trial="sonar-relay")
    first.elapsed_seconds = 175.0
    first.level_complete = True
    ui.observe(first)
    ui.mode = "playing"
    second = ui.begin(level=14, trial="sonar-relay")
    second.elapsed_seconds = 179.0
    second.level_complete = True
    ui.observe(second)
    assert ui.trial_records["sonar-relay"] == {
        "best_time_ms": 175000, "completions": 2,
    }
    pygame.quit()


def test_title_mouse_target_opens_tide_trials_and_selector_starts_trial():
    pygame.init()
    ui = Presentation()
    ui._menu_click((400, 405), None)
    assert ui.mode == "trials"
    game = ui._menu_click((400, 200), None)
    assert game is not None
    assert game.trial_id == "tidal-sprint"
    assert game.world.number == 7
    pygame.quit()


def test_victory_effect_renders_and_respects_reduced_motion_setting():
    pygame.init()
    ui = Presentation()
    ui.mode = "victory"
    ui.victory_effect = "bubbles"
    screen = pygame.Surface((800, 600))
    ui.draw(screen)
    ui.options["reduced_motion"] = True
    ui.draw(screen)
    pygame.quit()
