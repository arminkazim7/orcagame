# Orca Adventure Pygame port test report

- Generated: 2026-12-16T15:00:00+00:00
- Commit: `cc26542599ffa84e607df208356a7434687ed934` (`main`)
- Commit subject: Merge pull request #235 from testuserforme123777-byte/fix/pygame-latest-test-report-failures
- Total: 1518  ·  passed 1503  ·  failed 15  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (15)

### FAILED: tests.test_custom_level :: test_editor_places_and_inspects_kelp_growth_and_gate_fields

- Where: `tests.test_custom_level`
- Message: assert [1000.0, 200.0, -3.0, 160.0] == [1000.0, 200.0, 30.0, 160.0]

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
        assert specs["ep7:flag|selected|gate.enabled"][2] is False
    
        editor._apply_inspector_value("growth_rate", 0.9)
        editor._apply_inspector_value("ep7:flag|selected|gate.enabled", True)
        editor._apply_inspector_value("ep7:value|selected|gate.0", "1000")
        editor._apply_inspector_value("ep7:value|selected|gate.1", "200")
        editor._apply_inspector_value("ep7:value|selected|gate.2", "30")
        editor._apply_inspector_value("ep7:value|selected|gate.3", "160")
        assert field["growth_rate"] == pytest.approx(0.9)
        assert field["gate"] == [1000.0, 200.0, 30.0, 160.0]
        editor._apply_inspector_value("ep7:value|selected|gate.2", "-3")
>       assert field["gate"] == [1000.0, 200.0, 30.0, 160.0]
E       assert [1000.0, 200.0, -3.0, 160.0] == [1000.0, 200.0, 30.0, 160.0]
E         At index 2 diff: -3.0 != 30.0
E         Use -v to get more diff

tests/test_custom_level.py:4338: AssertionError
```

### FAILED: tests.test_editor_typed_collection_inspector :: test_puzzle_device_transitions_and_light_network_nodes_use_typed_controls

- Where: `tests.test_editor_typed_collection_inspector`
- Message: assert 0 == 1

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
>           assert len(editor.doc["objective"]["authored_puzzle"]["devices"][0]["transitions"]) == 1
E           assert 0 == 1
E            +  where 0 = le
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

## Slowest tests

- 4.12s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.12s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.41s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.38s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.66s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

