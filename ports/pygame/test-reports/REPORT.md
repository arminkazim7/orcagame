# Orca Adventure Pygame port test report

- Generated: 2026-12-13T19:33:39+00:00
- Commit: `90d1e6f20d5985c146f025a7d0ea07c518de9646` (`main`)
- Commit subject: Merge pull request #351 from arminkazim7/fix/prey-recovery-grace-delta
- Total: 1124  ·  passed 1121  ·  failed 3  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (3)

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
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-magnetic-cradle#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-iron-relic#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mreservoir-gate#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33meast-waterwheel-gate#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-cradle#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33marchive-weight#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:1349: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_mechanics_authoring_tools_from_empty_document

- Where: `tests.test_editor_smoke`
- Message: IndexError: list index out of range

```
make_editor = <function make_editor.<locals>.factory at 0x000002A6B9AC8360>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-17/test_mechanics_authoring_tools0')

    def test_mechanics_authoring_tools_from_empty_document(make_editor, tmp_path) -> None:
        """Create each WP-2 mechanic using palette actions and round-trip the result."""
        from orca_game.editor.app import new_document
        from orca_game.custom_level import load_level
    
        editor = make_editor()
        editor.doc = new_document()
        try:
            editor.tool = "movable_object"
            editor.place((420, 350))
            object_selection = editor.selected
            assert object_selection and object_selection[0] == "movable_objects"
            movable = editor.doc["movable_objects"][object_selection[1]]
            assert movable["bounds"][0] <= movable["x"] <= movable["bounds"][1]
    
            editor.tool = "movable_stop"
            editor.place((500, 350))
            editor.place((560, 390))
            assert len(movable["stops"]) == 2
    
            editor.tool = "magnetic_field"
            editor.place((480, 350))
>           assert editor.doc["movable_fields"][0]["object_ids"] == [movable["id"]]
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

tests\test_editor_smoke.py:197: IndexError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_authored_school_attractor_is_optional_and_shell_plate_gated

- Where: `tests.test_level_two_gameplay`
- Message: NameError: name 'pytest' is not defined

```
def test_level_two_authored_school_attractor_is_optional_and_shell_plate_gated():
        authored = LevelTwoPuzzle()
        baseline = LevelTwoPuzzle(ecosystem_fields=())
        assert len(authored.ecosystem_fields) == 2
        assert {field.source_id for field in authored.ecosystem_fields} == {
            "shell-plate", "garden-flee-lamp",
        }
        authored.school_x = baseline.school_x = 3300.0
        authored.school_y = baseline.school_y = 390.0
        for puzzle in (authored, baseline):
            puzzle.states["blue-anemone"] = True
            puzzle.states["crosscurrent-anemone"] = True
    
        # The field is inert before the pearl-shell plate is activated.
        authored.update(0.1)
        baseline.update(0.1)
>       assert authored.school_x == pytest.approx(baseline.school_x)
                                    ^^^^^^
E       NameError: name 'pytest' is not defined

tests\test_level_two_gameplay.py:348: NameError
```

## Slowest tests

- 2.09s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.33s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.06s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 0.95s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 0.87s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit

