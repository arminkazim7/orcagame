# Orca Adventure Pygame port test report

- Generated: 2026-12-14T20:52:23+00:00
- Commit: `cccb75f5d7d9ea84138d1b826aad89b02e85ee77` (`main`)
- Commit subject: Merge pull request #394 from arminkazim7/fix/latest-pygame-report-regressions
- Total: 1339  ·  passed 1312  ·  failed 27  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (27)

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[2]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: garden-cache-school-attractor has no movable object with compatible response tags; garden-flee-lamp-field has no movable object with compatible response tags

```
number = 2

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
>       imported = to_campaign_level(document)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:199: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Coral Coast — Dive 2', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: garden-cache-school-attractor has no movable object with compatible response tags; garden-flee-lamp-field has no movable object with compatible response tags

orca_game\custom_level.py:3199: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[13]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'id': 'arcti...': 190.0, ...} == {'id': 'ice-a...': 190.0, ...}

```
number = 13

    @pytest.mark.parametrize("number", [13, 16, 18])
    def test_campaign_import_extracts_breath_and_pressure_profiles(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        if number == 13:
            profile = document["breath_profile"]
            assert profile["zone"] == [0.0, 0.0, 4800.0, 540.0]
            assert len(profile["pockets"]) == 5
>           assert profile["pockets"][0] == {
                "id": "ice-air-pocket-1", "x": 385.0, "y": 70.0, "w": 190.0, "h": 180.0,
            }
E           AssertionError: assert {'id': 'arcti...': 190.0, ...} == {'id': 'ice-a...': 190.0, ...}
E             
E             Omitting 4 identical items, use -vv to show
E             Differing items:
E             #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33marctic-surface-hole-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m != #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mid#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[33m'#x1B[39;49;00m#x1B[33mice-air-pocket-1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_custom_level.py:237: AssertionError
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

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[2]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='garden-cache-school-attractor has no movable object with compatible respon...-lamp-field has no movable object with compatible response tags', object_id='ecosystem_fields.garden-flee-lamp-field')]

```
number = 2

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
E       AssertionError: assert not [ValidationIssue(severity='error', message='garden-cache-school-attractor has no movable object with compatible respon...-lamp-field has no movable object with compatible response tags', object_id='ecosystem_fields.garden-flee-lamp-field')]

tests\test_custom_level.py:1412: AssertionError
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

### FAILED: tests.test_custom_level :: test_campaign_current_zones_are_imported_and_validate[2-1]

- Where: `tests.test_custom_level`
- Message: AssertionError: (2, [ValidationIssue(severity='warning', message="platform gap between 'lagoon-start' and 'reef-bed' is 1200 px; revie...en 'reef-bed' and 'garden-flee-light-baffle' is 690 px; review traversal", object_id='garden-flee-light-baffle'), ...])

```
number = 2, expected_count = 1

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(1, 4), (2, 1), (3, 1), (5, 4), (6, 2), (8, 3), (10, 3),
         (11, 1), (12, 2), (14, 3), (19, 1), (20, 2), (21, 1)],
    )
    def test_campaign_current_zones_are_imported_and_validate(number: int, expected_count: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["current_zones"]) == expected_count
        restored = loads_level(dumps_level(document))
        assert restored["current_zones"] == document["current_zones"]
>       assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ], (number, validate_level(restored))
E       AssertionError: (2, [ValidationIssue(severity='warning', message="platform gap between 'lagoon-start' and 'reef-bed' is 1200 px; revie...en 'reef-bed' and 'garden-flee-light-baffle' is 690 px; review traversal", object_id='garden-flee-light-baffle'), ...])
E       assert not [ValidationIssue(severity='error', message='garden-cache-school-attractor has no movable object with compatible respon...-lamp-field has no movable object with compatible response tags', object_id='ecosystem_fields.garden-flee-lamp-field')]

tests\test_custom_level.py:3600: AssertionError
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
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='garden-cache-school-attractor has no movable object with compatible respon...-lamp-field has no movable object with compatible response tags', object_id='ecosystem_fields.garden-flee-lamp-field')]

