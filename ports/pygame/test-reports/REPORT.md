# Orca Adventure Pygame port test report

- Generated: 2026-12-18T08:11:50+00:00
- Commit: `7aa5eb468e06eca052700312bfd006412f1ee23c` (`main`)
- Commit subject: Merge pull request #239 from testuserforme123777-byte/fix/pygame-latest-test-report
- Total: 1594  ·  passed 1503  ·  failed 91  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (91)

### FAILED: tests.test_javascript_live_import :: test_javascript_live_snapshot_converts_supported_player_and_puzzle_state

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_snapshot_converts_supported_player_and_puzzle_state():
        source = javascript_live_save()
        progress = default_save()
        progress["badges"] = [1]
    
>       resume, note = convert_javascript_live_save(source, progress)

tests/test_javascript_live_import.py:148: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e753159d0>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_coop_only_with_both_actor_snapshots

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_restores_coop_only_with_both_actor_snapshots():
        source = javascript_live_save()
        source["gameplayState"]["playerCount"] = 2
        source["gameplayState"]["coop"] = True
        source["gameplayState"]["partner"] = {
            "x": 660.0, "y": 282.0, "vx": -12.0, "vy": 4.0,
            "grounded": True, "facing": "right",
            "characterType": "raccoon", "animationState": "swim",
        }
    
>       resume, note = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:214: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e75a1be30>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_recreates_and_aligns_unsaved_source_coop_partner

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_recreates_and_aligns_unsaved_source_coop_partner():
        source = javascript_live_save()
        source["gameplayState"]["playerCount"] = 2
    
>       resume, note = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:228: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e72470290>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_regular_enemy_entity_by_authored_type_and_state

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_restores_regular_enemy_entity_by_authored_type_and_state():
        game = Game(level_number=1, difficulty="hard")
        assert game.walkers.enemies
        source = javascript_live_save()
        source["gameplayState"]["world"]["encounter"]["enemies"] = [
            _js_enemy(game.walkers.enemies[0])
        ]
    
>       resume, note = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:257: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e72472b40>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_player_and_enemy_projectiles

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_restores_player_and_enemy_projectiles():
        source = javascript_live_save()
        source["gameplayState"]["world"]["encounter"]["projectiles"] = [
            {
                "id": 81, "x": 450.0, "y": 240.0, "vx": 190.0, "vy": -25.0,
                "owner": "player", "damage": 2, "radius": 5.0,
                "gravity": 0.0, "color": "#ffe066", "ttl": 3.0,
            },
            {
                "id": 82, "x": 620.0, "y": 260.0, "vx": -140.0, "vy": 25.0,
                "owner": "enemy", "damage": 1, "radius": 6.0,
                "gravity": 120.0, "color": "#ff6b6b", "ttl": 4.0,
            },
        ]
    
>       resume, _ = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:283: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e7244adb0>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unknown_projectile_owner_identity

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_rejects_unknown_projectile_owner_identity():
        source = javascript_live_save()
        source["gameplayState"]["world"]["encounter"]["projectiles"] = [{
            "id": 82, "x": 620.0, "y": 260.0, "vx": -140.0, "vy": 25.0,
            "owner": "enemy", "ownerId": "missing-guardian", "damage": 1, "radius": 6.0,
            "gravity": 120.0, "color": "#ff6b6b", "ttl": 4.0,
        }]
    
>       resume, note = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:300: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e72665a30>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_routes_explicit_hostile_projectile_owners

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.

