# Orca Adventure Pygame port test report

- Generated: 2026-12-31T16:32:36+00:00
- Commit: `6cdcbbf585432ffa834af16a8c656111db1390c5` (`main`)
- Commit subject: Merge pull request #645 from arminkazim7/fix/latest-test-report-failures-20261231
- Total: 2006  ·  passed 1993  ·  failed 4  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (4)

### FAILED: tests.test_coop :: test_local_coop_is_opt_in_and_creates_second_diver

- Where: `tests.test_coop`
- Message: AssertionError: assert 'octopus' == 'raccoon'

```
def test_local_coop_is_opt_in_and_creates_second_diver():
        solo = Game(level_number=1)
        assert solo.partner is None
    
        coop = Game(level_number=1, coop=True)
        assert coop.coop_enabled
        assert coop.partner is not None
>       assert coop.partner.character_type == "raccoon"
E       AssertionError: assert 'octopus' == 'raccoon'
E         
E         #x1B[0m#x1B[91m- raccoon#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ octopus#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_coop.py:17: AssertionError
```

### FAILED: tests.test_hud :: test_air_hud_reads_breath_system_without_mutating_puzzle_attributes

- Where: `tests.test_hud`
- Message: AssertionError: assert not True

```
def test_air_hud_reads_breath_system_without_mutating_puzzle_attributes():
        game = Game(13, coop=True)
        assert game.partner is not None
        assert game.breath_system is not None
    
        chips = build_hud_chips(game)
    
        assert ("air", f"{round(game.breath_system.state_for(0).air)}%", "Air") in chips
        assert (
            "air",
            f"P2 {round(game.breath_system.state_for(1).air)}%",
            "Partner air",
        ) in chips
>       assert not hasattr(game.puzzle, "air")
E       AssertionError: assert not True
E        +  where True = hasattr(<orca_game.level_thirteen.LevelThirteenPuzzle object at 0x000001ECE12E7490>, 'air')
E        +    where <orca_game.level_thirteen.LevelThirteenPuzzle object at 0x000001ECE12E7490> = <orca_game.game.Game object at 0x000001ECE1A989D0>.puzzle

tests\test_hud.py:174: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_recreates_and_aligns_unsaved_source_coop_partner

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'octopus' == 'raccoon'

```
def test_javascript_live_import_recreates_and_aligns_unsaved_source_coop_partner():
        source = javascript_live_save()
        source["gameplayState"]["playerCount"] = 2
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, "")
        assert resume["coop"] is True
>       assert resume["partner"]["character_type"] == "raccoon"
E       AssertionError: assert 'octopus' == 'raccoon'
E         
E         #x1B[0m#x1B[91m- raccoon#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ octopus#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_javascript_live_import.py:253: AssertionError
```

### FAILED: tests.test_resume_data :: test_level_two_predator_prey_checkpoint_is_fully_validated_before_restore

- Where: `tests.test_resume_data`
- Message: KeyError: 'predator_prey'

```
def test_level_two_predator_prey_checkpoint_is_fully_validated_before_restore():
        import pytest
    
        snapshot = snapshot_game(Game(2))
>       predator_state = snapshot["ecosystem_resume"]["predator_prey"]
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'predator_prey'

tests\test_resume_data.py:760: KeyError
```

## Slowest tests

- 6.29s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 2.29s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 2.12s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.85s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.32s  tests.test_boss_sprites :: test_uploaded_png_atlases_are_used_for_all_available_campaign_bosses

## Skipped (9)

- tests.test_puzzle_data_parity :: test_fixture_is_fresh_from_javascript_source
- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

