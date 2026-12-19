# Orca Adventure Pygame port test report

- Generated: 2026-12-19T18:04:26+00:00
- Commit: `3f84b2864ce475f030f6d7cda10c99678616eb20` (`main`)
- Commit subject: Merge pull request #465 from arminkazim7/fix/pygame-test-report-regressions
- Total: 1705  ·  passed 1695  ·  failed 2  ·  errors 0  ·  skipped 8
- Result: **FAIL**

## Failures (2)

### FAILED: tests.test_custom_environment :: test_custom_breath_environment_keeps_coop_air_recovery_and_damage_independent

- Where: `tests.test_custom_environment`
- Message: assert 0.0 == 100

```
def test_custom_breath_environment_keeps_coop_air_recovery_and_damage_independent() -> None:
        data = environment_level()
        level = to_campaign_level(data)
        game = Game(custom_level=level, custom_objective=data["objective"], coop=True)
        partner = game.partner
        assert partner is not None
        assert game.breath_system is not None
    
        # Player 1 drains in the hazardous zone while Player 2 refills in a pocket.
        game.player.x, game.player.y = 250, 250
        partner.x, partner.y = 100, 100
        first = game.breath_system.update(game.player, 10.0, 0)
        second = game.breath_system.update(partner, 10.0, 1)
        assert first["air"] == 0
        assert first["grace_remaining"] == 3
        assert second["air"] == 100
        assert second["pocket_id"] == "air-pocket"
    
        # Player 1's grace and damage timers advance without affecting Player 2.
        first = game.breath_system.update(game.player, 3.0, 0)
        assert first["grace_remaining"] == 0
        assert first["damage"] is False
        first = game.breath_system.update(game.player, 2.0, 0)
        assert first["damage"] is True
        second = game.breath_system.update(partner, 2.0, 1)
        assert second["damage"] is False
        assert second["air"] == 100
    
        # Leaving the zone restores only the diver who exits; the other keeps draining.
        game.player.x, game.player.y = 700, 700
        partner.x, partner.y = 250, 250
        first = game.breath_system.update(game.player, 0.1, 0)
        second = game.breath_system.update(partner, 1.0, 1)
>       assert first["air"] == 100
E       assert 0.0 == 100

tests\test_custom_environment.py:212: AssertionError
```

### FAILED: tests.test_save_data :: test_javascript_best_time_import_uses_fastest_finite_mode_time

- Where: `tests.test_save_data`
- Message: assert None == 90.0

```
def test_javascript_best_time_import_uses_fastest_finite_mode_time():
        source = javascript_save()
        source["progression"]["records"]["hard"]["1"]["bestTime"] = 68.5
        source["progression"]["records"]["easy"]["3"]["bestTime"] = None
    
        migrated = migrate_save(source)
    
        assert migrated["records"]["1"]["best_time"] == 68.5
>       assert migrated["records"]["3"]["best_time"] == 90.0
E       assert None == 90.0

tests\test_save_data.py:606: AssertionError
```

## Slowest tests

- 1.75s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.57s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.56s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.50s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.00s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

## Skipped (8)

- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

