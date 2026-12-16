# Orca Adventure Pygame port test report

- Generated: 2026-12-16T12:05:58+00:00
- Commit: `750691775270a664ad61b55ee619fd68f2ceb844` (`main`)
- Commit subject: Merge pull request #230 from testuserforme123777-byte/fix/level-12-live-receiver-gate
- Total: 1495  ·  passed 1494  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_campaign_state_cycles :: test_level_twelve_custom_runtime_gates_root_sequence_on_live_light_receiver

- Where: `tests.test_campaign_state_cycles`
- Message: AssertionError: assert [] == [{'id': 'tide...state': True}]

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
        root_machine = next(
            item for item in puzzle.campaign_state_machines.definitions
            if item.get("id") == "root-pillars"
        )
>       assert root_machine["requires"] == [{"id": "tide-receiver", "state": True}]
E       AssertionError: assert [] == [{'id': 'tide...state': True}]
E         Right contains one more item: {'id': 'tide-receiver', 'state': True}
E         Use -v to get more diff

tests/test_campaign_state_cycles.py:156: AssertionError
```

## Slowest tests

- 4.20s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.17s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.45s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.42s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.63s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

