# Orca Adventure Pygame port test report

- Generated: 2026-12-14T20:25:34+00:00
- Commit: `da0f4610f6dfd1c414430d61536fb2ead4ab3ca8` (`main`)
- Commit subject: Merge pull request #386 from arminkazim7/fix/predator-prey-lifecycle-state
- Total: 1339  ·  passed 1312  ·  failed 27  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (27)

### FAILED: tests.test_custom_level :: test_level_three_campaign_import_requires_all_four_hearts

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'type': 'com...econds': 0.0}} == {'type': 'com...tate': True}]}

```
def test_level_three_campaign_import_requires_all_four_hearts() -> None:
        document = from_campaign_level(create_campaign_level(3))
        expected = [
            {"id": "tide-heart", "state": True},
            {"id": "glow-heart", "state": True},
            {"id": "deep-echo-shell", "state": True},
            {"id": "root-heart", "state": True},
        ]
    
>       assert document["objective"] == {
            "type": "complete_devices",
            "required_states": expected,
        }
E       AssertionError: assert {'type': 'com...econds': 0.0}} == {'type': 'com...tate': True}]}
E         
E         Omitting 2 identical items, use -vv to show
E         Left contains 1 more item:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mboss_station#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: {#x1B[33m'#x1B[39;49;00m#x1B[33mcooldown_seconds#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m0.0#x1B[39;49;00m,#x1B[90m#x1B[39;49;00m
E                           #x1B[33m'#x1B[39;49;00m#x1B[33mrequires_complete#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94mTrue#x1B[39;49;00m,#x1B[90m#x1B[39;49;00m
E                           #x1B[33m'#x1B[39;49;00m#x1B[33mtrigger#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33msonar#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m,#x1B[90m#x1B[39;49;00m
E                           #x1B[33m'#x1B[39;49;00m#x1B[33mwindow_seconds#x1B[39;4...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_custom_level.py:342: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_recovery_copy_restores_its_source_document

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'format': 'o...l-coast', ...} == {'format': 'o...l-coast', ...}

```
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-19/test_editor_recovery_copy_rest0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x000002C86D19D410>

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
E         Left contains 3 more items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mgravity_fields#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [], #x1B[33m'#x1B[39;49;00m#x1B[33mkelp_fields#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [], #x1B[33m'#x1B[39;49;00m#x1B[33mmoving_platforms#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: []}#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:859: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_inspector_numeric_scrub_and_keyboard_enum_popup

- Where: `tests.test_custom_level`
- Message: StopIteration

```
def test_editor_inspector_numeric_scrub_and_keyboard_enum_popup() -> None:
        pygame = pytest.importorskip("pygame")
        from orca_game.editor.app import Editor
    
        pygame.init()
        editor = Editor()
        editor.doc = sample_level()
        editor.draw()
        width_row = next(row for row in editor.inspector_rows if row["field"] == "width")
        old_width = editor.doc["width"]
        editor._handle_inspector_click(width_row["control"].center)
        editor.handle(pygame.event.Event(pygame.MOUSEMOTION, {
            "pos": (width_row["control"].centerx+10, width_row["control"].centery),
            "rel": (10, 0), "buttons": (1, 0, 0),
        }))
        editor.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, {"button": 1, "pos": width_row["control"].center}))
        assert editor.doc["width"] == old_width + 20
    
        editor.draw()
>       objective_row = next(row for row in editor.inspector_rows if row["field"] == "objective")
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       StopIteration

tests\test_custom_level.py:941: StopIteration
```

### FAILED: tests.test_custom_level :: test_boss_station_validation_and_editor_inspector_round_trip

- Where: `tests.test_custom_level`
- Message: assert False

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
        editor.doc = sample_level()
        editor.doc["objective"] = {"type": "defeat_boss"}
        editor.selected = None
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
>       assert any(row[0] == "objective.boss_station" for row in editor._inspector_specs())
E       assert False
E        +  where False = any(<generator object test_boss_station_validation_and_editor_inspector_round_trip.<locals>.<genexpr> at 0x000002C86C583100>)

