# Orca Adventure Pygame port test report

- Generated: 2026-12-17T12:24:29+00:00
- Commit: `bfc3779dde72279ff01b8d739ec3699821f59281` (`main`)
- Commit subject: Merge pull request #442 from arminkazim7/feature/pp-5-puzzle-data-parity-guard
- Total: 1548  ·  passed 1543  ·  failed 5  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (5)

### FAILED: tests.test_editor_typed_collection_inspector :: test_puzzle_device_transitions_and_light_network_nodes_use_typed_controls

- Where: `tests.test_editor_typed_collection_inspector`
- Message: KeyError: 'ep7:add|network|obstacles'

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
            assert rows["ep7:refs|selected|requires"][3] == "refs"
            assert rows["ep7:add|selected|transitions"][3] == "sequence_add"
            editor._apply_inspector_value("ep7:add|selected|transitions", None)
            assert len(editor.doc["objective"]["authored_puzzle"]["devices"][0]["transitions"]) == 1
    
            editor.doc["light_network"] = {
     
```

### FAILED: tests.test_presentation :: test_campaign_hud_shows_profile_wide_badge_total_on_new_level

- Where: `tests.test_presentation`
- Message: AssertionError: assert ('✪', '3/21', 'Badges') in (('player', 'Ocean Explorer', 'Player'), ('snowflake', 'L07', 'Deep Sea Trench'), ('easy', 'EASY', 'Difficulty'), ('heart', '3', 'Lives'), ('star', '0', 'Score'), ('skull', '0', 'Deaths'), ...)

```
def test_campaign_hud_shows_profile_wide_badge_total_on_new_level():
        pygame.init()
        ui = Presentation()
        ui.badges.update({1, 4, 21})
    
        game = ui.begin(level=7)
    
        assert game.badges == {1, 4, 21}
>       assert ("✪", "3/21", "Badges") in build_hud_chips(game)
E       AssertionError: assert ('✪', '3/21', 'Badges') in (('player', 'Ocean Explorer', 'Player'), ('snowflake', 'L07', 'Deep Sea Trench'), ('easy', 'EASY', 'Difficulty'), ('heart', '3', 'Lives'), ('star', '0', 'Score'), ('skull', '0', 'Deaths'), ...)
E        +  where (('player', 'Ocean Explorer', 'Player'), ('snowflake', 'L07', 'Deep Sea Trench'), ('easy', 'EASY', 'Difficulty'), ('heart', '3', 'Lives'), ('star', '0', 'Score'), ('skull', '0', 'Deaths'), ...) = build_hud_chips(<orca_game.game.Game object at 0x000001D91D41E690>)

tests\test_presentation.py:517: AssertionError
```

### FAILED: tests.test_puzzle_data_parity :: test_fixture_is_fresh_from_javascript_source

- Where: `tests.test_puzzle_data_parity`
- Message: AssertionError: puzzle-data.js changed; refresh the reference with tools/export-puzzle-data-parity.mjs

```
def test_fixture_is_fresh_from_javascript_source() -> None:
        fixture = _load_fixture()
        raw = SOURCE_PATH.read_bytes()
        git_blob = hashlib.sha1(
            b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
        ).hexdigest()
        assert fixture["format_version"] == 1
        assert fixture["source_path"] == "src/worlds/puzzle-data.js"
>       assert fixture["source_blob_sha"] == git_blob, (
            "puzzle-data.js changed; refresh the reference with "
            "tools/export-puzzle-data-parity.mjs"
        )
E       AssertionError: puzzle-data.js changed; refresh the reference with tools/export-puzzle-data-parity.mjs
E       assert '2fcca62a2680...6b5fa4d816807' == '0fe7c4191c19...7aff0a87e5251'
E         
E         #x1B[0m#x1B[91m- 0fe7c4191c19f79eafc4cb286ac7aff0a87e5251#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ 2fcca62a268060e6b1c24d8d2df6b5fa4d816807#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_puzzle_data_parity.py:169: AssertionError
```

### FAILED: tests.test_resume_data :: test_level_two_campaign_ecosystem_state_round_trips_with_encounters_and_recomputes_fields

- Where: `tests.test_resume_data`
- Message: AssertionError: assert {'version': 1...0, ...}], ...} == {'version': 1...0, ...}], ...}

```
def test_level_two_campaign_ecosystem_state_round_trips_with_encounters_and_recomputes_fields():
        source = Game(2)
        puzzle = source.puzzle
        puzzle.states["garden-flee-lamp"] = True
        puzzle.shell_positions["garden-shell-weight"].update({"x": 3070.0, "y": 430.0})
        puzzle.update(0.0, source.player)
        puzzle.states["garden-ecosystem-plate"] = True
        puzzle.school_follow_seconds = 3.0
        puzzle.school_owner_index = 0
        puzzle.school_plate_seconds = 0.25
    
        snapshot = snapshot_game(source)
        assert "ecosystem_resume" in snapshot
        assert "encounters" in snapshot
        assert validate_resume(snapshot) == (True, "")
    
        restored = Game(2)
        restore_game(restored, snapshot)
        assert restored.puzzle.states["garden-flee-lamp"] is True
        assert restored.puzzle.states["shell-plate"] is True
        assert restored.puzzle.states["garden-ecosystem-plate"] is True
        assert restored.puzzle.school_follow_seconds == 3.0
        assert restored.puzzle.school_owner_index == 0
        assert restored.puzzle.school_plate_seconds == 0.25
        assert restored.puzzle.school_runtime.snapshot() == snapshot["ecosystem_resume"]["school"]
>       assert restored.walkers.resume_state() == snapshot["encounters"]["walkers"]
E       AssertionError: assert {'version': 1...0, ...}], ...} == {'version': 1...0, ...}], ...}
E         
E         Omitting 4 identical items, use -vv to show
E         Differing items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mrng_state#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: (#x1B[94m3#x1B[39;49;00m, (#x1B[94m2209797851#x1B[39;49;00m, #x1B[94m1310782419#x1B[39;49;00m, #x1B[94m3119086015#x1B[39;49;00m, #x1B[94m1729616049#x1B[39;49;00m, #x1B[94m3847713558#x1B[39;49;00m, #x1B[94m3139771108#x1B[39;49;00m, ...), #x1B[94mNone#x1B[39;49;00m)}#x1B[90m#x1B[39;49;00m != #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mrng_state#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: [#x1B[94m3#x1B[39;49;00m, [#x1B[94m2209797851#x1B[39;49;00m, #x1B[94m1310782419#x1B[39;49;00m, #x1B[94m3119086015#x1B[39;49;00m, #x1B[94m1729616049#x1B[39;49;00m, #x1B[94m3847713558...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_resume_data.py:726: AssertionError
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
        # Reviewed 2026-12-15. Custom levels use number 0, so every `== N` below is False for them.
        #   ga
```

## Slowest tests

- 4.05s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 2.00s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.97s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.48s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.25s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

