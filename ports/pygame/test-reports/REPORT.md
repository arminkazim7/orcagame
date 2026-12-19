# Orca Adventure Pygame port test report

<<<<<<< HEAD
- Generated: 2026-12-17T20:02:41+00:00
- Commit: `00438297d7a137df098401643197f6505eb3a1d0` (`main`)
- Commit subject: Merge pull request #447 from arminkazim7/feat/ep-6-live-save-import
- Total: 1552  ·  passed 1551  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_resume_data :: test_level_two_campaign_ecosystem_state_round_trips_with_encounters_and_recomputes_fields

- Where: `tests.test_resume_data`
- Message: AssertionError: assert {'version': 1...0, ...}], ...} == {'version': 1...0, ...}], ...}

```
def test_level_two_campaign_ecosystem_state_round_trips_with_encounters_and_recomputes_fields():
        source = Game(2)
        puzzle = source.puzzle
        puzzle.states["garden-flee-lamp"] = True
        puzzle.shell_positions["garden-shell-weight"].update({"x": 3070.0, "y": 430.0})
        puzzle.update(0.0, source.player)
        puzzle.states["garden-ecosystem-plate"] = True
        puzzle.school_follow_seconds = 3.0
        puzzle.school_owner_index = 0
        puzzle.school_plate_seconds = 0.25
    
        snapshot = snapshot_game(source)
        assert "ecosystem_resume" in snapshot
        assert "encounters" in snapshot
        assert validate_resume(snapshot) == (True, "")
    
        restored = Game(2)
        restore_game(restored, snapshot)
        assert restored.puzzle.states["garden-flee-lamp"] is True
        assert restored.puzzle.states["shell-plate"] is True
        assert restored.puzzle.states["garden-ecosystem-plate"] is True
        assert restored.puzzle.school_follow_seconds == 3.0
        assert restored.puzzle.school_owner_index == 0
        assert restored.puzzle.school_plate_seconds == 0.25
        assert restored.puzzle.school_runtime.snapshot() == snapshot["ecosystem_resume"]["school"]
>       assert restored.walkers.resume_state() == snapshot["encounters"]["walkers"]
E       AssertionError: assert {'version': 1...0, ...}], ...} == {'version': 1...0, ...}], ...}
E         
E         Omitting 5 identical items, use -vv to show
E         Differing items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33menemies#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [{#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m1#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m300.0#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33my#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m280#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mpatrol_min#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: -#x1B[94m40#x1B[39;49;00m, ...}, {#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m1100.0#x1B...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_resume_data.py:726: AssertionError
```

## Slowest tests

- 10.57s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 5.55s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.41s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 2.20s  tests.test_presentation :: test_expedition_journal_uses_original_creature_and_guardian_sprite_sheets
- 2.19s  tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited
=======
- Generated: 2026-12-18T11:35:56+00:00
- Commit: `040ee8222b5dcf4832ff6233e9d52aafb4186e05` (`main`)
- Commit subject: Merge pull request #249 from testuserforme123777-byte/fix/pygame-report-3-coop-interaction-failures
- Total: 1653  ·  passed 1645  ·  failed 0  ·  errors 0  ·  skipped 8
- Result: **PASS**

## Slowest tests

- 4.59s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.52s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.67s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.65s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.88s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

## Skipped (8)

- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data
>>>>>>> 5bb2da2545ff8efcddfcd0f82c91c2bc41e9e02f

