# Orca Adventure Pygame port test report

- Generated: 2026-12-16T09:43:12+00:00
- Commit: `923b2296de540e78a5a54aaabe37b09fb1cd28eb` (`main`)
- Commit subject: Merge pull request #223 from testuserforme123777-byte/feature/editor-ep2-structured-actors
- Total: 1484  ·  passed 1467  ·  failed 17  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (17)

### FAILED: tests.test_campaign_state_cycles :: test_level_twelve_custom_runtime_gates_root_sequence_on_live_light_receiver

- Where: `tests.test_campaign_state_cycles`
- Message: assert 0 == 1

```
def test_level_twelve_custom_runtime_gates_root_sequence_on_live_light_receiver() -> None:
        document, puzzle = _campaign_puzzle(12)
        sequence = next(
            item for item in document["objective"]["campaign_runtime"]["ordered_sequences"]
            if item["id"] == "root-pillars"
        )
        assert sequence["steps"] == [
            "spore-pillar-a", "spore-pillar-b", "spore-pillar-c"
        ]
    
        blocked = _interact_device(puzzle, "spore-pillar-a")
        assert "Focus the tide deflector" in blocked
        assert puzzle.campaign_sequence_index == 0
    
        blocked_deflector = _interact_device(puzzle, "tide-deflector")
        assert "Open the tide valve" in blocked_deflector
        assert puzzle.states["tide-deflector"] == 0
    
        blocked_stone = _interact_device(puzzle, "root-seed-stone")
        assert "Restore all three root pillars" in blocked_stone
        assert puzzle.states["root-seed-stone"] == 0
    
        _interact_device(puzzle, "tide-valve")
        assert puzzle.states["tide-valve"] is True
>       assert len(puzzle.beam_segments) == 1
E       assert 0 == 1
E        +  where 0 = len(())
E        +    where () = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7c06c32f29f0>.beam_segments

tests/test_campaign_state_cycles.py:165: AssertionError
```

### FAILED: tests.test_campaign_state_cycles :: test_hadal_campaign_baffles_and_relief_wheel_export_finite_cycles

- Where: `tests.test_campaign_state_cycles`
- Message: assert [1, 2, 2, 2] == [1, 2, 3, 0]

```
def test_hadal_campaign_baffles_and_relief_wheel_export_finite_cycles() -> None:
        expected_cycles = {
            16: {"north-deflector": 4, "transit-relief-wheel": 4},
            17: {"west-basalt-baffle": 4, "east-basalt-baffle": 4},
        }
        for level_number, expected in expected_cycles.items():
            document, puzzle = _campaign_puzzle(level_number)
            if level_number == 17:
                # The western baffle is locked until sonar reveals the smoker receiver.
                puzzle.states["hidden-smoker-receiver"] = True
            exported = {
                device["id"]: device.get("state_cycle")
                for device in document["puzzle_devices"]
            }
            for device_id, cycle in expected.items():
                assert exported[device_id] == cycle
                device = next(item for item in puzzle.devices if item.id == device_id)
                actor = _actor_at(device.x, device.y)
                observed = []
                for _ in range(cycle):
                    puzzle.nearest(actor)
                    puzzle.interact(actor)
                    observed.append(puzzle.states[device_id])
>               assert observed == [1, 2, 3, 0]
E               assert [1, 2, 2, 2] == [1, 2, 3, 0]
E                 At index 2 diff: 2 != 3
E                 Use -v to get more diff

tests/test_campaign_state_cycles.py:218: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_coop_game_loop_updates_live_diver_occupancy_plates

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string

```
def test_custom_coop_game_loop_updates_live_diver_occupancy_plates() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
            "diver_plates": [{
                "device_id": "companion-signal", "x": 80, "y": 80, "w": 60, "h": 60,
            }],
        }
>       game = _custom_companion_game(objective, coop=True)

tests/test_custom_level.py:3283: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3146: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, 'collectibles': [{'id': 'c1', 'kind': 'powerup', 'power_up': 'sea-berry', 'x': 520, ...}], 'decorations': [{'kind': 'coral', 'scale': 1.2, 'x': 350, 'y': 470}], ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string

