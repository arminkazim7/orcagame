# Orca Adventure Pygame port test report

- Generated: 2026-12-15T08:30:30+00:00
- Commit: `1ab7f63581e57bee0437abd2dcc8e261840fe7d7` (`main`)
- Commit subject: Merge pull request #190 from testuserforme123777-byte/fix/pygame-report-followup-13-failures
- Total: 1358  ·  passed 1351  ·  failed 7  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (7)

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[13]

- Where: `tests.test_custom_level`
- Message: assert [0.0, 70.0, 4800.0, 770.0] == [0.0, 0.0, 4800.0, 540.0]

```
number = 13

    @pytest.mark.parametrize("number", [13, 16, 18])
    def test_campaign_import_extracts_breath_and_pressure_profiles(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        if number == 13:
            profile = document["breath_profile"]
>           assert profile["zone"] == [0.0, 0.0, 4800.0, 540.0]
E           assert [0.0, 70.0, 4800.0, 770.0] == [0.0, 0.0, 4800.0, 540.0]
E             At index 1 diff: 70.0 != 0.0
E             Use -v to get more diff

tests/test_custom_level.py:235: AssertionError
```

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[13]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert [('ice-air-po...190.0, 180.0)] == [('arctic-sur...190.0, 180.0)]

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
            assert custom_system.zone == campaign_system.zone
>           assert [
                (item.id, item.x, item.y, item.width, item.height)
                for item in custom_system.pockets
            ] == [
                (item.id, item.x, item.y, item.width, item.height)
                for item in campaign_system.pockets
            ]
E           AssertionError: assert [('ice-air-po...190.0, 180.0)] == [('arctic-sur...190.0, 180.0)]
E             At index 0 diff: ('ice-air-pocket-1', 385.0, 70.0, 190.0, 180.0) != ('arctic-surface-hole-1', 385.0, 70.0, 190.0, 180.0)
E             Use -v to get more diff

tests/test_custom_level.py:3413: AssertionError
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[3-coral-warden]

- Where: `tests.test_custom_level`
- Message: assert True is False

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

tests/test_custom_level.py:5842: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_sanctum_dawn_dusk_roles_auto_activate_only_for_assigned_divers

- Where: `tests.test_level_twenty_one`
- Message: AssertionError: assert 'sanctum-duet-cache' not in {'sanctum-duet-cache'}

```
def test_sanctum_dawn_dusk_roles_auto_activate_only_for_assigned_divers():
        puzzle = LevelTwentyOnePuzzle()
        dawn_diver = at(3750, 330)
        dusk_diver = at(4000, 330)
    
        puzzle.update(1 / 60, dawn_diver, None)
        assert puzzle.states["sanctum-dawn-role"] is True
        assert puzzle.states["sanctum-dusk-role"] is False
        assert not puzzle.duet_ready
        assert puzzle.states["sanctum-duet-cache"] is False
    
        # A single diver cannot satisfy both player-indexed source roles.
        puzzle.update(1 / 60, dawn_diver, dawn_diver)
        assert not puzzle.duet_ready
        assert puzzle.states["sanctum-duet-cache"] is False
    
        puzzle.update(1 / 60, dawn_diver, dusk_diver)
        assert puzzle.duet_ready
        # Co-op activates the live duet, not the solo-only optional cache.
        assert puzzle.states["sanctum-duet-cache"] is False
>       assert "sanctum-duet-cache" not in puzzle.revealed
E       AssertionError: assert 'sanctum-duet-cache' not in {'sanctum-duet-cache'}
E        +  where {'sanctum-duet-cache'} = <orca_game.level_twenty_one.LevelTwentyOnePuzzle object at 0x7a46a5131460>.revealed

tests/test_level_twenty_one.py:141: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_level_twenty_one_runtime_updates_duet_with_both_players

- Where: `tests.test_level_twenty_one`
- Message: AssertionError: assert 'sanctum-duet-cache' not in {'sanctum-duet-cache'}

```
def test_level_twenty_one_runtime_updates_duet_with_both_players():
        game = Game(level_number=21, coop=True)
        game.player.x, game.player.y = 3750 - 33, 330 - 21.5
        game.partner.x, game.partner.y = 4000 - 33, 330 - 21.5
        game.update(1 / 60)
    
        assert game.puzzle.duet_ready
        assert game.puzzle.states["sanctum-duet-cache"] is False
>       assert "sanctum-duet-cache" not in game.puzzle.revealed
E       AssertionError: assert 'sanctum-duet-cache' not in {'sanctum-duet-cache'}
E        +  where {'sanctum-duet-cache'} = <orca_game.level_twenty_one.LevelTwentyOnePuzzle object at 0x7a46a51333e0>.revealed
E        +    where <orca_game.level_twenty_one.LevelTwentyOnePuzzle object at 0x7a46a51333e0> = <orca_game.game.Game object at 0x7a46a5133a40>.puzzle

tests/test_level_twenty_one.py:253: AssertionError
```

## Slowest tests

- 6.45s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 4.97s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 3.65s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 3.56s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 3.36s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