tests\test_custom_level.py:2677: AssertionError
```

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[13]

- Where: `tests.test_custom_level`
- Message: assert (0.0, 0.0, 4800.0, 540.0) == (0.0, 70.0, 4800.0, 770.0)

```
number = 13

    @pytest.mark.parametrize("number", [13, 18])
    def test_rw4_imported_environment_profiles_match_campaign_system(number: int) -> None:
        """Imported breath/pressure profiles preserve campaign geometry and responses."""
        authored = Game(level_number=number)
        document = from_campaign_level(create_campaign_level(number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
            custom_puzzle_devices=tuple(restored["puzzle_devices"]),
        )
    
        if number == 13:
            campaign_system = authored.breath_system
            custom_system = custom.breath_system
            assert campaign_system is not None and custom_system is not None
>           assert custom_system.zone == campaign_system.zone
E           assert (0.0, 0.0, 4800.0, 540.0) == (0.0, 70.0, 4800.0, 770.0)
E             
E             At index 1 diff: #x1B[0m#x1B[94m0.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m70.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_custom_level.py:3361: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_current_zones_support_campaign_overlap_exclusions_and_gates

- Where: `tests.test_custom_level`
- Message: assert 0.0 == 125.0 ± 1.3e-04

```
def test_custom_current_zones_support_campaign_overlap_exclusions_and_gates() -> None:
        document = sample_level()
        document["puzzle_devices"] = [
            {"id": "current-switch", "label": "Current switch", "x": 400, "y": 250,
             "initial_state": True},
        ]
        document["current_zones"] = [
            {
                "id": "overlap-current", "x": 200, "y": 180, "w": 180, "h": 120,
                "flow_x": 125.0, "flow_y": -8.0, "mode": "overlap",
                "surf_multiplier": 1.3, "requires": [{"id": "current-switch", "state": True}],
                "exclusions": [[260, 210, 45, 50]],
            },
        ]
        game = Game(custom_level=to_campaign_level(document))
        game.player.x, game.player.y = 220.0, 205.0
        game._update_custom_currents(game.player)
>       assert game.player.current_flow_x == pytest.approx(125.0)
E       assert 0.0 == 125.0 ± 1.3e-04
E         
E         comparison failed
E         Obtained: 0.0
E         Expected: 125.0 ± 1.3e-04

tests\test_custom_level.py:3666: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[1]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'LevelOnePuzzle' object has no attribute 'sonar'

```
number = 1

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        station = document["objective"]["boss_station"]
        assert station["trigger"] == "sonar"
        campaign = Game(level_number=number)
        custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )
        if station.get("requires_complete"):
            for requirement in document["objective"].get("required_states", []):
                campaign.puzzle.states[requirement["id"]] = requirement["state"]
                custom.puzzle.states[requirement["id"]] = requirement["state"]
            if hasattr(custom.puzzle, "_refresh_completion"):
                custom.puzzle._refresh_completion()
            assert campaign.puzzle.completed is True
            assert custom.puzzle.completed is True
        if "x" in station:
            for game in (campaign, custom):
                game.player.x = float(station["x"]) - game.player.width / 2
                game.player.y = float(station["y"]) - game.player.height / 2
>       campaign.puzzle.sonar(campaign.player)
        ^^^^^^^^^^^^^^^^^^^^^
E       AttributeError: 'LevelOnePuzzle' object has no attribute 'sonar'

tests\test_custom_level.py:3757: AttributeError
```

### FAILED: tests.test_custom_level :: test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import

- Where: `tests.test_custom_level`
- Message: AssertionError: assert set() == {'garden-cach...e-lamp-field'}

```
def test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import() -> None:
        document = from_campaign_level(create_campaign_level(2))
