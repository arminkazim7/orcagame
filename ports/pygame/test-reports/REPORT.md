# Orca Adventure Pygame port test report

- Generated: 2026-12-19T17:56:28+00:00
- Commit: `37a19b003a1ee05ed595a80cfad72f31bec33d24` (`main`)
- Commit subject: test23
- Total: 1705  ·  passed 1683  ·  failed 14  ·  errors 0  ·  skipped 8
- Result: **FAIL**

## Failures (14)

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[16]

- Where: `tests.test_campaign_current_echo_parity`
- Message: orca_game.custom_level.LevelFileError: pressure_profile.domes must contain 1 to 12 entries

```
level_number = 16

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
        custom = Game(
>           custom_level=to_campaign_level(restored),
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
            custom_objective=restored["objective"],
        )

tests\test_campaign_current_echo_parity.py:102: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Hadal Depths — Dive 1', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: pressure_profile.domes must contain 1 to 12 entries

orca_game\custom_level.py:4460: LevelFileError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[16]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: pressure_profile.domes must contain 1 to 12 entries

```
number = 16

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
>       imported = to_campaign_level(document)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:202: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Hadal Depths — Dive 1', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: pressure_profile.domes must contain 1 to 12 entries

orca_game\custom_level.py:4460: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[16]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='pressure_profile.domes must contain 1 to 12 entries', object_id='pressure_profile')]

```
number = 16

    @pytest.mark.parametrize("number", [13, 16, 18])
    def test_campaign_import_extracts_breath_and_pressure_profiles(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        if number == 13:
            profile = document["breath_profile"]
            assert profile["zone"] == [0.0, 0.0, 4800.0, 540.0]
            assert len(profile["pockets"]) == 5
            assert profile["pockets"][0] == {
                "id": "ice-air-pocket-1", "x": 385.0, "y": 70.0, "w": 190.0, "h": 180.0,
            }
            assert profile["max_air"] == 100.0
            assert "pressure_profile" not in document
        elif number == 16:
            profile = document["pressure_profile"]
            assert "zone" not in profile
            assert profile["fields"] == [{
                "id": "sponge-gallery-pressure", "x": 1900.0, "y": 280.0,
                "w": 820.0, "h": 180.0, "vx": 92.0, "vy": -12.0,
                "strength": 1.0, "device_id": "hidden-sponge-receiver",
                "device_value": True,
            }]
            assert "breath_profile" not in document
        else:
            profile = document["pressure_profile"]
            assert profile["zone"] == [0.0, 70.0, 4800.0, 410.0]
            assert [dome["id"] for dome in profile["domes"]] == [
                "hadal-18-entry-dome", "hadal-18-intake-dome",
                "hadal-18-coil-dome", "hadal-18-engine-dome",
            ]
            assert [field["id"] for field in profile["fields"]] == [
                "engine-lift-pressure", "engine-crossflow-pressure",
            ]
            assert profile["emitters"][0]["id"] == "engine-pressure-coil"
            assert profile["emitters"][0]["device_id"] == "pressure-coil"
            assert profile["relays"][0]["id"] == "engine-crossflow-relay"
            assert profile["relays"][0]["emitter_id"] == "engine-pressure-coil"
>       assert not [issue for issue in validate_level(document) if issue.severity == "error"]
E       AssertionError: assert not [ValidationIssue(severity='error', message='pressure_profile.domes must contain 1 to 12 entries', object_id='pressure_profile')]

tests\test_custom_level.py:275: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_pressure_profile_executes_gated_fields_and_emitter_relay

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: pressure_profile.domes must contain 1 to 12 entries

```
def test_custom_pressure_profile_executes_gated_fields_and_emitter_relay() -> None:
        document = sample_level()
        document["puzzle_devices"] = [{
            "id": "pressure-coil", "label": "Pressure coil", "x": 240, "y": 200,
            "initial_state": True,
        }]
        document["pressure_profile"] = {
            "emitters": [{
                "id": "test-emitter", "device_id": "pressure-coil", "x": 80.0, "y": 200.0,
                "direction": [1.0, 0.0], "range": 500.0, "half_angle": 1.0,
                "strength": 100.0, "cooldown": 1.0,
            }],
            "relays": [{
                "id": "test-relay", "emitter_id": "test-emitter", "x": 200.0, "y": 200.0,
                "direction": [0.0, 1.0], "range": 300.0, "half_angle": 1.0,
                "strength_multiplier": 0.5,
            }],
            "fields": [{
                "id": "test-field", "x": 60.0, "y": 180.0, "w": 300.0, "h": 100.0,
                "vx": 50.0, "vy": 0.0, "device_id": "pressure-coil", "device_value": True,
            }],
        }
