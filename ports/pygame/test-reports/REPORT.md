# Orca Adventure Pygame port test report

- Generated: 2026-12-10T14:13:03+00:00
- Commit: `5d73b2dca1a6aab2b54aa38fd37ecc7a828179cd` (`main`)
- Commit subject: Merge pull request #124 from testuserforme123777-byte/fix/pygame-latest-test-report-regressions
- Total: 634  ·  passed 633  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_level_six :: test_game_sonar_opens_ruin_colossus_weak_point_window

- Where: `tests.test_level_six`
- Message: AttributeError: 'InputState' object has no attribute 'set_control'

```
def test_game_sonar_opens_ruin_colossus_weak_point_window():
        game = Game(level_number=6)
        _complete_sanctuary(game.puzzle)
        game.player.x = 3_120
        game._start_boss_if_ready()
    
>       game.input.set_control("sonar", True)
E       AttributeError: 'InputState' object has no attribute 'set_control'

tests/test_level_six.py:190: AttributeError
```

## Slowest tests

- 0.81s  tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels
- 0.79s  tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character
- 0.68s  tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames
- 0.24s  tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[octopus]
- 0.23s  tests.test_audio :: test_stage_music_is_selected_for_campaign_echo_and_convergence