>       assert {field["id"] for field in document["ecosystem_fields"]} == {
            "garden-cache-school-attractor", "garden-flee-lamp-field",
        }
E       AssertionError: assert set() == {'garden-cach...e-lamp-field'}
E         
E         Extra items in the right set:
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mgarden-flee-lamp-field#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mgarden-cache-school-attractor#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:3869: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_eleven_school_and_companion_share_gated_obstacle_aware_current

- Where: `tests.test_custom_level`
- Message: assert 240.0 > 2000.0

```
def test_level_eleven_school_and_companion_share_gated_obstacle_aware_current() -> None:
        document = from_campaign_level(create_campaign_level(11))
        school = document["objective"]["school"]
        assert school["entity_current"]["device_id"] == "crosswind-fan"
        assert len(school["entity_current"]["members"]) == 2
        assert document["objective"]["companion"]["task"]["prerequisites"]
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
        game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )
        puzzle = game.puzzle
        puzzle.school_config["route"] = []
        puzzle.school_config["lure"] = None
        puzzle.school_x, puzzle.school_y = 2000.0, 350.0
        puzzle.companion_x, puzzle.companion_y = 2000.0, 350.0
        puzzle.states["crosswind-fan"] = 1
        school_before = puzzle.school_x
        companion_before = puzzle.companion_x
        puzzle.update_entities_current(0.05, (game.player,))
>       assert puzzle.school_x > school_before
E       assert 240.0 > 2000.0
E        +  where 240.0 = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000002C86CD637D0>.school_x

tests\test_custom_level.py:3927: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_places_and_inspects_gravity_and_moving_platforms

- Where: `tests.test_custom_level`
- Message: assert '"null"' == 'null'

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
E       assert '"null"' == 'null'
E         
E         #x1B[0m#x1B[91m- null#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ "null"#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         ? +    +#x1B[90m#x1B[39;49;00m

tests\test_custom_level.py:3986: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_waits_for_authored_root_sequence

- Where: `tests.test_custom_level`
- Message: KeyError: 'companion'

```
def test_level_ten_companion_import_waits_for_authored_root_sequence() -> None:
        document = from_campaign_level(create_campaign_level(10))
>       companion = document["objective"]["companion"]
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'companion'

tests\test_custom_level.py:4041: KeyError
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
               ^^^^^^^^^^^^^
E       KeyError: 'gate'

tests\test_custom_level.py:4087: KeyError
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_is_live_and_completes_its_authored_task

- Where: `tests.test_custom_level`
- Message: KeyError: 'companion'

```
def test_level_ten_companion_import_is_live_and_completes_its_authored_task() -> None:
        document = from_campaign_level(create_campaign_level(10))
>       companion = document["objective"]["companion"]
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'companion'

tests\test_custom_level.py:4239: KeyError
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: assert True == False

```
def test_level_twenty_one_duet_roles_and_solo_release_match_campaign() -> None:
        document = from_campaign_level(create_campaign_level(21))
        assert len(document["objective"]["diver_plates"]) == 2
        assert document["objective"]["duet"]["min_players"] == 2
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        campaign = Game(level_number=21, coop=True)
        custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
            coop=True,
        )
        assert campaign.partner is not None and custom.partner is not None
        for game in (campaign, custom):
            game.player.x = 3750.0 - game.player.width / 2
            game.player.y = 330.0 - game.player.height / 2
            game.partner.x = 4000.0 - game.partner.width / 2
            game.partner.y = 330.0 - game.partner.height / 2
    
        campaign.puzzle.update(0.0, campaign.player, campaign.partner)
        custom.puzzle.update_diver_occupancy((custom.player, custom.partner))
        for device_id in ("sanctum-dawn-role", "sanctum-dusk-role"):
            assert custom.puzzle.states[device_id] == campaign.puzzle.states[device_id]
        assert custom.puzzle.duet_ready is True
        assert custom.puzzle.duet_ready == campaign.puzzle.duet_ready
