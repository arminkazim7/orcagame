# Orca Adventure Pygame port test report

- Generated: 2026-12-16T09:01:40+00:00
- Commit: `659204913d08beaeb909ce239633a3ba29f5bb20` (`main`)
- Commit subject: Merge pull request #218 from testuserforme123777-byte/fix/resume-data-restore-syntax
- Total: 1484  ·  passed 1417  ·  failed 67  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (67)

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[2]

- Where: `tests.test_campaign_current_echo_parity`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

```
level_number = 2

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
        custom = Game(
>           custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:136: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 2, ...}, 'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[11]

- Where: `tests.test_campaign_current_echo_parity`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

```
level_number = 11

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
        custom = Game(
>           custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:136: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 11, ...}, 'background': {'bottom': '#52b788', 'top': '#075b4a'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[21]

- Where: `tests.test_campaign_current_echo_parity`
- Message: orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

```
level_number = 21

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
        document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
        expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
        for zone in document["current_zones"]:
            assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
        if level_number == 11:
            # Entity-group exclusion geometry must not suppress the diver current.
            assert all(not zone.get("exclusions", []) for zone in document["current_zones"])
    
        campaign = Game(level_number=level_number)
        custom = Game(
>           custom_level=to_campaign_level(document),
            custom_objective=document["objective"],
        )

tests/test_campaign_current_echo_parity.py:136: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': {'cooldown_seconds': 1.2999999999999998, '...'campaign_level': 21, ...}, 'background': {'bottom': '#9cc9d9', 'top': '#173d57'}, 'boss': {'id': 'frost-jotunn'}, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_campaign_state_cycles :: test_level_eleven_custom_runtime_preserves_spore_bell_order_and_fan_gate

- Where: `tests.test_campaign_state_cycles`
- Message: KeyError: 'sequence'

```
def test_level_eleven_custom_runtime_preserves_spore_bell_order_and_fan_gate() -> None:
        document, puzzle = _campaign_puzzle(11)
>       assert document["objective"]["campaign_runtime"]["sequence"] == [
            "amber-spore-bell", "teal-spore-bell", "violet-spore-bell"
        ]
E       KeyError: 'sequence'

tests/test_campaign_state_cycles.py:105: KeyError
```

### FAILED: tests.test_campaign_state_cycles :: test_level_twelve_custom_runtime_gates_root_sequence_on_live_light_receiver

- Where: `tests.test_campaign_state_cycles`
- Message: KeyError: 'sequence'

```
def test_level_twelve_custom_runtime_gates_root_sequence_on_live_light_receiver() -> None:
        document, puzzle = _campaign_puzzle(12)
>       assert document["objective"]["campaign_runtime"]["sequence"] == [
            "spore-pillar-a", "spore-pillar-b", "spore-pillar-c"
        ]
E       KeyError: 'sequence'

tests/test_campaign_state_cycles.py:139: KeyError
```

### FAILED: tests.test_campaign_state_cycles :: test_hadal_campaign_baffles_and_relief_wheel_export_finite_cycles

- Where: `tests.test_campaign_state_cycles`
- Message: assert [0, 0, 0, 0] == [1, 2, 3, 0]

```
def test_hadal_campaign_baffles_and_relief_wheel_export_finite_cycles() -> None:
        expected_cycles = {
            16: {"north-deflector": 4, "transit-relief-wheel": 4},
            17: {"west-basalt-baffle": 4, "east-basalt-baffle": 4},
        }
        for level_number, expected in expected_cycles.items():
            document, puzzle = _campaign_puzzle(level_number)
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
E               assert [0, 0, 0, 0] == [1, 2, 3, 0]
E                 At index 0 diff: 0 != 1
E                 Use -v to get more diff

tests/test_campaign_state_cycles.py:207: AssertionError
```

### FAILED: tests.test_campaign_state_cycles :: test_level_seventeen_custom_smoker_applies_authored_currents_and_pressure_burst

- Where: `tests.test_campaign_state_cycles`
- Message: AttributeError: 'Actor' object has no attribute 'current_flow_x'

```
def test_level_seventeen_custom_smoker_applies_authored_currents_and_pressure_burst() -> None:
        document, puzzle = _campaign_puzzle(17)
        assert document["objective"]["campaign_runtime"]["kind"] == "smoker_fields"
    
        west_actor = _actor_at(1500.0, 335.0)
        west_actor.vx = west_actor.vy = 0.0
        puzzle.states["west-basalt-baffle"] = 2
>       puzzle.update_environment((west_actor,), 0.05)

tests/test_campaign_state_cycles.py:233: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7f3b600330b0>
players = (<test_campaign_state_cycles.Actor object at 0x7f3b60031e80>,), delta_time = 0.05

    def update_environment(self, players=(), delta_time: float = 0.0) -> bool | tuple[Any, ...] | None:
        """Advance growing kelp fields and campaign-specific environmental effects."""
        actors = players if isinstance(players, (tuple, list)) else (players,)
        actors = tuple(actor for actor in actors if actor is not None)
        dt = max(0.0, min(float(delta_time), 0.1))
        self._update_campaign_environment(actors, dt)
        self._update_smoker_environment(actors, dt)
        campaign_damage = self._update_campaign_frost_environment(actors, dt)
        station_bounds = self.boss_station.get("safe_recovery_bounds")
        if not self.frost_profile and isinstance(station_bounds, (tuple, list)) and len(station_bounds) == 4:
            bx, by, bw, bh = (float(value) for value in station_bounds)
            for player_index in range(2):
                actor = actors[player_index] if player_index < len(actors) else None
                if actor is None:
                    continue
                inside = (
                    actor.x < bx + bw and actor.x + actor.width > bx
                    and actor.y < by + bh and actor.y + actor.height > by
                )
                if inside:
                    self.boss_station_safe_seconds_by_player[player_index] = 0.0
                else:
                    self.boss_station_safe_seconds_by_player[player_index] += dt
        if self.kelp_fields:
            for field in self.kelp_fields:
                field_id = str(field["id"])
                target = 1.0 if self.states.get(
                    str(field["device_id"])
        
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[2]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

```
number = 2

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
>       imported = to_campaign_level(document)

tests/test_custom_level.py:199: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 2, ...}, 'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[11]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

```
number = 11

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
>       imported = to_campaign_level(document)

tests/test_custom_level.py:199: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 11, ...}, 'background': {'bottom': '#52b788', 'top': '#075b4a'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[21]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

```
number = 21

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
>       imported = to_campaign_level(document)

tests/test_custom_level.py:199: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': {'cooldown_seconds': 1.2999999999999998, '...'campaign_level': 21, ...}, 'background': {'bottom': '#9cc9d9', 'top': '#173d57'}, 'boss': {'id': 'frost-jotunn'}, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[18]

- Where: `tests.test_custom_level`
- Message: assert 0.0 > 0.0

```
number = 18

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
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
        assert imported.breath_profile == document.get("breath_profile")
        assert imported.pressure_profile == document.get("pressure_profile")
        game = Game(custom_level=imported)
        if number == 13:
            assert game.breath_system is not None
         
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
        # Keep the diver inside the relay's downward-facing cone as well as
        # the emitter's forward cone.
        game.player.x, game.player.y = 220.0, 240.0
        game._apply_custom_pressure_fields(0.05)
        assert game.player.vx > 0.0
>       assert game.player.vy > 0.0
E       assert 0.0 > 0.0
E        +  where 0.0 = Player(x=220.0, y=240.0, base_width=66.0, base_height=43.0, vx=2.5, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).vy
E        +    where Player(x=220.0, y=240.0, base_width=66.0, base_height=43.0, vx=2.5, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False) = <orca_game.game.Game object at 0x7f3b5cd38e00>.player

tests/test_custom_level.py:328: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_recovery_copy_restores_its_source_document

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'background'...': 470}], ...} == {'background'...': 470}], ...}

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_editor_recovery_copy_rest0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7f3b5ce2e000>

    def test_editor_recovery_copy_restores_its_source_document(tmp_path, monkeypatch) -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        source = tmp_path / "reef.orcalevel.json"
        source.write_text(json.dumps(sample_level()), encoding="utf-8")
        editor.path = source
        editor.recovery_session_id = "session-a"
        editor.dirty = True
        editor.message = ""
        monkeypatch.setattr(Editor, "_recovery_directory", lambda self: tmp_path)
        editor.recovery_path = editor._recovery_path_for(source)
        editor._write_recovery_copy()
    
        editor.recovery_candidates = editor._find_recovery_files()
        editor.recovery_index = 0
        editor.path = None
        editor.dirty = False
        assert editor.recover_selected() is True
        assert editor.path == source
