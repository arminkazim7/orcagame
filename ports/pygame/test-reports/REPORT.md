# Orca Adventure Pygame port test report

- Generated: 2026-12-18T11:11:16+00:00
- Commit: `8962722626f9cf3c175cf00f8b1ee0e4bcdd5d5d` (`main`)
- Commit subject: Merge pull request #247 from testuserforme123777-byte/fix/pygame-pp7-audio-controls
- Total: 1651  ·  passed 1635  ·  failed 8  ·  errors 0  ·  skipped 8
- Result: **FAIL**

## Failures (8)

### FAILED: tests.test_audio :: test_victory_fanfare_uses_effect_toggle_and_source_six_note_phrase

- Where: `tests.test_audio`
- Message: assert [523.25, 659....046.5, 783.99] == [523.25, 659....83.99, 1046.5]

```
def test_victory_fanfare_uses_effect_toggle_and_source_six_note_phrase():
        audio = AudioManager(music_enabled=False, sound_enabled=True)
        played = []
        audio._play_effect_tone = lambda frequency, duration, volume, waveform="sine", end_frequency=None, pan=0.0: played.append(
            (frequency, duration, volume, waveform, pan)
        ) or True
    
        assert audio.play_victory_fanfare()
        audio._update_effect_notes(0.0)
        for _ in range(5):
            audio._update_effect_notes(0.105)
    
>       assert [item[0] for item in played] == [523.25, 659.25, 783.99, 1046.5, 783.99, 1046.5]
E       assert [523.25, 659....046.5, 783.99] == [523.25, 659....83.99, 1046.5]
E         Right contains one more item: 1046.5
E         Use -v to get more diff

tests/test_audio.py:177: AssertionError
```

### FAILED: tests.test_audio :: test_spatial_pan_is_clamped_and_equal_power

- Where: `tests.test_audio`
- Message: AssertionError: assert 1.0 == 0.0

```
def test_spatial_pan_is_clamped_and_equal_power():
        import math
        import pytest
        from orca_game.audio import _clamp_pan, _pan_gains
    
        assert _clamp_pan(-4) == -1.0
        assert _clamp_pan(0.25) == 0.25
        assert _clamp_pan(4) == 1.0
        assert _clamp_pan(float("nan")) == 0.0
>       assert _clamp_pan(float("inf")) == 0.0
E       AssertionError: assert 1.0 == 0.0
E        +  where 1.0 = <function _clamp_pan at 0x75693b60bb00>(inf)
E        +    where inf = float('inf')

tests/test_audio.py:195: AssertionError
```

### FAILED: tests.test_coop :: test_player_two_has_separate_movement_and_action_bindings

- Where: `tests.test_coop`
- Message: AssertionError: assert False

```
def test_player_two_has_separate_movement_and_action_bindings():
        controls = InputState()
        controls.press_key("right")
        controls.press_key("right ctrl")
        controls.press_key("right shift")
        controls.press_key("right alt")
        assert controls.is_down("right")
>       assert controls.is_down("shoot")
E       AssertionError: assert False
E        +  where False = <bound method InputState.is_down of InputState(held_keys={'right alt', 'right', 'right ctrl', 'right shift'}, bindings...down': 's', 'shoot': 'x', 'interact': 'e', 'sonar': 'q', 'call_whistle': 'c', 'call_pulse': 'v', 'call_contact': 'b'})>('shoot')
E        +    where <bound method InputState.is_down of InputState(held_keys={'right alt', 'right', 'right ctrl', 'right shift'}, bindings...down': 's', 'shoot': 'x', 'interact': 'e', 'sonar': 'q', 'call_whistle': 'c', 'call_pulse': 'v', 'call_contact': 'b'})> = InputState(held_keys={'right alt', 'right', 'right ctrl', 'right shift'}, bindings={'left': 'a', 'right': 'd', 'up': '...'down': 's', 'shoot': 'x', 'interact': 'e', 'sonar': 'q', 'call_whistle': 'c', 'call_pulse': 'v', 'call_contact': 'b'}).is_down

tests/test_coop.py:28: AssertionError
```

### FAILED: tests.test_coop :: test_second_diver_moves_and_can_fire_independently

- Where: `tests.test_coop`
- Message: assert 0 == 1

```
def test_second_diver_moves_and_can_fire_independently():
        game = Game(level_number=1, coop=True)
        partner = game.partner
        assert partner is not None
        start_x = partner.x
        game.partner_input.press_key("right")
        game.update(1 / 30)
        assert partner.x > start_x
    
        game.partner_input.release_all()
        game.partner_input.press_key("right ctrl")
        game._update_partner_shooting(1 / 60)
>       assert len(game.projectiles) == 1
E       assert 0 == 1
E        +  where 0 = len([])
E        +    where [] = <orca_game.game.Game object at 0x75693a9e98b0>.projectiles

tests/test_coop.py:45: AssertionError
```

### FAILED: tests.test_coop :: test_partner_interacts_with_shared_puzzle_as_partner_actor

