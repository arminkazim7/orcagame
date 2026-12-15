# Orca Adventure Pygame port test report

- Generated: 2026-12-15T12:05:24+00:00
- Commit: `6c8356b2149a11c361441f91500c4b2f3f4dea7a` (`main`)
- Commit subject: Merge pull request #202 from testuserforme123777-byte/codex/campaign-custom-sonar-parity
- Total: 1375  ·  passed 1368  ·  failed 7  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (7)

### FAILED: tests.test_custom_level :: test_editor_keyboard_cycles_palette_items_and_wraps_with_focus

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'acoustic_chamber' == 'platform'

```
def test_editor_keyboard_cycles_palette_items_and_wraps_with_focus() -> None:
        pygame = pytest.importorskip("pygame")
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.screen = pygame.Surface((1280, 720))
        editor.palette_group = 1
        editor.palette_search = ""
        editor.palette_scroll = 0
        editor.tool = "platform"
        editor.palette_focus_tool = None
    
        assert editor._cycle_palette_tool(1) is True
        assert editor.tool == "one_way"
        assert editor.palette_focus_tool == "one_way"
        assert editor._cycle_palette_tool(1) is True
        assert editor.tool == "slope"
        assert editor._cycle_palette_tool(1) is True
>       assert editor.tool == "platform"
E       AssertionError: assert 'acoustic_chamber' == 'platform'
E         - platform
E         + acoustic_chamber

tests/test_custom_level.py:1192: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_scatter_capture_moves_school_and_round_trips_live_member_state

- Where: `tests.test_custom_level`
- Message: TypeError: 'SchoolMemberRuntime' object is not subscriptable

```
def test_custom_scatter_capture_moves_school_and_round_trips_live_member_state() -> None:
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        profile = _custom_predator_prey_profile()
        profile["relationships"][0]["outcome"] = "scatter"
        profile["roster"][1]["group_id"] = "silver-minnow-school"
        objective = {"type": "reach_exit"}
        puzzle = CustomLevelPuzzle(objective, predator_prey=profile)
    
        for _ in range(12):
            puzzle.update_predator_prey(0.1)
    
        prey = next(item for item in puzzle.predator_prey_runtime.roster if item["id"] == "minnow-1")
        assert prey["lifecycle_state"] == "scattered"
        school = puzzle.school_runtimes["silver-minnow-school"]
        assert school.state == "scattered"
        assert set(school.destinations) == {"minnow-1", "protected-school"}
    
        checkpoint = puzzle.snapshot_ecosystem_state()
        restored = CustomLevelPuzzle(objective, predator_prey=profile)
>       restored.restore_ecosystem_state(checkpoint)