orca_game/custom_level.py:4312: LevelFileError
```

### FAILED: tests.test_custom_level :: test_custom_diver_plate_configuration_validation

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objective.diver_plates[0]')]

```
def test_custom_diver_plate_configuration_validation() -> None:
        data = sample_level()
        data["puzzle_devices"] = [{"id": "co-op-plate", "label": "Co-op plate", "x": 100, "y": 100}]
        data["objective"] = {
            "type": "complete_devices",
            "required_states": [{"id": "co-op-plate", "state": True}],
            "diver_plates": [{
                "device_id": "co-op-plate", "x": 80, "y": 80, "w": 60, "h": 60,
                "active_state": True, "inactive_state": False,
            }],
        }
>       assert not [issue for issue in validate_level(data) if issue.severity == "error"]
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objective.diver_plates[0]')]

tests/test_custom_level.py:3311: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_coop_checkpoint_recovery_resets_shared_puzzle_and_companion

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string

```
def test_custom_coop_checkpoint_recovery_resets_shared_puzzle_and_companion() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
            "companion": {"enabled": True, "start": {"x": 180, "y": 220}},
            "diver_plates": [{
                "device_id": "companion-signal", "x": 80, "y": 80, "w": 60, "h": 60,
                "active_state": True, "inactive_state": False,
            }],
        }
>       game = _custom_companion_game(objective, coop=True)

tests/test_custom_level.py:3390: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3146: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, 'collectibles': [{'id': 'c1', 'kind': 'powerup', 'power_up': 'sea-berry', 'x': 520, ...}], 'decorations': [{'kind': 'coral', 'scale': 1.2, 'x': 350, 'y': 470}], ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string

orca_game/custom_level.py:4312: LevelFileError
```

### FAILED: tests.test_custom_level :: test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'device_id':...': 700.0, ...} == {'device_id':...0, 'y': 390.0}

```
def test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import() -> None:
        document = from_campaign_level(create_campaign_level(2))
        assert {field["id"] for field in document["ecosystem_fields"]} == {
            "garden-cache-school-attractor", "garden-flee-lamp-field",
        }
        shell = next(item for item in document["movable_objects"] if item["id"] == "garden-shell-weight")
        assert shell["stops"] == [[2870, 430], [2970, 430], [3070, 430]]
>       assert document["objective"]["school"]["route"][0] == {
            "x": 700.0, "y": 390.0, "device_id": "blue-anemone", "state": True,
        }
E       AssertionError: assert {'device_id':...': 700.0, ...} == {'device_id':...0, 'y': 390.0}
E         Omitting 4 identical items, use -vv to show
E         Left contains 1 more item:
E         {'id': 'school-waypoint-1'}
E         Use -v to get more diff

tests/test_custom_level.py:4054: AssertionError
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[3-coral-warden]

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'boss_state' where it is not associated with a value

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
        station = restored["objective"]["boss_station"]
        assert restored["boss"]["id"] == guardian_id
        assert station["trigger"] in {"sonar", "device"}
        assert 0.1 <= station["window_seconds"] <= 60.0
        assert 0.0 <= station["cooldown_seconds"] <= 600.0
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["c
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[6-ruin-colossus]

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'boss_state' where it is not associated with a value

```
level_number = 6, guardian_id = 'ruin-colossus'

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
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[9-abyss-emperor]

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'boss_state' where it is not associated with a value

