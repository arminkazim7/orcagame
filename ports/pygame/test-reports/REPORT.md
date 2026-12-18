# Orca Adventure Pygame port test report

- Generated: 2026-12-18T08:21:14+00:00
- Commit: `8e916bfba5c0bd5b33e297bb64dfd5c2d95d22e8` (`main`)
- Commit subject: Merge pull request #240 from testuserforme123777-byte/fix/pygame-test-report-dec18-followup
- Total: 1594  ·  passed 1580  ·  failed 14  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (14)

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[2]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 2

    @pytest.mark.parametrize("level", range(1, 22))
    def test_campaign_stage_identity_mapping(level):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world.pop("bonusIndex", None)
        world.pop("finalStage", None)
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
        target_game = Game(level_number=level, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
        if level == 13:
            world["breath"] = {"version": 1, "players": []}
        if level in (16, 17, 18):
            world["pressureDepth"] = {}
        if level == 19:
            world["shadeTraces"] = [None, None]
        progress = default_save()
        progress["badges"] = [1]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:518: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[10]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 10

    @pytest.mark.parametrize("level", range(1, 22))
    def test_campaign_stage_identity_mapping(level):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world.pop("bonusIndex", None)
        world.pop("finalStage", None)
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
        target_game = Game(level_number=level, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
        if level == 13:
            world["breath"] = {"version": 1, "players": []}
        if level in (16, 17, 18):
            world["pressureDepth"] = {}
        if level == 19:
            world["shadeTraces"] = [None, None]
        progress = default_save()
        progress["badges"] = [1]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:518: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[11]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 11

    @pytest.mark.parametrize("level", range(1, 22))
    def test_campaign_stage_identity_mapping(level):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world.pop("bonusIndex", None)
        world.pop("finalStage", None)
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
        target_game = Game(level_number=level, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
        if level == 13:
            world["breath"] = {"version": 1, "players": []}
        if level in (16, 17, 18):
            world["pressureDepth"] = {}
        if level == 19:
            world["shadeTraces"] = [None, None]
        progress = default_save()
        progress["badges"] = [1]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:518: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[12]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 12

    @pytest.mark.parametrize("level", range(1, 22))
    def test_campaign_stage_identity_mapping(level):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world.pop("bonusIndex", None)
        world.pop("finalStage", None)
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
        target_game = Game(level_number=level, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
        if level == 13:
            world["breath"] = {"version": 1, "players": []}
        if level in (16, 17, 18):
            world["pressureDepth"] = {}
        if level == 19:
            world["shadeTraces"] = [None, None]
        progress = default_save()
        progress["badges"] = [1]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:518: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[16]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 16

    @pytest.mark.parametrize("level", range(1, 22))
    def test_campaign_stage_identity_mapping(level):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world.pop("bonusIndex", None)
        world.pop("finalStage", None)
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
        target_game = Game(level_number=level, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
        if level == 13:
            world["breath"] = {"version": 1, "players": []}
        if level in (16, 17, 18):
            world["pressureDepth"] = {}
        if level == 19:
            world["shadeTraces"] = [None, None]
        progress = default_save()
        progress["badges"] = [1]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:518: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[17]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 17

    @pytest.mark.parametrize("level", range(1, 22))
    def test_campaign_stage_identity_mapping(level):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world.pop("bonusIndex", None)
        world.pop("finalStage", None)
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
        target_game = Game(level_number=level, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
        if level == 13:
            world["breath"] = {"version": 1, "players": []}
        if level in (16, 17, 18):
            world["pressureDepth"] = {}
        if level == 19:
            world["shadeTraces"] = [None, None]
        progress = default_save()
        progress["badges"] = [1]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:518: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[18]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 18

    @pytest.mark.parametrize("level", range(1, 22))
    def test_campaign_stage_identity_mapping(level):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world.pop("bonusIndex", None)
        world.pop("finalStage", None)
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
        target_game = Game(level_number=level, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
        if level == 13:
            world["breath"] = {"version": 1, "players": []}
        if level in (16, 17, 18):
            world["pressureDepth"] = {}
        if level == 19:
            world["shadeTraces"] = [None, None]
        progress = default_save()
        progress["badges"] = [1]
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:518: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_falls_back_for_unauthored_campaign_predator_prey_state

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'no matching authored Pygame runtime' in 'JavaScript school roster does not match the Pygame Level 2 school; profile/progression imported only.'

```
def test_javascript_live_import_falls_back_for_unauthored_campaign_predator_prey_state():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[1]
        game = Game(2)
        assert game.puzzle.predator_prey_runtime is None
        _prime_puzzle_from_pygame(source, game)
    
        # The JavaScript campaign does not author a Level 2 predator/prey roster.
        # Do not invent a target runtime just to resume an unsupported extension.
        world["puzzle"]["predatorPrey"] = {
            "roster": [], "assignments": [], "huntStates": [], "tickId": 17,
        }
        world["puzzle"]["processedHuntEventIds"] = ["hunt-event-1"]
        source["progression"]["unlockedLevels"] = [2]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "no matching authored Pygame runtime" in note
E       AssertionError: assert 'no matching authored Pygame runtime' in 'JavaScript school roster does not match the Pygame Level 2 school; profile/progression imported only.'

tests/test_javascript_live_import.py:1028: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[0.0-True]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.

```
phase_ms = 0.0, expected_active = True

    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1799.0, True),
        (1800.0, False),
        (4199.0, False),
    ])
    def test_javascript_live_import_maps_level_seventeen_smoker_phase(phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 17
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1050: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[1799.0-True]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.

```
phase_ms = 1799.0, expected_active = True

    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1799.0, True),
        (1800.0, False),
        (4199.0, False),
    ])
    def test_javascript_live_import_maps_level_seventeen_smoker_phase(phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 17
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1050: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[1800.0-False]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.

```
phase_ms = 1800.0, expected_active = False

    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1799.0, True),
        (1800.0, False),
        (4199.0, False),
    ])
    def test_javascript_live_import_maps_level_seventeen_smoker_phase(phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 17
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1050: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[4199.0-False]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.

```
phase_ms = 4199.0, expected_active = False

    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1799.0, True),
        (1800.0, False),
        (4199.0, False),
    ])
    def test_javascript_live_import_maps_level_seventeen_smoker_phase(phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 17
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript stage 17 is missing its pressureDepth snapshot; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1050: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_echo_phase_outside_period[3-void-tide]

- Where: `tests.test_javascript_live_import`
- Message: Failed: DID NOT RAISE <class 'ValueError'>

```
stage = 3, phase_id = 'void-tide'

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    def test_javascript_live_import_rejects_echo_phase_outside_period(stage, phase_id):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: 3600.0}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
    
>       with pytest.raises(ValueError, match="outside its authored period"):
E       Failed: DID NOT RAISE <class 'ValueError'>

tests/test_javascript_live_import.py:1110: Failed
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_echo_phase_outside_period[6-deep-pressure-pulse]

- Where: `tests.test_javascript_live_import`
- Message: Failed: DID NOT RAISE <class 'ValueError'>

```
stage = 6, phase_id = 'deep-pressure-pulse'

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    def test_javascript_live_import_rejects_echo_phase_outside_period(stage, phase_id):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: 3600.0}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
    
>       with pytest.raises(ValueError, match="outside its authored period"):
E       Failed: DID NOT RAISE <class 'ValueError'>

tests/test_javascript_live_import.py:1110: Failed
```

## Slowest tests

- 4.46s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.27s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.65s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.57s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.75s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