tests/test_custom_level.py:6339: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7b99a3206a80>
snapshot = {'campaign_environment': {'boss_station_safe_seconds_by_player': [0.0, 0.0], 'frost_control_active': False, 'frost_dam...': {'mode': 'follow', 'owner_index': None, 'wait_position': [320.0, 245.0], 'x': 320.0, ...}, 'device_states': {}, ...}
players = ()

    def restore_ecosystem_state(self, snapshot: Mapping[str, Any], players=()) -> None:
        """Validate a custom ecosystem checkpoint completely before applying it."""
        if (not isinstance(snapshot, Mapping)
                or type(snapshot.get("schema_version")) is not int
                or snapshot.get("schema_version") != 1):
            raise ValueError("custom ecosystem snapshot requires schema_version 1")
        player_list = tuple(players)
        states = snapshot.get("device_states")
        if not isinstance(states, Mapping) or set(states) != set(self.states):
            raise ValueError("custom ecosystem snapshot device states do not match this level")
        if any(
            type(value) not in (bool, int, float, str)
            or (type(value) in (int, float) and not math.isfinite(value))
            for value in states.values()
        ):
         
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver

- Where: `tests.test_custom_level`
- Message: assert 1.0269562977782698e-15 == 0.0

```
def test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver() -> None:
        document = from_campaign_level(create_campaign_level(15))
        profile = document["objective"]["campaign_runtime"]["frost_profile"]
        assert profile["bounds"] == [2760.0, 250.0, 520.0, 205.0]
        assert profile["max_exposure_seconds"] == 9.0
        assert profile["recovery_seconds"] == 5.0
        assert profile["damage_interval_seconds"] == 2.5
    
        puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )
        puzzle.states["vault-beacon"] = True
        assert puzzle._interact_campaign_mechanic("vault-frost-relay", "Vault frost relay")
        assert puzzle.states["vault-frost-relay"] is True
        assert puzzle.frost_control_active is True
    
        def diver(x: float, y: float):
            return type("Diver", (), {
                "x": x, "y": y, "width": 40.0, "height": 30.0,
                "center_x": x + 20.0, "center_y": y + 15.0,
                "vx": 0.0, "vy": 0.0,
                "current_flow_x": 0.0, "current_flow_y": 0.0,
            })()
    
        exposed = diver(2800.0, 270.0)
        safe = diver(3400.0, 270.0)
        damaged = ()
        for _ in range(90):
            damaged = puzzle.update_environment((exposed, safe), 0.1)
    
        assert exposed in damaged
        assert puzzle.frost_exposure_by_player == [9.0, 0.0]
        assert puzzle.frost_damage_cooldown_by_player == [2.5, 0.0]
        assert puzzle.boss_station_safe_seconds_by_player[0] == 0.0
        assert puzzle.boss_station_safe_seconds_by_player[1] == pytest.approx(9.0)
    
        snapshot = puzzle.snapshot_ecosystem_state()
        restored = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )
        restored.restore_ecosystem_state(snapshot)
        assert restored.frost_exposure_by_player == puzzle.frost_exposure_by_player
        assert restored.frost_recovery_by_player == puzzle.frost_recovery_by_player
        assert restored.frost_damage_cooldown_by_player == puzzle.frost_damage_cooldown_
```

### FAILED: tests.test_editor_accessibility :: test_standalone_editor_announces_palette_menu_inspector_and_selection

- Where: `tests.test_editor_accessibility`
- Message: assert False

```
make_editor = <function make_editor.<locals>.factory at 0x7b99a2718220>

    def test_standalone_editor_announces_palette_menu_inspector_and_selection(make_editor) -> None:
        editor = make_editor()
        try:
            narrator = _RecordingNarrator()
            editor.narrator = narrator
            editor.narration_enabled = True
    
            _key(editor, pygame.K_F10)
            _key(editor, pygame.K_DOWN)
            assert any("File menu" in message for message in narrator.messages)
            assert any("Open" in message for message in narrator.messages)
    
            _key(editor, pygame.K_ESCAPE)
            _key(editor, pygame.K_k, pygame.KMOD_CTRL)
            _text(editor, "enemy")
            _key(editor, pygame.K_RETURN)
            assert any("Palette search" in message for message in narrator.messages)
>           assert any("Palette." in message for message in narrator.messages)
E           assert False
E            +  where False = any(<generator object test_standalone_editor_announces_palette_menu_inspector_and_selection.<locals>.<genexpr> at 0x7b99a2373c60>)

tests/test_editor_accessibility.py:59: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: acoustic_chamber did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x7b99a31d7ba0>
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_every_palette_tool_can_be0')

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
E               AssertionError: acoustic_chamber did not add or update an authored item
E               assert '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...opening-1",\n        "x": 426.0,\n        "y": 312.0,\n        "w": 48.0,\n        "h": 16.0\n      }\n    ]\n  }\n}\n' != '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...opening-1",\n        "x": 426.0,\n        "y": 312.0,\n        "w": 48.0,\n        "h": 16.0\n      }\n    ]\n  }\n}\n'

tests/test_editor_smoke.py:91: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

- Where: `tests.test_editor_smoke`
- Message: AssertionError: assert (('breath_zone', 0) is None or not [ValidationIssue(severity='error', message='no solid platform supports the start position within 200 px', object_id='s...ms'), ValidationIssue(severity='error', message='a boss requires a last non-one-way arena platform', object_id='boss')])

```
make_editor = <function make_editor.<locals>.factory at 0x7b99a2692de0>
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_editor_document_fuzz_is_r0')

    def test_editor_document_fuzz_is_readable_and_never_crashes(make_editor, tmp_path) -> None:
        """Fixed-seed malformed and incomplete examples stay inside the validation UI."""
        import copy
        import random
    
        import pygame
    
        from orca_game.custom_level import load_level
    
        root = Path(__file__).resolve().parents[1]
        examples = sorted((root / "examples").glob("*.orcalevel.json"))
        assert examples, "no example levels found"
        editor = make_editor()
        optional_keys = (
            "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
            "current_zones", "echo_surfaces", "hazards", "decorations", "enemies",
            "collectibles",
        )
        try:
            for path in examples:
                original = load_level(str(path))
                for seed in (7, 23, 101):
                    rng = random.Random(seed)
                    document = copy.deepcopy(original)
                    removed_keys = []
                    if seed == 7:
                        # Optional collections may be absent in older or hand-edited files.
                        removed_keys = rng.sample(optional_keys, k=4)
                        for key in removed_keys:
                            document.pop(key, None)
                    elif seed == 23:
                        # Invalid numeric data must be reported before canvas rendering.
                        document["start"] = dict(document.get("start", {}))
                        document["start"]["x"] = "not-a-number"
                    else:
                        # Truncated required collections must produce validation feedback.
                        document["platforms"] = []
    
                    fuzz_path = tmp_path / f"{path.stem}-{seed}.orcalevel.json"
                    fuzz_path.write_text(dumps_level(document), encoding="utf-8")
                    document = load_level(str(fuzz_path))
                    if seed == 7:
                        assert all(document[key] == [] for key in removed_keys)
    
                    editor.doc = document
                    editor.draw()
                    editor.handle(pygame.event.Event(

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

- 5.61s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 4.42s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 3.09s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.63s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.40s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

