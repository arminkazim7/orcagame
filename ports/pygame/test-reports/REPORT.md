# Orca Adventure Pygame port test report

- Generated: 2026-12-16T14:41:17+00:00
- Commit: `ea292b1a1d66c3ea836b884cb9f5e7d26722a929` (`main`)
- Commit subject: Merge pull request #234 from testuserforme123777-byte/feature/pygame-editor-ep7-typed-collection-inspector
- Total: 1518  ·  passed 1485  ·  failed 33  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (33)

### FAILED: tests.test_custom_level :: test_editor_selects_and_edits_imported_authored_puzzle_devices

- Where: `tests.test_custom_level`
- Message: KeyError: 'requires'

```
def test_editor_selects_and_edits_imported_authored_puzzle_devices() -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["authored_puzzle"] = {
            "schema_version": 1,
            "campaign_level": 1,
            "puzzle_class": "LevelOnePuzzle",
            "devices": [{
                "id": "reef-switch", "label": "Reef switch", "x": 120.0, "y": 140.0,
                "initial_state": False, "hidden": False, "shootable": True,
                "external": False, "requires": [],
            }],
        }
        editor.selected = None
        editor.selected_items = set()
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
        editor.inspector_focus_index = None
        editor.inspector_scroll = 0
    
        assert editor.hit_test((120.0, 140.0)) == ("authored_puzzle_devices", 0)
        editor.selected = ("authored_puzzle_devices", 0)
        editor.selected_items = {editor.selected}
        specs = {field: value for field, _, value, _, _ in editor._inspector_specs()}
        assert specs["shootable"] is True
>       assert specs["requires"] == "[]"
E       KeyError: 'requires'

tests/test_custom_level.py:1457: KeyError
```

### FAILED: tests.test_custom_level :: test_editor_exposes_and_edits_imported_authored_mechanic_settings

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'readonly' == 'text'

```
def test_editor_exposes_and_edits_imported_authored_mechanic_settings() -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["authored_puzzle"] = {
            "settings": {
                "interaction_radius": 128.0,
                "phase_period_seconds": 4.2,
                "enabled": True,
                "water_volume": {"x": 20, "y": 30, "w": 400, "h": 120},
            },
            "module_constants": {"MAX_BOUNCES": 3},
        }
        editor.selected = None
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
    
        specs = {field: (value, kind) for field, _, value, kind, _ in editor._inspector_specs()}
        assert specs["authored_puzzle.settings.interaction_radius"] == (128.0, "number")
        assert specs["authored_puzzle.settings.enabled"] == (True, "bool")
>       assert specs["authored_puzzle.settings.water_volume"][1] == "text"
E       AssertionError: assert 'readonly' == 'text'
E         - text
E         + readonly

tests/test_custom_level.py:1491: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_places_selects_and_edits_magnetic_fields

- Where: `tests.test_custom_level`
- Message: KeyError: 'object_ids'

```
def test_editor_places_selects_and_edits_magnetic_fields() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["puzzle_devices"] = [{"id": "switch-a", "label": "Switch", "x": 100, "y": 100, "initial_state": 1}]
        editor.doc["movable_objects"] = [{"id": "core-a", "x": 200, "y": 100, "w": 30, "h": 30, "bounds": [100, 400, 50, 300]}]
        editor.doc["movable_fields"] = []
        editor.undo, editor.redo = [], []
        editor.dirty, editor.message = False, ""
        editor.selected = None
        editor.selected_items = set()
        editor.tool = "magnetic_field"
        editor.place((250, 120))
        assert editor.selected == ("movable_fields", 0)
        field = editor.doc["movable_fields"][0]
        assert field["controller_id"] == "switch-a"
        assert field["object_ids"] == ["core-a"]
        assert editor.hit_test((field["x"], field["y"])) == ("movable_fields", 0)
        assert editor.hit_test((200, 100)) == ("movable_objects", 0)
        specs = {spec[0]: spec for spec in editor._inspector_specs()}
        assert specs["controller_id"][3] == "enum"
        assert specs["controller_id"][4] == ("switch-a",)
>       assert specs["object_ids"][2] == '["core-a"]'
E       KeyError: 'object_ids'

