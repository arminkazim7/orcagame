# Orca Adventure Pygame port test report

- Generated: 2026-12-13T19:21:54+00:00
- Commit: `d26f2570a089a117fcc571a5a64c585787cbe009` (`main`)
- Commit subject: Merge pull request #349 from arminkazim7/codex/custom-coop-companion-runtime
- Total: 1124  ·  passed 1103  ·  failed 21  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (21)

### FAILED: tests.test_campaign :: test_coral_coast_level_two_static_layout_matches_source_catalogue

- Where: `tests.test_campaign`
- Message: AssertionError: assert 'reef-crown' == 'sandy-ledge'

```
def test_coral_coast_level_two_static_layout_matches_source_catalogue():
        level = create_campaign_level(2)
    
        assert level.id == "level-02"
        assert level.name == "Coral Coast — Dive 2"
        assert level.width == 4_800
        # Includes the authored solid baffle that shields the flee-light source.
        assert len(level.platforms) == 14
        assert len(level.hazards) == 3
        assert len(level.decorations) == 9
        assert len(level.enemy_spawn_points) == 4
        assert level.platforms[0].id == "lagoon-start"
>       assert level.platforms[8].id == "sandy-ledge"
E       AssertionError: assert 'reef-crown' == 'sandy-ledge'
E         
E         #x1B[0m#x1B[91m- sandy-ledge#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ reef-crown#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_campaign.py:87: AssertionError
```

### FAILED: tests.test_custom_environment :: test_editor_inspector_authors_custom_breath_and_pressure_profiles

- Where: `tests.test_custom_environment`
- Message: AttributeError: 'Editor' object has no attribute 'model'

```
def test_editor_inspector_authors_custom_breath_and_pressure_profiles() -> None:
        editor = Editor.__new__(Editor)
>       editor.doc = environment_level()
        ^^^^^^^^^^

tests\test_custom_environment.py:129: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x0000023E92710290>
value = {'format': 'orca-level', 'version': 1, 'name': 'Environment test', 'realm': 'custom', ...}

    @doc.setter
    def doc(self, value: dict) -> None:
>       self.model.document = value
        ^^^^^^^^^^
E       AttributeError: 'Editor' object has no attribute 'model'

orca_game\editor\app.py:192: AttributeError
```

### FAILED: tests.test_custom_level :: test_editor_right_click_context_menu_can_delete_selection

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 2 == 1

```
def test_editor_right_click_context_menu_can_delete_selection() -> None:
        pygame = pytest.importorskip("pygame")
        from orca_game.editor.app import Editor
    
        pygame.init()
        editor = Editor()
        editor.doc = sample_level()
        editor.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, {
            "button": 3, "pos": (290, 542),
        }))
        assert editor.context_open is True
        editor.handle(pygame.event.Event(pygame.KEYDOWN, {
            "key": pygame.K_DOWN, "mod": 0, "unicode": "",
        }))
        editor.handle(pygame.event.Event(pygame.KEYDOWN, {
            "key": pygame.K_RETURN, "mod": 0, "unicode": "",
        }))
        assert editor.context_open is False
>       assert len(editor.doc["platforms"]) == 1
E       AssertionError: assert 2 == 1
E        +  where 2 = len([{'id': 'start-floor', 'x': 0, 'y': 480, 'w': 760, ...}, {'id': 'exit-floor', 'x': 4500, 'y': 480, 'w': 300, ...}])

tests\test_custom_level.py:530: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_recovery_copy_restores_its_source_document

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'format': 'o...l-coast', ...} == {'format': 'o...l-coast', ...}

```
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-15/test_editor_recovery_copy_rest0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x0000023E94474990>

    def test_editor_recovery_copy_restores_its_source_document(tmp_path, monkeypatch) -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        source = tmp_path / "reef.orcalevel.json"
        source.write_text(json.dumps(sample_level()), encoding="utf-8")
        editor.path = source
        editor.recovery_session_id = "session-a"
        editor.dirty = True
        editor.message = ""
        monkeypatch.setattr(Editor, "_recovery_directory", lambda self: tmp_path)
        editor.recovery_path = editor._recovery_path_for(source)
        editor._write_recovery_copy()
    
        editor.recovery_candidates = editor._find_recovery_files()
        editor.recovery_index = 0
        editor.path = None
        editor.dirty = False
        assert editor.recover_selected() is True
        assert editor.path == source