>       game = Game(custom_level=to_campaign_level(document))
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:334: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Test Reef', 'realm': 'coral-coast', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: pressure_profile.domes must contain 1 to 12 entries

orca_game\custom_level.py:4460: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[16]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='pressure_profile.domes must contain 1 to 12 entries', object_id='pressure_profile')]

```
number = 16

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_extracts_authored_puzzle_inventory(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
        inventory = document["authored_puzzle"]
    
        assert inventory["campaign_level"] == number
        assert inventory["schema_version"] == 1
        assert inventory["editable"] is False
        assert inventory["source_kind"] == "instantiated-authored-puzzle-inventory"
        assert inventory["puzzle_class"].endswith("Puzzle")
        assert inventory["devices"]
        assert inventory["module_constants"]
        assert isinstance(inventory["settings"], dict)
        assert len({device["id"] for device in inventory["devices"]}) == len(inventory["devices"])
        assert all(
            {"id", "label", "x", "y", "initial_state", "hidden", "shootable", "requires"} <= device.keys()
            for device in inventory["devices"]
        )
        restored = loads_level(dumps_level(document))
        assert restored["authored_puzzle"] == inventory
>       assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='pressure_profile.domes must contain 1 to 12 entries', object_id='pressure_profile')]

tests\test_custom_level.py:1552: AssertionError
```

### FAILED: tests.test_editor_accessibility :: test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics

- Where: `tests.test_editor_accessibility`
- Message: ValueError: Breath system requires between 1 and 32 pockets

```
make_editor = <function make_editor.<locals>.factory at 0x0000026C20F93BA0>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-24/test_keyboard_only_walkthrough0')

    def test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics(make_editor, tmp_path) -> None:
        editor = make_editor()
        try:
            editor.doc = new_document()
            _key(editor, pygame.K_8)
            _choose_tool_by_keyboard(editor, "movable object")
            _key(editor, pygame.K_RETURN)
            assert len(editor.doc["movable_objects"]) == 1
    
            _choose_tool_by_keyboard(editor, "movable stop")
            for key in (pygame.K_l, pygame.K_l, pygame.K_i):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
            for key in (pygame.K_l, pygame.K_l, pygame.K_k):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
            assert len(editor.doc["movable_objects"][0]["stops"]) == 2
    
            _choose_tool_by_keyboard(editor, "magnetic field")
            _key(editor, pygame.K_RETURN)
            _choose_tool_by_keyboard(editor, "current zone")
            for key in (pygame.K_l, pygame.K_l, pygame.K_l):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
            _choose_tool_by_keyboard(editor, "surface profile")
            for key in (pygame.K_i, pygame.K_i):
                _key(editor, key)
            _key(editor, pygame.K_RETURN)
    
            errors = [issue.message for issue in validate_level(editor.doc) if issue.severity == "error"]
            assert not errors, errors
            path = tmp_path / "keyboard-only.orcalevel.json"
            editor.path = path
            _key(editor, pygame.K_s, pygame.KMOD_CTRL)
            restored = load_level(str(path))
            assert restored == editor.doc
>           game = Game(custom_level=to_campaign_level(restored), custom_objective=restored["objective"])
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_editor_accessibility.py:171: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:290: in __init__
    BreathSystem(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: AssertionError: ['pressure_profile.domes must contain 1 to 12 entries']

```
make_editor = <function make_editor.<locals>.factory at 0x0000026C20FDCE00>, source_kind = 'campaign'

    @pytest.mark.parametrize("source_kind", ["examples", "campaign"])
    def test_real_editor_and_custom_runtime_smoke(make_editor, source_kind: str) -> None:
        """Exercise the real window/draw path and custom runtime without a physical display."""
        from orca_game.custom_level import load_level
    
        root = Path(__file__).resolve().parents[1]
        if source_kind == "examples":
            documents = [
                load_level(str(path))
                for path in sorted((root / "examples").glob("*.orcalevel.json"))
            ]
        else:
            documents = [
                from_campaign_level(create_campaign_level(number))
                for number in range(1, 22)
            ]
    
        assert documents, f"no {source_kind} fixtures found"
        editor = make_editor()
        try:
            for document in documents:
                editor.doc = document
                editor.draw()
                editor.draw()
                for position in ((0, 0), (80, 432), (480, 480), (2400, 420), (4700, 480)):
                    editor.hit_test(position)
    
                errors = [
                    issue for issue in validate_level(document)
                    if issue.severity == "error"
                ]