- Where: `tests.test_coop`
- Message: AssertionError: assert ('interact', Player(x=162, y=432, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_sc....1, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)) in [('nearest', Player(x=162, y=432,

```
def test_partner_interacts_with_shared_puzzle_as_partner_actor():
        from types import SimpleNamespace
    
        game = Game(level_number=1, coop=True)
        partner = game.partner
        assert partner is not None
        calls = []
        class PuzzleStub:
            progress = (0, 1)
            completed = False
            last_interaction_id = None
            last_hint = ""
            def nearest(self, actor):
                calls.append(("nearest", actor))
            def interact(self, actor):
                calls.append(("interact", actor))
                return "Partner interaction received."
    
        game.puzzle = PuzzleStub()
        game.partner_input.press_key("right shift")
        game._try_interact(partner, game.partner_input, False)
>       assert ("interact", partner) in calls
E       AssertionError: assert ('interact', Player(x=162, y=432, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_sc....1, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)) in [('nearest', Player(x=162, y=432, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_sc...1, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))]

tests/test_coop.py:111: AssertionError
```

### FAILED: tests.test_coop :: test_player_two_has_independent_fjord_gravity_and_arctic_frost_safety

- Where: `tests.test_coop`
- Message: assert 0.0 > 0

```
def test_player_two_has_independent_fjord_gravity_and_arctic_frost_safety():
        fjord = Game(level_number=19, coop=True)
        fjord.puzzle.states["tide-rune"] = True
        fjord.puzzle.states["fjord-gravity-anchor"] = 1
        fjord.player.x = fjord.partner.x = 2600.0
        fjord.player.y = fjord.partner.y = 308.5
        fjord.puzzle.update_environment((fjord.player, fjord.partner), 0.05)
        assert fjord.player.vx > 0
        assert fjord.partner.vx > 0
    
        arctic = Game(level_number=15, coop=True)
        partner = arctic.partner
        assert partner is not None
        puzzle = arctic.puzzle
        from orca_game.level_fifteen import LEVEL_FIFTEEN_REQUIRED
        for device_id, value in LEVEL_FIFTEEN_REQUIRED:
            puzzle.states[device_id] = value
    
        # Player 2 accumulates frost exposure independently of Player 1.
        partner.x, partner.y = 3000 - partner.width / 2, 330 - partner.height / 2
        puzzle.update_environment((arctic.player, partner), 1.0)
        assert puzzle.frost_exposure_by_player[0] == 0
        assert puzzle.frost_exposure_by_player[1] > 0
    
        # The Ice Leviathan station checks the diver's own recovery state.
        arctic.player.x, arctic.player.y = 4480 - arctic.player.width / 2, 330 - arctic.player.height / 2
        partner.x, partner.y = 4480 - partner.width / 2, 330 - partner.height / 2
        puzzle.boss_station_safe_seconds_by_player[1] = puzzle.boss_station_min_safe_seconds
        arctic.partner_input.press_key("right alt")
        arctic._try_partner_sonar()
>       assert puzzle.boss_window_seconds > 0
E       assert 0.0 > 0
E        +  where 0.0 = <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x75693a9eacf0>.boss_window_seconds

tests/test_coop.py:191: AssertionError
```

### FAILED: tests.test_level_seven :: test_partner_sonar_is_attributed_as_player_two_in_game_runtime

- Where: `tests.test_level_seven`
- Message: assert 1 == 2

```
def test_partner_sonar_is_attributed_as_player_two_in_game_runtime():
        from orca_game.game import Game
    
        game = Game(level_number=7, coop=True)
        game.player.x, game.player.y = 2150 - 33, 315 - 21.5
        game.partner.x, game.partner.y = 2580 - 33, 315 - 21.5
        game.input.press_key("q")
        game.partner_input.press_key("right alt")
        game.update(1 / 60)
    
>       assert game.puzzle.recording_count == 2
E       assert 1 == 2
E        +  where 1 = <orca_game.level_seven.LevelSevenPuzzle object at 0x756937cde0c0>.recording_count
E        +    where <orca_game.level_seven.LevelSevenPuzzle object at 0x756937cde0c0> = <orca_game.game.Game object at 0x756937cdcce0>.puzzle

tests/test_level_seven.py:183: AssertionError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_keyboard_bindings_allow_player_two_to_complete_harmony_duet

- Where: `tests.test_level_two_gameplay`
- Message: assert False

```
def test_level_two_keyboard_bindings_allow_player_two_to_complete_harmony_duet():
        game = Game(level_number=2, coop=True)
        game.input.press_key("v")
        game._try_calls()
        game.partner_input.press_key("1")
        game._try_calls(game.partner, game.partner_input, actor_index=1)
        game.puzzle.update(1 / 60, game.player, game.partner)
    
>       assert game.puzzle.states["garden-harmony-cache"]
E       assert False

tests/test_level_two_gameplay.py:217: AssertionError
```

## Slowest tests

- 4.77s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.52s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.89s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.78s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.83s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

## Skipped (8)

- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

