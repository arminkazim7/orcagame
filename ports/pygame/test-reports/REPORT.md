# Orca Adventure Pygame port test report

- Generated: 2026-12-18T11:28:03+00:00
- Commit: `5c3d89ddc6e0d8b1d27c756798f1e902b7dad90d` (`main`)
- Commit subject: Merge pull request #248 from testuserforme123777-byte/fix/pygame-report-8-failures
- Total: 1652  ·  passed 1641  ·  failed 3  ·  errors 0  ·  skipped 8
- Result: **FAIL**

## Failures (3)

### FAILED: tests.test_custom_level :: test_coop_partner_completes_shared_custom_devices_with_custom_feedback

- Where: `tests.test_custom_level`
- Message: assert False is True

```
def test_coop_partner_completes_shared_custom_devices_with_custom_feedback() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
        }
        game = _custom_companion_game(objective, coop=True)
        assert game.partner is not None
        game.partner.x = 100.0
        game.partner.y = 100.0
        game.partner_input.press_key("e")
    
        game._try_interact(game.partner, game.partner_input)
    
>       assert game.puzzle.states["companion-signal"] is True
E       assert False is True

tests/test_custom_level.py:3268: AssertionError
```

### FAILED: tests.test_custom_level :: test_coop_game_loop_recovers_companion_beside_partner_owner

- Where: `tests.test_custom_level`
- Message: assert None is Player(x=120.0, y=100.0, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...1.1, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)

```
def test_coop_game_loop_recovers_companion_beside_partner_owner() -> None:
        objective = {
            "type": "reach_exit",
            "companion": {
                "enabled": True,
                "start": {"x": 100, "y": 100},
                "bounds": [0, 4700, 0, 500],
                "command_radius": 118,
                "follow_distance": 98,
                "recover_distance": 200,
                "speed": 195,
            },
        }
        game = _custom_companion_game(objective, coop=True)
        assert game.partner is not None
        game.player.x = 700.0
        game.partner.x = 120.0
        game.partner.y = 100.0
    
        # The partner takes ownership through the same interaction path as play.
        game.partner_input.press_key("e")
        for _ in range(3):
            game._try_interact(game.partner, game.partner_input, was_held=False)
>       assert game.puzzle.companion_owner is game.partner
E       assert None is Player(x=120.0, y=100.0, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...1.1, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)
E        +  where None = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7bf955cf4d10>.companion_owner
E        +    where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7bf955cf4d10> = <orca_game.game.Game object at 0x7bf955cf59a0>.puzzle
E        +  and   Player(x=120.0, y=100.0, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...1.1, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False) = <orca_game.game.Game object at 0x7bf955cf59a0>.partner

tests/test_custom_level.py:3297: AssertionError
```

### FAILED: tests.test_level_nineteen :: test_player_two_sigil_interaction_is_recorded_on_the_player_two_trace

- Where: `tests.test_level_nineteen`
- Message: assert False

```
def test_player_two_sigil_interaction_is_recorded_on_the_player_two_trace():
        game = Game(level_number=19, coop=True)
        try:
            assert game.partner is not None
            game.puzzle.states["shore-rune"] = True
            game.puzzle.revealed.add("shade-memory-sigil")
            game.partner.x, game.partner.y = 1087.0, 223.0
            assert game.toggle_shade_recording(1)
    
            game.partner_input.press_key("e")
            game._try_interact(game.partner, game.partner_input, False)
            game.partner_input.release_key("e")
            game.shades[1].record(0.05, game.partner)
            assert game.toggle_shade_recording(1)
    
>           assert any(
                frame["interactDeviceId"] == "shade-memory-sigil"
                for frame in game.shades[1].frames
            )
E           assert False
E            +  where False = any(<generator object test_player_two_sigil_interaction_is_recorded_on_the_player_two_trace.<locals>.<genexpr> at 0x7bf953213030>)

tests/test_level_nineteen.py:250: AssertionError
```

## Slowest tests

- 4.71s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.60s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.86s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.77s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.00s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

## Skipped (8)

- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