>               assert not errors, [issue.message for issue in errors]
E               AssertionError: ['pressure_profile.domes must contain 1 to 12 entries']
E               assert not [ValidationIssue(severity='error', message='pressure_profile.domes must contain 1 to 12 entries', object_id='pressure_profile')]

tests\test_editor_smoke.py:49: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_mechanics_authoring_tools_from_empty_document

- Where: `tests.test_editor_smoke`
- Message: ValueError: Invalid breathing-pocket definition

```
make_editor = <function make_editor.<locals>.factory at 0x0000026C20FDF6A0>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-24/test_mechanics_authoring_tools0')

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
    
            # Magnetic fields require an existing puzzle-device controller
            # as well as a movable object; author the controller from the palette.
            editor.tool = "puzzle_device"
            editor.place((460, 350))
    
            editor.tool = "magnetic_field"
            editor.place((480, 350))
            assert editor.doc["movable_fields"][0]["object_ids"] == [movable["id"]]
            assert editor.doc["movable_fields"][0]["controller_id"] == editor.doc["puzzle_devices"][0]["id"]
    
            editor.tool = "current_zone"
            editor.place((700, 360))
            zone = editor.doc["current_zones"][0]
            assert zone["w"] > 0 and zone["h"] > 0
            assert "flow_x" in zone and "flow_y" in zone
    
            editor.tool = "ecosystem_field"
            editor.place((900, 350))
            field = editor.doc["ecosystem_fields"][0]
            assert field["center"] == [900, 350]
            assert field["targets"] == ["attractible"]
    
            editor.tool = "surface_profile"
            editor.place((0, 280))
            editor.tool = "surface_opening"
            editor.place((1100, 280))
            assert editor.doc["surface_profile"]["waterline_y"] == 280
            assert len(editor.doc["surface_profile"]["holes"]) 
```

### FAILED: tests.test_environment :: test_breath_system_applies_grace_then_damage_and_resets_outside_zone

- Where: `tests.test_environment`
- Message: assert False is True

```
def test_breath_system_applies_grace_then_damage_and_resets_outside_zone():
        system = BreathSystem(
            zone=(0, 0, 500, 500),
            pockets=(BreathPocket("safe", 400, 400, 20, 20),),
            max_air=4,
            drain_per_second=4,
            warning_at=3,
            grace_seconds=1.0,
            damage_interval_seconds=1.0,
        )
        diver = Player(x=30, y=100)
    
        result = system.update(diver, 1.0)
        assert result["air"] == 0
        assert result["warning_started"] is True
        assert result["damage"] is False
        assert system.update(diver, 0.1)["damage"] is False
>       assert system.update(diver, 0.1)["damage"] is True
E       assert False is True

tests\test_environment.py:63: AssertionError
```

### FAILED: tests.test_environment :: test_pressure_system_uses_authored_safe_dome_and_recovers_exposure

- Where: `tests.test_environment`
- Message: assert 16.0 == 8