```
level_number = 9, guardian_id = 'abyss-emperor'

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
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[12-kelp-guardian]

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'boss_state' where it is not associated with a value

```
level_number = 12, guardian_id = 'kelp-guardian'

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
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source[
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[15-ice-leviathan]

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'boss_state' where it is not associated with a value

```
level_number = 15, guardian_id = 'ice-leviathan'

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
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source[
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[21-frost-jotunn]

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'boss_state' where it is not associated with a value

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
        if level_number == 15:
            from orca_game.level_fifteen import LevelFifteenPuzzle
    
            source = LevelFifteenPuzzle
            assert (station["x"], station["y"]) == pytest.approx(source.boss_station_position)
            assert station["radius"] == pytest.approx(source.boss_station_radius)
            assert station["window_seconds"] == pytest.approx(source.boss_weakness_window_seconds)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source.boss_station_cooldown_seconds - source.boss_weakness_window_seconds)
            )
            assert station["min_safe_seconds"] == pytest.approx(source.boss_station_min_safe_seconds)
            assert station["safe_recovery_bounds"] == [float(value) for value in source.frost_bounds]
        elif level_number == 18:
            from orca_game.level_eighteen import LevelEighteenPuzzle
    
            source = LevelEighteenPuzzle.boss_station
            assert station["trigger"] == "device"
            assert station["device_id"] == source["id"]
            assert station["x"] == pytest.approx(source["x"])
            assert station["y"] == pytest.approx(source["y"])
            assert station["radius"] == pytest.approx(source["radius"])
            assert station["window_seconds"] == pytest.approx(source["window_ms"] / 1000.0)
            assert station["cooldown_seconds"] == pytest.approx(
                max(0.0, source["
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_preserves_ordered_beacons_and_aurora_optics

- Where: `tests.test_custom_level`
- Message: AssertionError: assert [] == ['vault lantern']

```
def test_custom_level_fifteen_preserves_ordered_beacons_and_aurora_optics() -> None:
        document = from_campaign_level(create_campaign_level(15))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["kind"] == "aurora_vault"
        beacon_sequence = next(
            item for item in runtime["ordered_sequences"]
            if item["id"] == "aurora-beacons"
        )
        assert beacon_sequence["steps"] == ["low-beacon", "vault-beacon", "crown-beacon"]
        puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )
    
        assert puzzle.states["aurora-prism"] is False
        assert puzzle.states["aurora-ice-prism"] is False
>       assert [item["source"] for item in puzzle.beam_segments] == ["vault lantern"]
E       AssertionError: assert [] == ['vault lantern']
E         Right contains one more item: 'vault lantern'
E         Use -v to get more diff

tests/test_custom_level.py:6888: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver

- Where: `tests.test_custom_level`
- Message: assert 4.999999999999998 == 0.1 ± 1.0e-07

```
def test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver() -> None:
        document = from_campaign_level(create_campaign_level(15))
        profile = document["objective"]["campaign_runtime"]["frost_zones"][0]
        assert [profile[key] for key in ("x", "y", "w", "h")] == [2760.0, 250.0, 520.0, 205.0]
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
        assert restored.frost_damage_cooldown_by_player ==
```

### FAILED: tests.test_editor_references :: test_deleting_referenced_movable_object_detaches_mechanic_dependencies

- Where: `tests.test_editor_references`
- Message: AssertionError: assert [] == ['crate-b']

```
make_editor = <function make_editor.<locals>.factory at 0x7c06c03187c0>

    def test_deleting_referenced_movable_object_detaches_mechanic_dependencies(make_editor) -> None:
        editor = make_editor()
        try:
            editor.doc = new_document()
            editor.doc["puzzle_devices"] = [
                {"id": "device-a", "label": "Controller", "x": 300, "y": 300,
                 "initial_state": True, "required": False, "interaction_radius": 100,
                 "requires": []},
            ]
            editor.doc["movable_objects"] = [
                {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
                 "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
                 "field_response_tags": ["attractible"]},
                {"id": "crate-b", "x": 360, "y": 300, "w": 40, "h": 40,
                 "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
                 "field_response_tags": ["attractible"]},
            ]
            editor.doc["movable_fields"] = [
                {"id": "field-a", "controller_id": "device-a", "x": 300, "y": 300,
                 "radius": 120, "strength": 80, "object_ids": ["crate-a", "crate-b"], "stop_radius": 18,
                 "requires": []},
            ]
            editor.selected = ("movable_objects", 0)
            editor.selected_items = {editor.selected}
    
            editor.delete_selection()
            assert editor.dialog == "delete_references"
            editor._delete_selection_now(editor.pending_delete_targets, detach=True)
>           assert [item["id"] for item in editor.doc["movable_objects"]] == ["crate-b"]
E           AssertionError: assert [] == ['crate-b']
E             Right contains one more item: 'crate-b'
E             Use -v to get more diff

tests/test_editor_references.py:132: AssertionError
```