tests/test_custom_level.py:1770: KeyError
```

### FAILED: tests.test_custom_level :: test_editor_exposes_light_network_controls_without_json_object_editing

- Where: `tests.test_custom_level`
- Message: KeyError: 'light_network.sources'

```
def test_editor_exposes_light_network_controls_without_json_object_editing() -> None:
        document = from_campaign_level(create_campaign_level(4))
        editor = Editor(create_window=False)
        editor.doc = document
        editor.selected = None
        specs = {item[0]: item for item in editor._inspector_specs()}
        assert specs["light_network.maxBounces"][3] == "number"
        assert specs["light_network.maxSegments"][3] == "number"
        for section in ("sources", "mirrors", "receivers", "obstacles"):
>           assert specs[f"light_network.{section}"][3] == "text"
E           KeyError: 'light_network.sources'

tests/test_custom_level.py:2233: KeyError
```

### FAILED: tests.test_custom_level :: test_editor_places_and_inspects_gravity_and_moving_platforms

- Where: `tests.test_custom_level`
- Message: KeyError: 'water'

```
def test_editor_places_and_inspects_gravity_and_moving_platforms() -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
    
        editor.tool = "gravity_field"
        editor.place((700.0, 250.0))
        assert editor.selected == ("gravity_fields", 0)
        gravity = editor.doc["gravity_fields"][0]
        editor._apply_inspector_value("radius", 240.0)
        assert gravity["radius"] == 240.0
        assert editor.object_bounds("gravity_fields", 0) is not None
    
        editor.tool = "moving_platform"
        editor.place((900.0, 300.0))
        assert editor.selected == ("moving_platforms", 0)
        moving = editor.doc["moving_platforms"][0]
        assert moving["mooring_device"] in {
            item["id"] for item in editor.doc["puzzle_devices"]
        }
        assert editor.object_bounds("moving_platforms", 0) is not None
        specs = {item[0]: item for item in editor._inspector_specs()}
>       assert specs["water"][2] == "null"
E       KeyError: 'water'

tests/test_custom_level.py:4227: KeyError
```

### FAILED: tests.test_custom_level :: test_editor_places_and_inspects_kelp_growth_and_gate_fields

- Where: `tests.test_custom_level`
- Message: KeyError: 'gate'

```
def test_editor_places_and_inspects_kelp_growth_and_gate_fields() -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
        editor.doc.setdefault("puzzle_devices", []).append({
            "id": "kelp-controller", "label": "Kelp controller", "x": 900.0, "y": 300.0,
            "initial_state": False,
        })
        editor.tool = "kelp_field"
        editor.place((900.0, 300.0))
        assert editor.selected == ("kelp_fields", 0)
        field = editor.doc["kelp_fields"][0]
        assert field["device_id"] in {
            item["id"] for item in editor.doc["puzzle_devices"]
        }
        specs = {item[0]: item for item in editor._inspector_specs()}
        assert specs["device_id"][3] == "enum"
>       assert specs["gate"][2] == "null"
E       KeyError: 'gate'

tests/test_custom_level.py:4330: KeyError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_native_profile_canvas_tools_create_select_and_move_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: assert [1.0, -1.0] == [0.0, -1.0]

