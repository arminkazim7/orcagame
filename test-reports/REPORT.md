# Orca Adventure Pygame port test report

- Generated: 2026-12-31T19:37:59+00:00
- Commit: `47dcbe0d930062d942c241f98e0ddc9ef055f75d` (`main`)
- Commit subject: Merge pull request #651 from arminkazim7/ci/benchmark-world-map-cache
- Total: 2013  ·  passed 2004  ·  failed 0  ·  errors 0  ·  skipped 9
- Result: **PASS**

## Slowest tests

- 4.41s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 1.53s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.50s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.36s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 0.98s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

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