```
def test_javascript_live_import_routes_explicit_hostile_projectile_owners():
        game = Game(level_number=3, difficulty="easy")
        source = javascript_live_save()
        source["difficulty"] = "easy"
        world = source["gameplayState"]["world"]
        world["level"] = 3
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[2]
        _prime_puzzle_from_pygame(source, game)
        source.pop("checkpoint", None)
        enemy = _js_enemy(game.walkers.enemies[0])
        enemy.update({"id": 73, "type": "shooter", "fireCooldown": 2.0, "fireTimer": 1.0, "range": 360.0})
        world["encounter"]["enemies"] = [enemy]
        boss = game.bosses.spawn(game.world.boss_id, game.difficulty, game.boss_arena)
        world["encounter"]["bosses"] = [_js_campaign_boss(boss)]
        world["encounter"]["activeBossId"] = boss.id
        world["encounter"]["projectiles"] = [
            {"id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
             "owner": "enemy", "ownerId": 73, "damage": 1, "radius": 5.0,
             "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0},
            {"id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
             "owner": "enemy", "ownerId": boss.id, "damage": 1, "radius": 6.0,
             "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0},
        ]
        source["progression"]["unlockedLevels"] = [3]
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:333: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_regular_guardian_snapshot

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.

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
        world["puzzle"]["id"] = "heart-of-the-reef"
        _prime_puzzle_from_pygame(source, game)
        world["encounter"]["bosses"] = [_js_campaign_boss(game.bosses.boss)]
        world["encounter"]["activeBossId"] = game.bosses.boss.id
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:362: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_normalizes_legacy_encounters_and_boss_ids[1-1]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.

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
        world["puzzle"]["id"] = "heart-of-the-reef"
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_campaign_boss(game.bosses.boss)
        boss_state["id"] = "boss-w1"
        boss_state.pop("bonus", None)
        encounter = world["encounter"]
        encounter["schemaVersion"] = encounter_version
        encounter["bosses"] = [boss_state]
        encounter.pop("activeBossId", None)
        encounter["activeBossWorld"] = 1
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:391: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_normalizes_legacy_encounters_and_boss_ids[2-2]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.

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
        world["puzzle"]["id"] = "heart-of-the-reef"
        _prime_puzzle_from_pygame(source, game)
        boss_state = _js_campaign_boss(game.bosses.boss)
        boss_state["id"] = "boss-w1"
        boss_state.pop("bonus", None)
        encounter = world["encounter"]
        encounter["schemaVersion"] = encounter_version
        encounter["bosses"] = [boss_state]
        encounter.pop("activeBossId", None)
        encounter["activeBossWorld"] = 1
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 3; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:391: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_progressed_puzzle_states_by_device_id

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_restores_progressed_puzzle_states_by_device_id():
        source = javascript_live_save()
        source["gameplayState"]["world"]["puzzle"]["states"]["outer-bud"] = True
    
>       resume, _ = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:411: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e7532d220>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unknown_puzzle_device_ids

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_rejects_unknown_puzzle_device_ids():
        source = javascript_live_save()
        source["gameplayState"]["world"]["puzzle"]["states"]["unmapped-device"] = True
    
>       resume, note = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:421: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e7244a240>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_unmapped_dynamic_puzzle_objects

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_rejects_unmapped_dynamic_puzzle_objects():
        source = javascript_live_save()
        source["gameplayState"]["world"]["puzzle"]["objects"] = {"pearl-shell": {"x": 2, "y": 3}}
    
>       resume, note = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:431: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e72448e90>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_mismatched_puzzle_identity

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
def test_javascript_live_import_rejects_mismatched_puzzle_identity():
        source = javascript_live_save()
        source["gameplayState"]["world"]["puzzle"]["id"] = "anemone-gardens"
    
>       resume, note = convert_javascript_live_save(source, default_save())

tests/test_javascript_live_import.py:474: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e7244b8f0>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'anemone-gardens', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[1]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
level = 1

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
    
>       resume, note = convert_javascript_live_save(source, progress)

tests/test_javascript_live_import.py:516: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e72449c40>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'living-reef', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
            else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
>           else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:335: KeyError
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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[3]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 3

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[4]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 4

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[5]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 5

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[6]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 6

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[7]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 7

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[8]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 8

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[9]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 9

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[13]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 13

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[14]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 14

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[15]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 15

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[19]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 19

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[20]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 20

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

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[21]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
level = 21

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

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[1]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
stage = 1

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
>       resume, note = convert_javascript_live_save(source, progress)

tests/test_javascript_live_import.py:539: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e75a2e540>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'echo-tidal-chorus', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
>           else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
            else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:334: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[2]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 2

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:541: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[3]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 3

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:541: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[4]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 4

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:541: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[5]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 5

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:541: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[6]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 6

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:541: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[7]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 7

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        target_game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, target_game)
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:541: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[1]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

```
stage = 1

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        # The fixture starts at campaign level 1; an Echo snapshot must not carry
        # its level-1 checkpoint into a different stage.
        source.pop("checkpoint", None)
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
    
>       resume, note = convert_javascript_live_save(source, progress)