### FAILED: tests.test_editor_references :: test_deleting_controller_rebinds_magnetic_field_to_remaining_device

- Where: `tests.test_editor_references`
- Message: AssertionError: assert [] == ['controller-b']

```
make_editor = <function make_editor.<locals>.factory at 0x7c06c001a660>

    def test_deleting_controller_rebinds_magnetic_field_to_remaining_device(make_editor) -> None:
        editor = make_editor()
        try:
            editor.doc = new_document()
            editor.doc["puzzle_devices"] = [
                {"id": "controller-a", "label": "Controller A", "x": 200, "y": 300,
                 "initial_state": True, "required": False, "interaction_radius": 100,
                 "requires": []},
                {"id": "controller-b", "label": "Controller B", "x": 400, "y": 300,
                 "initial_state": True, "required": False, "interaction_radius": 100,
                 "requires": []},
            ]
            editor.doc["movable_objects"] = [
                {"id": "crate-a", "x": 300, "y": 300, "w": 40, "h": 40,
                 "bounds": [200, 400, 200, 400], "stops": [], "snap_radius": 30,
                 "field_response_tags": ["attractible"]},
            ]
            editor.doc["movable_fields"] = [
                {"id": "field-a", "controller_id": "controller-a", "x": 300, "y": 300,
                 "radius": 120, "strength": 80, "object_ids": ["crate-a"], "stop_radius": 18,
                 "requires": []},
            ]
            editor.selected = ("puzzle_devices", 0)
            editor.selected_items = {editor.selected}
    
            editor.delete_selection()
            assert editor.dialog == "delete_references"
            editor._delete_selection_now(editor.pending_delete_targets, detach=True)
>           assert [item["id"] for item in editor.doc["puzzle_devices"]] == ["controller-b"]
E           AssertionError: assert [] == ['controller-b']
E             Right contains one more item: 'controller-b'
E             Use -v to get more diff

tests/test_editor_references.py:200: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_diver_plate_validator_rejects_duplicate_ids_and_out_of_level_rectangles

- Where: `tests.test_editor_school_companion_inspector`
- Message: assert False

```
def test_diver_plate_validator_rejects_duplicate_ids_and_out_of_level_rectangles():
        from orca_game.custom_level import validate_level
    
        editor = _editor()
        editor.doc["puzzle_devices"] = [
            {"id": "plate-device-a", "x": 40.0, "y": 40.0, "initial_state": False},
            {"id": "plate-device-b", "x": 80.0, "y": 40.0, "initial_state": False},
        ]
        editor.doc["objective"]["diver_plates"] = [
            {"id": "duplicate", "device_id": "plate-device-a",
             "x": -10.0, "y": 20.0, "w": 80.0, "h": 40.0,
             "required_dwell_seconds": 1.0},
            {"id": "duplicate", "device_id": "plate-device-b",
             "x": 100.0, "y": 20.0, "w": 80.0, "h": 40.0,
             "required_dwell_seconds": 61.0},
        ]
        errors = [
            issue.message for issue in validate_level(editor.doc)
            if issue.severity == "error"
        ]
        assert any("duplicate diver plate id" in message for message in errors)
        assert any("contained in the level" in message for message in errors)
>       assert any("required_dwell_seconds" in message for message in errors)
E       assert False
E        +  where False = any(<generator object test_diver_plate_validator_rejects_duplicate_ids_and_out_of_level_rectangles.<locals>.<genexpr> at 0x7c06c0a40d40>)

tests/test_editor_school_companion_inspector.py:418: AssertionError
```

## Slowest tests

- 4.07s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.60s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.48s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 2.43s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.64s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