>       assert editor.doc == sample_level()
E       AssertionError: assert {'background'...': 470}], ...} == {'background'...': 470}], ...}
E         Omitting 16 identical items, use -vv to show
E         Differing items:
E         {'objective': {'diver_plates': [], 'type': 'reach_exit'}} != {'objective': {'type': 'reach_exit'}}
E         Use -v to get more diff

tests/test_custom_level.py:904: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[2]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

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
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:1503: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[11]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

```
number = 11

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
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:1503: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[21]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

```
number = 21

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
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

tests/test_custom_level.py:1503: AssertionError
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

tests/test_custom_level.py:3279: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, 'collectibles': [{'id': 'c1', 'kind': 'powerup', 'power_up': 'sea-berry', 'x': 520, ...}], 'decorations': [{'kind': 'coral', 'scale': 1.2, 'x': 350, 'y': 470}], ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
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

tests/test_custom_level.py:3307: AssertionError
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

tests/test_custom_level.py:3386: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_custom_level.py:3142: in _custom_companion_game
    return Game(custom_level=to_campaign_level(data), custom_objective=objective, coop=coop)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, 'collectibles': [{'id': 'c1', 'kind': 'powerup', 'power_up': 'sea-berry', 'x': 520, ...}], 'decorations': [{'kind': 'coral', 'scale': 1.2, 'x': 350, 'y': 470}], ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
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
E       assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:3776: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_current_zones_are_imported_and_validate[11-1]

