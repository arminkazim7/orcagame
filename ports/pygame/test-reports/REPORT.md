# Orca Adventure Pygame port test report

- Generated: 2026-12-18T07:39:04+00:00
- Commit: `062b65a28bb6536efc1084aefffca05799994a00` (`main`)
- Commit subject: docs(port,editor): re-review against latest source; detail remaining implementation (PP-0/3/5/7, EP-6)
- Total: 1594  ·  passed 1569  ·  failed 25  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (25)

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unknown_projectile_owner_identity

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
def test_javascript_live_import_rejects_unknown_projectile_owner_identity():
        source = javascript_live_save()
        source["gameplayState"]["world"]["encounter"]["projectiles"] = [{
            "id": 82, "x": 620.0, "y": 260.0, "vx": -140.0, "vy": 25.0,
            "owner": "enemy", "ownerId": "missing-guardian", "damage": 1, "radius": 6.0,
            "gravity": 120.0, "color": "#ff6b6b", "ttl": 4.0,
        }]
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert "unknown firing entity" in note
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:303: AssertionError
```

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

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_derives_repeatable_rng_from_echo_snapshot

- Where: `tests.test_javascript_live_import`
- Message: ValueError: The JavaScript Echo snapshot has no imported bonus-campaign unlock evidence.

```
def test_javascript_live_import_derives_repeatable_rng_from_echo_snapshot():
        game = Game(bonus_stage=1, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 3
        world["bonusIndex"] = 1
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[0]
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        source.pop("checkpoint", None)
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_echo_boss(1, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
    
>       first, first_note = convert_javascript_live_save(copy.deepcopy(source), default_save())

tests/test_javascript_live_import.py:625: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

source = {'activePowerUp': 'double-shot', 'deathCount': 3, 'difficulty': 'hard', 'gameplayState': {'player': {'animationState':...e, ...}, 'playerCount': 1, 'world': {'bonusIndex': 1, 'cameraX': 0, 'collectibles': [], 'completed': False, ...}}, ...}
progress = {'badges': [], 'character': 'orca', 'completed_levels': [], 'control_bindings': {'player1': {'call_contact': 'b', 'cal...'down': 's', ...}, 'player2': {'call_contact': '3', 'call_pulse': '2', 'call_whistle': '1', 'down': 'down', ...}}, ...}

    def convert_javascript_live_save(source: str | dict[str, Any], progress: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
        """Return a validated Pygame resume snapshot and a user-facing conversion note.
    
        Profile-only or unsupported active JavaScript saves return (None, reason)
        so the caller can still import profile/progression. Malformed snapshots raise
        ValueError before persistent state is changed.
        """
        if isinstance(source, str):
            if len(source.encode("utf-8")) > MAX_GAMEPLAY_BYTES:
                raise ValueError("JavaScript save exceeds the 1 MB import limit.")
            try:
                data = json.loads(source)
            except json.JSONDecodeError as error:
                raise ValueError("Malformed JavaScript save JSON.") from error
        else:
            data = source
        if not isinstance(data, dict) or type(data.get("version")) is not int or data.get("version") not i
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_eighteen_pressure_depth_for_each_diver

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript pressure-depth state is outside Pygame survival limits; profile/progression imported only.

```
def test_javascript_live_import_maps_level_eighteen_pressure_depth_for_each_diver():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 18
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["pressureDepth"] = {
            "version": 1,
            "players": [
                {"playerIndex": 0, "exposure": 72.0, "graceRemainingMs": 0.0,
                 "damageCooldownMs": 1250.0, "warning": True},
                {"playerIndex": 1, "exposure": 100.0, "graceRemainingMs": 2500.0,
                 "damageCooldownMs": 0.0, "warning": True},
            ],
        }
        source["progression"]["unlockedLevels"] = [18]
        source.pop("checkpoint", None)
        source["gameplayState"]["playerCount"] = 2
        game = Game(18, coop=True)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript pressure-depth state is outside Pygame survival limits; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:741: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_two_school_anchor

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.

```
def test_javascript_live_import_maps_level_two_school_anchor():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[2]
        game = Game(2)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [{
            "id": "glowfish-school", "x": 460.0, "y": 340.0,
            "lureSatisfied": False,
        }]
        source["progression"]["unlockedLevels"] = [2]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:802: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unmapped_level_two_school_state[school1-lure-arrival]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'lure-arrival' in 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.'

```
school = {'id': 'glowfish-school', 'lureSatisfied': True, 'x': 460.0, 'y': 340.0}
expected = 'lure-arrival'

    @pytest.mark.parametrize("school,expected", [
        ({"id": "not-the-glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False}, "identity"),
        ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": True}, "lure-arrival"),
        ({"id": "glowfish-school", "x": 9000.0, "y": 340.0, "lureSatisfied": False}, "position"),
        ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False,
          "members": [{"id": "fish-1", "x": 460.0, "y": 340.0}]}, "member/scatter"),
    ])
    def test_javascript_live_import_rejects_unmapped_level_two_school_state(school, expected):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[2]
        game = Game(2)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [school]
        source["progression"]["unlockedLevels"] = [2]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert expected in note.lower()
E       AssertionError: assert 'lure-arrival' in 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.' = <built-in method lower of str object at 0x721ffd18eb80>()
E        +    where <built-in method lower of str object at 0x721ffd18eb80> = 'JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:831: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unmapped_level_two_school_state[school2-position]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'position' in 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.'

```
school = {'id': 'glowfish-school', 'lureSatisfied': False, 'x': 9000.0, 'y': 340.0}
expected = 'position'

    @pytest.mark.parametrize("school,expected", [
        ({"id": "not-the-glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False}, "identity"),
        ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": True}, "lure-arrival"),
        ({"id": "glowfish-school", "x": 9000.0, "y": 340.0, "lureSatisfied": False}, "position"),
        ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False,
          "members": [{"id": "fish-1", "x": 460.0, "y": 340.0}]}, "member/scatter"),
    ])
    def test_javascript_live_import_rejects_unmapped_level_two_school_state(school, expected):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[2]
        game = Game(2)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [school]
        source["progression"]["unlockedLevels"] = [2]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert expected in note.lower()
E       AssertionError: assert 'position' in 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.' = <built-in method lower of str object at 0x721ffd18c810>()
E        +    where <built-in method lower of str object at 0x721ffd18c810> = 'JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:831: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unmapped_level_two_school_state[school3-member/scatter]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'member/scatter' in 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.'

```
school = {'id': 'glowfish-school', 'lureSatisfied': False, 'members': [{'id': 'fish-1', 'x': 460.0, 'y': 340.0}], 'x': 460.0, ...}
expected = 'member/scatter'

    @pytest.mark.parametrize("school,expected", [
        ({"id": "not-the-glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False}, "identity"),
        ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": True}, "lure-arrival"),
        ({"id": "glowfish-school", "x": 9000.0, "y": 340.0, "lureSatisfied": False}, "position"),
        ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False,
          "members": [{"id": "fish-1", "x": 460.0, "y": 340.0}]}, "member/scatter"),
    ])
    def test_javascript_live_import_rejects_unmapped_level_two_school_state(school, expected):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[2]
        game = Game(2)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [school]
        source["progression"]["unlockedLevels"] = [2]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert expected in note.lower()
E       AssertionError: assert 'member/scatter' in 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.' = <built-in method lower of str object at 0x721ffd18eca0>()
E        +    where <built-in method lower of str object at 0x721ffd18eca0> = 'JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:831: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_campaign_companion_runtime[10-tangled-forest-kelp-sprite-heart-root-gate-None]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Invalid enemy encounter resume state.

```
level = 10, puzzle_id = 'tangled-forest', companion_id = 'kelp-sprite'
task_device = 'heart-root-gate', school = None

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device", "school"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate", None),
        (11, "spore-gardens", "spore-sprite", "central-bloom",
         {"id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False}),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch", None),
    ])
    def test_javascript_live_import_maps_campaign_companion_runtime(
        level, puzzle_id, companion_id, task_device, school
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "wait", "taskIndex": 0,
                "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
            }
        }
        if school is not None:
            world["puzzle"]["schools"] = [school]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
        assert resume["companion_state"] == {
            "id": companion_id, "x": 510.0, "y": 260.0, "mode": "wait",
            "task_index": 0, "owner_index": 0, "wait_x": 520.0, "wait_y": 270.0,
        }
        assert resume["puzzle_state"]["companion_wait_position"] == [520.0, 270.0]
        if school is not None:
            assert resume["puzzle_state"]["school_x"] == school["x"]
    
        restored_game = Game(level)
>       restore_game(restored_game, resume)

tests/test_javascript_live_import.py:875: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/resume_data.py:518: in restore_game
    game.walkers.restore_resume_state(data["encounters"]["walkers"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.enemies.WalkerSystem object at 0x7220002f06e0>
data = {'difficulty': 'hard', 'en
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_campaign_companion_runtime[11-spore-gardens-spore-sprite-central-bloom-school1]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Invalid enemy encounter resume state.

```
level = 11, puzzle_id = 'spore-gardens', companion_id = 'spore-sprite'
task_device = 'central-bloom'
school = {'id': 'spore-glowfish', 'lureSatisfied': False, 'x': 410.0, 'y': 285.0}

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device", "school"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate", None),
        (11, "spore-gardens", "spore-sprite", "central-bloom",
         {"id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False}),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch", None),
    ])
    def test_javascript_live_import_maps_campaign_companion_runtime(
        level, puzzle_id, companion_id, task_device, school
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "wait", "taskIndex": 0,
                "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
            }
        }
        if school is not None:
            world["puzzle"]["schools"] = [school]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
        assert resume["companion_state"] == {
            "id": companion_id, "x": 510.0, "y": 260.0, "mode": "wait",
            "task_index": 0, "owner_index": 0, "wait_x": 520.0, "wait_y": 270.0,
        }
        assert resume["puzzle_state"]["companion_wait_position"] == [520.0, 270.0]
        if school is not None:
            assert resume["puzzle_state"]["school_x"] == school["x"]
    
        restored_game = Game(level)
>       restore_game(restored_game, resume)

tests/test_javascript_live_import.py:875: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/resume_data.py:518: in restore_game
    game.walkers.restore_resume_state(data["encounters"]["walkers"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.enemies.WalkerS
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_campaign_companion_runtime[12-kelp-cathedral-cathedral-sprite-root-current-switch-None]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Invalid enemy encounter resume state.

```
level = 12, puzzle_id = 'kelp-cathedral', companion_id = 'cathedral-sprite'
task_device = 'root-current-switch', school = None

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device", "school"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate", None),
        (11, "spore-gardens", "spore-sprite", "central-bloom",
         {"id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False}),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch", None),
    ])
    def test_javascript_live_import_maps_campaign_companion_runtime(
        level, puzzle_id, companion_id, task_device, school
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "wait", "taskIndex": 0,
                "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
            }
        }
        if school is not None:
            world["puzzle"]["schools"] = [school]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
        assert resume["companion_state"] == {
            "id": companion_id, "x": 510.0, "y": 260.0, "mode": "wait",
            "task_index": 0, "owner_index": 0, "wait_x": 520.0, "wait_y": 270.0,
        }
        assert resume["puzzle_state"]["companion_wait_position"] == [520.0, 270.0]
        if school is not None:
            assert resume["puzzle_state"]["school_x"] == school["x"]
    
        restored_game = Game(level)
>       restore_game(restored_game, resume)

tests/test_javascript_live_import.py:875: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/resume_data.py:518: in restore_game
    game.walkers.restore_resume_state(data["encounters"]["walkers"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.enemies.WalkerSystem object at 0x722000034950>
data = {'difficulty': 'h
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_level_two_predator_prey_checkpoint

- Where: `tests.test_javascript_live_import`
- Message: assert None is not None

```
def test_javascript_live_import_restores_level_two_predator_prey_checkpoint():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[2]
        game = Game(2)
        runtime = game.puzzle.predator_prey_runtime
>       assert runtime is not None
E       assert None is not None

tests/test_javascript_live_import.py:1014: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[0.0-True]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.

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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1062: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[1799.0-True]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.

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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1062: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[1800.0-False]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.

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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1062: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[4199.0-False]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.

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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 17; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1062: AssertionError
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

tests/test_javascript_live_import.py:1122: Failed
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

tests/test_javascript_live_import.py:1122: Failed
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_level_seventeen_phase_outside_period

- Where: `tests.test_javascript_live_import`
- Message: Failed: DID NOT RAISE <class 'ValueError'>

```
def test_javascript_live_import_rejects_level_seventeen_phase_outside_period():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 17
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["puzzle"]["phases"] = {"smoker-pulse": 4200.0}
        game = Game(17)
        _prime_puzzle_from_pygame(source, game)
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
>       with pytest.raises(ValueError, match="outside its authored period"):
E       Failed: DID NOT RAISE <class 'ValueError'>

tests/test_javascript_live_import.py:1137: Failed
```

## Slowest tests

- 5.15s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.56s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.74s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.59s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.85s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

