# Orca Adventure Pygame port test report

- Generated: 2026-12-16T11:34:15+00:00
- Commit: `cf5ce50f48138a75eed6ffd6ed2bf685830789e5` (`main`)
- Commit subject: Merge pull request #228 from testuserforme123777-byte/feature/pygame-editor-ep4-campaign-provenance
- Total: 1495  ·  passed 1492  ·  failed 3  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (3)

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
    
        blocked = _interact_device(puzzle, "spore-pillar-a")
>       assert "Focus the tide deflector" in blocked
E       AssertionError: assert 'Focus the tide deflector' in 'Root pillar restored in sequence.'

tests/test_campaign_state_cycles.py:152: AssertionError
```

### FAILED: tests.test_custom_environment :: test_editor_inspector_authors_custom_breath_and_pressure_profiles

- Where: `tests.test_custom_environment`
- Message: AssertionError: assert {'breath_profile', 'pressure_profile'} <= {'author', 'background.bottom', 'background.top', 'boss', 'breath_profile.damage_interval_seconds', 'breath_profile.drain_per_second', ...}

```
def test_editor_inspector_authors_custom_breath_and_pressure_profiles() -> None:
        editor = Editor.__new__(Editor)
        editor.doc = environment_level()
        editor.selected = None
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
        fields = {row[0] for row in editor._inspector_specs()}
>       assert {"breath_profile", "pressure_profile"} <= fields
E       AssertionError: assert {'breath_profile', 'pressure_profile'} <= {'author', 'background.bottom', 'background.top', 'boss', 'breath_profile.damage_interval_seconds', 'breath_profile.drain_per_second', ...}

tests/test_custom_environment.py:138: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_ep3_sequence_editor_adds_reorders_edits_and_removes_steps

- Where: `tests.test_editor_native_profile_authoring`
- Message: TypeError: EditorInspectorMixin._draw_inspector() missing 2 required positional arguments: 'sw' and 'sh'

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-5/test_ep3_sequence_editor_adds_0')

    def test_ep3_sequence_editor_adds_reorders_edits_and_removes_steps(tmp_path) -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc = new_document()
            editor.doc["puzzle_devices"] = [
                _device("switch-a"), _device("switch-b", 240, 120),
                _device("switch-c", 360, 120),
            ]
            editor.doc["objective"] = {
                "type": "sequence_devices",
                "steps": [
                    {"id": "switch-a", "state": True},
                    {"id": "switch-b", "state": 2},
                ],
                "timeout_seconds": 12.0,
            }
    
            specs = {row[0]: row for row in editor._inspector_specs()}
            assert "objective.steps" not in specs
            assert "objective.steps.0.id" in specs
            assert specs["objective.steps.0.id"][3] == "enum"
            assert specs["objective.steps.0.id"][4] == ("switch-a", "switch-b", "switch-c")
            assert specs["objective.steps.0.state"][3] == "bool"
            assert specs["objective.steps.1.state"][3] == "number"
            assert specs["objective.steps.actions.0"][3] == "sequence_actions"
            assert specs["objective.steps.add"][3] == "sequence_add"
    
            editor._apply_inspector_value("objective.steps.add", "switch-c")
            assert editor.doc["objective"]["steps"][-1] == {"id": "switch-c", "state": True}
            editor._apply_inspector_value("objective.steps.0.id", "switch-b")
            editor._apply_inspector_value("objective.steps.0.state", False)
            assert editor.doc["objective"]["steps"][0] == {"id": "switch-b", "state": False}
            editor._apply_inspector_value("objective.steps.0.id", "missing-device")
            assert editor.doc["objective"]["steps"][0]["id"] == "switch-b"
    
            editor.screen = pygame.Surface((1280, 720), pygame.SRCALPHA)
>           editor._draw_inspector()
E           TypeError: EditorInspectorMixin._draw_inspector() missing 2 required positional arguments: 'sw' and 'sh'

tests/test_editor_native_profile_authoring.py:423: TypeError
```

## Slowest tests

- 4.04s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.17s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.59s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.49s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.65s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

