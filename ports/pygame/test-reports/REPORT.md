# Orca Adventure Pygame port test report

- Generated: 2026-12-16T11:47:55+00:00
- Commit: `ce41bd81751fedede0dbe4af3c27a3bc41c2fed8` (`main`)
- Commit subject: Merge pull request #229 from testuserforme123777-byte/fix/pygame-test-report-2026-12-16
- Total: 1495  ·  passed 1494  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_campaign_state_cycles :: test_level_twelve_custom_runtime_gates_root_sequence_on_live_light_receiver

- Where: `tests.test_campaign_state_cycles`
- Message: AssertionError: assert 'Focus the tide deflector' in 'Root pillar restored in sequence.'

```
def test_level_twelve_custom_runtime_gates_root_sequence_on_live_light_receiver() -> None:
        document, puzzle = _campaign_puzzle(12)
        sequence = next(
            item for item in document["objective"]["campaign_runtime"]["ordered_sequences"]
            if item["id"] == "root-pillars"
        )
        assert sequence["steps"] == [
            "spore-pillar-a", "spore-pillar-b", "spore-pillar-c"
        ]
        assert sequence["requires_device_id"] == "tide-receiver"
        assert sequence["requires_state"] is True
    
        blocked = _interact_device(puzzle, "spore-pillar-a")
>       assert "Focus the tide deflector" in blocked
E       AssertionError: assert 'Focus the tide deflector' in 'Root pillar restored in sequence.'

tests/test_campaign_state_cycles.py:154: AssertionError
```

## Slowest tests

- 4.55s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.31s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.56s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.53s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.81s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