```
def test_pressure_system_uses_authored_safe_dome_and_recovers_exposure():
        system = PressureDepthSystem(
            (0, 0, 1000, 500),
            (PressureDome("entry", 20, 20, 180, 160),
             PressureDome("powered", 420, 20, 180, 160, "valve", True)),
        )
        diver = Player(x=250, y=200)
    
        exposed = system.update(diver, 3.0, {})
        assert exposed["exposure"] == 48
        assert exposed["protected"] is False
    
        diver.x = 440
        diver.y = 80
        protected = system.update(diver, 1.0, {"valve": True})
        assert protected["protected"] is True
        assert protected["dome_id"] == "powered"
>       assert protected["exposure"] == 8
E       assert 16.0 == 8

tests\test_environment.py:88: AssertionError
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[16]

- Where: `tests.test_import_all_levels_playable`
- Message: AssertionError: (16, ['pressure_profile.domes must contain 1 to 12 entries'])

```
number = 16

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
>       assert not errors, (number, errors)
E       AssertionError: (16, ['pressure_profile.domes must contain 1 to 12 entries'])
E       assert not ['pressure_profile.domes must contain 1 to 12 entries']

tests\test_import_all_levels_playable.py:15: AssertionError
```

### FAILED: tests.test_presentation_parity :: test_journal_discovery_count_and_realm_progress_stay_consistent

- Where: `tests.test_presentation_parity`
- Message: AssertionError: assert '22 of 22 discoveries' in 'Expedition Journal. Coral Coast. 5 of 5 discoveries. Reward Coral Bloom: unlocked. Orcalord access locked; clear all ...ource: pubmed.ncbi.nlm.nih.gov. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

```
def test_journal_discovery_count_and_realm_progress_stay_consistent():
        from orca_game.journal import SPECIES_CATALOG
    
        ui, surface = _draw("journal", (960, 540))
>       assert f"{len(SPECIES_CATALOG)} of {len(SPECIES_CATALOG)} discoveries" in ui.narration_text()
E       AssertionError: assert '22 of 22 discoveries' in 'Expedition Journal. Coral Coast. 5 of 5 discoveries. Reward Coral Bloom: unlocked. Orcalord access locked; clear all ...ource: pubmed.ncbi.nlm.nih.gov. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'
E        +  where 'Expedition Journal. Coral Coast. 5 of 5 discoveries. Reward Coral Bloom: unlocked. Orcalord access locked; clear all ...ource: pubmed.ncbi.nlm.nih.gov. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.' = narration_text()
E        +    where narration_text = <orca_game.presentation.Presentation object at 0x0000026C06F33CD0>.narration_text

tests\test_presentation_parity.py:40: AssertionError
```

### FAILED: tests.test_rendering_parity :: test_world_tint_boundaries_and_hard_filter_match_three_level_world_bands

- Where: `tests.test_rendering_parity`
- Message: assert (-35.0, 0.9, 1.0) == (-35.0, 1.0, 1.0)

```
def test_world_tint_boundaries_and_hard_filter_match_three_level_world_bands():
        expected_hues = (0.0, 45.0, 165.0, -35.0, 205.0, 95.0, -65.0)
        for world, hue in enumerate(expected_hues):
            first_level = world * 3 + 1
>           assert enemy_filter_parameters(first_level, "easy") == (hue, 1.0, 1.0)
E           assert (-35.0, 0.9, 1.0) == (-35.0, 1.0, 1.0)
E             
E             At index 1 diff: #x1B[0m#x1B[94m0.9#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m1.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_rendering_parity.py:62: AssertionError
```

### FAILED: tests.test_save_data :: test_javascript_best_time_import_uses_fastest_finite_mode_time

- Where: `tests.test_save_data`
- Message: assert None == 90.0

```
def test_javascript_best_time_import_uses_fastest_finite_mode_time():
        source = javascript_save()
        source["progression"]["records"]["hard"]["1"]["bestTime"] = 68.5
        source["progression"]["records"]["easy"]["3"]["bestTime"] = None
    
        migrated = migrate_save(source)
    
        assert migrated["records"]["1"]["best_time"] == 68.5
>       assert migrated["records"]["3"]["best_time"] == 90.0
E       assert None == 90.0

tests\test_save_data.py:606: AssertionError
```

## Slowest tests

- 4.14s  tests.test_editor_accessibility :: test_keyboard_cursor_and_space_pan_paths_are_available
- 4.06s  tests.test_custom_level :: test_editor_sprite_previews_fall_back_without_svg_assets
- 2.63s  tests.test_custom_level :: test_editor_recovery_prompt_selects_between_multiple_documents
- 1.98s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.60s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

## Skipped (8)

- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

