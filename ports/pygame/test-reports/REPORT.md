# Orca Adventure Pygame port test report

- Generated: 2026-12-15T12:41:08+00:00
- Commit: `f84a05f2d4e4a5b50195b57073336c52056e58cc` (`main`)
- Commit subject: Merge pull request #203 from testuserforme123777-byte/codex/fix-latest-test-report-failures
- Total: 1375  ·  passed 1374  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: shade_plate did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x7990c6b484a0>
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
E               AssertionError: shade_plate did not add or update an authored item
E               assert '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...opening-1",\n        "x": 426.0,\n        "y": 312.0,\n        "w": 48.0,\n        "h": 16.0\n      }\n    ]\n  }\n}\n' != '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...opening-1",\n        "x": 426.0,\n        "y": 312.0,\n        "w": 48.0,\n        "h": 16.0\n      }\n    ]\n  }\n}\n'

te
```

## Slowest tests

- 4.89s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 4.03s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.99s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.93s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.97s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