```
def test_native_profile_canvas_tools_create_select_and_move_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["puzzle_devices"] = [
                _device("memory-reveal"), _device("shade-plate-switch", 260, 120),
            ]
            editor.doc["echo_surfaces"] = [
                {"id": "echo-a", "x": 180, "y": 260, "w": 120, "h": 18, "material": "stone"},
                {"id": "echo-b", "x": 420, "y": 260, "w": 120, "h": 18, "material": "crystal"},
            ]
    
            editor.tool = "acoustic_chamber"
            editor.place_rectangle((400, 100), (800, 420))
            memory = editor.doc["objective"]["acoustic_memory"]
            assert memory["bounds"] == {"x": 400, "y": 100, "w": 400, "h": 320}
            assert memory["required_surface_ids"] == ["echo-a", "echo-b"]
    
            editor.tool = "acoustic_console"
            editor.place((560, 250))
            assert memory["console"]["x"] == 560
            assert memory["console"]["y"] == 250
            assert hit_test(editor.doc, (560, 250)) == ("acoustic_console", 0)
    
            editor.tool = "shade_plate"
            editor.place_rectangle((900, 300), (1040, 360))
            plate = editor.doc["objective"]["shade"]["plates"][0]
            assert plate["device_id"] == "memory-reveal"
            editor._apply_inspector_value("device_id", "shade-plate-switch")
            assert plate["device_id"] == "shade-plate-switch"
    
            editor.tool = "companion_start"
            editor.place((1280, 220))
            companion = editor.doc["objective"]["companion"]
            assert companion["start"] == {"x": 1280.0, "y": 220.0}
    
            editor.tool = "companion_task"
            editor.place((1480, 250))
            assert companion["task"]["x"] == 1480.0
            assert companion["task"]["y"] == 250.0
            assert companion["task"]["device_id"] == "memory-reveal"
            assert hit_test(editor.doc, (1280, 220)) == ("companion_start", 0)
            assert hit_test(editor.doc, (1480, 250)) == ("companion_task", 0)
    
            editor._translate_profile_canvas_object("companion_start", 0, 16, -16)
            assert companion["start"] == {"x": 1296.0, "y": 204.0}
    
            editor.selected = ("companion_task", 0)
            task_fields = {row[0]: row for row in editor._inspector_specs
```

### FAILED: tests.test_editor_native_profile_authoring :: test_ep3_sequence_editor_adds_reorders_edits_and_removes_steps

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert None

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-10/test_ep3_sequence_editor_adds_0')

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
            editor._draw_inspector(1280, 720)
            action_row = next(
                row for row in editor.inspector_rows
                if row["field"] == "objective.steps.actions.0"
            )
            insert_button = action_row["actions"]["insert"]
            assert editor._handle_inspector_click(insert_button.center)
            assert editor.inspector_popup is not
```

### FAILED: tests.test_editor_references :: test_reference_inspector_fields_offer_valid_id_pickers

- Where: `tests.test_editor_references`
- Message: KeyError: 'object_ids'

```
make_editor = <function make_editor.<locals>.factory at 0x75ecad5cd9e0>

    def test_reference_inspector_fields_offer_valid_id_pickers(make_editor) -> None:
        editor = make_editor()
        try:
            editor.doc = new_document()
            editor.doc["puzzle_devices"] = [
                {"id": "relay-a", "label": "Relay A", "x": 200, "y": 300,
                 "initial_state": False, "required": True, "interaction_radius": 100,
                 "requires": []},
            ]
            editor.doc["movable_objects"] = [
                {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
                 "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
                 "field_response_tags": ["attractible"]},
            ]
            editor.doc["movable_fields"] = [
                {"id": "field-a", "controller_id": "relay-a", "x": 250, "y": 300,
                 "radius": 120, "strength": 80, "object_ids": [], "stop_radius": 18,
                 "requires": []},
            ]
            editor.selected = ("movable_fields", 0)
            specs = {field: (kind, options) for field, _, _, kind, options in editor._inspector_specs()}
    
>           assert specs["object_ids"] == ("refs", ("crate-a",))
E           KeyError: 'object_ids'

tests/test_editor_references.py:30: KeyError
```

### FAILED: tests.test_editor_references :: test_prerequisite_pickers_expose_only_valid_non_self_references

- Where: `tests.test_editor_references`
- Message: KeyError: 'requires'

```
make_editor = <function make_editor.<locals>.factory at 0x75ecad5ce2a0>

    def test_prerequisite_pickers_expose_only_valid_non_self_references(make_editor) -> None:
        editor = make_editor()
        try:
            editor.doc = new_document()
            editor.doc["puzzle_devices"] = [
                {"id": "relay-a", "label": "Relay A", "x": 200, "y": 300,
                 "initial_state": False, "required": True, "interaction_radius": 100,
                 "requires": []},
                {"id": "relay-b", "label": "Relay B", "x": 400, "y": 300,
                 "initial_state": False, "required": True, "interaction_radius": 100,
                 "requires": []},
            ]
            editor.doc["movable_objects"] = [
                {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
                 "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
                 "field_response_tags": ["attractible"]},
            ]
            editor.doc["current_zones"] = [
                {"id": "current-a", "x": 100, "y": 250, "w": 200, "h": 100,
                 "flow_x": 80, "flow_y": 0, "requires": []},
            ]
            editor.selected = ("current_zones", 0)
            current_specs = {field: (kind, options) for field, _, _, kind, options in editor._inspector_specs()}
