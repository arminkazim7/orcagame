# Orca Adventure Pygame port test report

- Generated: 2026-12-14T20:35:50+00:00
- Commit: `f51c95787226eaeb9f1d8a80b12e775ec27f2e55` (`main`)
- Commit subject: Merge pull request #393 from arminkazim7/fix/editor-predator-prey-refuge-tool
- Total: 1339  ·  passed 1314  ·  failed 25  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (25)

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[13]

- Where: `tests.test_custom_level`
- Message: assert [0.0, 70.0, 4800.0, 770.0] == [0.0, 0.0, 4800.0, 540.0]

```
number = 13

    @pytest.mark.parametrize("number", [13, 16, 18])
    def test_campaign_import_extracts_breath_and_pressure_profiles(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        if number == 13:
            profile = document["breath_profile"]
>           assert profile["zone"] == [0.0, 0.0, 4800.0, 540.0]
E           assert [0.0, 70.0, 4800.0, 770.0] == [0.0, 0.0, 4800.0, 540.0]
E             
E             At index 1 diff: #x1B[0m#x1B[94m70.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m0.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_custom_level.py:235: AssertionError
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

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[13]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert [('ice-air-po...190.0, 180.0)] == [('arctic-sur...190.0, 180.0)]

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
            assert custom_system.zone == campaign_system.zone
>           assert [
                (item.id, item.x, item.y, item.width, item.height)
                for item in custom_system.pockets
            ] == [
                (item.id, item.x, item.y, item.width, item.height)
                for item in campaign_system.pockets
            ]
E           AssertionError: assert [('ice-air-po...190.0, 180.0)] == [('arctic-sur...190.0, 180.0)]
E             
E             At index 0 diff: #x1B[0m(#x1B[33m'#x1B[39;49;00m#x1B[33mice-air-pocket-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[94m385.0#x1B[39;49;00m, #x1B[94m70.0#x1B[39;49;00m, #x1B[94m190.0#x1B[39;49;00m, #x1B[94m180.0#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m != #x1B[0m(#x1B[33m'#x1B[39;49;00m#x1B[33marctic-surface-hole-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[94m385.0#x1B[39;49;00m, #x1B[94m70.0#x1B[39;49;00m, #x1B[94m190.0#x1B[39;49;00m, #x1B[94m180.0#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_custom_level.py:3362: AssertionError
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

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[3]

- Where: `tests.test_custom_level`
- Message: KeyError: 'boss_station'

```
number = 3

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
>       station = document["objective"]["boss_station"]
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'boss_station'

tests\test_custom_level.py:3738: KeyError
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
E        +  where 240.0 = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001630E309F90>.school_x

tests\test_custom_level.py:3927: AssertionError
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
E        +  where [] = <orca_game.editor.app.Editor object at 0x00000163732167D0>.undo

tests\test_custom_level.py:4393: AssertionError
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
E            +  where 'companion: complete the assigned task.' = <built-in method lower of str object at 0x00000163736039F0>()
E            +    where <built-in method lower of str object at 0x00000163736039F0> = 'Companion: complete the assigned task.'.lower
E            +      where 'Companion: complete the assigned task.' = interact(Player(x=307.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where interact = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001630E31C910>.interact
E            +          where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001630E31C910> = <orca_ga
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
E            +  where 'kelp sprite: open the seed-stone current.' = <built-in method lower of str object at 0x00000163735BE5B0>()
E            +    where <built-in method lower of str object at 0x00000163735BE5B0> = 'Kelp sprite: open the seed-stone current.'.lower
E            +      where 'Kelp sprite: open the seed-stone current.' = interact(Player(x=287.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where interact = <orca_game.level_twelve.LevelTwelvePuzzle object at 0x0000016376D59310>.interact
E            +          where <orca_game.level_twelve.LevelTwelvePuzzle object at 0x0000016376D59310> 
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

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[3-coral-warden]

- Where: `tests.test_custom_level`
- Message: KeyError: 'boss_station'

```
level_number = 3, guardian_id = 'coral-warden'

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
>       station = restored["objective"]["boss_station"]
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'boss_station'

tests\test_custom_level.py:5354: KeyError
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
- Message: AssertionError: assert 'Diver Plates... a JSON array' == 'Diver plates... a JSON array'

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
E           AssertionError: assert 'Diver Plates... a JSON array' == 'Diver plates... a JSON array'
E             
E             #x1B[0m#x1B[91m- Diver plates must be a JSON array#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             ?       ^#x1B[90m#x1B[39;49;00m
E             #x1B[92m+ Diver Plates must be a JSON array#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             ?       ^#x1B[90m#x1B[39;49;00m

tests\test_editor_school_companion_inspector.py:53: AssertionError
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'custom_leve...d.py': 1, ...} == {'game.py': 8...r.py': 2, ...}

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
        # Reviewed 2026-12-13. Custom levels use number 0, so every `== N` below is False for them.
        #   ga
```

## Slowest tests

- 2.12s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.60s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.12s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.07s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.07s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