```
def test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import() -> None:
        document = from_campaign_level(create_campaign_level(2))
        assert {field["id"] for field in document["ecosystem_fields"]} == {
            "garden-cache-school-attractor", "garden-flee-lamp-field",
        }
        shell = next(item for item in document["movable_objects"] if item["id"] == "garden-shell-weight")
        assert shell["stops"] == [[2870, 430], [2970, 430], [3070, 430]]
        assert document["objective"]["school"]["route"][0] == {
            "x": 700.0, "y": 390.0, "device_id": "blue-anemone", "state": True,
        }
>       assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='garden-cache-school-attractor has no movable object with compatible respon...-lamp-field has no movable object with compatible response tags', object_id='ecosystem_fields.garden-flee-lamp-field')]

tests\test_custom_level.py:3877: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_eleven_school_and_companion_share_gated_obstacle_aware_current

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'waiting' in ''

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
        assert puzzle.school_x > school_before
        assert puzzle.companion_x > companion_before
    
        puzzle.companion_mode = "assist"
        puzzle.companion_x, puzzle.companion_y = 4200.0, 320.0
        puzzle.states["amber-spore-bell"] = True
        puzzle.states["teal-spore-bell"] = True
        puzzle.states["violet-spore-bell"] = True
        puzzle.states["crosswind-fan"] = 1
        puzzle.states["mooncap-frond"] = False
        puzzle.update_companion(0.1, game.player)
        assert puzzle.states["central-bloom"] is False
>       assert "waiting" in puzzle.last_hint.lower()
E       AssertionError: assert 'waiting' in ''
E        +  where '' = <built-in method lower of str object at 0x00007FFB83A4C6E0>()
E        +    where <built-in method lower of str object at 0x00007FFB83A4C6E0> = ''.lower
E        +      where '' = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001DC752549D0>.last_hint

tests\test_custom_level.py:3939: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_waits_for_authored_root_sequence

- Where: `tests.test_custom_level`
- Message: assert False is True

```
def test_level_ten_companion_import_waits_for_authored_root_sequence() -> None:
        document = from_campaign_level(create_campaign_level(10))
        companion = document["objective"]["companion"]
        assert companion["task"]["device_id"] == "heart-root-gate"
        assert companion["task"]["prerequisites"] == [
            {"id": "seedling-bud", "state": True},
            {"id": "kelp-fan", "state": 1},
            {"id": "side-root-switch", "state": True},
        ]
        game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )
        puzzle = game.puzzle
        puzzle.companion_mode = "assist"
        puzzle.companion_x, puzzle.companion_y = 3910.0, 340.0
        puzzle.states["seedling-bud"] = True
        puzzle.states["kelp-fan"] = 1
        puzzle.states["side-root-switch"] = False
        puzzle.update_companion(0.1, game.player)
        assert puzzle.states["heart-root-gate"] is False
        puzzle.states["side-root-switch"] = True
        puzzle.update_companion(0.1, game.player)
>       assert puzzle.states["heart-root-gate"] is True
E       assert False is True

tests\test_custom_level.py:4062: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_places_and_inspects_kelp_growth_and_gate_fields

- Where: `tests.test_custom_level`
- Message: assert '"null"' == 'null'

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
E       assert '"null"' == 'null'
E         
E         #x1B[0m#x1B[91m- null#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ "null"#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         ? +    +#x1B[90m#x1B[39;49;00m

tests\test_custom_level.py:4087: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_is_live_and_completes_its_authored_task

- Where: `tests.test_custom_level`
- Message: assert False is True