>           assert current_specs["requires"] == ("refs", ("relay-a", "relay-b"))
E           KeyError: 'requires'

tests/test_editor_references.py:162: KeyError
```

### FAILED: tests.test_editor_typed_collection_inspector :: test_puzzle_device_transitions_and_light_network_nodes_use_typed_controls

- Where: `tests.test_editor_typed_collection_inspector`
- Message: KeyError: 'ep7:refs|selected|requires'

```
def test_puzzle_device_transitions_and_light_network_nodes_use_typed_controls():
        editor = _editor()
        try:
            editor.doc["movable_objects"] = [{
                "id": "shell", "x": 300.0, "y": 300.0, "w": 40.0, "h": 40.0,
                "bounds": [0.0, 900.0, 0.0, 700.0], "stops": [],
                "field_response_tags": ["attractible"],
            }]
            editor.doc["puzzle_devices"][0]["requires"] = [{"id": "gate-b", "state": True}]
            editor.doc["puzzle_devices"][0]["transitions"] = [
                {"from_state": False, "to_state": True, "after_seconds": 1.5},
            ]
            editor.selected = ("puzzle_devices", 0)
            rows = _rows(editor)
            assert rows["ep7:refs|selected|requires"][3] == "refs"
            assert rows["ep7:add|selected|transitions"][3] == "sequence_add"
            assert rows["ep7:value|selected|transitions.0.after_seconds"][3] == "number"
            editor._toggle_reference_option("ep7:refs|selected|requires", "gate-a")
            editor._apply_inspector_value("ep7:value|selected|transitions.0.after_seconds", "2.25")
            editor._apply_inspector_value("ep7:add|selected|transitions", None)
            device = editor.doc["puzzle_devices"][0]
            assert device["requires"][-1] == {"id": "gate-a", "state": True}
            assert device["transitions"][0]["after_seconds"] == 2.25
            assert len(device["transitions"]) == 2
    
            editor.doc["objective"]["authored_puzzle"] = {
                "schema_version": 1, "campaign_level": 1,
                "devices": [{
                    "id": "legacy-device", "label": "Legacy", "x": 250.0, "y": 240.0,
                    "requires": [], "transitions": [],
                }],
                "initial_states": {"legacy-device": False},
                "required_states": [], "settings": {}, "module_constants": {},
            }
            editor.selected = ("authored_puzzle_devices", 0)
            rows = _rows(editor)
>           assert rows["ep7:refs|selected|requires"][3] == "refs"
E           KeyError: 'ep7:refs|selected|requires'

tests/test_editor_typed_collection_inspector.py:223: KeyError
```

### FAILED: tests.test_editor_typed_collection_inspector :: test_imported_authored_devices_are_available_to_typed_prerequisite_pickers

- Where: `tests.test_editor_typed_collection_inspector`
- Message: KeyError: 'ep7:refs|selected|requires'

```
def test_imported_authored_devices_are_available_to_typed_prerequisite_pickers():
        editor = _editor()
        try:
            editor.doc["objective"]["authored_puzzle"] = {
                "schema_version": 1,
                "devices": [
                    {"id": "imported-switch", "label": "Imported switch",
                     "x": 240.0, "y": 220.0, "requires": [], "transitions": []},
                ],
                "initial_states": {"imported-switch": False},
                "required_states": [], "settings": {}, "module_constants": {},
            }
            editor.doc["puzzle_devices"][0]["requires"] = []
            editor.selected = ("puzzle_devices", 0)
            rows = _rows(editor)
            assert "imported-switch" in rows["ep7:refs|selected|requires"][4]
    
            editor.selected = ("authored_puzzle_devices", 0)
            rows = _rows(editor)
>           assert "gate-a" in rows["ep7:refs|selected|requires"][4]
E           KeyError: 'ep7:refs|selected|requires'