>       assert editor.doc == sample_level()
E       AssertionError: assert {'format': 'o...l-coast', ...} == {'format': 'o...l-coast', ...}
E         
E         Omitting 17 identical items, use -vv to show
E         Left contains 6 more items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mcurrent_zones#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [],#x1B[90m#x1B[39;49;00m
E          #x1B[33m'#x1B[39;49;00m#x1B[33mecho_surfaces#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [],#x1B[90m#x1B[39;49;00m
E          #x1B[33m'#x1B[39;49;00m#x1B[33mecosystem_fields#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [],#x1B[90m#x1B[39;49;00m
E          #x1B[33m'#x1B[39;49;00m#x1B[33mmovable_fields#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [],#x1B[90m#x1B[39;49;00m...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:653: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_selects_and_edits_imported_authored_puzzle_devices

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'Reef switch' == 'Hidden tide relay'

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
        assert specs["requires"] == "[]"
    
        editor._apply_inspector_value("label", "Hidden tide relay")
        editor._apply_inspector_value("hidden", True)
        editor._apply_inspector_value("requires", '[{"id":"reef-gate","state":true}]')
        device = editor.doc["authored_puzzle"]["devices"][0]
>       assert device["label"] == "Hidden tide relay"
E       AssertionError: assert 'Reef switch' == 'Hidden tide relay'
E         
E         #x1B[0m#x1B[91m- Hidden tide relay#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ Reef switch#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_custom_level.py:1116: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_radial_magnetic_fields_and_targets

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'court-mirro...t-prism', ...} == {'forecourt-magnet'}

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
>       assert {device["id"] for device in forecourt["puzzle_devices"]} == {"forecourt-magnet"}
E       AssertionError: assert {'court-mirro...t-prism', ...} == {'forecourt-magnet'}
E         
E         Extra items in the left set:
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mgallery-mirror#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mcourt-mirror#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mforecourt-mirror#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mforecourt-prism#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33msentinel-deflector#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:1336: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_requires_controller_and_object_before_field_placement

- Where: `tests.test_custom_level`
- Message: AssertionError: assert [{'id': 'fiel...y': 120, ...}] == []

```
def test_editor_requires_controller_and_object_before_field_placement() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["puzzle_devices"] = []
        editor.doc["movable_objects"] = []
        editor.doc["movable_fields"] = []
        editor.tool = "magnetic_field"
        editor.message = ""
        editor.place((250, 120))
>       assert editor.doc["movable_fields"] == []
E       AssertionError: assert [{'id': 'fiel...y': 120, ...}] == []
E         
E         Left contains one more item: #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mfield-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mcontroller_id#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mdevice-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m250#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33my#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m120#x1B[39;49;00m, ...}#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:1438: AssertionError
```

### FAILED: tests.test_custom_level :: test_load_level_normalizes_optional_collections_and_preserves_extensions