tests/test_javascript_live_import.py:603: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e754fe750>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'echo-tidal-chorus', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
   
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[2]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 23; profile/progression imported only.

```
stage = 2

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        # The fixture starts at campaign level 1; an Echo snapshot must not carry
        # its level-1 checkpoint into a different stage.
        source.pop("checkpoint", None)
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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 23; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:605: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[3]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.

```
stage = 3

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        # The fixture starts at campaign level 1; an Echo snapshot must not carry
        # its level-1 checkpoint into a different stage.
        source.pop("checkpoint", None)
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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:605: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[4]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 25; profile/progression imported only.

```
stage = 4

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        # The fixture starts at campaign level 1; an Echo snapshot must not carry
        # its level-1 checkpoint into a different stage.
        source.pop("checkpoint", None)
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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 25; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:605: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[5]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 26; profile/progression imported only.

```
stage = 5

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        # The fixture starts at campaign level 1; an Echo snapshot must not carry
        # its level-1 checkpoint into a different stage.
        source.pop("checkpoint", None)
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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 26; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:605: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[6]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.

```
stage = 6

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        # The fixture starts at campaign level 1; an Echo snapshot must not carry
        # its level-1 checkpoint into a different stage.
        source.pop("checkpoint", None)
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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:605: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_and_convergence_guardians[7]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 28; profile/progression imported only.

```
stage = 7

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        # The fixture starts at campaign level 1; an Echo snapshot must not carry
        # its level-1 checkpoint into a different stage.
        source.pop("checkpoint", None)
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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 28; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:605: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_derives_repeatable_rng_from_echo_snapshot

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 0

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
orca_game/javascript_live_import.py:1417: in convert_javascript_live_save
    puzzle_error = _map_puzzle_state(game, world.get("puzzle"))
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

game = <orca_game.game.Game object at 0x765e724484a0>
puzzle = {'companions': {}, 'completed': False, 'iceFloeAngles': {}, 'id': 'echo-tidal-chorus', ...}

    def _map_puzzle_state(game: Game, puzzle: Any) -> str | None:
        expected_puzzle_id = (
            FINAL_PUZZLE_ID if game.bonus_stage == 8
>           else ECHO_PUZZLE_IDS[game.bonus_stage - 1] if game.bonus_stage is not None
            else CAMPAIGN_PUZZLE_IDS[game.world.number - 1]
        )
E       KeyError: 0

orca_game/javascript_live_import.py:334: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_arctic_breath_timers_for_each_diver

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 13; profile/progression imported only.

```
def test_javascript_live_import_maps_arctic_breath_timers_for_each_diver():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 13
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[12]
        world["breath"] = {
            "version": 1,
            "players": [
                {"playerIndex": 0, "air": 42.0, "graceRemainingMs": 0.0,
                 "damageCooldownMs": 1250.0, "warning": True},
            ],
        }
        source["progression"]["unlockedLevels"] = [13]
        source.pop("checkpoint", None)
        game = Game(13)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 13; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:660: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_norn_shade_recordings

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 19; profile/progression imported only.

```
def test_javascript_live_import_maps_norn_shade_recordings():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 19
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[18]
        world["shadeTraces"] = [
            {"version": 1, "frames": [
                {"t": 0.0, "x": 1000.0, "y": 220.0, "w": 42.0, "h": 42.0,
                 "interactDeviceId": None},
                {"t": 50.0, "x": 1050.0, "y": 225.0, "w": 42.0, "h": 42.0,
                 "interactDeviceId": "shade-memory-sigil"},
            ]},
            None,
        ]
        source["progression"]["unlockedLevels"] = [19]
        source.pop("checkpoint", None)
        game = Game(19)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 19; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:688: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_norn_shade_recording_safely

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'Norn shade trace is invalid' in 'JavaScript puzzle identity or state does not match stage 19; profile/progression imported only.'