tests/test_editor_typed_collection_inspector.py:366: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_regular_enemy_entity_by_authored_type_and_state

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'validated encounter entities' in 'Solo stage 1 imported with all saved actor states, ID-mapped puzzle progress, validated enemy/guardian state, counter...nistic snapshot-derived seed rather than the original JavaScript RNG stream. Transient visual particles are discarded.'

```
def test_javascript_live_import_restores_regular_enemy_entity_by_authored_type_and_state():
        game = Game(level_number=1, difficulty="hard")
        assert game.walkers.enemies
        source = javascript_live_save()
        source["gameplayState"]["world"]["encounter"]["enemies"] = [
            _js_enemy(game.walkers.enemies[0])
        ]
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, "")
        saved = resume["encounters"]["walkers"]["enemies"]
        assert len(saved) == 1
        assert saved[0]["id"] == game.walkers.enemies[0].id
        assert saved[0]["type"] == game.walkers.enemies[0].type
        assert saved[0]["x"] == game.walkers.enemies[0].x
>       assert "validated encounter entities" in note
E       AssertionError: assert 'validated encounter entities' in 'Solo stage 1 imported with all saved actor states, ID-mapped puzzle progress, validated enemy/guardian state, counter...nistic snapshot-derived seed rather than the original JavaScript RNG stream. Transient visual particles are discarded.'

tests/test_javascript_live_import.py:265: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_regular_guardian_snapshot

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
def test_javascript_live_import_restores_regular_guardian_snapshot():
        game = Game(level_number=3, difficulty="easy")
        game.bosses.spawn(game.world.boss_id, game.difficulty, game.boss_arena)
        source = javascript_live_save()
        source["difficulty"] = "easy"
        source["progression"]["unlockedLevels"] = [3]
        source.pop("checkpoint", None)
        world = source["gameplayState"]["world"]
        world["level"] = 3
        _prime_puzzle_from_pygame(source, game)
        world["encounter"]["bosses"] = [_js_campaign_boss(game.bosses.boss)]
        world["encounter"]["activeBossId"] = game.bosses.boss.id
    
        resume, _ = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:307: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_normalizes_legacy_encounters_and_boss_ids[1-1]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
save_version = 1, encounter_version = 1

    @pytest.mark.parametrize(("save_version", "encounter_version"), [(1, 1), (2, 2)])
    def test_javascript_live_import_normalizes_legacy_encounters_and_boss_ids(save_version, encounter_version):
        game = Game(level_number=3, difficulty="easy")
        game.bosses.spawn(game.world.boss_id, game.difficulty, game.boss_arena)
        source = javascript_live_save()
        source["version"] = save_version
        source["difficulty"] = "easy"
        source["progression"]["unlockedLevels"] = [3]
        source.pop("checkpoint", None)
        world = source["gameplayState"]["world"]
        world["level"] = 3
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_campaign_boss(game.bosses.boss)
        boss_state["id"] = "boss-w1"
        boss_state.pop("bonus", None)
        encounter = world["encounter"]
        encounter["schemaVersion"] = encounter_version
        encounter["bosses"] = [boss_state]
        encounter.pop("activeBossId", None)
        encounter["activeBossWorld"] = 1
    
        resume, _ = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:335: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_normalizes_legacy_encounters_and_boss_ids[2-2]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
save_version = 2, encounter_version = 2

    @pytest.mark.parametrize(("save_version", "encounter_version"), [(1, 1), (2, 2)])
    def test_javascript_live_import_normalizes_legacy_encounters_and_boss_ids(save_version, encounter_version):
        game = Game(level_number=3, difficulty="easy")
        game.bosses.spawn(game.world.boss_id, game.difficulty, game.boss_arena)
        source = javascript_live_save()
        source["version"] = save_version
        source["difficulty"] = "easy"
        source["progression"]["unlockedLevels"] = [3]
        source.pop("checkpoint", None)
        world = source["gameplayState"]["world"]
        world["level"] = 3
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_campaign_boss(game.bosses.boss)
        boss_state["id"] = "boss-w1"
        boss_state.pop("bonus", None)
        encounter = world["encounter"]
        encounter["schemaVersion"] = encounter_version
        encounter["bosses"] = [boss_state]
        encounter.pop("activeBossId", None)
        encounter["activeBossWorld"] = 1
    
        resume, _ = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:335: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unmapped_dynamic_puzzle_objects

- Where: `tests.test_javascript_live_import`
- Message: assert 'objects' in "JavaScript movable object 'pearl-shell' does not resolve to exactly one Pygame object; profile/progression imported only."

```
def test_javascript_live_import_rejects_unmapped_dynamic_puzzle_objects():
        source = javascript_live_save()
        source["gameplayState"]["world"]["puzzle"]["objects"] = {"pearl-shell": {"x": 2, "y": 3}}
    
        resume, note = convert_javascript_live_save(source, default_save())
        assert resume is None
