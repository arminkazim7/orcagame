# Orca Adventure Pygame port test report

- Generated: 2026-12-15T08:08:25+00:00
- Commit: `0ae5405351871a874984a9a57373e81a67cd0921` (`main`)
- Commit subject: Consolidate ports/pygame/README.md
- Total: 1358  ·  passed 1340  ·  failed 18  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (18)

### FAILED: tests.test_custom_level :: test_level_three_campaign_import_requires_all_four_hearts

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'boss_statio...lete_devices'} == {'required_st...lete_devices'}

```
def test_level_three_campaign_import_requires_all_four_hearts() -> None:
        document = from_campaign_level(create_campaign_level(3))
        expected = [
            {"id": "tide-heart", "state": True},
            {"id": "glow-heart", "state": True},
            {"id": "deep-echo-shell", "state": True},
            {"id": "root-heart", "state": True},
        ]
    
>       assert document["objective"] == {
            "type": "complete_devices",
            "required_states": expected,
        }
E       AssertionError: assert {'boss_statio...lete_devices'} == {'required_st...lete_devices'}
E         Omitting 2 identical items, use -vv to show
E         Left contains 1 more item:
E         {'boss_station': {'cooldown_seconds': 0.0,
E                           'hint': 'CORAL WARDEN CORE EXPOSED — FIRE!',
E                           'requires_complete': True,
E                           'trigger': 'sonar',
E                           'window_seconds': 2.2}}
E         Use -v to get more diff

tests/test_custom_level.py:342: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_recovery_preserves_optional_mechanics_key_presence

- Where: `tests.test_custom_level`
- Message: AssertionError: assert [{'id': 'grav...'x': 10, ...}] == [{'id': 'grav... 10, 'y': 20}]

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-0/test_editor_recovery_preserves0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7083b5187140>

    def test_editor_recovery_preserves_optional_mechanics_key_presence(tmp_path, monkeypatch) -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["puzzle_devices"] = [
            {"id": "mooring-a", "label": "Mooring", "x": 40, "y": 50, "initial_state": False},
            {"id": "kelp-controller", "label": "Kelp controller", "x": 60, "y": 70, "initial_state": False},
        ]
        editor.doc["gravity_fields"] = [
            {"id": "gravity-a", "x": 10, "y": 20, "radius": 30, "strength": 1.0}
        ]
        editor.doc["moving_platforms"] = [{
            "id": "platform-a", "x": 40, "y": 50, "w": 80, "h": 20,
            "min_x": 40, "max_x": 120, "target_x": 120, "mooring_device": "mooring-a",
        }]
        editor.doc["kelp_fields"] = [{
            "id": "kelp-a", "x": 60, "y": 70, "w": 80, "h": 120,
            "device_id": "kelp-controller", "gate": None,
        }]
        editor.path = None
        editor.recovery_session_id = "mechanics-session"
        monkeypatch.setattr(Editor, "_recovery_directory", lambda self: tmp_path)
        editor.recovery_path = editor._recovery_path_for(None)
    
        editor._write_recovery_copy()
        editor.recovery_candidates = editor._find_recovery_files()
        editor.recovery_index = 0
    
        assert editor.recover_selected() is True
>       assert editor.doc["gravity_fields"] == [{"id": "gravity-a", "x": 10, "y": 20, "radius": 30}]
E       AssertionError: assert [{'id': 'grav...'x': 10, ...}] == [{'id': 'grav... 10, 'y': 20}]
E         At index 0 diff: {'id': 'gravity-a', 'x': 10, 'y': 20, 'radius': 30, 'strength': 1.0} != {'id': 'gravity-a', 'x': 10, 'y': 20, 'radius': 30}
E         Use -v to get more diff

tests/test_custom_level.py:896: AssertionError
```

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[13]

- Where: `tests.test_custom_level`
- Message: assert (0.0, 0.0, 4800.0, 540.0) == (0.0, 70.0, 4800.0, 770.0)