```
def test_level_ten_companion_import_is_live_and_completes_its_authored_task() -> None:
        document = from_campaign_level(create_campaign_level(10))
        companion = document["objective"]["companion"]
        assert companion["name"] == "Kelp sprite"
        assert companion["task"]["device_id"] == "heart-root-gate"
        assert {
            item["id"] for item in companion["task"]["prerequisites"]
        } == {"seedling-bud", "kelp-fan", "side-root-switch"}
        game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )
        puzzle = game.puzzle
        assert puzzle.companion_enabled is True
        for requirement in companion["task"]["prerequisites"]:
            puzzle.states[requirement["id"]] = requirement["state"]
        puzzle.companion_mode = "assist"
        puzzle.companion_x = float(companion["task"]["x"])
        puzzle.companion_y = float(companion["task"]["y"])
        puzzle.update_companion(0.05, game.player)
>       assert puzzle.states["heart-root-gate"] is True
E       assert False is True

tests\test_custom_level.py:4257: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'sanctum-duet-cache' in set()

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
        assert custom.puzzle.states["sanctum-duet-cache"] == (
            campaign.puzzle.states["sanctum-duet-cache"]
        )
>       assert "sanctum-duet-cache" in custom.puzzle.revealed
E       AssertionError: assert 'sanctum-duet-cache' in set()
E        +  where set() = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001DC7415F890>.revealed
E        +    where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001DC7415F890> = <orca_game.game.Game object at 0x000001DC7415EB10>.puzzle

tests\test_custom_level.py:4290: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_two_glowfish_school_plate_and_cache_match_campaign_custom_import

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: garden-cache-school-attractor has no movable object with compatible response tags; garden-flee-lamp-field has no movable object with compatible response tags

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
>           custom_level=to_campaign_level(restored),
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
            custom_objective=restored["objective"],
        )

tests\test_custom_level.py:4804: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Coral Coast — Dive 2', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: garden-cache-school-attractor has no movable object with compatible response tags; garden-flee-lamp-field has no movable object with compatible response tags

orca_game\custom_level.py:3199: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[10]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'assist' in 'companion: complete the assigned task.'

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
E            +  where 'companion: complete the assigned task.' = <built-in method lower of str object at 0x000001DC59605D70>()
E            +    where <built-in method lower of str object at 0x000001DC59605D70> = 'Companion: complete the assigned task.'.lower
E            +      where 'Companion: complete the assigned task.' = interact(Player(x=387.0, y=228.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where interact = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001DC74991450>.interact
E            +          where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001DC74991450> = <orca_ga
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
E            +  where 'companion: complete the assigned task.' = <built-in method lower of str object at 0x000001DC59605D70>()
E            +    where <built-in method lower of str object at 0x000001DC59605D70> = 'Companion: complete the assigned task.'.lower
E            +      where 'Companion: complete the assigned task.' = interact(Player(x=307.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where interact = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001DC74AB4E90>.interact
E            +          where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x000001DC74AB4E90> = <orca_ga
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
E            +  where 'kelp sprite: open the seed-stone current.' = <built-in method lower of str object at 0x000001DC595BE550>()
E            +    where <built-in method lower of str object at 0x000001DC595BE550> = 'Kelp sprite: open the seed-stone current.'.lower
E            +      where 'Kelp sprite: open the seed-stone current.' = interact(Player(x=287.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where interact = <orca_game.level_twelve.LevelTwelvePuzzle object at 0x000001DC5CCC7D10>.interact
E            +          where <orca_game.level_twelve.LevelTwelvePuzzle object at 0x000001DC5CCC7D10> 
```

### FAILED: tests.test_custom_level :: test_level_eleven_living_school_campaign_custom_route_and_device_parity

- Where: `tests.test_custom_level`
- Message: assert (2010.1034694...8977367802293) == approx((2002.....0 ± 3.5e-04))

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
    
        advance(30)
        interact_both("amber-spore-bell", 520.0, 340.0)
        advance(120)
        assert custom.school_y < 275.0
        assert campaign.school_y < 275.0
    
        interact_both("teal-spore-bell", 1710.0, 330.0)
        advance(8)
        interact_both("crosswind-fan", 2200.0, 330.0)
        assert custom.states["crosswind-fan"] == campaign.states["crosswind-fan"] == 1
        advance(24)
    
        interact_both("glowfish-lure", 1180.0, 250.0)
        advance(80)
        assert custom.school_lure_satisfied is campaign.school_lure_satisfied
        assert custom.school_lure_satisfied is True
    
        interact_both("violet-spore-bell", 3020.0, 335.0)
        advance(24)
        interact_both("mooncap-frond", 3650.0, 340.0)
        advance(24)
    
        campaign.companion_x, campaign.companion_y = 2000.0, 350.0
        custom.companion_x, custom.companion_y = 2000.0, 350.0
        campaign.school_x, campaign.school_y = 2000.0, 350.0
        custom.school_x, custom.school_y = 2000.0, 350.0
        campaign.update_entities_current(0.05)
        custom.update_entities_current(0.05, (custom_game.player,))
