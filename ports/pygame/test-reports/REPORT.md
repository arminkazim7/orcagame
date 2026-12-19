# Orca Adventure Pygame port test report

- Generated: 2026-12-19T18:10:57+00:00
- Commit: `2bf491f4412c1f465b783330b568d063dbf96294` (`main`)
- Commit subject: Merge pull request #466 from arminkazim7/fix/pygame-latest-test-report-regressions
- Total: 1705  ·  passed 1696  ·  failed 1  ·  errors 0  ·  skipped 8
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_save_data :: test_javascript_best_time_import_uses_fastest_finite_mode_time

- Where: `tests.test_save_data`
- Message: KeyError: '3'

```
def test_javascript_best_time_import_uses_fastest_finite_mode_time():
        source = javascript_save()
        source["progression"]["records"]["hard"]["1"]["bestTime"] = 68.5
        source["progression"]["records"]["easy"]["3"]["bestTime"] = None
>       source["progression"]["records"]["hard"]["3"]["bestTime"] = 90.0
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: '3'

tests\test_save_data.py:602: KeyError
```

## Slowest tests

- 1.92s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.83s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.51s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.37s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.25s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

## Skipped (8)

- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

