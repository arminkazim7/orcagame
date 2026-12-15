# Orca Adventure Pygame port test report

- Generated: 2026-12-15T15:10:10+00:00
- Commit: `23605826349eca52783e67f563488f89801187b6` (`main`)
- Commit subject: Merge pull request #212 from testuserforme123777-byte/codex/fix-latest-pygame-test-report
- Total: 1425  ·  passed 1422  ·  failed 3  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (3)

### FAILED: tests.test_custom_level :: test_imported_level_twenty_uses_two_gated_magnetic_root_objects

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 3599.853778190443 == 3600.0

```
def test_imported_level_twenty_uses_two_gated_magnetic_root_objects() -> None:
        document = from_campaign_level(create_campaign_level(20))
        objects = {item["id"]: item for item in document["movable_objects"]}
        fields = {item["id"]: item for item in document["movable_fields"]}
        devices = {item["id"]: item for item in document["puzzle_devices"]}
    
        assert set(objects) >= {"west-root-weight", "east-root-weight"}
        assert set(fields) >= {"yggdrasil-west-root-well", "yggdrasil-east-root-well"}
        assert objects["west-root-weight"]["stops"] == [[850.0, 345.0], [1200.0, 345.0]]
        assert objects["east-root-weight"]["stops"] == [[3300.0, 345.0], [3600.0, 345.0]]
        assert objects["east-root-weight"]["requires"] == [
            {"id": "hidden-root-rune-b", "state": True},
        ]
        assert fields["yggdrasil-west-root-well"]["object_ids"] == ["west-root-weight"]
        assert fields["yggdrasil-west-root-well"]["controller_id"] == "yggdrasil-gravity-anchor"
        assert fields["yggdrasil-west-root-well"]["requires"] == [
            {"id": "root-current-valve", "state": True},
        ]
        assert fields["yggdrasil-east-root-well"]["object_ids"] == ["east-root-weight"]
        assert fields["yggdrasil-east-root-well"]["controller_id"] == "yggdrasil-repel-anchor"
        assert fields["yggdrasil-east-root-well"]["requires"] == [
            {"id": "hidden-root-rune-b", "state": True},
        ]
        for device_id in ("west-root-weight", "west-root-plate", "east-root-weight", "east-root-plate"):
            assert devices[device_id]["interaction_enabled"] is False
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
    
        game = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )
        try:
            assert game.movable_objects is not None
            states = game.puzzle.states
            states["yggdrasil-gravity-anchor"] = 1
            states["yggdrasil-repel-anchor"] = 2
            # Both controller polarities are set, but the current and second rune
            # still gate their respective root routes.
            for _ in range(24):
                game._step_custom_movable_objects(1 / 60)
            assert game.movable_objects.x("west-root-weight") == 850.0
       
```

### FAILED: tests.test_editor_native_profile_authoring :: test_companion_task_requires_a_real_puzzle_device

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert ('none', 'task-switch') == ('task-switch',)

```
def test_companion_task_requires_a_real_puzzle_device() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["puzzle_devices"] = []
            editor.tool = "companion_task"
            editor.place((480, 320))
            assert editor.doc["objective"].get("companion") is None
            assert "Add a puzzle device" in editor.message
    
            editor.doc["puzzle_devices"] = [_device("task-switch")]
            editor.place((480, 320))
            companion = editor.doc["objective"]["companion"]
            assert companion["task"]["device_id"] == "task-switch"
            editor.selected = ("companion_task", 0)
            task_fields = {row[0]: row for row in editor._inspector_specs()}
            assert task_fields["device_id"][3] == "enum"
>           assert task_fields["device_id"][4] == ("task-switch",)
E           AssertionError: assert ('none', 'task-switch') == ('task-switch',)
E             At index 0 diff: 'none' != 'task-switch'
E             Left contains one more item: 'task-switch'
E             Use -v to get more diff

tests/test_editor_native_profile_authoring.py:229: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: air_pocket did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x7562d9818b80>
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-1/test_every_palette_tool_can_be0')

    def test_every_palette_tool_can_be_placed_and_saved(make_editor, tmp_path) -> None:
        """Exercise every palette entry, then verify the resulting document survives save/load."""
        from orca_game.editor.app import PALETTE, new_document
        from orca_game.custom_level import load_level
    
        editor = make_editor()
        document = new_document()
        # Magnetic fields require both references to exist before the tool is used.
        document["puzzle_devices"].append({
            "id": "test-device", "label": "Test device", "x": 200, "y": 300,
            "initial_state": False, "required": True, "interaction_radius": 112,
            "requires": [],
        })
        document["movable_objects"] = [{
            "id": "test-object", "x": 260, "y": 300, "w": 32, "h": 32,
        }]
        editor.doc = document
    
        no_op_tools = {"pan", "erase", "select"}
        for index, (_, tool) in enumerate(PALETTE):
            before = dumps_level(editor.doc)
            editor.tool = tool
            if tool in {"breath_zone", "pressure_zone", "pressure_dome", "pressure_field"}:
                x = 300 + index * 3
                editor.place_rectangle((x, 280), (x + 80, 360))
            else:
                editor.place((300 + index * 3, 320))
            after = dumps_level(editor.doc)
            if tool == "acoustic_chamber":
                bounds = editor.doc["objective"]["acoustic_memory"]["bounds"]
                assert bounds == {
                    "x": max(0.0, 300.0 + index * 3 - 180.0),
                    "y": 200.0, "w": 360.0, "h": 240.0,
                }
            if tool in no_op_tools:
                assert after == before, f"{tool} unexpectedly changed the document"
            else:
>               assert after != before, f"{tool} did not add or update an authored item"
E               AssertionError: air_pocket did not add or update an authored item
E               assert '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...l_per_second": 40.0,\n    "warning_at": 30.0,\n    "grace_seconds": 5.0,\n    "damage_interval_seconds": 2.5\n  }\n}\n' != '{\n  "format": "orca-level",\n
```

## Slowest tests

- 4.03s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.28s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.47s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.38s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.65s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