- Where: `tests.test_custom_level`
- Message: AssertionError: assert [{'id': 'h1',...y': 458, ...}] == []

```
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-15/test_load_level_normalizes_opt0')

    def test_load_level_normalizes_optional_collections_and_preserves_extensions(tmp_path) -> None:
        document = sample_level()
        document["future_extension"] = {"enabled": True}
        source = tmp_path / "legacy.orcalevel.json"
        source.write_text(dumps_level(document), encoding="utf-8")
    
        loaded = load_level(source)
        for key in (
            "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
            "current_zones", "echo_surfaces", "hazards", "decorations", "enemies",
            "collectibles",
        ):
>           assert loaded[key] == []
E           AssertionError: assert [{'id': 'h1',...y': 458, ...}] == []
E             
E             Left contains one more item: #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mh1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mkind#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mspikes#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33mx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m600#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33my#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m458#x1B[39;49;00m, ...}#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_custom_level.py:1773: AssertionError
```

### FAILED: tests.test_custom_level :: test_boss_station_validation_and_editor_inspector_round_trip

- Where: `tests.test_custom_level`
- Message: AttributeError: 'Editor' object has no attribute 'model'

```
def test_boss_station_validation_and_editor_inspector_round_trip() -> None:
        data = sample_level()
        data["boss"] = {"id": "coral-warden"}
        data["objective"] = {"type": "defeat_boss", "boss_station": {
            "device_id": "station", "active_state": True,
            "window_seconds": 4.0, "cooldown_seconds": 5.0,
        }}
        data["puzzle_devices"] = [{
            "id": "station", "label": "Boss station", "x": 4200, "y": 350,
            "transitions": [{"from_state": True, "to_state": False, "after_seconds": 2.0}],
        }]
        assert not [issue for issue in validate_level(data) if issue.severity == "error"]
        data["objective"]["boss_station"]["device_id"] = "missing"
        assert any("boss station references missing puzzle device" in issue.message
                   for issue in validate_level(data))
    
        editor = Editor.__new__(Editor)
>       editor.doc = sample_level()
        ^^^^^^^^^^

tests\test_custom_level.py:2326: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x0000023E92B5C110>
value = {'format': 'orca-level', 'version': 1, 'name': 'Test Reef', 'realm': 'coral-coast', ...}

    @doc.setter
    def doc(self, value: dict) -> None:
>       self.model.document = value
        ^^^^^^^^^^
E       AttributeError: 'Editor' object has no attribute 'model'

orca_game\editor\app.py:192: AttributeError
```

### FAILED: tests.test_ecosystem_fields :: test_field_immunity_empty_targets_and_disabled_sources_are_inert

- Where: `tests.test_ecosystem_fields`
- Message: ValueError: field_immune cannot be combined with other response tags

```
def test_field_immunity_empty_targets_and_disabled_sources_are_inert():
        immune = target(tags=frozenset({"attractible", "field_immune"}))
>       assert evaluate_fields([field()], [immune])["fish"] == (0.0, 0.0)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_ecosystem_fields.py:65: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

fields = (FieldSpec(id='a', type='attract', center=(0.0, 0.0), radius=10, strength=100, falloff='linear', targets=frozenset({'attractible'}), source_id=None, source_value=True, when=None, enabled=True, max_acceleration=None, occlusion='none'),)
targets = (FieldTarget(id='fish', x=5.0, y=0.0, tags=frozenset({'attractible', 'field_immune'}), lure_active=False),)
source_states = {}, occluders = (), max_total_acceleration = 900.0

    def evaluate_fields(fields: Iterable[FieldSpec], targets: Iterable[FieldTarget], *,
                        source_states: Mapping[str, bool | int | float] | None = None,
                        occluders: Iterable[tuple[float, float, float, float]] = (),
                        max_total_acceleration: float = 900.0) -> dict[str, tuple[float, float]]:
        """Return capped acceleration by target ID, independent of input order.
    
        Sources default inactive. Field vectors are accumulated in stable field-ID
        order, and the total vector is clamped once per target.
        """
        if type(max_total_acceleration) not in (int, float) or not math.isfinite(max_total_acceleration) or max_total_acceleration < 0:
            raise ValueError("max_total_acceleration must be finite and non-negative")
        if source_states is None:
            source_states = {}
        if not isinstance(source_states, Mapping) or any(
            not isinstance(key, str) or not key.strip() or (not isinstance(value, bool) and (type(value) not in (int, float) or not math.isfinite(value)))
            for key, value in source_states.items()
        ):
            raise ValueError("source states must map non-empty IDs to booleans or finite numbers")
        fields = tuple(fields)
        targets = tuple(targets)
        if any(not isinstance(field, FieldSpec) for field in fields):
            raise ValueError("fields must contain validated FieldSpec records")
        if len({f.id for f in fields}) != len(fields):
      
```

### FAILED: tests.test_ecosystem_fields :: test_multiple_fields_sum_deterministically_and_clamp_total

- Where: `tests.test_ecosystem_fields`
- Message: assert 0.0 == 30 ± 3.0e-05

```
def test_multiple_fields_sum_deterministically_and_clamp_total():
        left = field("a", strength=100)
        right = field("b", center=[10, 0], strength=100)
        a = evaluate_fields([left, right], [target()], max_total_acceleration=30)
        b = evaluate_fields([right, left], [target()], max_total_acceleration=30)
        assert a == b
>       assert math.hypot(*a["fish"]) == pytest.approx(30)
E       assert 0.0 == 30 ± 3.0e-05
E         
E         comparison failed
E         Obtained: 0.0
E         Expected: 30 ± 3.0e-05

tests\test_ecosystem_fields.py:77: AssertionError
```

### FAILED: tests.test_ecosystem_fields :: test_duplicate_ids_and_non_boolean_source_states_are_rejected

- Where: `tests.test_ecosystem_fields`
- Message: Failed: DID NOT RAISE ValueError

```
def test_duplicate_ids_and_non_boolean_source_states_are_rejected():
        spec = field()
        with pytest.raises(ValueError):
            evaluate_fields([spec, spec], [target()])
        light = field(type="flee_light", targets=["flee_light"], source_id="lamp")
>       with pytest.raises(ValueError):
E       Failed: DID NOT RAISE ValueError

tests\test_ecosystem_fields.py:100: Failed
```

### FAILED: tests.test_environment :: test_environment_transition_validates_all_geometry_before_mutating_any_system

- Where: `tests.test_environment`
- Message: AssertionError: Regex pattern did not match.

```
def test_environment_transition_validates_all_geometry_before_mutating_any_system():
        import pytest
    
        game = Game(level_number=13)
        original_waterline = game.surface_system.surface_y
        original_breath_zone = game.breath_system.zone
>       with pytest.raises(ValueError, match="Pressure zone"):
E       AssertionError: Regex pattern did not match.
E         Expected regex: 'Pressure zone'
E         Actual message: 'This level has no pressure-depth system'

tests\test_environment.py:213: AssertionError
```

### FAILED: tests.test_level_six :: test_magnetic_core_requires_coils_and_moves_continuously_between_cradles

- Where: `tests.test_level_six`
- Message: assert 1819.2758211359244 > 1822.001524130871

```
def test_magnetic_core_requires_coils_and_moves_continuously_between_cradles():
        puzzle = LevelSixPuzzle()
    
        _interact_at(puzzle, "colossus-magnetic-core")
        assert puzzle.states["colossus-magnetic-core"] == 0
        assert "western coil" in puzzle.last_hint
    
        _interact_at(puzzle, "colossus-attractor")
        start_x = puzzle.core_x
        puzzle.update(1 / 60)
        assert puzzle.core_x < start_x
        _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-west"])
        assert puzzle.states["colossus-magnetic-core"] == 1
    
        _interact_at(puzzle, "colossus-magnetic-core")
        assert "eastern coil" in puzzle.last_hint
        _interact_at(puzzle, "colossus-repeller")
        _interact_at(puzzle, "colossus-repeller")
        west_x = puzzle.core_x
        puzzle.update(1 / 60)
>       assert puzzle.core_x > west_x
E       assert 1819.2758211359244 > 1822.001524130871
E        +  where 1819.2758211359244 = <orca_game.level_six.LevelSixPuzzle object at 0x0000023E92B0C2D0>.core_x

tests\test_level_six.py:91: AssertionError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_update_runs_and_commits_an_authored_predator_prey_frame

- Where: `tests.test_level_two_gameplay`
- Message: assert True is False

```
def test_level_two_update_runs_and_commits_an_authored_predator_prey_frame():
        predator_prey = {
            "species": [
                {
                    "species_id": "reef-hunter", "ecosystem_role": "predator",
                    "behavior_tags": ("hunts",), "perception_radius": 100,
                    "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                    "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2,
                },
                {
                    "species_id": "silver-minnow", "ecosystem_role": "prey",
                    "behavior_tags": ("evades",), "perception_radius": 100,
                    "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                    "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0,
                },
            ],
            "relationships": [{
                "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
                "prey_species": "silver-minnow", "outcome": "consume",
                "prey_recovery": "remain_absent",
            }],
            "roster": [
                {"id": "hunter-1", "species_id": "reef-hunter", "x": 100, "y": 100, "active": True},
                {"id": "minnow-1", "species_id": "silver-minnow", "x": 110, "y": 100, "active": True},
            ],
            "bounds": (0, 0, 500, 300),
        }
        puzzle = LevelTwoPuzzle(predator_prey=predator_prey)
        for _ in range(8):
            puzzle.update(0.1)
        runtime = puzzle.predator_prey_runtime
        minnow = next(actor for actor in runtime["roster"] if actor["id"] == "minnow-1")
        hunter = next(actor for actor in runtime["roster"] if actor["id"] == "hunter-1")
>       assert minnow["active"] is False
E       assert True is False

tests\test_level_two_gameplay.py:107: AssertionError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_authored_school_attractor_is_optional_and_shell_plate_gated

- Where: `tests.test_level_two_gameplay`
- Message: AssertionError: assert 2 == 1

```
def test_level_two_authored_school_attractor_is_optional_and_shell_plate_gated():
        authored = LevelTwoPuzzle()
        baseline = LevelTwoPuzzle(ecosystem_fields=())
>       assert len(authored.ecosystem_fields) == 1
E       AssertionError: assert 2 == 1
E        +  where 2 = len((FieldSpec(id='garden-cache-school-attractor', type='attract', center=(3650.0, 420.0), radius=520, strength=24, fallof...ce_id='garden-flee-lamp', source_value=True, when=None, enabled=True, max_acceleration=52, occlusion='solid_geometry')))
E        +    where (FieldSpec(id='garden-cache-school-attractor', type='attract', center=(3650.0, 420.0), radius=520, strength=24, fallof...ce_id='garden-flee-lamp', source_value=True, when=None, enabled=True, max_acceleration=52, occlusion='solid_geometry')) = <orca_game.puzzle.LevelTwoPuzzle object at 0x0000023E92C66E90>.ecosystem_fields

tests\test_level_two_gameplay.py:335: AssertionError
```

### FAILED: tests.test_predator_prey :: test_school_scatter_holds_then_reforms_and_renews_scatter_on_threat

- Where: `tests.test_predator_prey`
- Message: ValueError: invalid school scatter/reform input

```
def test_school_scatter_holds_then_reforms_and_renews_scatter_on_threat():
        from orca_game.predator_prey import step_school_scatter_reform
    
        scattered = step_school_scatter_reform(dt=0.1, threat_present=True)
        assert scattered == {
            "state": "scattered", "scatter_remaining": 1.5, "reform_remaining": 0.0,
        }
>       held = step_school_scatter_reform(
            state="scattered", dt=0.5, threat_present=False, scatter_remaining=0.4,
        )

tests\test_predator_prey.py:432: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

state = 'scattered', dt = 0.5, threat_present = False, scatter_remaining = 0.4, reform_remaining = 0.0
scatter_seconds = 1.5, reform_seconds = 1.0

    def step_school_scatter_reform(
        *,
        state: str = "schooling",
        dt: float,
        threat_present: bool = False,
        scatter_remaining: float = 0.0,
        reform_remaining: float = 0.0,
        scatter_seconds: float = 1.5,
        reform_seconds: float = 1.0,
    ) -> dict:
        """Advance deterministic school scatter/reform intent timers, without moving actors."""
        states = {"schooling", "scattered", "reforming"}
        timers = (scatter_remaining, reform_remaining, scatter_seconds, reform_seconds)
        if (state not in states or type(dt) not in (int, float) or not math.isfinite(dt) or
                not 0 < dt <= 0.25 or type(threat_present) is not bool or
                any(type(value) not in (int, float) or not math.isfinite(value) or
                    not 0 <= value <= 10 for value in timers)):
>           raise ValueError("invalid school scatter/reform input")
E           ValueError: invalid school scatter/reform input

orca_game\predator_prey.py:919: ValueError
```

### FAILED: tests.test_predator_prey :: test_owned_hunt_tick_composes_visibility_intent_and_movement_without_mutation

- Where: `tests.test_predator_prey`
- Message: AssertionError: assert 'alert' == 'pursuit'

```
def test_owned_hunt_tick_composes_visibility_intent_and_movement_without_mutation():
        registry = species()
        relationship = relationships(registry)[0]
        predator = actor("hunter-1", "reef-hunter", 100, 100)
        prey = actor("minnow-1", "silver-minnow", 300, 100)
        ownership = {
            "predator_id": predator["id"], "relationship_id": relationship.id,
            "target_id": prey["id"],
        }
        first = step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship, ownership=ownership,
            species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
        )
        assert first["target_visible"] is True
        assert first["hunt"]["state"] == "alert"
        assert first["predator_movement"] is None
        # Feed the complete returned state into the next tick, as the runtime does.
        assert first["hunt"]["telegraph"] is True
        second = step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship, ownership=ownership,
            species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
            hunt=first["hunt"],
        )
>       assert second["hunt"]["state"] == "pursuit"
E       AssertionError: assert 'alert' == 'pursuit'
E         
E         #x1B[0m#x1B[91m- pursuit#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ alert#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_predator_prey.py:616: AssertionError
```

### FAILED: tests.test_predator_prey :: test_scattered_prey_and_cooling_predators_are_excluded_from_new_hunts

- Where: `tests.test_predator_prey`
- Message: assert [] == ()

```
def test_scattered_prey_and_cooling_predators_are_excluded_from_new_hunts():
        registry = species()
        relationship = relationships(registry)[0]
        predator = actor("hunter-1", "reef-hunter", 100, 100)
        scattered = actor("minnow-1", "silver-minnow", 120, 100, lifecycle_state="scattered")
        assert select_prey_target(predator, [scattered], registry, [relationship]) is None
    
        stale = step_predator_prey_frame(
            predators=[predator], creatures=[scattered], species_registry=registry,
            relationships=[relationship], bounds=(0, 0, 500, 300), dt=0.1,
            existing_assignments=({
                "predator_id": predator["id"], "relationship_id": relationship.id,
                "target_id": scattered["id"],
            },),
        )
>       assert stale["assignments"] == ()
E       assert [] == ()
E         
E         Use -v to get more diff

tests\test_predator_prey.py:766: AssertionError
```

### FAILED: tests.test_predator_prey :: test_predators_in_cooldown_release_retained_prey_assignments

- Where: `tests.test_predator_prey`
- Message: assert [] == ()

```
def test_predators_in_cooldown_release_retained_prey_assignments():
        registry = species()
        predator = actor("hunter-1", "reef-hunter", 100, 100)
        prey = actor("minnow-1", "silver-minnow", 120, 100)
        frame = step_predator_prey_frame(
            predators=(predator,), creatures=(prey,), species_registry=registry,
            relationships=relationships(registry), bounds=(0, 0, 500, 300), dt=0.1,
            existing_assignments=({
                "predator_id": "hunter-1", "relationship_id": "reef-hunter-minnow",
                "target_id": "minnow-1",
            },),
            hunt_states={"hunter-1": {"state": "cooldown", "cooldown_remaining": 1}},
        )
>       assert frame["assignments"] == ()
E       assert [] == ()
E         
E         Use -v to get more diff

tests\test_predator_prey.py:836: AssertionError
```

### FAILED: tests.test_predator_prey :: test_returned_prey_remains_unhuntable_for_bounded_recovery_grace

- Where: `tests.test_predator_prey`
- Message: ValueError: invalid prey recovery grace input

```
def test_returned_prey_remains_unhuntable_for_bounded_recovery_grace():
        returned = actor(
            "minnow-1", "silver-minnow", 100, 100,
            lifecycle_state="returned", huntable=False, recovery_grace_remaining=1.5,
        )
>       first = step_prey_recovery_grace(actor=returned, dt=0.5)
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_predator_prey.py:844: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

actor = {'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 100, 'y': 100, ...}, dt = 0.5, duration = 1.5

    def step_prey_recovery_grace(*, actor, dt, duration=1.5):
        """Advance the short hunt-immunity window after prey reaches its recovery target."""
        if (not isinstance(actor, Mapping) or type(dt) not in (int, float) or
                not math.isfinite(dt) or not 0 <= dt <= 0.25 or
                type(duration) not in (int, float) or not math.isfinite(duration) or
                not 0 < duration <= 5):
>           raise ValueError("invalid prey recovery grace input")
E           ValueError: invalid prey recovery grace input

orca_game\predator_prey.py:1037: ValueError
```

## Slowest tests

- 2.06s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.75s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.19s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 0.98s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 0.93s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit

