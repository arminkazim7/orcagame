# Orca Adventure Pygame port test report

- Generated: 2026-12-14T08:07:16+00:00
- Commit: `566516c3f135efbf7e07af46bf6d1064b6a81cce` (`main`)
- Commit subject: Remove duplicated and stale sections from assets and enemies AGENTS.md
- Total: 1162  ·  passed 1151  ·  failed 11  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (11)

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[13]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: _number() got an unexpected keyword argument 'maximum'

```
number = 13

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
>       imported = to_campaign_level(document)

tests/test_custom_level.py:125: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'breath_profile': {'damage_interval_seconds': 2.5, 'drain_per_second': 4.0, 'grace_...m', 'initial_state': False, ...}, ...], ...}, 'background': {'bottom': '#bde0fe', 'top': '#2b6f9c'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: _number() got an unexpected keyword argument 'maximum'

orca_game/custom_level.py:1950: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[13]

- Where: `tests.test_custom_level`
- Message: assert not [ValidationIssue(severity='error', message="_number() got an unexpected keyword argument 'maximum'", object_id='light_network')]

```
number = 13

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
E       assert not [ValidationIssue(severity='error', message="_number() got an unexpected keyword argument 'maximum'", object_id='light_network')]

tests/test_custom_level.py:192: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_pressure_profile_executes_gated_fields_and_emitter_relay

- Where: `tests.test_custom_level`
- Message: assert 0.0 > 0.0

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
        game = Game(custom_level=to_campaign_level(document))
        game.player.x, game.player.y = 220.0, 210.0
        game._apply_custom_pressure_fields(0.05)
        assert game.player.vx > 0.0
>       assert game.player.vy > 0.0
E       assert 0.0 > 0.0
E        +  where 0.0 = Player(x=220.0, y=210.0, base_width=66.0, base_height=43.0, vx=102.5, vy=0.0, facing=1, grounded=False, size_scale=1.0...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).vy
E        +    where Player(x=220.0, y=210.0, base_width=66.0, base_height=43.0, vx=102.5, vy=0.0, facing=1, grounded=False, size_scale=1.0...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False) = <orca_game.game.Game object at 0x7b8a77224050>.player

tests/test_custom_level.py:252: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_three_campaign_import_requires_all_four_hearts

- Where: `tests.test_custom_level`
- Message: assert False is True

```
def test_level_three_campaign_import_requires_all_four_hearts() -> None:
        document = from_campaign_level(create_campaign_level(3))
        expected = [
            {"id": "tide-heart", "state": True},
            {"id": "glow-heart", "state": True},
            {"id": "deep-echo-shell", "state": True},
            {"id": "root-heart", "state": True},
        ]
    
        assert document["objective"] == {
            "type": "complete_devices",
            "required_states": expected,
        }
    
        game = Game(
            custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )
        assert game.puzzle.completed is False
        for requirement in expected:
            game.puzzle.states[requirement["id"]] = requirement["state"]
>       assert game.puzzle.completed is True
E       assert False is True
E        +  where False = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7b8a772269c0>.completed
E        +    where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7b8a772269c0> = <orca_game.game.Game object at 0x7b8a77227080>.puzzle

tests/test_custom_level.py:278: AssertionError
```

### FAILED: tests.test_custom_level :: test_surface_profile_is_editable_and_round_trips

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: _number() got an unexpected keyword argument 'maximum'

```
def test_surface_profile_is_editable_and_round_trips() -> None:
        authored = create_campaign_level(13)
        document = from_campaign_level(authored)
        assert document["surface_profile"]["waterline_y"] == authored.surface_profile.waterline_y
        assert len(document["surface_profile"]["holes"]) == len(authored.surface_profile.holes)
    
        restored = loads_level(dumps_level(document))
>       imported = to_campaign_level(restored)

tests/test_custom_level.py:288: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'breath_profile': {'damage_interval_seconds': 2.5, 'drain_per_second': 4.0, 'grace_...m', 'initial_state': False, ...}, ...], ...}, 'background': {'bottom': '#bde0fe', 'top': '#2b6f9c'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: _number() got an unexpected keyword argument 'maximum'

orca_game/custom_level.py:1950: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[13]

- Where: `tests.test_custom_level`
- Message: assert not [ValidationIssue(severity='error', message="_number() got an unexpected keyword argument 'maximum'", object_id='light_network')]

```
number = 13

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
E       assert not [ValidationIssue(severity='error', message="_number() got an unexpected keyword argument 'maximum'", object_id='light_network')]

tests/test_custom_level.py:1336: AssertionError
```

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
E         Extra items in the left set:
E         'east-waterwheel-gate'
E         'archive-weight'
E         'archive-iron-relic'
E         'reservoir-gate'
E         'archive-cradle'
E         'archive-magnetic-cradle'
E         Use -v to get more diff

tests/test_custom_level.py:1475: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_exposes_draggable_state_indexed_mirror_normal_handle

- Where: `tests.test_custom_level`
- Message: pygame.error: video system not initialized

```
def test_editor_exposes_draggable_state_indexed_mirror_normal_handle() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["puzzle_devices"] = [{
            "id": "test-mirror", "label": "Mirror", "x": 200.0, "y": 100.0,
            "initial_state": 1,
        }]
        editor.doc["light_network"] = {
            "sources": [], "receivers": [], "obstacles": [], "prisms": [],
            "mirrors": [{
                "deviceId": "test-mirror", "x": 200.0, "y": 100.0,
                "radius": 26.0, "normals": [[1.0, 0.0], [1.0, 0.0]],
            }],
        }
        editor.selected = ("light_mirrors", 0)
        editor.zoom = 1.0
        editor.camera_x = editor.camera_y = 0.0
        editor.snap = False
    
        handle = (190 + 200 + 47, 42 + 100)
        assert editor.light_normal_handle_at(handle) == (0, 1)
        editor.light_normal_drag = (0, 1)
>       editor._apply_light_normal_drag((190 + 200, 42 + 150))

tests/test_custom_level.py:1860: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/editor/app.py:1539: in _apply_light_normal_drag
    world_x, world_y = self.world_pos(pos)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.editor.app.Editor object at 0x7b8a784fde20>, pos = (390, 192)

    def world_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
>       mods = pygame.key.get_mods()
E       pygame.error: video system not initialized

orca_game/editor/app.py:405: error
```

### FAILED: tests.test_custom_level :: test_levels_thirteen_and_nineteen_extract_authored_light_networks

- Where: `tests.test_custom_level`
- Message: assert not [ValidationIssue(severity='error', message="_number() got an unexpected keyword argument 'maximum'", object_id='light_network')]

```
def test_levels_thirteen_and_nineteen_extract_authored_light_networks() -> None:
        from orca_game.world import create_campaign_level
    
        level_thirteen = from_campaign_level(create_campaign_level(13))
        network_thirteen = level_thirteen["light_network"]
        assert {item["deviceId"] for item in network_thirteen["mirrors"]} == {
            "shore-mirror", "blue-mirror", "aurora-mirror",
        }
        assert {item["id"] for item in network_thirteen["receivers"]} == {
            "shore-prism", "shore-ice-prism", "frost-prism", "aurora-prism",
        }
        assert len(network_thirteen["prisms"]) == 1
        assert network_thirteen["obstacles"] == []
        assert network_thirteen["sources"][0]["direction"] == [520.0, 115.0]
>       assert not [issue for issue in validate_level(level_thirteen) if issue.severity == "error"]
E       assert not [ValidationIssue(severity='error', message="_number() got an unexpected keyword argument 'maximum'", object_id='light_network')]

tests/test_custom_level.py:1880: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: AssertionError: ["_number() got an unexpected keyword argument 'maximum'"]

```
make_editor = <function make_editor.<locals>.factory at 0x7b8a7756de40>
source_kind = 'campaign'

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
E               AssertionError: ["_number() got an unexpected keyword argument 'maximum'"]
E               assert not [ValidationIssue(severity='error', message="_number() got an unexpected keyword argument 'maximum'", object_id='light_network')]

tests/test_editor_smoke.py:49: AssertionError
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
        # Reviewed 2026-12-13. Custom levels use number 0, so every `== N` below is False for them.
        #   ga
```

## Slowest tests

- 5.55s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 4.10s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 2.43s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.07s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 0.84s  tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character