>       assert custom.puzzle.states["sanctum-duet-cache"] == (
            campaign.puzzle.states["sanctum-duet-cache"]
        )
E       assert True == False

tests\test_custom_level.py:4287: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_exposes_and_undoes_acoustic_memory_and_boss_station_settings

- Where: `tests.test_custom_level`
- Message: assert []

```
def test_editor_exposes_and_undoes_acoustic_memory_and_boss_station_settings() -> None:
        acoustic_document = from_campaign_level(create_campaign_level(7))
        editor = Editor(create_window=False)
        editor.doc = acoustic_document
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
    
        specs = {item[0]: item for item in editor._inspector_specs()}
        for field in (
            "objective.acoustic_memory.bounds.x",
            "objective.acoustic_memory.console.radius",
            "objective.acoustic_memory.max_pulses",
            "objective.acoustic_memory.max_echoes_per_pulse",
            "objective.acoustic_memory.required_surface_ids",
        ):
            assert field in specs
    
        original_x = acoustic_document["objective"]["acoustic_memory"]["bounds"]["x"]
        editor._apply_inspector_value("objective.acoustic_memory.bounds.x", original_x + 10.0)
        assert acoustic_document["objective"]["acoustic_memory"]["bounds"]["x"] == original_x + 10.0
>       assert editor.undo
E       assert []
E        +  where [] = <orca_game.editor.app.Editor object at 0x000002C86C807050>.undo

tests\test_custom_level.py:4393: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_predator_prey_runtime_advances_from_the_main_game_step

- Where: `tests.test_custom_level`
- Message: assert 2 == 1

```
def test_custom_predator_prey_runtime_advances_from_the_main_game_step() -> None:
        document = sample_level()
        document["predator_prey"] = _custom_predator_prey_profile()
        level = to_campaign_level(loads_level(dumps_level(document)))
        game = Game(custom_level=level, custom_objective=document["objective"])
        runtime = game.puzzle.predator_prey_runtime
        assert runtime is not None
        assert runtime.tick_id == 0
    
        game._step(1.0 / 60.0)
    
>       assert runtime.tick_id == 1
E       assert 2 == 1
E        +  where 2 = <orca_game.predator_prey_runtime.PredatorPreyRuntime object at 0x000002C86ADD1ED0>.tick_id

tests\test_custom_level.py:4602: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_two_glowfish_school_plate_and_cache_match_campaign_custom_import

- Where: `tests.test_custom_level`
- Message: AssertionError: assert True is False

```
def test_level_two_glowfish_school_plate_and_cache_match_campaign_custom_import() -> None:
        document = from_campaign_level(create_campaign_level(2))
        school = document["objective"]["school"]
        assert school["plate"] == {
            "device_id": "garden-ecosystem-plate",
            "cache_device_id": "garden-ecosystem-cache",
            "x": 3650.0, "y": 420.0, "radius": 58.0,
            "hold_seconds": 0.5,
        }
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = Game(level_number=2)
    
        custom_devices = {item.id: item for item in custom.puzzle.devices}
>       assert custom_devices["garden-ecosystem-plate"].interaction_enabled is False
E       AssertionError: assert True is False
E        +  where True = CustomPuzzleDevice(id='garden-ecosystem-plate', label='Glowfish garden plate', x=3650.0, y=420.0, initial_state=False,...radius=112.0, requires=(), hidden=False, shootable=False, transitions=(), interaction_enabled=True, reveal_requires=()).interaction_enabled

tests\test_custom_level.py:4810: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[10]

- Where: `tests.test_custom_level`
- Message: KeyError: 'companion'

```
level_number = 10

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = Game(level_number=level_number)
>       imported = restored["objective"]["companion"]
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'companion'

tests\test_custom_level.py:4866: KeyError
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[11]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'assist' in 'companion: complete the assigned task.'

