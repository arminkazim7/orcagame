# Orca Adventure Pygame port test report

- Generated: 2026-12-11T07:33:34+00:00
- Commit: `7f08789b28504c04f42b506ab735015512323a5e` (`main`)
- Commit subject: Merge pull request #130 from testuserforme123777-byte/fix/pygame-empty-profile-name-crash
- Total: 757  ·  passed 756  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_surface :: test_ballistic_return_cannot_pass_through_solid_ice

- Where: `tests.test_surface`
- Message: assert 75 == (70 - 43.0)

```
def test_ballistic_return_cannot_pass_through_solid_ice():
        system = SurfaceSystem(
            SurfaceProfile(70, (("hole", 100, 70, 190, 180),), max_airtime=1.15)
        )
        diver = Player(x=140, y=20, vx=600.0, vy=-190.0)
        system.update_after_swim(diver, InputState(), 1 / 60, 0, previous_bottom=75)
    
        for _ in range(20):
            if not system.state_for(0).airborne:
                break
            system.update_airborne(diver, 0.05, 0)
    
        assert system.state_for(0).airborne is False
        assert diver.x + diver.width / 2 > 290
        # Solid ice begins 10 px above the waterline; land on its upper face.
        assert diver.y == 70 - 10 - diver.height
        assert diver.vy == 0
    
        previous_top = diver.y
        diver.y = 75
        system.update_after_swim(
            diver, InputState(), 1 / 60, 0, previous_bottom=diver.y + diver.height,
            previous_top=previous_top,
        )
>       assert diver.y == 70 - diver.height
E       assert 75 == (70 - 43.0)
E        +  where 75 = Player(x=441.7360633182459, y=75, base_width=66.0, base_height=43.0, vx=508.1006913751535, vy=0.0, facing=1, grounded=...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).y
E        +  and   43.0 = Player(x=441.7360633182459, y=75, base_width=66.0, base_height=43.0, vx=508.1006913751535, vy=0.0, facing=1, grounded=...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).height

tests/test_surface.py:218: AssertionError
```

## Slowest tests

- 0.96s  tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels
- 0.85s  tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames
- 0.80s  tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character
- 0.44s  tests.test_audio :: test_stage_music_is_selected_for_campaign_echo_and_convergence
- 0.24s  tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[octopus]