```
number = 13

    @pytest.mark.parametrize("number", [13, 18])
    def test_rw4_imported_environment_profiles_match_campaign_system(number: int) -> None:
        """Imported breath/pressure profiles preserve campaign geometry and responses."""
        authored = Game(level_number=number)
        document = from_campaign_level(create_campaign_level(number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
            custom_puzzle_devices=tuple(restored["puzzle_devices"]),
        )
    
        if number == 13:
            campaign_system = authored.breath_system
            custom_system = custom.breath_system
            assert campaign_system is not None and custom_system is not None
>           assert custom_system.zone == campaign_system.zone
E           assert (0.0, 0.0, 4800.0, 540.0) == (0.0, 70.0, 4800.0, 770.0)
E             At index 1 diff: 0.0 != 70.0
E             Use -v to get more diff

tests/test_custom_level.py:3399: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_eleven_school_and_companion_share_gated_obstacle_aware_current

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'waiting' in ''

```
def test_level_eleven_school_and_companion_share_gated_obstacle_aware_current() -> None:
        document = from_campaign_level(create_campaign_level(11))
        school = document["objective"]["school"]
        assert school["entity_current"]["device_id"] == "crosswind-fan"
        assert len(school["entity_current"]["members"]) == 2
        assert document["objective"]["companion"]["task"]["prerequisites"]
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
    
        game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )
        puzzle = game.puzzle
        puzzle.school_config["route"] = []
        puzzle.school_config["lure"] = None
        puzzle.school_x, puzzle.school_y = 2000.0, 350.0
        puzzle.companion_x, puzzle.companion_y = 2000.0, 350.0
        puzzle.states["crosswind-fan"] = 1
        school_before = puzzle.school_x
        companion_before = puzzle.companion_x
        puzzle.update_entities_current(0.05, (game.player,))
        assert puzzle.school_x > school_before
        assert puzzle.companion_x > companion_before
    
        puzzle.companion_mode = "assist"
        puzzle.companion_x, puzzle.companion_y = 4200.0, 320.0
        puzzle.states["amber-spore-bell"] = True
        puzzle.states["teal-spore-bell"] = True
        puzzle.states["violet-spore-bell"] = True
        puzzle.states["crosswind-fan"] = 1
        puzzle.states["mooncap-frond"] = False
        puzzle.update_companion(0.1, game.player)
        assert puzzle.states["central-bloom"] is False
>       assert "waiting" in puzzle.last_hint.lower()
E       AssertionError: assert 'waiting' in ''
E        +  where '' = <built-in method lower of str object at 0xb3d3f0>()
E        +    where <built-in method lower of str object at 0xb3d3f0> = ''.lower
E        +      where '' = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7083b545d880>.last_hint

tests/test_custom_level.py:4062: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_places_and_inspects_kelp_growth_and_gate_fields