```
level_number = 11

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = Game(level_number=level_number)
        imported = restored["objective"]["companion"]
        campaign_puzzle, custom_puzzle = campaign.puzzle, custom.puzzle
    
        # The imported companion starts at the same authored recovery point.
        start = imported["start"]
        assert (custom_puzzle.companion_x, custom_puzzle.companion_y) == pytest.approx(
            (start["x"], start["y"])
        )
        assert campaign_puzzle.companion_position == pytest.approx(
            (start["x"], start["y"])
        )
    
        # Exercise the actual follow -> wait -> assist command cycle for both games.
        for game in (campaign, custom):
            game.player.x = start["x"] - game.player.width / 2
            game.player.y = start["y"] - game.player.height / 2
            assert "hold position" in game.puzzle.interact(game.player).lower()
>           assert "assist" in game.puzzle.interact(game.player).lower()
E           AssertionError: assert 'assist' in 'companion: complete the assigned task.'
E            +  where 'companion: complete the assigned task.' = <built-in method lower of str object at 0x000002C867D1D650>()
E            +    where <built-in method lower of str object at 0x000002C867D1D650> = 'Companion: complete the assigned task.'.lower
E            +      where 'Companion: complete the assigned task.' = interact(Player(x=307.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where interact = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000002C86A4E5B10>.interact
E            +          where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000002C86A4E5B10> = <orca_ga
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[12]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'assist' in 'kelp sprite: open the seed-stone current.'

```
level_number = 12

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = Game(level_number=level_number)
        imported = restored["objective"]["companion"]
        campaign_puzzle, custom_puzzle = campaign.puzzle, custom.puzzle
    
        # The imported companion starts at the same authored recovery point.
        start = imported["start"]
        assert (custom_puzzle.companion_x, custom_puzzle.companion_y) == pytest.approx(
            (start["x"], start["y"])
        )
        assert campaign_puzzle.companion_position == pytest.approx(
            (start["x"], start["y"])
        )
    
        # Exercise the actual follow -> wait -> assist command cycle for both games.
        for game in (campaign, custom):
            game.player.x = start["x"] - game.player.width / 2
            game.player.y = start["y"] - game.player.height / 2
            assert "hold position" in game.puzzle.interact(game.player).lower()
