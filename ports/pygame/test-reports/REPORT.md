# Orca Adventure Pygame port test report

- Generated: 2026-12-13T22:19:35+00:00
- Commit: `c499fcc9355764e7401b8b79e04c414e1cc723ec` (`main`)
- Commit subject: tests28
- Total: 1153  ·  passed 1152  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_radial_magnetic_fields_and_targets

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'archive-cra...el-gate', ...} == {'archive-pol...current-gate'}

```
def test_campaign_import_extracts_radial_magnetic_fields_and_targets() -> None:
        forecourt = from_campaign_level(create_campaign_level(4))
        assert forecourt["movable_fields"] == [{
            "id": "forecourt-relic-field",
            "controller_id": "forecourt-magnet",
            "x": 1650.0, "y": 420.0, "radius": 700.0, "strength": 220.0,
            "object_ids": ["forecourt-iron-relic"], "stop_radius": 18.0, "requires": [],
        }]
        relic = forecourt["movable_objects"][0]
        assert relic["id"] == "forecourt-iron-relic"
        assert relic["x"] == 2050.0 and relic["y"] == 420.0
        assert relic["bounds"] == [1500.0, 2100.0, 380.0, 445.0]
        imported_device_ids = {device["id"] for device in forecourt["puzzle_devices"]}
        assert "forecourt-magnet" in imported_device_ids
        assert {"forecourt-mirror", "forecourt-prism"} <= imported_device_ids
    
        archive = from_campaign_level(create_campaign_level(5))
        field = archive["movable_fields"][0]
        assert field["id"] == "archive-relic-field"
        assert field["controller_id"] == "archive-polarity-control"
        assert field["requires"] == [{"id": "west-current-gate", "state": True}]
>       assert {device["id"] for device in archive["puzzle_devices"]} == {
            "archive-polarity-control", "west-current-gate",
        }
E       AssertionError: assert {'archive-cra...el-gate', ...} == {'archive-pol...current-gate'}
E         
E         Extra items in the left set:
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-weight#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-iron-relic#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-magnetic-cradle#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33meast-waterwheel-gate#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-cradle#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mreservoir-gate#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:1349: AssertionError
```

## Slowest tests

- 2.60s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 2.29s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.60s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.37s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.34s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