- Where: `tests.test_custom_level`
- Message: assert (<rect(820, 200, 160, 200)> is not None and (160, 200) == (180, 100)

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
        assert specs["gate"][2] == "null"
    
        editor._apply_inspector_value("growth_rate", 0.9)
        editor._apply_inspector_value("gate", "[1000,200,30,160]")
        assert field["growth_rate"] == pytest.approx(0.9)
        assert field["gate"] == [1000, 200, 30, 160]
        editor._apply_inspector_value("gate", "[1,2,-3,4]")
        assert field["gate"] == [1000, 200, 30, 160]
        assert "positive dimensions" in editor.message.lower()
    
        bounds = editor.object_bounds("kelp_fields", 0)
>       assert bounds is not None and (bounds.width, bounds.height) == (180, 100)
E       assert (<rect(820, 200, 160, 200)> is not None and (160, 200) == (180, 100)
E         At index 0 diff: 160 != 180
E         Use -v to get more diff)

tests/test_custom_level.py:4221: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: assert True == False

```
def test_level_twenty_one_duet_roles_and_solo_release_match_campaign() -> None:
        document = from_campaign_level(create_campaign_level(21))
        assert len(document["objective"]["diver_plates"]) == 2
        assert document["objective"]["duet"]["min_players"] == 2
        assert not [
            issue for issue in validate_level(loads_level(dumps_level(document)))
            if issue.severity == "error"
        ]
        campaign = Game(level_number=21, coop=True)
        custom = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
            coop=True,
        )
        assert campaign.partner is not None and custom.partner is not None
        for game in (campaign, custom):
            game.player.x = 3750.0 - game.player.width / 2
            game.player.y = 330.0 - game.player.height / 2
            game.partner.x = 4000.0 - game.partner.width / 2
            game.partner.y = 330.0 - game.partner.height / 2
    
        campaign.puzzle.update(0.0, campaign.player, campaign.partner)
        custom.puzzle.update_diver_occupancy((custom.player, custom.partner))
        for device_id in ("sanctum-dawn-role", "sanctum-dusk-role"):
            assert custom.puzzle.states[device_id] == campaign.puzzle.states[device_id]
        assert custom.puzzle.duet_ready is True
        assert custom.puzzle.duet_ready == campaign.puzzle.duet_ready
>       assert custom.puzzle.states["sanctum-duet-cache"] == (
            campaign.puzzle.states["sanctum-duet-cache"]
        )
E       assert True == False

tests/test_custom_level.py:4410: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[10]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'assist' in 'companion: complete the assigned task.'

```
level_number = 10

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = Game(level_number=level_number)
        imported = restored["objective"]["companion"]
        campaign_puzzle, custom_puzzle = campaign.puzzle, custom.puzzle
    
        # The imported companion starts at the same authored recovery point.
        start = imported["start"]
        assert (custom_puzzle.companion_x, custom_puzzle.companion_y) == pytest.approx(
            (start["x"], start["y"])
        )
        assert campaign_puzzle.companion_position == pytest.approx(
            (start["x"], start["y"])
        )
    
        # Exercise the actual follow -> wait -> assist command cycle for both games.
        for game in (campaign, custom):
            game.player.x = start["x"] - game.player.width / 2
            game.player.y = start["y"] - game.player.height / 2
            assert "hold position" in game.puzzle.interact(game.player).lower()
>           assert "assist" in game.puzzle.interact(game.player).lower()
E           AssertionError: assert 'assist' in 'companion: complete the assigned task.'
E            +  where 'companion: complete the assigned task.' = <built-in method lower of str object at 0x7083b7dfda20>()
E            +    where <built-in method lower of str object at 0x7083b7dfda20> = 'Companion: complete the assigned task.'.lower
E            +      where 'Companion: complete the assigned task.' = <bound method CustomLevelPuzzle.interact of <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7083b79ae960>>(Player(x=387.0, y=228.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where <bound method CustomLevelPuzzle.interact of <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7083b79ae9
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[11]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'assist' in 'companion: complete the assigned task.'

```
level_number = 11

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = Game(level_number=level_number)
        imported = restored["objective"]["companion"]
        campaign_puzzle, custom_puzzle = campaign.puzzle, custom.puzzle
    
        # The imported companion starts at the same authored recovery point.
        start = imported["start"]
        assert (custom_puzzle.companion_x, custom_puzzle.companion_y) == pytest.approx(
            (start["x"], start["y"])
        )
        assert campaign_puzzle.companion_position == pytest.approx(
            (start["x"], start["y"])
        )
    
        # Exercise the actual follow -> wait -> assist command cycle for both games.
        for game in (campaign, custom):
            game.player.x = start["x"] - game.player.width / 2
            game.player.y = start["y"] - game.player.height / 2
            assert "hold position" in game.puzzle.interact(game.player).lower()
>           assert "assist" in game.puzzle.interact(game.player).lower()
E           AssertionError: assert 'assist' in 'companion: complete the assigned task.'
E            +  where 'companion: complete the assigned task.' = <built-in method lower of str object at 0x7083b7dfda20>()
E            +    where <built-in method lower of str object at 0x7083b7dfda20> = 'Companion: complete the assigned task.'.lower
E            +      where 'Companion: complete the assigned task.' = <bound method CustomLevelPuzzle.interact of <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7083b4fe6270>>(Player(x=307.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where <bound method CustomLevelPuzzle.interact of <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7083b4fe62
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[12]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'assist' in 'kelp sprite: open the seed-stone current.'

```
level_number = 12

    @pytest.mark.parametrize("level_number", [10, 11, 12])
    def test_campaign_companion_progression_matches_custom_after_round_trip(level_number: int) -> None:
        """Compare companion commands, gating and completion against each authored puzzle."""
        document = from_campaign_level(create_campaign_level(level_number))
        restored = loads_level(dumps_level(document))
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = Game(level_number=level_number)
        imported = restored["objective"]["companion"]
        campaign_puzzle, custom_puzzle = campaign.puzzle, custom.puzzle
    
        # The imported companion starts at the same authored recovery point.
        start = imported["start"]
        assert (custom_puzzle.companion_x, custom_puzzle.companion_y) == pytest.approx(
            (start["x"], start["y"])
        )
        assert campaign_puzzle.companion_position == pytest.approx(
            (start["x"], start["y"])
        )
    
        # Exercise the actual follow -> wait -> assist command cycle for both games.
        for game in (campaign, custom):
            game.player.x = start["x"] - game.player.width / 2
            game.player.y = start["y"] - game.player.height / 2
            assert "hold position" in game.puzzle.interact(game.player).lower()
>           assert "assist" in game.puzzle.interact(game.player).lower()
E           AssertionError: assert 'assist' in 'kelp sprite: open the seed-stone current.'
E            +  where 'kelp sprite: open the seed-stone current.' = <built-in method lower of str object at 0x7083b80500f0>()
E            +    where <built-in method lower of str object at 0x7083b80500f0> = 'Kelp sprite: open the seed-stone current.'.lower
E            +      where 'Kelp sprite: open the seed-stone current.' = <bound method LevelTwelvePuzzle.interact of <orca_game.level_twelve.LevelTwelvePuzzle object at 0x7083b7b1dfd0>>(Player(x=287.0, y=223.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E            +        where <bound method LevelTwelvePuzzle.interact of <orca_game.level_twelve.LevelTwelvePuzzle object at 0x
```

### FAILED: tests.test_custom_level :: test_campaign_companion_recovery_policy_is_preserved_in_custom_imports

- Where: `tests.test_custom_level`
- Message: assert (True, False) == (True, True)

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
>           assert (
                companion["recover_to_start"],
                companion["recover_during_assist"],
            ) == policy
E           assert (True, False) == (True, True)
E             At index 1 diff: False != True
E             Use -v to get more diff

tests/test_custom_level.py:5101: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_eleven_living_school_campaign_custom_route_and_device_parity

- Where: `tests.test_custom_level`
- Message: assert (2010.1034694...8977367802293) == approx((2002.....0 ± 3.5e-04))

```
def test_level_eleven_living_school_campaign_custom_route_and_device_parity() -> None:
        from orca_game.level_eleven import LevelElevenPuzzle
    
        document = from_campaign_level(create_campaign_level(11))
        restored = loads_level(dumps_level(document))
        custom_game = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        campaign = LevelElevenPuzzle()
        custom = custom_game.puzzle
    
        def interact_both(device_id: str, x: float, y: float) -> None:
            actor_campaign = Player(x=x - 33.0, y=y - 21.5)
            actor_custom = Player(x=x - 33.0, y=y - 21.5)
            campaign.interact(actor_campaign)
            custom.nearest(actor_custom)
            custom.interact(actor_custom)
            assert custom.states[device_id] == campaign.states[device_id]
    
        def advance(steps: int = 1) -> None:
            for _ in range(steps):
                campaign.update(0.05)
                campaign.update_entities_current(0.05)
                custom.update_entities_current(0.05, (custom_game.player,))
                assert custom.school_position == pytest.approx(campaign.school_position)
    
        advance(30)
        interact_both("amber-spore-bell", 520.0, 340.0)
        advance(120)
        assert custom.school_y < 275.0
        assert campaign.school_y < 275.0
    
        interact_both("teal-spore-bell", 1710.0, 330.0)
        advance(8)
        interact_both("crosswind-fan", 2200.0, 330.0)
        assert custom.states["crosswind-fan"] == campaign.states["crosswind-fan"] == 1
        advance(24)
    
        interact_both("glowfish-lure", 1180.0, 250.0)
        advance(80)
        assert custom.school_lure_satisfied is campaign.school_lure_satisfied
        assert custom.school_lure_satisfied is True
    
        interact_both("violet-spore-bell", 3020.0, 335.0)
        advance(24)
        interact_both("mooncap-frond", 3650.0, 340.0)
        advance(24)
    
        campaign.companion_x, campaign.companion_y = 2000.0, 350.0
        custom.companion_x, custom.companion_y = 2000.0, 350.0
        campaign.school_x, campaign.school_y = 2000.0, 350.0
        custom.school_x, custom.school_y = 2000.0, 350.0
        campaign.update_entities_current(0.05)
        custom.update_entities_current(0.05, (custom_game.player,))
>       ass
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[18-hadal-sovereign]

- Where: `tests.test_custom_level`
- Message: assert True is False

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
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    
        campaign = Game(level_number=level_number)
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        try:
            # Seed the same authored completion state in both runtimes before
            # comparing the guardian's station activation.
            for requirement in restored["objective"].get("required_states", ()):
                device_id, expected = requirement["id"], requirement["state"]
                campaign.puzzle.states[device_id] = expected
                custom.puzzle.states[device_id] = expected
            if hasattr(custom.puzzle, "_refresh_completion"):
                custom.puzzle._refresh_completion()
    
            sx = float(station.get("x", 4480.0))
            sy = float(station.get("y", 335.0))
            actor = Player(x=sx - 33.0, y=sy - 21.5)
    
            if station["trigger"] == "sonar":
                if level_number == 15:
                    safe_seconds = float(station["min_safe_seconds"])
                    campaign.puzzle.boss_station_safe_seconds_by_player[0] = safe_seconds
                    for _ in range(round(safe_seconds / 0.1)):
                        custom.puzzle.update_environment((actor,), 0.1)
                campaign.puzzle.sonar(actor)
  
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[21-frost-jotunn]

- Where: `tests.test_custom_level`
- Message: assert True is False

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
        assert not [
            issue for issue in validate_level(restored)
            if issue.severity == "error"
        ]
    
        campaign = Game(level_number=level_number)
        custom = Game(
            custom_level=to_campaign_level(restored),
            custom_objective=restored["objective"],
        )
        try:
            # Seed the same authored completion state in both runtimes before
            # comparing the guardian's station activation.
            for requirement in restored["objective"].get("required_states", ()):
                device_id, expected = requirement["id"], requirement["state"]
                campaign.puzzle.states[device_id] = expected
                custom.puzzle.states[device_id] = expected
            if hasattr(custom.puzzle, "_refresh_completion"):
                custom.puzzle._refresh_completion()
    
            sx = float(station.get("x", 4480.0))
            sy = float(station.get("y", 335.0))
            actor = Player(x=sx - 33.0, y=sy - 21.5)
    
            if station["trigger"] == "sonar":
                if level_number == 15:
                    safe_seconds = float(station["min_safe_seconds"])
                    campaign.puzzle.boss_station_safe_seconds_by_player[0] = safe_seconds
                    for _ in range(round(safe_seconds / 0.1)):
                        custom.puzzle.update_environment((actor,), 0.1)
                campaign.puzzle.sonar(actor)
     
```

### FAILED: tests.test_custom_level :: test_editor_align_and_distribute_nested_actor_and_light_objects

- Where: `tests.test_custom_level`
- Message: assert 7.0 == 10.0 ± 1.0e-05

```
def test_editor_align_and_distribute_nested_actor_and_light_objects() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["predator_prey"] = {
            "roster": [{"id": "prey-1", "x": 1200.0, "y": 250.0, "species_id": "reef-fish"}],
            "refuges": [],
        }
        editor.doc["light_network"] = {
            "maxBounces": 0, "maxSegments": 16,
            "sources": [{"id": "light-source-a", "x": 2200.0, "y": 250.0, "radius": 10.0}],
            "mirrors": [], "receivers": [], "obstacles": [],
        }
        editor.selected = ("platforms", 0)
        editor.selected_items = {
            ("platforms", 0), ("predator_prey_roster", 0), ("light_sources", 0),
        }
    
        editor.align_selection("left")
        platform = editor.object_bounds("platforms", 0)
        actor = editor.object_bounds("predator_prey_roster", 0)
        source = editor.object_bounds("light_sources", 0)
        assert platform is not None and actor is not None and source is not None
        assert actor.left == platform.left
        assert source.left == platform.left
        # Actor and light-source coordinates are centres, not rectangle origins.
        assert editor.doc["predator_prey"]["roster"][0]["x"] == pytest.approx(12.0)
>       assert editor.doc["light_network"]["sources"][0]["x"] == pytest.approx(10.0)
E       assert 7.0 == 10.0 ± 1.0e-05
E         comparison failed
E         Obtained: 7.0
E         Expected: 10.0 ± 1.0e-05

tests/test_custom_level.py:5816: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_canvas_drag_moves_centred_mechanics_without_adding_xy

- Where: `tests.test_custom_level`
- Message: assert [320.0, 180.0] == [340.0, 200.0]

```
def test_editor_canvas_drag_moves_centred_mechanics_without_adding_xy() -> None:
        import pygame
        from orca_game.editor.shared import SIDEBAR
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["movable_fields"] = [{"id": "magnet", "center": [320.0, 180.0], "radius": 80.0}]
        editor.doc["ecosystem_fields"] = [{"id": "ecosystem", "center": [520.0, 220.0], "radius": 70.0}]
        editor.doc["gravity_fields"] = [{"id": "gravity", "center": [720.0, 260.0], "radius": 60.0}]
    
        for key, index, start in (
            ("movable_fields", 0, (320.0, 180.0)),
            ("ecosystem_fields", 0, (520.0, 220.0)),
            ("gravity_fields", 0, (720.0, 260.0)),
        ):
            editor.selected = (key, index)
            editor.selected_items = {(key, index)}
            editor.drag_world = start
            screen_pos = (
                round(SIDEBAR + (start[0] + editor.grid - editor.camera_x) * editor.zoom),
                round(42 + (start[1] + editor.grid - editor.camera_y) * editor.zoom),
            )
            editor.handle(pygame.event.Event(pygame.MOUSEBUTTONUP, {"button": 1, "pos": screen_pos}))
    
            item = editor.doc[key][index]
>           assert item["center"] == [start[0] + editor.grid, start[1] + editor.grid]
E           assert [320.0, 180.0] == [340.0, 200.0]
E             At index 0 diff: 320.0 != 340.0
E             Use -v to get more diff

tests/test_custom_level.py:5876: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_box_selection_includes_all_copyable_canvas_mechanics

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {('boss_station', 0), ('current_zones', 0), ('echo_surfaces', 0), ('ecosystem_fields', 0), ('gravity_fields', 0), ('kelp_fields', 0), ...} <= set()

```
def test_editor_box_selection_includes_all_copyable_canvas_mechanics() -> None:
        import pygame
        from orca_game.editor.shared import SIDEBAR
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc.update({
            "puzzle_devices": [{"id": "switch", "x": 180, "y": 120}],
            "moving_platforms": [{"id": "lift", "x": 260, "y": 120, "w": 80, "h": 20}],
            "movable_fields": [{"id": "magnet", "center": [420, 160], "radius": 40}],
            "ecosystem_fields": [{"id": "ecosystem", "center": [560, 160], "radius": 40}],
            "gravity_fields": [{"id": "gravity", "center": [700, 160], "radius": 40}],
            "current_zones": [{"id": "current", "x": 780, "y": 120, "w": 80, "h": 80}],
            "echo_surfaces": [{"id": "echo", "x": 900, "y": 120, "w": 80, "h": 20}],
            "kelp_fields": [{"id": "kelp", "x": 1020, "y": 120, "w": 80, "h": 100}],
            "movable_objects": [{"id": "crate", "x": 1140, "y": 120, "w": 40, "h": 40}],
        })
        editor.doc["surface_profile"] = {"holes": [{"id": "opening", "x": 1260, "y": 100, "w": 80, "h": 30}]}
        editor.doc["predator_prey"] = {
            "roster": [{"id": "prey", "x": 1400, "y": 150, "species_id": "reef-fish"}],
            "refuges": [{"id": "refuge", "x": 1480, "y": 120, "w": 80, "h": 60}],
        }
        editor.doc["light_network"] = {
            "sources": [{"id": "source", "x": 1640, "y": 150, "radius": 10}],
            "mirrors": [{"id": "mirror", "deviceId": "mirror-device", "x": 1740, "y": 150}],
            "receivers": [{"id": "receiver", "x": 1840, "y": 150}],
        }
        editor.doc["objective"]["boss_station"] = {
            "id": "station", "x": 1940, "y": 150, "radius": 30,
        }
    
        editor.box_start = (0.0, 0.0)
        end = (2100.0, 400.0)
        screen_pos = (
            round(SIDEBAR + (end[0] + editor.grid - editor.camera_x) * editor.zoom),
            round(42 + (end[1] + editor.grid - editor.camera_y) * editor.zoom),
        )
        editor.handle(pygame.event.Event(
            pygame.MOUSEBUTTONUP, {"button": 1, "pos": screen_pos},
        ))
    
        expected = {
            ("puzzle_devices", 0), ("moving_platforms", 0),
            ("movable_fields", 0), ("ecosystem_fields", 0), ("gravity_fields", 0),
            ("current_zones", 0), ("echo_surfa
```

### FAILED: tests.test_custom_level :: test_editor_reverse_tab_cycle_starts_at_last_canvas_object

- Where: `tests.test_custom_level`
- Message: AssertionError: assert ('exit', 0) == ('puzzle_devices', 1)

```
def test_editor_reverse_tab_cycle_starts_at_last_canvas_object() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc["puzzle_devices"] = [
            {"id": "first-switch", "x": 180, "y": 120},
            {"id": "last-switch", "x": 480, "y": 120},
        ]
        editor.selected = None
        editor.selected_items.clear()
    
        editor.cycle_selection(reverse=True)
>       assert editor.selected == ("puzzle_devices", 1)
E       AssertionError: assert ('exit', 0) == ('puzzle_devices', 1)
E         At index 0 diff: 'exit' != 'puzzle_devices'
E         Use -v to get more diff

tests/test_custom_level.py:6237: AssertionError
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

- 7.00s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 5.37s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 4.41s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]
- 3.96s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 3.92s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