```
def test_javascript_live_import_rejects_invalid_norn_shade_recording_safely():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 19
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[18]
        world["shadeTraces"] = [
            {"version": 1, "frames": [
                {"t": 0.0, "x": 1000.0, "y": 220.0, "w": 42.0, "h": 42.0,
                 "interactDeviceId": "not-an-authored-device"},
                {"t": 50.0, "x": 1050.0, "y": 225.0, "w": 42.0, "h": 42.0,
                 "interactDeviceId": None},
            ]},
            None,
        ]
        source["progression"]["unlockedLevels"] = [19]
        source.pop("checkpoint", None)
        game = Game(19)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "Norn shade trace is invalid" in note
E       AssertionError: assert 'Norn shade trace is invalid' in 'JavaScript puzzle identity or state does not match stage 19; profile/progression imported only.'

tests/test_javascript_live_import.py:715: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_eighteen_pressure_depth_for_each_diver

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.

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
E       AssertionError: JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:741: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_pressure_depth_without_resume[exposure-101.0]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

```
field = 'exposure', value = 101.0

    @pytest.mark.parametrize("field,value", [
        ("exposure", 101.0),
        ("graceRemainingMs", 6000.0),
        ("damageCooldownMs", 3000.0),
        ("warning", False),
    ])
    def test_javascript_live_import_rejects_invalid_pressure_depth_without_resume(field, value):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 18
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["pressureDepth"] = {
            "version": 1,
            "players": [
                {"playerIndex": 0, "exposure": 72.0, "graceRemainingMs": 0.0,
                 "damageCooldownMs": 1250.0, "warning": True},
            ],
        }
        world["pressureDepth"]["players"][0][field] = value
        source["progression"]["unlockedLevels"] = [18]
        source.pop("checkpoint", None)
        game = Game(18)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "pressure-depth" in note
E       AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

tests/test_javascript_live_import.py:779: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_pressure_depth_without_resume[graceRemainingMs-6000.0]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

```
field = 'graceRemainingMs', value = 6000.0

    @pytest.mark.parametrize("field,value", [
        ("exposure", 101.0),
        ("graceRemainingMs", 6000.0),
        ("damageCooldownMs", 3000.0),
        ("warning", False),
    ])
    def test_javascript_live_import_rejects_invalid_pressure_depth_without_resume(field, value):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 18
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["pressureDepth"] = {
            "version": 1,
            "players": [
                {"playerIndex": 0, "exposure": 72.0, "graceRemainingMs": 0.0,
                 "damageCooldownMs": 1250.0, "warning": True},
            ],
        }
        world["pressureDepth"]["players"][0][field] = value
        source["progression"]["unlockedLevels"] = [18]
        source.pop("checkpoint", None)
        game = Game(18)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "pressure-depth" in note
E       AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

tests/test_javascript_live_import.py:779: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_pressure_depth_without_resume[damageCooldownMs-3000.0]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

```
field = 'damageCooldownMs', value = 3000.0

    @pytest.mark.parametrize("field,value", [
        ("exposure", 101.0),
        ("graceRemainingMs", 6000.0),
        ("damageCooldownMs", 3000.0),
        ("warning", False),
    ])
    def test_javascript_live_import_rejects_invalid_pressure_depth_without_resume(field, value):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 18
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["pressureDepth"] = {
            "version": 1,
            "players": [
                {"playerIndex": 0, "exposure": 72.0, "graceRemainingMs": 0.0,
                 "damageCooldownMs": 1250.0, "warning": True},
            ],
        }
        world["pressureDepth"]["players"][0][field] = value
        source["progression"]["unlockedLevels"] = [18]
        source.pop("checkpoint", None)
        game = Game(18)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "pressure-depth" in note
E       AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

tests/test_javascript_live_import.py:779: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_pressure_depth_without_resume[warning-False]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

```
field = 'warning', value = False

    @pytest.mark.parametrize("field,value", [
        ("exposure", 101.0),
        ("graceRemainingMs", 6000.0),
        ("damageCooldownMs", 3000.0),
        ("warning", False),
    ])
    def test_javascript_live_import_rejects_invalid_pressure_depth_without_resume(field, value):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 18
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
        world["pressureDepth"] = {
            "version": 1,
            "players": [
                {"playerIndex": 0, "exposure": 72.0, "graceRemainingMs": 0.0,
                 "damageCooldownMs": 1250.0, "warning": True},
            ],
        }
        world["pressureDepth"]["players"][0][field] = value
        source["progression"]["unlockedLevels"] = [18]
        source.pop("checkpoint", None)
        game = Game(18)
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "pressure-depth" in note
E       AssertionError: assert 'pressure-depth' in 'JavaScript puzzle identity or state does not match stage 18; profile/progression imported only.'

tests/test_javascript_live_import.py:779: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_two_school_anchor

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.

```
def test_javascript_live_import_maps_level_two_school_anchor():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[1]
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
E        +  where 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.' = <built-in method lower of str object at 0x765e728101e0>()
E        +    where <built-in method lower of str object at 0x765e728101e0> = 'JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.'.lower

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
E        +  where 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.' = <built-in method lower of str object at 0x765e752c9740>()
E        +    where <built-in method lower of str object at 0x765e752c9740> = 'JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.'.lower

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
E        +  where 'javascript puzzle identity or state does not match stage 2; profile/progression imported only.' = <built-in method lower of str object at 0x765e752cbcf0>()
E        +    where <built-in method lower of str object at 0x765e752cbcf0> = 'JavaScript puzzle identity or state does not match stage 2; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:831: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_campaign_companion_runtime[10-tangled-forest-kelp-sprite-heart-root-gate-None]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.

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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:865: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_campaign_companion_runtime[11-spore-gardens-spore-sprite-central-bloom-school1]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 11; profile/progression imported only.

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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 11; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:865: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_campaign_companion_runtime[12-kelp-cathedral-cathedral-sprite-root-current-switch-None]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 12; profile/progression imported only.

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
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 12; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:865: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_campaign_companion_checkpoint[10-tangled-forest-kelp-sprite-heart-root-gate]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'companion mode' in 'javascript puzzle identity or state does not match stage 10; profile/progression imported only.'

```
level = 10, puzzle_id = 'tangled-forest', companion_id = 'kelp-sprite'
task_device = 'heart-root-gate'

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate"),
        (11, "spore-gardens", "spore-sprite", "central-bloom"),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch"),
    ])
    def test_javascript_live_import_rejects_invalid_campaign_companion_checkpoint(
        level, puzzle_id, companion_id, task_device
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "teleport", "taskIndex": 0,
                "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
            }
        }
        if level == 11:
            world["puzzle"]["schools"] = [{
                "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
            }]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "companion mode" in note.lower()
E       AssertionError: assert 'companion mode' in 'javascript puzzle identity or state does not match stage 10; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 10; profile/progression imported only.' = <built-in method lower of str object at 0x765e752c9230>()
E        +    where <built-in method lower of str object at 0x765e752c9230> = 'JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:913: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_campaign_companion_checkpoint[11-spore-gardens-spore-sprite-central-bloom]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'companion mode' in 'javascript puzzle identity or state does not match stage 11; profile/progression imported only.'

```
level = 11, puzzle_id = 'spore-gardens', companion_id = 'spore-sprite'
task_device = 'central-bloom'

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate"),
        (11, "spore-gardens", "spore-sprite", "central-bloom"),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch"),
    ])
    def test_javascript_live_import_rejects_invalid_campaign_companion_checkpoint(
        level, puzzle_id, companion_id, task_device
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "teleport", "taskIndex": 0,
                "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
            }
        }
        if level == 11:
            world["puzzle"]["schools"] = [{
                "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
            }]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "companion mode" in note.lower()
E       AssertionError: assert 'companion mode' in 'javascript puzzle identity or state does not match stage 11; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 11; profile/progression imported only.' = <built-in method lower of str object at 0x765e752c9110>()
E        +    where <built-in method lower of str object at 0x765e752c9110> = 'JavaScript puzzle identity or state does not match stage 11; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:913: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_invalid_campaign_companion_checkpoint[12-kelp-cathedral-cathedral-sprite-root-current-switch]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'companion mode' in 'javascript puzzle identity or state does not match stage 12; profile/progression imported only.'

```
level = 12, puzzle_id = 'kelp-cathedral', companion_id = 'cathedral-sprite'
task_device = 'root-current-switch'

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate"),
        (11, "spore-gardens", "spore-sprite", "central-bloom"),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch"),
    ])
    def test_javascript_live_import_rejects_invalid_campaign_companion_checkpoint(
        level, puzzle_id, companion_id, task_device
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "teleport", "taskIndex": 0,
                "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
            }
        }
        if level == 11:
            world["puzzle"]["schools"] = [{
                "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
            }]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "companion mode" in note.lower()
E       AssertionError: assert 'companion mode' in 'javascript puzzle identity or state does not match stage 12; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 12; profile/progression imported only.' = <built-in method lower of str object at 0x765e752ca0d0>()
E        +    where <built-in method lower of str object at 0x765e752ca0d0> = 'JavaScript puzzle identity or state does not match stage 12; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:913: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_preserves_companion_player_two_ownership

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.

```
def test_javascript_live_import_preserves_companion_player_two_ownership():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 10
        world["puzzle"]["id"] = "tangled-forest"
        source["gameplayState"]["playerCount"] = 2
        game = Game(10, coop=True)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["companions"] = {
            "kelp-sprite": {
                "x": 510.0, "y": 260.0, "mode": "follow", "taskIndex": 0,
                "ownerIndex": 1, "waitX": 510.0, "waitY": 260.0,
            }
        }
        source["progression"]["currentLevel"] = 10
        source["progression"]["unlockedLevels"] = [10]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:938: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_missing_campaign_companion_checkpoint[10-tangled-forest]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'companion checkpoint is missing' in 'javascript puzzle identity or state does not match stage 10; profile/progression imported only.'

```
level = 10, puzzle_id = 'tangled-forest'

    @pytest.mark.parametrize(("level", "puzzle_id"), [
        (10, "tangled-forest"),
        (11, "spore-gardens"),
        (12, "kelp-cathedral"),
    ])
    def test_javascript_live_import_rejects_missing_campaign_companion_checkpoint(level, puzzle_id):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        if level == 11:
            world["puzzle"]["schools"] = [{
                "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
            }]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "companion checkpoint is missing" in note.lower()
E       AssertionError: assert 'companion checkpoint is missing' in 'javascript puzzle identity or state does not match stage 10; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 10; profile/progression imported only.' = <built-in method lower of str object at 0x765e752ca1f0>()
E        +    where <built-in method lower of str object at 0x765e752ca1f0> = 'JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:967: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_missing_campaign_companion_checkpoint[11-spore-gardens]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'companion checkpoint is missing' in 'javascript puzzle identity or state does not match stage 11; profile/progression imported only.'

```
level = 11, puzzle_id = 'spore-gardens'

    @pytest.mark.parametrize(("level", "puzzle_id"), [
        (10, "tangled-forest"),
        (11, "spore-gardens"),
        (12, "kelp-cathedral"),
    ])
    def test_javascript_live_import_rejects_missing_campaign_companion_checkpoint(level, puzzle_id):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        if level == 11:
            world["puzzle"]["schools"] = [{
                "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
            }]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "companion checkpoint is missing" in note.lower()
E       AssertionError: assert 'companion checkpoint is missing' in 'javascript puzzle identity or state does not match stage 11; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 11; profile/progression imported only.' = <built-in method lower of str object at 0x765e752ca940>()
E        +    where <built-in method lower of str object at 0x765e752ca940> = 'JavaScript puzzle identity or state does not match stage 11; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:967: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_rejects_missing_campaign_companion_checkpoint[12-kelp-cathedral]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'companion checkpoint is missing' in 'javascript puzzle identity or state does not match stage 12; profile/progression imported only.'

```
level = 12, puzzle_id = 'kelp-cathedral'

    @pytest.mark.parametrize(("level", "puzzle_id"), [
        (10, "tangled-forest"),
        (11, "spore-gardens"),
        (12, "kelp-cathedral"),
    ])
    def test_javascript_live_import_rejects_missing_campaign_companion_checkpoint(level, puzzle_id):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        if level == 11:
            world["puzzle"]["schools"] = [{
                "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
            }]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert resume is None
>       assert "companion checkpoint is missing" in note.lower()
E       AssertionError: assert 'companion checkpoint is missing' in 'javascript puzzle identity or state does not match stage 12; profile/progression imported only.'
E        +  where 'javascript puzzle identity or state does not match stage 12; profile/progression imported only.' = <built-in method lower of str object at 0x765e72812ee0>()
E        +    where <built-in method lower of str object at 0x765e72812ee0> = 'JavaScript puzzle identity or state does not match stage 12; profile/progression imported only.'.lower

tests/test_javascript_live_import.py:967: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_completed_companion_task_cursor[10-tangled-forest-kelp-sprite-heart-root-gate-None]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.

```
level = 10, puzzle_id = 'tangled-forest', companion_id = 'kelp-sprite'
task_device = 'heart-root-gate', school = None

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device", "school"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate", None),
        (11, "spore-gardens", "spore-sprite", "central-bloom",
         {"id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False}),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch", None),
    ])
    def test_javascript_live_import_maps_completed_companion_task_cursor(
        level, puzzle_id, companion_id, task_device, school
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["states"][task_device] = True
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "follow", "taskIndex": 1,
                "ownerIndex": 0, "waitX": 510.0, "waitY": 260.0,
            }
        }
        if school is not None:
            world["puzzle"]["schools"] = [school]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 10; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1002: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_completed_companion_task_cursor[11-spore-gardens-spore-sprite-central-bloom-school1]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 11; profile/progression imported only.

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
    def test_javascript_live_import_maps_completed_companion_task_cursor(
        level, puzzle_id, companion_id, task_device, school
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["states"][task_device] = True
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "follow", "taskIndex": 1,
                "ownerIndex": 0, "waitX": 510.0, "waitY": 260.0,
            }
        }
        if school is not None:
            world["puzzle"]["schools"] = [school]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 11; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1002: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_completed_companion_task_cursor[12-kelp-cathedral-cathedral-sprite-root-current-switch-None]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 12; profile/progression imported only.

```
level = 12, puzzle_id = 'kelp-cathedral', companion_id = 'cathedral-sprite'
task_device = 'root-current-switch', school = None

    @pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device", "school"), [
        (10, "tangled-forest", "kelp-sprite", "heart-root-gate", None),
        (11, "spore-gardens", "spore-sprite", "central-bloom",
         {"id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False}),
        (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch", None),
    ])
    def test_javascript_live_import_maps_completed_companion_task_cursor(
        level, puzzle_id, companion_id, task_device, school
    ):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = level
        world["puzzle"]["id"] = puzzle_id
        game = Game(level)
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["states"][task_device] = True
        world["puzzle"]["companions"] = {
            companion_id: {
                "x": 510.0, "y": 260.0, "mode": "follow", "taskIndex": 1,
                "ownerIndex": 0, "waitX": 510.0, "waitY": 260.0,
            }
        }
        if school is not None:
            world["puzzle"]["schools"] = [school]
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 12; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1002: AssertionError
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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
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
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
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

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[0.0-True-3-void-tide]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.

```
stage = 3, phase_id = 'void-tide', phase_ms = 0.0, expected_active = True

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[0.0-True-6-deep-pressure-pulse]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.

```
stage = 6, phase_id = 'deep-pressure-pulse', phase_ms = 0.0
expected_active = True

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[1399.0-True-3-void-tide]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.

```
stage = 3, phase_id = 'void-tide', phase_ms = 1399.0, expected_active = True

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[1399.0-True-6-deep-pressure-pulse]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.

```
stage = 6, phase_id = 'deep-pressure-pulse', phase_ms = 1399.0
expected_active = True

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[1450.0-False-3-void-tide]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.

```
stage = 3, phase_id = 'void-tide', phase_ms = 1450.0, expected_active = False

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[1450.0-False-6-deep-pressure-pulse]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.

```
stage = 6, phase_id = 'deep-pressure-pulse', phase_ms = 1450.0
expected_active = False

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[3599.0-False-3-void-tide]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.

```
stage = 3, phase_id = 'void-tide', phase_ms = 3599.0, expected_active = False

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 24; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_echo_puzzle_phase[3599.0-False-6-deep-pressure-pulse]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.

```
stage = 6, phase_id = 'deep-pressure-pulse', phase_ms = 3599.0
expected_active = False

    @pytest.mark.parametrize(("stage", "phase_id"), [
        (3, "void-tide"),
        (6, "deep-pressure-pulse"),
    ])
    @pytest.mark.parametrize(("phase_ms", "expected_active"), [
        (0.0, True),
        (1399.0, True),
        (1450.0, False),
        (3599.0, False),
    ])
    def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        world["puzzle"]["phases"] = {phase_id: phase_ms}
        source.pop("checkpoint", None)
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        game = Game(bonus_stage=stage, difficulty="hard")
        _prime_puzzle_from_pygame(source, game)
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, ""), note
E       AssertionError: JavaScript puzzle identity or state does not match stage 27; profile/progression imported only.
E       assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:1095: AssertionError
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

- 4.11s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.12s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.41s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.38s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.68s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