>       ass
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

### FAILED: tests.test_custom_level :: test_boss_station_canvas_tool_places_selects_moves_and_deletes_profile

- Where: `tests.test_custom_level`
- Message: AttributeError: 'History' object has no attribute 'undo'

```
def test_boss_station_canvas_tool_places_selects_moves_and_deletes_profile() -> None:
        editor = Editor.__new__(Editor)
        editor.doc = sample_level()
        editor.selected = None
        editor.selected_items = set()
        editor.history = type("History", (), {"push": lambda self, document: None})()
        editor.pending_delete_targets = []
        editor.pending_delete_dependents = []
        editor.dirty = False
        editor.message = ""
        editor.tool = "boss_station"
        editor.palette_group = 7
        editor.palette_search = ""
        assert ("Boss station", "boss_station") in editor.filtered_palette()
    
>       editor.place((1800.0, 320.0))

tests\test_custom_level.py:5441: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\editing.py:837: in place
    self.snapshot()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001DC74992CD0>

    def snapshot(self) -> None:
        self.history.push(self.doc)
        # Keep the public undo/redo list aliases coherent when callers replace
        # them while resetting an editor session (tests and recovery flows do).
>       self.undo = self.history.undo
                    ^^^^^^^^^^^^^^^^^
E       AttributeError: 'History' object has no attribute 'undo'

orca_game\editor\app.py:276: AttributeError
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[2]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: garden-cache-school-attractor has no movable object with compatible response tags; garden-flee-lamp-field has no movable object with compatible response tags

```
number = 2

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
>           custom_level=to_campaign_level(restored),
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
            custom_objective=restored["objective"],
        )

tests\test_custom_level.py:5481: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Coral Coast — Dive 2', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: garden-cache-school-attractor has no movable object with compatible response tags; garden-flee-lamp-field has no movable object with compatible response tags

orca_game\custom_level.py:3199: LevelFileError
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: AssertionError: ['garden-cache-school-attractor has no movable object with compatible response tags', 'garden-flee-lamp-field has no movable object with compatible response tags']

```
make_editor = <function make_editor.<locals>.factory at 0x000001DC5CC7F880>, source_kind = 'campaign'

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
E               AssertionError: ['garden-cache-school-attractor has no movable object with compatible response tags', 'garden-flee-lamp-field has no movable object with compatible response tags']
E               assert not [ValidationIssue(severity='error', message='garden-cache-school-attractor has no movable object with compatible respon...-lamp-field has no movable object with compatible response tags', object_id='ecosystem_fields.garden-flee-lamp-field')]

tests\test_editor_smoke.py:49: AssertionError
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[2]

- Where: `tests.test_import_all_levels_playable`
- Message: AssertionError: (2, ['garden-cache-school-attractor has no movable object with compatible response tags', 'garden-flee-lamp-field has no movable object with compatible response tags'])

```
number = 2

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
>       assert not errors, (number, errors)
E       AssertionError: (2, ['garden-cache-school-attractor has no movable object with compatible response tags', 'garden-flee-lamp-field has no movable object with compatible response tags'])
E       assert not ['garden-cache-school-attractor has no movable object with compatible response tags', 'garden-flee-lamp-field has no movable object with compatible response tags']

tests\test_import_all_levels_playable.py:15: AssertionError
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

- 2.92s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.87s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.85s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.84s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]
- 1.53s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