>       assert "objects" in note
E       assert 'objects' in "JavaScript movable object 'pearl-shell' does not resolve to exactly one Pygame object; profile/progression imported only."

tests/test_javascript_live_import.py:377: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[1]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
stage = 1

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
>       resume, note = convert_javascript_live_save(source, progress)

tests/test_javascript_live_import.py:483: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1080: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x75ecaffac710>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'echo-tidal-chorus', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
>           else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
            else CAMPAIGN_PUZZLE_IDS[game.world.number]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:202: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[2]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 2

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:485: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[3]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 3

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:485: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[4]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 4

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:485: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[5]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 5

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:485: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[6]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 6

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:485: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[7]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 7

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:485: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[1]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 1

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[2]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 2

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[3]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 3

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[4]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 4

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[5]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 5

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[6]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 6

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[7]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 7

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[8]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 8

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
            source["player"]["badges"] = list(range(1, 22))
        else:
            world.pop("finalStage", None)
            source["progression"]["bonusCampaignUnlocked"] = True
            source["player"]["badges"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:546: AssertionError
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'custom_leve...d.py': 1, ...} == {'custom_leve...d.py': 1, ...}

```
def test_game_level_number_branches_are_fully_audited() -> None:
        """Pin the complete set of number comparisons; a new branch requires an explicit audit."""
        game_source = (Path(__file__).resolve().parents[1] / "orca_game" / "game.py").read_text()
        actual = {}
        for owner, number in re.findall(
            r"\b(level_number|self\.world\.number)\s*==\s*(\d+)", game_source
        ):
            key = f"{owner}=={number}"
            actual[key] = actual.get(key, 0) + 1
        expected = {
            "level_number==1": 2, "level_number==2": 2, "level_number==3": 2,
            "level_number==4": 2, "level_number==5": 2, "level_number==6": 2,
            "level_number==7": 1, "level_number==8": 2, "level_number==9": 2,
            "level_number==10": 2, "level_number==11": 2, "level_number==12": 2,
            "level_number==13": 2, "level_number==14": 2, "level_number==15": 2,
            "level_number==16": 2, "level_number==17": 2, "level_number==18": 4,
            "level_number==19": 4, "level_number==20": 2, "level_number==21": 2,
            "self.world.number==1": 1, "self.world.number==2": 2,
            "self.world.number==3": 1, "self.world.number==4": 2,
            "self.world.number==5": 2, "self.world.number==6": 2,
            "self.world.number==8": 1, "self.world.number==9": 2,
            "self.world.number==10": 3, "self.world.number==11": 3,
            "self.world.number==12": 2, "self.world.number==13": 1,
            "self.world.number==14": 3, "self.world.number==15": 1,
            "self.world.number==16": 2, "self.world.number==17": 3,
            "self.world.number==18": 3, "self.world.number==19": 2,
            "self.world.number==20": 1, "self.world.number==21": 1,
        }
        assert actual == expected
    
        package_root = Path(__file__).resolve().parents[1] / "orca_game"
        audited_sites = {}
        for path in package_root.rglob("*.py"):
            source = path.read_text(encoding="utf-8")
            matches = re.findall(
                r"\b(?:level_number|(?:self\.)?world\.number|(?:self\.)?level\.number)\s*==\s*\d+",
                source,
            )
            if matches:
                audited_sites[path.relative_to(package_root).as_posix()] = len(matches)
        # Reviewed 2026-12-15. Custom levels use number 0, so every `== N` below is False for them.
        #   ga
```

## Slowest tests

- 4.24s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.13s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.57s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.44s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.75s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