>           assert "assist" in game.puzzle.interact(game.player).lower()
E           AssertionError: assert 'assist' in 'kelp sprite: open the seed-stone current.'
E            +  where 'kelp sprite: open the seed-stone current.' = <built-in method lower of str object at 0x000002C867C55E30>()
E            +    where <built-in method lower of str object at 0x000002C867C55E30> = 'Kelp sprite: open the seed-stone current.'.lower
E            +      where 'Kelp sprite: open the seed-stone current.' = interact(Player(x=287.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where interact = <orca_game.level_twelve.LevelTwelvePuzzle object at 0x000002C86A462F50>.interact
E            +          where <orca_game.level_twelve.LevelTwelvePuzzle object at 0x000002C86A462F50> 
```

### FAILED: tests.test_custom_level :: test_campaign_companion_recovery_policy_is_preserved_in_custom_imports

- Where: `tests.test_custom_level`
- Message: KeyError: 'companion'

```
def test_campaign_companion_recovery_policy_is_preserved_in_custom_imports() -> None:
        expected = {
            10: (True, True),
            11: (True, True),
            12: (True, False),
        }
        for level_number, policy in expected.items():
            document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
>           companion = document["objective"]["companion"]
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E           KeyError: 'companion'

tests\test_custom_level.py:4977: KeyError
```

### FAILED: tests.test_custom_level :: test_level_eleven_living_school_campaign_custom_route_and_device_parity

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'school_position'

```
def test_level_eleven_living_school_campaign_custom_route_and_device_parity() -> None:
        from orca_game.level_eleven import LevelElevenPuzzle
    
        document = from_campaign_level(create_campaign_level(11))
        restored = loads_level(dumps_level(document))
        custom_game = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = LevelElevenPuzzle()
        custom = custom_game.puzzle
    
        def interact_both(device_id: str, x: float, y: float) -> None:
            actor_campaign = Player(x=x - 33.0, y=y - 21.5)
            actor_custom = Player(x=x - 33.0, y=y - 21.5)
            campaign.interact(actor_campaign)
            custom.nearest(actor_custom)
            custom.interact(actor_custom)
            assert custom.states[device_id] == campaign.states[device_id]
    
        def advance(steps: int = 1) -> None:
            for _ in range(steps):
                campaign.update(0.05)
                campaign.update_entities_current(0.05)
                custom.update_entities_current(0.05, (custom_game.player,))
                assert custom.school_position == pytest.approx(campaign.school_position)
    
>       advance(30)

tests\test_custom_level.py:5015: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

steps = 30

    def advance(steps: int = 1) -> None:
        for _ in range(steps):
            campaign.update(0.05)
            campaign.update_entities_current(0.05)
            custom.update_entities_current(0.05, (custom_game.player,))
>           assert custom.school_position == pytest.approx(campaign.school_position)
                   ^^^^^^^^^^^^^^^^^^^^^^
E           AttributeError: 'CustomLevelPuzzle' object has no attribute 'school_position'

tests\test_custom_level.py:5013: AttributeError
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[18-hadal-sovereign]

- Where: `tests.test_custom_level`
- Message: assert True is False

```
level_number = 18, guardian_id = 'hadal-sovereign'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    
        campaign = Game(level_number=level_number)
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        try:
            # Seed the same authored completion state in both runtimes before
            # comparing the guardian's station activation.
            for requirement in restored["objective"].get("required_states", ()):
                device_id, expected = requirement["id"], requirement["state"]
                campaign.puzzle.states[device_id] = expected
                custom.puzzle.states[device_id] = expected
            if hasattr(custom.puzzle, "_refresh_completion"):
                custom.puzzle._refresh_completion()
    
            sx = float(station.get("x", 4480.0))
            sy = float(station.get("y", 335.0))
            actor = Player(x=sx - 33.0, y=sy - 21.5)
    
            if station["trigger"] == "sonar":
                if level_number == 15:
                    safe_seconds = float(station["min_safe_seconds"])
                    campaign.puzzle.boss_station_safe_seconds_by_player[0] = safe_seconds
                    for _ in range(round(safe_seconds / 0.1)):
                        custom.puzzle.update_environment((actor,), 0.1)
                campaign.puzzle.sonar(actor)
  
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[21-frost-jotunn]

- Where: `tests.test_custom_level`
- Message: assert True is False

```
level_number = 21, guardian_id = 'frost-jotunn'

    @pytest.mark.parametrize(
        ("level_number", "guardian_id"),
        [
            (3, "coral-warden"),
            (6, "ruin-colossus"),
            (9, "abyss-emperor"),
            (12, "kelp-guardian"),
            (15, "ice-leviathan"),
            (18, "hadal-sovereign"),
            (21, "frost-jotunn"),
        ],
    )
    def test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability(
        level_number: int, guardian_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    
        campaign = Game(level_number=level_number)
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        try:
            # Seed the same authored completion state in both runtimes before
            # comparing the guardian's station activation.
            for requirement in restored["objective"].get("required_states", ()):
                device_id, expected = requirement["id"], requirement["state"]
                campaign.puzzle.states[device_id] = expected
                custom.puzzle.states[device_id] = expected
            if hasattr(custom.puzzle, "_refresh_completion"):
                custom.puzzle._refresh_completion()
    
            sx = float(station.get("x", 4480.0))
            sy = float(station.get("y", 335.0))
            actor = Player(x=sx - 33.0, y=sy - 21.5)
    
            if station["trigger"] == "sonar":
                if level_number == 15:
                    safe_seconds = float(station["min_safe_seconds"])
                    campaign.puzzle.boss_station_safe_seconds_by_player[0] = safe_seconds
                    for _ in range(round(safe_seconds / 0.1)):
                        custom.puzzle.update_environment((actor,), 0.1)
                campaign.puzzle.sonar(actor)
     
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[11]

- Where: `tests.test_custom_level`
- Message: AssertionError: (11, 'mooncap-crosswind-current')

```
number = 11

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert document["current_zones"], number
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=number)
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
    
        for zone in restored["current_zones"]:
            requirements = zone.get("requires", ())
            for game in (campaign, custom):
                for requirement in requirements:
                    game.puzzle.states[requirement["id"]] = requirement.get("state", True)
                game.player.x = (
                    float(zone["x"]) + float(zone["w"]) / 2 - game.player.width / 2
                )
                game.player.y = (
                    float(zone["y"]) + float(zone["h"]) / 2 - game.player.height / 2
                )
    
            campaign.puzzle.update_currents(campaign.player)
            custom._update_custom_currents(custom.player)
>           assert custom.player.current_flow_x == pytest.approx(
                campaign.player.current_flow_x
            ), (number, zone["id"])
E           AssertionError: (11, 'mooncap-crosswind-current')
E           assert 0.0 == 125 ± 1.3e-04
E             
E             comparison failed
E             Obtained: 0.0
E             Expected: 125 ± 1.3e-04

tests\test_custom_level.py:5499: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_editor_rejects_malformed_school_companion_and_duet_profiles[objective.diver_plates-{}-Diver plates must be a JSON array]

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert 'Diver Plates...ay of objects' == 'Diver plates... a JSON array'

```
field = 'objective.diver_plates', value = '{}', message = 'Diver plates must be a JSON array'

    @pytest.mark.parametrize(
        ("field", "value", "message"),
        [
            ("objective.school", "[]", "School must be a JSON object"),
            ("objective.companion", "null", "Companion must be a JSON object"),
            ("objective.duet", "[]", "Duet must be a JSON object"),
            ("objective.diver_plates", "{}", "Diver plates must be a JSON array"),
            ("objective.diver_plates", '[1, "dusk"]', "Diver plates must be a JSON array of objects"),
        ],
    )
    def test_editor_rejects_malformed_school_companion_and_duet_profiles(field, value, message):
        from orca_game.editor import Editor
    
        editor = Editor(create_window=False)
        try:
            editor._apply_inspector_value(field, value)
>           assert editor.message == message
E           AssertionError: assert 'Diver Plates...ay of objects' == 'Diver plates... a JSON array'
E             
E             #x1B[0m#x1B[91m- Diver plates must be a JSON array#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             ?       ^#x1B[90m#x1B[39;49;00m
E             #x1B[92m+ Diver Plates must be a JSON array of objects#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             ?       ^                          +++++++++++#x1B[90m#x1B[39;49;00m

tests\test_editor_school_companion_inspector.py:53: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: predator_prey_refuge did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x000002C86A4AC860>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-19/test_every_palette_tool_can_be0')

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
            if tool in no_op_tools:
                assert after == before, f"{tool} unexpectedly changed the document"
            else:
>               assert after != before, f"{tool} did not add or update an authored item"
E               AssertionError: predator_prey_refuge did not add or update an authored item
E               assert '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...: [],\n    "occluders": [],\n    "puzzle_tags": [],\n    "recovery_targets": {},\n    "recovery_speed": 90.0\n  }\n}\n' != '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...: [],\n    "occluders": [],\n    "puzzle_tags": [],\n    "recovery_targets": {},\n    "recovery_speed": 90.0\n  }\n}\n'

tests\test_editor_smoke.py:91: AssertionError
```

## Slowest tests

- 3.02s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.15s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 2.04s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.60s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.55s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