- Where: `tests.test_custom_level`
- Message: AssertionError: (11, [ValidationIssue(severity='warning', message="platform gap between 'fern-bank' and 'green-basin' is 1260 px; revi...ue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')])

```
number = 11, expected_count = 1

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
E       AssertionError: (11, [ValidationIssue(severity='warning', message="platform gap between 'fern-bank' and 'green-basin' is 1260 px; revi...ue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')])
E       assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:3776: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_current_zones_are_imported_and_validate[21-1]

- Where: `tests.test_custom_level`
- Message: AssertionError: (21, [ValidationIssue(severity='warning', message="platform gap between 'valhalla-gate' and 'world-tree-court' is 1220...ty='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')])

```
number = 21, expected_count = 1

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
E       AssertionError: (21, [ValidationIssue(severity='warning', message="platform gap between 'valhalla-gate' and 'world-tree-court' is 1220...ty='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')])
E       assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

tests/test_custom_level.py:3776: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[21]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

```
number = 21

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        station = document["objective"]["boss_station"]
        assert station["trigger"] == "sonar"
        campaign = Game(level_number=number)
        custom = Game(
>           custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )

tests/test_custom_level.py:3918: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': {'cooldown_seconds': 1.2999999999999998, '...'campaign_level': 21, ...}, 'background': {'bottom': '#9cc9d9', 'top': '#173d57'}, 'boss': {'id': 'frost-jotunn'}, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_gravity_fields_import_and_obey_gate_and_polarity[21-ragnarok-gravity-field]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

```
number = 21, field_id = 'ragnarok-gravity-field'

    @pytest.mark.parametrize(
        ("number", "field_id"),
        [(19, "fjord-gravity-field"), (20, "world-tree-gravity-field"), (21, "ragnarok-gravity-field")],
    )
    def test_campaign_gravity_fields_import_and_obey_gate_and_polarity(
        number: int, field_id: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        assert len(document["gravity_fields"]) == 1
        field = document["gravity_fields"][0]
        assert field["id"] == field_id
>       assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

tests/test_custom_level.py:3971: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_two_ecosystem_fields_pearl_shell_and_glowfish_school_import

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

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
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:4053: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_eleven_school_and_companion_share_gated_obstacle_aware_current

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

```
def test_level_eleven_school_and_companion_share_gated_obstacle_aware_current() -> None:
        document = from_campaign_level(create_campaign_level(11))
        school = document["objective"]["school"]
        assert school["entity_current"]["device_id"] == "crosswind-fan"
        assert len(school["entity_current"]["members"]) == 2
        assert document["objective"]["companion"]["task"]["prerequisites"]
>       assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:4085: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

```
def test_level_twenty_one_duet_roles_and_solo_release_match_campaign() -> None:
        document = from_campaign_level(create_campaign_level(21))
        assert len(document["objective"]["diver_plates"]) == 2
        assert document["objective"]["duet"]["min_players"] == 2
>       assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

tests/test_custom_level.py:4444: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_two_glowfish_school_plate_and_cache_match_campaign_custom_import

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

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
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:4984: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 2, ...}, 'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[11]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

```
level_number = 11

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        custom = Game(
>           custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5042: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 11, ...}, 'background': {'bottom': '#52b788', 'top': '#075b4a'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_companion_recovery_policy_is_preserved_in_custom_imports

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

```
def test_campaign_companion_recovery_policy_is_preserved_in_custom_imports() -> None:
        expected = {
            10: (True, True),
            11: (True, True),
            12: (True, False),
        }
        for level_number, policy in expected.items():
            document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
            companion = document["objective"]["companion"]
            assert (
                companion["recover_to_start"],
                companion["recover_during_assist"],
            ) == policy
>           assert not [
                issue for issue in validate_level(document)
                if issue.severity == "error"
            ]
E           AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:5162: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_eleven_living_school_campaign_custom_route_and_device_parity

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

```
def test_level_eleven_living_school_campaign_custom_route_and_device_parity() -> None:
        from orca_game.level_eleven import LevelElevenPuzzle
    
        document = from_campaign_level(create_campaign_level(11))
        restored = loads_level(dumps_level(document))
        custom_game = Game(
>           custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5174: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 11, ...}, 'background': {'bottom': '#52b788', 'top': '#075b4a'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[18-hadal-sovereign]

- Where: `tests.test_custom_level`
- Message: assert False is True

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
                max(0.0, sourc
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[21-frost-jotunn]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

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

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[2]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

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
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5767: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 2, ...}, 'background': {'bottom': '#43c6ac', 'top': '#0b7189'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[11]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

```
number = 11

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
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5767: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': None, 'breath_profile': None, 'campaign_level': 11, ...}, 'background': {'bottom': '#52b788', 'top': '#075b4a'}, 'boss': None, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.school.route[0].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[21]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

```
number = 21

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
            custom_objective=restored["objective"],
        )

tests/test_custom_level.py:5767: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

data = {'author': '', 'authored_puzzle': {'acoustic_memory': None, 'boss_station': {'cooldown_seconds': 1.2999999999999998, '...'campaign_level': 21, ...}, 'background': {'bottom': '#9cc9d9', 'top': '#173d57'}, 'boss': {'id': 'frost-jotunn'}, ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: objective.diver_plates[0].id must be a non-empty string; objective.diver_plates[1].id must be a non-empty string

orca_game/custom_level.py:4287: LevelFileError
```

### FAILED: tests.test_custom_level :: test_imported_level_twenty_one_root_gravity_is_gated_and_resumes_exact_position

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

```
def test_imported_level_twenty_one_root_gravity_is_gated_and_resumes_exact_position() -> None:
        document = from_campaign_level(create_campaign_level(21))
        objects = {item["id"]: item for item in document["movable_objects"]}
        fields = {item["id"]: item for item in document["movable_fields"]}
        assert "root-anchor" in objects
        root_field = fields["ragnarok-root-well"]
        assert root_field["controller_id"] == "ragnarok-gravity-anchor"
        assert root_field["x"] == 3400.0 and root_field["y"] == 345.0
        assert root_field["radius"] == 520.0 and root_field["strength"] == 220.0
        assert root_field["object_ids"] == ["root-anchor"]
        assert root_field["requires"] == [{"id": "root-valve", "state": True}]
        assert objects["root-anchor"]["requires"] == [{"id": "root-valve", "state": True}]
>       assert not [issue for issue in validate_level(document) if issue.severity == "error"]
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

tests/test_custom_level.py:6719: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_preserves_ordered_beacons_and_aurora_optics

- Where: `tests.test_custom_level`
- Message: KeyError: 'beacon_sequence'

```
def test_custom_level_fifteen_preserves_ordered_beacons_and_aurora_optics() -> None:
        document = from_campaign_level(create_campaign_level(15))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["kind"] == "aurora_vault"
>       assert runtime["beacon_sequence"] == ["low-beacon", "vault-beacon", "crown-beacon"]
E       KeyError: 'beacon_sequence'

tests/test_custom_level.py:6870: KeyError
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_boss_station_resets_the_successful_divers_recovery_timer

- Where: `tests.test_custom_level`
- Message: assert False is True

```
def test_custom_level_fifteen_boss_station_resets_the_successful_divers_recovery_timer() -> None:
        document = from_campaign_level(create_campaign_level(15))
        puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )
        puzzle.states.update({
            "low-beacon": True,
            "vault-beacon": True,
            "hidden-archive-receiver": True,
            "crown-beacon": True,
            "prism-wheel": 2,
        })
        puzzle._refresh_campaign_mechanics()
>       assert puzzle.completed is True
E       assert False is True
E        +  where False = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7f3b5ce4be00>.completed

tests/test_custom_level.py:6966: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver

- Where: `tests.test_custom_level`
- Message: KeyError: 'frost_profile'

```
def test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver() -> None:
        document = from_campaign_level(create_campaign_level(15))
>       profile = document["objective"]["campaign_runtime"]["frost_profile"]
E       KeyError: 'frost_profile'

tests/test_custom_level.py:6980: KeyError
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[11-spore_garden_sequence-rotating_fans]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

```
number = 11, kind = 'spore_garden_sequence', section = 'rotating_fans'

    @pytest.mark.parametrize(
        ("number", "kind", "section"),
        [
            (11, "spore_garden_sequence", "rotating_fans"),
            (12, "kelp_cathedral_sequence", "deflectors"),
            (15, "aurora_vault", "frost_zones"),
            (17, "smoker_fields", "phased_currents"),
            (20, "world_tree_roots", "root_weights"),
            (21, "ragnarok_sanctum", "anchors"),
        ],
    )
    def test_ep1_campaign_runtime_imports_typed_editable_sections(
        number: int, kind: str, section: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["schema_version"] == 1
        assert runtime["kind"] == kind
        assert runtime[section]
        assert runtime["ordered_sequences"] or kind in {"smoker_fields", "world_tree_roots", "ragnarok_sanctum"}
>       assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_custom_level.py:7062: AssertionError
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[12-kelp_cathedral_sequence-deflectors]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 0 == 12

```
number = 12, kind = 'kelp_cathedral_sequence', section = 'deflectors'

    @pytest.mark.parametrize(
        ("number", "kind", "section"),
        [
            (11, "spore_garden_sequence", "rotating_fans"),
            (12, "kelp_cathedral_sequence", "deflectors"),
            (15, "aurora_vault", "frost_zones"),
            (17, "smoker_fields", "phased_currents"),
            (20, "world_tree_roots", "root_weights"),
            (21, "ragnarok_sanctum", "anchors"),
        ],
    )
    def test_ep1_campaign_runtime_imports_typed_editable_sections(
        number: int, kind: str, section: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["schema_version"] == 1
        assert runtime["kind"] == kind
        assert runtime[section]
        assert runtime["ordered_sequences"] or kind in {"smoker_fields", "world_tree_roots", "ragnarok_sanctum"}
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
>       assert imported.number == number
E       AssertionError: assert 0 == 12
E        +  where 0 = CampaignLevel(number=0, id='custom-level', name='Kelp Forest — Dive 3', world_id='kelp-forest', world_name='kelp-fores...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).number

tests/test_custom_level.py:7068: AssertionError
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[15-aurora_vault-frost_zones]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 0 == 15

```
number = 15, kind = 'aurora_vault', section = 'frost_zones'

    @pytest.mark.parametrize(
        ("number", "kind", "section"),
        [
            (11, "spore_garden_sequence", "rotating_fans"),
            (12, "kelp_cathedral_sequence", "deflectors"),
            (15, "aurora_vault", "frost_zones"),
            (17, "smoker_fields", "phased_currents"),
            (20, "world_tree_roots", "root_weights"),
            (21, "ragnarok_sanctum", "anchors"),
        ],
    )
    def test_ep1_campaign_runtime_imports_typed_editable_sections(
        number: int, kind: str, section: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["schema_version"] == 1
        assert runtime["kind"] == kind
        assert runtime[section]
        assert runtime["ordered_sequences"] or kind in {"smoker_fields", "world_tree_roots", "ragnarok_sanctum"}
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
>       assert imported.number == number
E       AssertionError: assert 0 == 15
E        +  where 0 = CampaignLevel(number=0, id='custom-level', name='Arctic Ice Shelf — Dive 3', world_id='arctic-ice-shelf', world_name='...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).number

tests/test_custom_level.py:7068: AssertionError
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[17-smoker_fields-phased_currents]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 0 == 17

```
number = 17, kind = 'smoker_fields', section = 'phased_currents'

    @pytest.mark.parametrize(
        ("number", "kind", "section"),
        [
            (11, "spore_garden_sequence", "rotating_fans"),
            (12, "kelp_cathedral_sequence", "deflectors"),
            (15, "aurora_vault", "frost_zones"),
            (17, "smoker_fields", "phased_currents"),
            (20, "world_tree_roots", "root_weights"),
            (21, "ragnarok_sanctum", "anchors"),
        ],
    )
    def test_ep1_campaign_runtime_imports_typed_editable_sections(
        number: int, kind: str, section: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["schema_version"] == 1
        assert runtime["kind"] == kind
        assert runtime[section]
        assert runtime["ordered_sequences"] or kind in {"smoker_fields", "world_tree_roots", "ragnarok_sanctum"}
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
>       assert imported.number == number
E       AssertionError: assert 0 == 17
E        +  where 0 = CampaignLevel(number=0, id='custom-level', name='Hadal Depths — Dive 2', world_id='hadal-depths', world_name='hadal-de...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).number

tests/test_custom_level.py:7068: AssertionError
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[20-world_tree_roots-root_weights]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 0 == 20

```
number = 20, kind = 'world_tree_roots', section = 'root_weights'

    @pytest.mark.parametrize(
        ("number", "kind", "section"),
        [
            (11, "spore_garden_sequence", "rotating_fans"),
            (12, "kelp_cathedral_sequence", "deflectors"),
            (15, "aurora_vault", "frost_zones"),
            (17, "smoker_fields", "phased_currents"),
            (20, "world_tree_roots", "root_weights"),
            (21, "ragnarok_sanctum", "anchors"),
        ],
    )
    def test_ep1_campaign_runtime_imports_typed_editable_sections(
        number: int, kind: str, section: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["schema_version"] == 1
        assert runtime["kind"] == kind
        assert runtime[section]
        assert runtime["ordered_sequences"] or kind in {"smoker_fields", "world_tree_roots", "ragnarok_sanctum"}
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        restored = loads_level(dumps_level(document))
        imported = to_campaign_level(restored)
>       assert imported.number == number
E       AssertionError: assert 0 == 20
E        +  where 0 = CampaignLevel(number=0, id='custom-level', name='Nordic Realms — Dive 2', world_id='nordic-realms', world_name='nordic...2, 'max_vx': 500.0, 'max_vy': 500.0, 'max_delta_time': 0.1},), moving_platforms=(), kelp_fields=(), predator_prey=None).number

tests/test_custom_level.py:7068: AssertionError
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[21-ragnarok_sanctum-anchors]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

```
number = 21, kind = 'ragnarok_sanctum', section = 'anchors'

    @pytest.mark.parametrize(
        ("number", "kind", "section"),
        [
            (11, "spore_garden_sequence", "rotating_fans"),
            (12, "kelp_cathedral_sequence", "deflectors"),
            (15, "aurora_vault", "frost_zones"),
            (17, "smoker_fields", "phased_currents"),
            (20, "world_tree_roots", "root_weights"),
            (21, "ragnarok_sanctum", "anchors"),
        ],
    )
    def test_ep1_campaign_runtime_imports_typed_editable_sections(
        number: int, kind: str, section: str,
    ) -> None:
        document = from_campaign_level(create_campaign_level(number))
        runtime = document["objective"]["campaign_runtime"]
        assert runtime["schema_version"] == 1
        assert runtime["kind"] == kind
        assert runtime[section]
        assert runtime["ordered_sequences"] or kind in {"smoker_fields", "world_tree_roots", "ragnarok_sanctum"}
>       assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='objective.diver_plates[0].id must be a non-empty string', object_id='objec...ity='error', message='objective.diver_plates[1].id must be a non-empty string', object_id='objective.diver_plates[1]')]

tests/test_custom_level.py:7062: AssertionError
```

### FAILED: tests.test_custom_level :: test_ep1_light_source_device_gates_control_receiver_activation

- Where: `tests.test_custom_level`
- Message: KeyError: 'lantern-receiver'

```
def test_ep1_light_source_device_gates_control_receiver_activation() -> None:
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        puzzle = CustomLevelPuzzle(
            {"type": "reach_exit"},
            devices=[{"id": "lantern-valve", "x": 20, "y": 20, "initial_state": False}],
            light_network={
                "maxBounces": 0,
                "maxSegments": 8,
                "sources": [{
                    "id": "gated-lantern", "x": 0, "y": 20, "direction": [1, 0],
                    "maxDistance": 200, "color": "#ffffff",
                    "requires": [{"id": "lantern-valve", "state": True}],
                }],
                "mirrors": [], "prisms": [],
                "receivers": [{"id": "lantern-receiver", "x": 120, "y": 20, "radius": 14}],
                "obstacles": [],
            },
        )
        puzzle.update_light_network()
>       assert puzzle.states["lantern-receiver"] is False
E       KeyError: 'lantern-receiver'

tests/test_custom_level.py:7110: KeyError
```

### FAILED: tests.test_custom_level :: test_ep1_frost_zones_keep_their_own_exposure_limits

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'short-frost' not in {'long-frost': 1.0, 'short-frost': 0.0}

```
def test_ep1_frost_zones_keep_their_own_exposure_limits() -> None:
        from types import SimpleNamespace
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        puzzle = CustomLevelPuzzle({
            "type": "reach_exit",
            "campaign_runtime": {
                "schema_version": 1,
                "kind": "aurora_vault",
                "aligned_orientation": 2,
                "ordered_sequences": [{"id": "aurora-beacons", "steps": ["vault-beacon"]}],
                "rotating_fans": [], "deflectors": [],
                "frost_zones": [
                    {"id": "short-frost", "x": 0, "y": 0, "w": 100, "h": 100,
                     "max_exposure_seconds": 1.0, "recovery_seconds": 2.0,
                     "damage_interval_seconds": 1.0, "temperature": -42,
                     "control_activate_at": -30, "control_release_at": -20},
                    {"id": "long-frost", "x": 200, "y": 0, "w": 100, "h": 100,
                     "max_exposure_seconds": 5.0, "recovery_seconds": 8.0,
                     "damage_interval_seconds": 4.0, "temperature": -42,
                     "control_activate_at": -30, "control_release_at": -20},
                ],
                "phased_currents": [], "pressure_pulses": [], "thermal_fields": [],
                "root_weights": [], "anchors": [], "mirror_requirements": [],
            },
        })
        puzzle.states["vault-beacon"] = True
        actor = SimpleNamespace(x=210.0, y=10.0, width=20.0, height=20.0)
        assert puzzle._update_campaign_frost_environment((actor,), 1.0) is False
        assert puzzle.frost_zone_exposure_by_player[0]["long-frost"] == 1.0
>       assert "short-frost" not in puzzle.frost_zone_exposure_by_player[0]
E       AssertionError: assert 'short-frost' not in {'long-frost': 1.0, 'short-frost': 0.0}

tests/test_custom_level.py:7250: AssertionError
```

### FAILED: tests.test_editor_references :: test_deleting_referenced_movable_object_detaches_mechanic_dependencies

- Where: `tests.test_editor_references`
- Message: AssertionError: assert [] == ['crate-b']

```
make_editor = <function make_editor.<locals>.factory at 0x7f3b5dce6de0>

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
make_editor = <function make_editor.<locals>.factory at 0x7f3b5dce7600>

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

### FAILED: tests.test_editor_school_companion_inspector :: test_school_and_diver_palette_tools_create_selectable_linked_objects[school_waypoint-school_route]

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert ('school_start', 0) == ('school_route', 0)

```
tool = 'school_waypoint', expected_key = 'school_route'

    @pytest.mark.parametrize(
        ("tool", "expected_key"),
        [
            ("school_start", "school_start"),
            ("school_waypoint", "school_route"),
            ("school_lure", "school_lure"),
            ("school_plate", "school_plate"),
            ("school_entity_current", "school_entity_current"),
            ("diver_plate", "diver_plates"),
        ],
    )
    def test_school_and_diver_palette_tools_create_selectable_linked_objects(tool, expected_key):
        from orca_game.editor.geometry import hit_test
    
        editor = _editor()
        editor.tool = tool
        editor.place((420.0, 280.0))
        assert editor.selected is not None
        assert editor.selected[0] == expected_key
        item = editor._property_item()
        assert isinstance(item, dict)
        if "device_id" in item:
            assert item["device_id"] in {
                device["id"] for device in editor.doc["puzzle_devices"]
            }
>       assert hit_test(editor.doc, (420.0, 280.0)) == editor.selected
E       AssertionError: assert ('school_start', 0) == ('school_route', 0)
E         At index 0 diff: 'school_start' != 'school_route'
E         Use -v to get more diff

tests/test_editor_school_companion_inspector.py:152: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_school_and_diver_palette_tools_create_selectable_linked_objects[school_lure-school_lure]

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert ('school_start', 0) == ('school_lure', 0)

```
tool = 'school_lure', expected_key = 'school_lure'

    @pytest.mark.parametrize(
        ("tool", "expected_key"),
        [
            ("school_start", "school_start"),
            ("school_waypoint", "school_route"),
            ("school_lure", "school_lure"),
            ("school_plate", "school_plate"),
            ("school_entity_current", "school_entity_current"),
            ("diver_plate", "diver_plates"),
        ],
    )
    def test_school_and_diver_palette_tools_create_selectable_linked_objects(tool, expected_key):
        from orca_game.editor.geometry import hit_test
    
        editor = _editor()
        editor.tool = tool
        editor.place((420.0, 280.0))
        assert editor.selected is not None
        assert editor.selected[0] == expected_key
        item = editor._property_item()
        assert isinstance(item, dict)
        if "device_id" in item:
            assert item["device_id"] in {
                device["id"] for device in editor.doc["puzzle_devices"]
            }
>       assert hit_test(editor.doc, (420.0, 280.0)) == editor.selected
E       AssertionError: assert ('school_start', 0) == ('school_lure', 0)
E         At index 0 diff: 'school_start' != 'school_lure'
E         Use -v to get more diff

tests/test_editor_school_companion_inspector.py:152: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_school_and_diver_palette_tools_create_selectable_linked_objects[school_plate-school_plate]

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert ('school_start', 0) == ('school_plate', 0)

```
tool = 'school_plate', expected_key = 'school_plate'

    @pytest.mark.parametrize(
        ("tool", "expected_key"),
        [
            ("school_start", "school_start"),
            ("school_waypoint", "school_route"),
            ("school_lure", "school_lure"),
            ("school_plate", "school_plate"),
            ("school_entity_current", "school_entity_current"),
            ("diver_plate", "diver_plates"),
        ],
    )
    def test_school_and_diver_palette_tools_create_selectable_linked_objects(tool, expected_key):
        from orca_game.editor.geometry import hit_test
    
        editor = _editor()
        editor.tool = tool
        editor.place((420.0, 280.0))
        assert editor.selected is not None
        assert editor.selected[0] == expected_key
        item = editor._property_item()
        assert isinstance(item, dict)
        if "device_id" in item:
            assert item["device_id"] in {
                device["id"] for device in editor.doc["puzzle_devices"]
            }
>       assert hit_test(editor.doc, (420.0, 280.0)) == editor.selected
E       AssertionError: assert ('school_start', 0) == ('school_plate', 0)
E         At index 0 diff: 'school_start' != 'school_plate'
E         Use -v to get more diff

tests/test_editor_school_companion_inspector.py:152: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_school_and_diver_palette_tools_create_selectable_linked_objects[school_entity_current-school_entity_current]

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert ('school_start', 0) == ('school_entity_current', 0)

```
tool = 'school_entity_current', expected_key = 'school_entity_current'

    @pytest.mark.parametrize(
        ("tool", "expected_key"),
        [
            ("school_start", "school_start"),
            ("school_waypoint", "school_route"),
            ("school_lure", "school_lure"),
            ("school_plate", "school_plate"),
            ("school_entity_current", "school_entity_current"),
            ("diver_plate", "diver_plates"),
        ],
    )
    def test_school_and_diver_palette_tools_create_selectable_linked_objects(tool, expected_key):
        from orca_game.editor.geometry import hit_test
    
        editor = _editor()
        editor.tool = tool
        editor.place((420.0, 280.0))
        assert editor.selected is not None
        assert editor.selected[0] == expected_key
        item = editor._property_item()
        assert isinstance(item, dict)
        if "device_id" in item:
            assert item["device_id"] in {
                device["id"] for device in editor.doc["puzzle_devices"]
            }
>       assert hit_test(editor.doc, (420.0, 280.0)) == editor.selected
E       AssertionError: assert ('school_start', 0) == ('school_entity_current', 0)
E         At index 0 diff: 'school_start' != 'school_entity_current'
E         Use -v to get more diff

tests/test_editor_school_companion_inspector.py:152: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_campaign_school_imports_have_stable_editable_waypoint_ids[2]

- Where: `tests.test_editor_school_companion_inspector`
- Message: KeyError: 'id'

```
level_number = 2

    @pytest.mark.parametrize("level_number", [2, 11])
    def test_campaign_school_imports_have_stable_editable_waypoint_ids(level_number):
        from orca_game.custom_level import dumps_level, from_campaign_level, loads_level, validate_level
        from orca_game.world import create_campaign_level
    
        document = from_campaign_level(create_campaign_level(level_number))
        school = document["objective"]["school"]
        assert isinstance(school["start"], dict)
        assert school["route"]
>       waypoint_ids = [item["id"] for item in school["route"]]
E       KeyError: 'id'

tests/test_editor_school_companion_inspector.py:358: KeyError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_campaign_school_imports_have_stable_editable_waypoint_ids[11]

- Where: `tests.test_editor_school_companion_inspector`
- Message: KeyError: 'id'

```
level_number = 11

    @pytest.mark.parametrize("level_number", [2, 11])
    def test_campaign_school_imports_have_stable_editable_waypoint_ids(level_number):
        from orca_game.custom_level import dumps_level, from_campaign_level, loads_level, validate_level
        from orca_game.world import create_campaign_level
    
        document = from_campaign_level(create_campaign_level(level_number))
        school = document["objective"]["school"]
        assert isinstance(school["start"], dict)
        assert school["route"]
>       waypoint_ids = [item["id"] for item in school["route"]]
E       KeyError: 'id'

tests/test_editor_school_companion_inspector.py:358: KeyError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_campaign_level_21_duet_import_has_stable_role_and_device_records

- Where: `tests.test_editor_school_companion_inspector`
- Message: KeyError: 'role'

```
def test_campaign_level_21_duet_import_has_stable_role_and_device_records():
        from orca_game.custom_level import dumps_level, from_campaign_level, loads_level, validate_level
        from orca_game.world import create_campaign_level
    
        document = from_campaign_level(create_campaign_level(21))
        objective = document["objective"]
        duet = objective["duet"]
        plates = objective["diver_plates"]
>       assert {plate["role"] for plate in plates} == {"Dawn", "Dusk"}
E       KeyError: 'role'

tests/test_editor_school_companion_inspector.py:379: KeyError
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
>       assert any("contained in the level" in message for message in errors)
E       assert False
E        +  where False = any(<generator object test_diver_plate_validator_rejects_duplicate_ids_and_out_of_level_rectangles.<locals>.<genexpr> at 0x7f3b5eab9f20>)

tests/test_editor_school_companion_inspector.py:417: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_deleting_school_and_companion_devices_removes_invalid_dependent_records

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='school member_offsets must contain at least one number', object_id='object...ionIssue(severity='error', message='prerequisite-device.label must be a non-empty string', object_id='puzzle_devices')]

```
def test_deleting_school_and_companion_devices_removes_invalid_dependent_records():
        from orca_game.custom_level import validate_level
    
        editor = _editor()
        editor.doc["puzzle_devices"] = [
            {"id": "lure-device", "x": 400.0, "y": 200.0, "initial_state": False},
            {"id": "task-device", "x": 500.0, "y": 200.0, "initial_state": False},
            {"id": "prerequisite-device", "x": 600.0, "y": 200.0, "initial_state": False},
        ]
        editor.doc["objective"].update({
            "school": {
                "start": {"x": 100.0, "y": 100.0},
                "bounds": [0.0, 0.0, 4800.0, 840.0],
                "lure": {
                    "device_id": "lure-device", "x": 400.0, "y": 200.0,
                    "radius": 500.0, "arrival_radius": 40.0,
                },
            },
            "companion": {
                "enabled": True,
                "task": {
                    "x": 500.0, "y": 200.0, "device_id": "task-device",
                    "prerequisites": [{"id": "prerequisite-device", "state": True}],
                },
            },
        })
        editor._detach_references({"lure-device", "task-device"})
        assert "lure" not in editor.doc["objective"]["school"]
        assert "task" not in editor.doc["objective"]["companion"]
        assert {item["id"] for item in editor.doc["puzzle_devices"]} == {"prerequisite-device"}
>       assert not [
            issue for issue in validate_level(editor.doc)
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='school member_offsets must contain at least one number', object_id='object...ionIssue(severity='error', message='prerequisite-device.label must be a non-empty string', object_id='puzzle_devices')]

tests/test_editor_school_companion_inspector.py:451: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_deleting_a_duet_role_device_removes_the_incomplete_duet_profile

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='dusk.label must be a non-empty string', object_id='puzzle_devices')]

```
def test_deleting_a_duet_role_device_removes_the_incomplete_duet_profile():
        from orca_game.custom_level import validate_level
    
        editor = _editor()
        editor.doc["puzzle_devices"] = [
            {"id": "dawn", "x": 100.0, "y": 100.0, "initial_state": False},
            {"id": "dusk", "x": 300.0, "y": 100.0, "initial_state": False},
            {"id": "solo", "x": 500.0, "y": 100.0, "initial_state": False},
            {"id": "cache", "x": 700.0, "y": 100.0, "initial_state": False},
        ]
        editor.doc["objective"].update({
            "duet": {
                "min_players": 2, "dawn_device": "dawn", "dusk_device": "dusk",
                "solo_switch_device": "solo", "cache_device": "cache",
            },
            "diver_plates": [
                {"id": "dawn-plate", "role": "Dawn", "device_id": "dawn",
                 "x": 50.0, "y": 50.0, "w": 100.0, "h": 50.0, "actor_index": 0},
                {"id": "dusk-plate", "role": "Dusk", "device_id": "dusk",
                 "x": 250.0, "y": 50.0, "w": 100.0, "h": 50.0, "actor_index": 1},
            ],
        })
        editor._detach_references({"dawn"})
        assert "duet" not in editor.doc["objective"]
        assert [plate["id"] for plate in editor.doc["objective"]["diver_plates"]] == ["dusk-plate"]
        assert "dawn" not in {device["id"] for device in editor.doc["puzzle_devices"]}
>       assert not [
            issue for issue in validate_level(editor.doc)
            if issue.severity == "error"
        ]
E       AssertionError: assert not [ValidationIssue(severity='error', message='dusk.label must be a non-empty string', object_id='puzzle_devices')]

tests/test_editor_school_companion_inspector.py:483: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: AssertionError: ['objective.school.route[0].id must be a non-empty string']

```
make_editor = <function make_editor.<locals>.factory at 0x7f3b5dc29a80>, source_kind = 'campaign'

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
E               AssertionError: ['objective.school.route[0].id must be a non-empty string']
E               assert not [ValidationIssue(severity='error', message='objective.school.route[0].id must be a non-empty string', object_id='objective.school')]

tests/test_editor_smoke.py:49: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: campaign_deflector did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x7f3b5dc2a0c0>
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
            if tool in {"breath_zone", "pressure_zone", "pressure_dome", "pressure_field"}:
                x = 300 + index * 3
                editor.place_rectangle((x, 280), (x + 80, 360))
            else:
                editor.place((300 + index * 3, 320))
            after = dumps_level(editor.doc)
            if tool == "acoustic_chamber":
                bounds = editor.doc["objective"]["acoustic_memory"]["bounds"]
                assert bounds == {
                    "x": max(0.0, 300.0 + index * 3 - 180.0),
                    "y": 200.0, "w": 360.0, "h": 240.0,
                }
            if tool in no_op_tools:
                assert after == before, f"{tool} unexpectedly changed the document"
            else:
>               assert after != before, f"{tool} did not add or update an authored item"
E               AssertionError: campaign_deflector did not add or update an authored item
E               assert '{\n  "format": "orca-level",\n  "version": 1,\n  "name": "Untitled Reef",\n  "author": "",\n  "description": "",\n  "...y_per_second": 32.0,\n    "warning_at": 60.0,\n    "grace_seconds": 3.0,\n    "damage_interval_seconds": 2.0\n  }\n}\n' != '{\n  "format": "orca-l
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[2]

- Where: `tests.test_import_all_levels_playable`
- Message: AssertionError: (2, ['objective.school.route[0].id must be a non-empty string'])

```
number = 2

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
>       assert not errors, (number, errors)
E       AssertionError: (2, ['objective.school.route[0].id must be a non-empty string'])
E       assert not ['objective.school.route[0].id must be a non-empty string']

tests/test_import_all_levels_playable.py:15: AssertionError
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[11]

- Where: `tests.test_import_all_levels_playable`
- Message: AssertionError: (11, ['objective.school.route[0].id must be a non-empty string'])

```
number = 11

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
>       assert not errors, (number, errors)
E       AssertionError: (11, ['objective.school.route[0].id must be a non-empty string'])
E       assert not ['objective.school.route[0].id must be a non-empty string']

tests/test_import_all_levels_playable.py:15: AssertionError
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[21]

- Where: `tests.test_import_all_levels_playable`
- Message: AssertionError: (21, ['objective.diver_plates[0].id must be a non-empty string', 'objective.diver_plates[1].id must be a non-empty string'])

```
number = 21

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
>       assert not errors, (number, errors)
E       AssertionError: (21, ['objective.diver_plates[0].id must be a non-empty string', 'objective.diver_plates[1].id must be a non-empty string'])
E       assert not ['objective.diver_plates[0].id must be a non-empty string', 'objective.diver_plates[1].id must be a non-empty string']

tests/test_import_all_levels_playable.py:15: AssertionError
```

### FAILED: tests.test_level_eighteen :: test_custom_hadal_station_window_is_interrupted_when_recovery_ends

- Where: `tests.test_level_eighteen`
- Message: assert False

```
def test_custom_hadal_station_window_is_interrupted_when_recovery_ends():
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        station_id = "hadal-sovereign-station"
        puzzle = CustomLevelPuzzle(
            {
                "type": "reach_exit",
                "boss_station": {
                    "trigger": "device", "device_id": station_id,
                    "active_state": True, "requires_complete": True,
                    "requires_boss_recovery": True,
                    "min_boss_recovery_seconds": 0.5,
                    "window_seconds": 1.7, "cooldown_seconds": 1.3,
                },
            },
            devices=[{
                "id": station_id, "label": "Pressure Core Station",
                "x": 4480.0, "y": 335.0, "initial_state": False,
                "required": False,
            }],
        )
        diver = Player(x=4480 - 33, y=335 - 21.5)
        boss = SimpleNamespace(defeated=False, dash_state=None, attack_timer=0.6)
    
        puzzle.update_boss_station(0.0, boss)
        assert "exposed" in puzzle.interact(diver).lower()
        assert puzzle.is_boss_vulnerable()
    
        boss.dash_state = {"phase": "dashing"}
        puzzle.update_boss_station(0.05, boss)
        assert not puzzle.is_boss_vulnerable()
        assert not puzzle.boss_station_ready
    
        boss.dash_state = None
        boss.attack_timer = 0.6
        puzzle.update_boss_station(0.0, boss)
        assert not puzzle.is_boss_vulnerable()
>       assert puzzle.boss_station_ready
E       assert False
E        +  where False = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7f3b600185f0>.boss_station_ready

tests/test_level_eighteen.py:528: AssertionError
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
        # Reviewed 2026-12-15. Custom levels use number 0, so every `== N` below is False for them.
        #   ga
```

## Slowest tests

- 4.13s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 2.44s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.38s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.62s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]
- 0.81s  tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels

