# Orca Adventure Pygame port test report

- Generated: 2026-12-18T09:27:25+00:00
- Commit: `15c475a967c6d80402c1cbd378f8aa78b05f159e` (`main`)
- Commit subject: Merge pull request #242 from testuserforme123777-byte/fix/pygame-echo-enemy-resume-parity
- Total: 1618  ·  passed 1604  ·  failed 14  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (14)

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[1]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert {'difficulty'...0, ...}], ...} == {'difficulty'...0, ...}], ...}

```
stage = 1

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
        assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[2]

- Where: `tests.test_javascript_live_import`
- Message: assert 6 == 3

```
stage = 2

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
>       assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[3]

- Where: `tests.test_javascript_live_import`
- Message: assert 9 == 3

```
stage = 3

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
>       assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[4]

- Where: `tests.test_javascript_live_import`
- Message: assert 12 == 3

```
stage = 4

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
>       assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[5]

- Where: `tests.test_javascript_live_import`
- Message: assert 15 == 3

```
stage = 5

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
>       assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[6]

- Where: `tests.test_javascript_live_import`
- Message: assert 18 == 3

```
stage = 6

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
>       assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[7]

- Where: `tests.test_javascript_live_import`
- Message: assert 21 == 3

```
stage = 7

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
>       assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles[8]

- Where: `tests.test_javascript_live_import`
- Message: assert 21 == 3

```
stage = 8

    @pytest.mark.parametrize("stage", range(1, 9))
    def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
        game = Game(bonus_stage=stage, difficulty="hard")
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3 if stage < 8 else 21
        world["bonusIndex"] = stage if stage < 8 else None
        if stage == 8:
            world["finalStage"] = True
            world.pop("bonusIndex", None)
            source["progression"]["completedBonusLevels"] = list(range(1, 8))
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            progress = default_save()
            progress["badges"] = list(range(1, 22))
            progress["echo_cleared"] = list(range(1, 8))
        else:
            world.pop("finalStage", None)
            progress = default_save()
            progress["badges"] = list(range(1, 22))
        world["puzzle"]["id"] = (
            "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
        )
        source.pop("checkpoint", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        _prime_puzzle_from_pygame(source, game)
    
        enemy = game.walkers.enemies[0]
        source_enemy = _js_enemy(enemy)
        world["encounter"]["enemies"] = [source_enemy]
        boss_state = _js_echo_boss(stage, game)
        world["encounter"]["bosses"] = [boss_state]
        world["encounter"]["activeBossId"] = boss_state["id"]
        world["encounter"]["projectiles"] = [
            {
                "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
                "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
            },
            {
                "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
                "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
                "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
            },
        ]
    
        resume, note = convert_javascript_live_save(source, progress)
    
        assert validate_resume(resume) == (True, ""), note
        assert len(resume["echo_walkers"]["enemies"]) == 1
>       assert resume["echo_walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_authored_anchor_school_and_checkpoint[1-None-reef-companion-school-740.0-318.0]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Invalid enemy encounter resume state.

```
level = 1, bonus_stage = None, school_id = 'reef-companion-school', x = 740.0
y = 318.0

    @pytest.mark.parametrize(("level", "bonus_stage", "school_id", "x", "y"), [
        (1, None, "reef-companion-school", 740.0, 318.0),
        (3, None, "reef-heart-companion-school", 910.0, 210.0),
        (None, 1, "tidal-chorus-school", 390.0, 290.0),
        (None, 4, "thornheart-glowfish", 330.0, 275.0),
    ])
    def test_javascript_live_import_maps_authored_anchor_school_and_checkpoint(
        level, bonus_stage, school_id, x, y
    ):
        if bonus_stage is None:
            game = Game(level)
            source_level = level
            puzzle_id = CAMPAIGN_PUZZLE_IDS[level - 1]
        else:
            game = Game(bonus_stage=bonus_stage)
            source_level = bonus_stage * 3
            puzzle_id = ECHO_PUZZLE_IDS[bonus_stage - 1]
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = source_level
        world["puzzle"]["id"] = puzzle_id
        if bonus_stage is not None:
            world["bonusIndex"] = bonus_stage
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            source["player"]["badges"] = list(range(1, 22))
            source["progression"]["completedBonusLevels"] = list(range(1, bonus_stage))
        else:
            world.pop("bonusIndex", None)
            source["progression"]["currentLevel"] = level
            source["progression"]["unlockedLevels"] = [level]
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [{
            "id": school_id, "x": x, "y": y, "lureSatisfied": False,
        }]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
        assert resume["authored_school_state"] == {
            "school_id": school_id, "x": x, "y": y,
        }
        restored = Game(level) if bonus_stage is None else Game(bonus_stage=bonus_stage)
>       restore_game(restored, resume)

tests/test_javascript_live_import.py:954: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/resume_data.py:545: in restore_game
    game.walkers.restore_resume_state(data["encounters"]["walkers"
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_authored_anchor_school_and_checkpoint[3-None-reef-heart-companion-school-910.0-210.0]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Invalid enemy encounter resume state.

```
level = 3, bonus_stage = None, school_id = 'reef-heart-companion-school'
x = 910.0, y = 210.0

    @pytest.mark.parametrize(("level", "bonus_stage", "school_id", "x", "y"), [
        (1, None, "reef-companion-school", 740.0, 318.0),
        (3, None, "reef-heart-companion-school", 910.0, 210.0),
        (None, 1, "tidal-chorus-school", 390.0, 290.0),
        (None, 4, "thornheart-glowfish", 330.0, 275.0),
    ])
    def test_javascript_live_import_maps_authored_anchor_school_and_checkpoint(
        level, bonus_stage, school_id, x, y
    ):
        if bonus_stage is None:
            game = Game(level)
            source_level = level
            puzzle_id = CAMPAIGN_PUZZLE_IDS[level - 1]
        else:
            game = Game(bonus_stage=bonus_stage)
            source_level = bonus_stage * 3
            puzzle_id = ECHO_PUZZLE_IDS[bonus_stage - 1]
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = source_level
        world["puzzle"]["id"] = puzzle_id
        if bonus_stage is not None:
            world["bonusIndex"] = bonus_stage
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            source["player"]["badges"] = list(range(1, 22))
            source["progression"]["completedBonusLevels"] = list(range(1, bonus_stage))
        else:
            world.pop("bonusIndex", None)
            source["progression"]["currentLevel"] = level
            source["progression"]["unlockedLevels"] = [level]
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [{
            "id": school_id, "x": x, "y": y, "lureSatisfied": False,
        }]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
        assert resume["authored_school_state"] == {
            "school_id": school_id, "x": x, "y": y,
        }
        restored = Game(level) if bonus_stage is None else Game(bonus_stage=bonus_stage)
>       restore_game(restored, resume)

tests/test_javascript_live_import.py:954: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/resume_data.py:545: in restore_game
    game.walkers.restore_resume_state(data["encounters"]["wa
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_authored_anchor_school_and_checkpoint[None-1-tidal-chorus-school-390.0-290.0]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Invalid enemy encounter resume state.

```
level = None, bonus_stage = 1, school_id = 'tidal-chorus-school', x = 390.0
y = 290.0

    @pytest.mark.parametrize(("level", "bonus_stage", "school_id", "x", "y"), [
        (1, None, "reef-companion-school", 740.0, 318.0),
        (3, None, "reef-heart-companion-school", 910.0, 210.0),
        (None, 1, "tidal-chorus-school", 390.0, 290.0),
        (None, 4, "thornheart-glowfish", 330.0, 275.0),
    ])
    def test_javascript_live_import_maps_authored_anchor_school_and_checkpoint(
        level, bonus_stage, school_id, x, y
    ):
        if bonus_stage is None:
            game = Game(level)
            source_level = level
            puzzle_id = CAMPAIGN_PUZZLE_IDS[level - 1]
        else:
            game = Game(bonus_stage=bonus_stage)
            source_level = bonus_stage * 3
            puzzle_id = ECHO_PUZZLE_IDS[bonus_stage - 1]
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = source_level
        world["puzzle"]["id"] = puzzle_id
        if bonus_stage is not None:
            world["bonusIndex"] = bonus_stage
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            source["player"]["badges"] = list(range(1, 22))
            source["progression"]["completedBonusLevels"] = list(range(1, bonus_stage))
        else:
            world.pop("bonusIndex", None)
            source["progression"]["currentLevel"] = level
            source["progression"]["unlockedLevels"] = [level]
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [{
            "id": school_id, "x": x, "y": y, "lureSatisfied": False,
        }]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
        assert resume["authored_school_state"] == {
            "school_id": school_id, "x": x, "y": y,
        }
        restored = Game(level) if bonus_stage is None else Game(bonus_stage=bonus_stage)
>       restore_game(restored, resume)

tests/test_javascript_live_import.py:954: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/resume_data.py:550: in restore_game
    game.walkers.restore_resume_state(data["echo_walkers"])
_ _ _ _ 
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_authored_anchor_school_and_checkpoint[None-4-thornheart-glowfish-330.0-275.0]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Invalid enemy encounter resume state.

```
level = None, bonus_stage = 4, school_id = 'thornheart-glowfish', x = 330.0
y = 275.0

    @pytest.mark.parametrize(("level", "bonus_stage", "school_id", "x", "y"), [
        (1, None, "reef-companion-school", 740.0, 318.0),
        (3, None, "reef-heart-companion-school", 910.0, 210.0),
        (None, 1, "tidal-chorus-school", 390.0, 290.0),
        (None, 4, "thornheart-glowfish", 330.0, 275.0),
    ])
    def test_javascript_live_import_maps_authored_anchor_school_and_checkpoint(
        level, bonus_stage, school_id, x, y
    ):
        if bonus_stage is None:
            game = Game(level)
            source_level = level
            puzzle_id = CAMPAIGN_PUZZLE_IDS[level - 1]
        else:
            game = Game(bonus_stage=bonus_stage)
            source_level = bonus_stage * 3
            puzzle_id = ECHO_PUZZLE_IDS[bonus_stage - 1]
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = source_level
        world["puzzle"]["id"] = puzzle_id
        if bonus_stage is not None:
            world["bonusIndex"] = bonus_stage
            source["progression"]["bonusCampaignUnlocked"] = True
            source["progression"]["unlockedLevels"] = list(range(1, 22))
            source["player"]["badges"] = list(range(1, 22))
            source["progression"]["completedBonusLevels"] = list(range(1, bonus_stage))
        else:
            world.pop("bonusIndex", None)
            source["progression"]["currentLevel"] = level
            source["progression"]["unlockedLevels"] = [level]
        _prime_puzzle_from_pygame(source, game)
        world["puzzle"]["schools"] = [{
            "id": school_id, "x": x, "y": y, "lureSatisfied": False,
        }]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
        assert resume["authored_school_state"] == {
            "school_id": school_id, "x": x, "y": y,
        }
        restored = Game(level) if bonus_stage is None else Game(bonus_stage=bonus_stage)
>       restore_game(restored, resume)

tests/test_javascript_live_import.py:954: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/resume_data.py:550: in restore_game
    game.walkers.restore_resume_state(data["echo_walkers"])
_ _ _ _ 
```

### FAILED: tests.test_level_three_puzzle :: test_sonar_exposes_coral_warden_core_for_authored_2200_milliseconds

- Where: `tests.test_level_three_puzzle`
- Message: ValueError: invalid authored school timestep

```
def test_sonar_exposes_coral_warden_core_for_authored_2200_milliseconds():
        puzzle = LevelThreePuzzle()
        for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
            puzzle.states[device_id] = True
    
        assert not puzzle.is_boss_vulnerable()
        puzzle.sonar(player_at(4500, 340))
        assert puzzle.is_boss_vulnerable()
        assert puzzle.boss_window_ms == pytest.approx(2200)
        assert "CORE EXPOSED" in puzzle.last_hint
    
>       puzzle.update(1.0)

tests/test_level_three_puzzle.py:93: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/puzzle.py:1068: in update
    self.school_actor.update(delta_time, self.states, players)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.school_runtime.AuthoredSchoolRuntime object at 0x7e8684827b60>
dt = 1.0
states = {'deep-echo-shell': True, 'glow-heart': True, 'root-heart': True, 'tide-heart': True}
players = ()

    def update(self, dt, states, players=()):
        """Advance toward the next route stop or the owner diver's follow position."""
        if type(dt) not in (int, float) or not math.isfinite(dt) or not 0 <= dt <= 0.25:
>           raise ValueError("invalid authored school timestep")
E           ValueError: invalid authored school timestep

orca_game/school_runtime.py:94: ValueError
```

### FAILED: tests.test_puzzle :: test_optional_seedshot_bud_requires_outer_bud_and_expires_after_fourteen_seconds

- Where: `tests.test_puzzle`
- Message: ValueError: invalid authored school timestep

```
def test_optional_seedshot_bud_requires_outer_bud_and_expires_after_fourteen_seconds():
        puzzle = LevelOnePuzzle()
    
        assert not puzzle.activate_seedshot_bud()
        assert not puzzle.states["seedshot-bud"]
    
        puzzle.states["outer-bud"] = True
        assert puzzle.activate_seedshot_bud()
        assert puzzle.states["seedshot-bud"]
    
>       puzzle.update(13.9)

tests/test_puzzle.py:78: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/puzzle.py:205: in update
    self.school_actor.update(delta_time, self.states, players)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.school_runtime.AuthoredSchoolRuntime object at 0x7e8684a1e6f0>
dt = 13.9
states = {'bubble-vent': False, 'gate-bud': False, 'nursery-bud': False, 'outer-bud': True, ...}
players = ()

    def update(self, dt, states, players=()):
        """Advance toward the next route stop or the owner diver's follow position."""
        if type(dt) not in (int, float) or not math.isfinite(dt) or not 0 <= dt <= 0.25:
>           raise ValueError("invalid authored school timestep")
E           ValueError: invalid authored school timestep

orca_game/school_runtime.py:94: ValueError
```

## Slowest tests

- 4.44s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.55s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.90s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.65s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.99s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

