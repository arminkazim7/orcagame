# Orca Adventure Pygame port test report

- Generated: 2026-12-15T08:22:08+00:00
- Commit: `843dbfd5e624509def8183c1992b2fa1cd331bd5` (`main`)
- Commit subject: Merge pull request #189 from testuserforme123777-byte/fix/pygame-latest-test-report
- Total: 1358  ·  passed 1345  ·  failed 13  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (13)

### FAILED: tests.test_custom_level :: test_editor_recovery_preserves_optional_mechanics_key_presence

- Where: `tests.test_custom_level`
- Message: AssertionError: assert [{'id': 'grav...'x': 10, ...}] == [{'id': 'grav... 10, 'y': 20}]

```
tmp_path = PosixPath('/tmp/pytest-of-ubuntu/pytest-1/test_editor_recovery_preserves0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7bf0b1d1a2d0>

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

tests/test_custom_level.py:901: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_companion_cycles_modes_and_holds_its_wait_position

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'Companion: a...ssigned task.' == 'Companion: c...ssigned task.'

```
def test_custom_companion_cycles_modes_and_holds_its_wait_position() -> None:
        puzzle = CustomLevelPuzzle(
            {"type": "reach_exit", "companion": {
                "enabled": True, "start": {"x": 100, "y": 100},
                "bounds": [0, 500, 0, 300], "command_radius": 80,
            }},
        )
        actor = type("Actor", (), {
            "x": 90.0, "y": 90.0, "center_x": 100.0, "center_y": 100.0,
            "facing": 1,
        })()
        assert puzzle.interact(actor) == "Companion: hold position."
        wait_position = (puzzle.companion_x, puzzle.companion_y)
        actor.center_x = 350.0
        puzzle.update_companion(0.1, actor)
        assert (puzzle.companion_x, puzzle.companion_y) == wait_position
        actor.center_x = 100.0
>       assert puzzle.interact(actor) == "Companion: complete the assigned task."
E       AssertionError: assert 'Companion: a...ssigned task.' == 'Companion: c...ssigned task.'
E         - Companion: complete the assigned task.
E         ?                   ^
E         + Companion: assist by completing the assigned task.
E         ?            ++++++++++       ^^^

tests/test_custom_level.py:2860: AssertionError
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

tests/test_custom_level.py:3404: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_waits_for_authored_root_sequence

- Where: `tests.test_custom_level`
- Message: assert False is True

```
def test_level_ten_companion_import_waits_for_authored_root_sequence() -> None:
        document = from_campaign_level(create_campaign_level(10))
        companion = document["objective"]["companion"]
        assert companion["task"]["device_id"] == "heart-root-gate"
        assert companion["task"]["prerequisites"] == [
            {"id": "seedling-bud", "state": True},
            {"id": "kelp-fan", "state": 1},
            {"id": "side-root-switch", "state": True},
        ]
        game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )
        puzzle = game.puzzle
        puzzle.companion_mode = "assist"
        puzzle.companion_x, puzzle.companion_y = 3910.0, 340.0
        puzzle.states["seedling-bud"] = True
        puzzle.states["kelp-fan"] = 1
        puzzle.states["side-root-switch"] = False
        puzzle.update_companion(0.1, game.player)
        assert puzzle.states["heart-root-gate"] is False
        puzzle.states["side-root-switch"] = True
        puzzle.update_companion(0.1, game.player)
>       assert puzzle.states["heart-root-gate"] is True
E       assert False is True

tests/test_custom_level.py:4190: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_ten_companion_import_is_live_and_completes_its_authored_task

- Where: `tests.test_custom_level`
- Message: assert False is True

```
def test_level_ten_companion_import_is_live_and_completes_its_authored_task() -> None:
        document = from_campaign_level(create_campaign_level(10))
        companion = document["objective"]["companion"]
        assert companion["name"] == "Kelp sprite"
        assert companion["task"]["device_id"] == "heart-root-gate"
        assert {
            item["id"] for item in companion["task"]["prerequisites"]
        } == {"seedling-bud", "kelp-fan", "side-root-switch"}
        game = Game(
            custom_level=to_campaign_level(loads_level(dumps_level(document))),
            custom_objective=document["objective"],
        )
        puzzle = game.puzzle
        assert puzzle.companion_enabled is True
        for requirement in companion["task"]["prerequisites"]:
            puzzle.states[requirement["id"]] = requirement["state"]
        puzzle.companion_mode = "assist"
        puzzle.companion_x = float(companion["task"]["x"])
        puzzle.companion_y = float(companion["task"]["y"])
        puzzle.update_companion(0.05, game.player)
>       assert puzzle.states["heart-root-gate"] is True
E       assert False is True

tests/test_custom_level.py:4385: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 'sanctum-duet-cache' in set()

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
        assert custom.puzzle.states["sanctum-duet-cache"] == (
            campaign.puzzle.states["sanctum-duet-cache"]
        )
>       assert "sanctum-duet-cache" in custom.puzzle.revealed
E       AssertionError: assert 'sanctum-duet-cache' in set()
E        +  where set() = <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7bf0b1edf3e0>.revealed
E        +    where <orca_game.custom_puzzle.CustomLevelPuzzle object at 0x7bf0b1edf3e0> = <orca_game.game.Game object at 0x7bf0b47c4800>.puzzle

tests/test_custom_level.py:4418: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[10]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'companion_position'. Did you mean: 'companion_wait_position'?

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
            assert "assist" in game.puzzle.interact(game.player).lower()
            assert game.puzzle.companion_mode == "assist"
    
        task = imported["task"]
        task_position = (float(task["x"]), float(task["y"]))
        task_id = str(task["device_id"])
    
        if level_number in (10, 11):
            # Levels 10 and 11 recover to their authored start even during assist.
            # Level 12 intentionally keeps an assisting companion at its task.
            for game in (campaign, custom):
                game.puzzle.companion_x, game.puzzle.companion_y = (
                    task_position[0] - 500.0, task_position[1]
                )
            campaign.puzzle.update_companion(0.05, campaign.player)
            custom.puzzle.update_companion(0.05, custom.player)
            assert campaign.puzzle.companion_mode == custom.puzzle.companion_mode == "follow"
            assert custom.puzzle.companion_position == pytest.approx(
           
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[11]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'companion_position'. Did you mean: 'companion_wait_position'?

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
            assert "assist" in game.puzzle.interact(game.player).lower()
            assert game.puzzle.companion_mode == "assist"
    
        task = imported["task"]
        task_position = (float(task["x"]), float(task["y"]))
        task_id = str(task["device_id"])
    
        if level_number in (10, 11):
            # Levels 10 and 11 recover to their authored start even during assist.
            # Level 12 intentionally keeps an assisting companion at its task.
            for game in (campaign, custom):
                game.puzzle.companion_x, game.puzzle.companion_y = (
                    task_position[0] - 500.0, task_position[1]
                )
            campaign.puzzle.update_companion(0.05, campaign.player)
            custom.puzzle.update_companion(0.05, custom.player)
            assert campaign.puzzle.companion_mode == custom.puzzle.companion_mode == "follow"
            assert custom.puzzle.companion_position == pytest.approx(
           
```

### FAILED: tests.test_custom_level :: test_campaign_companion_progression_matches_custom_after_round_trip[12]

- Where: `tests.test_custom_level`
- Message: AttributeError: 'CustomLevelPuzzle' object has no attribute 'companion_position'. Did you mean: 'companion_wait_position'?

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
            assert "assist" in game.puzzle.interact(game.player).lower()
            assert game.puzzle.companion_mode == "assist"
    
        task = imported["task"]
        task_position = (float(task["x"]), float(task["y"]))
        task_id = str(task["device_id"])
    
        if level_number in (10, 11):
            # Levels 10 and 11 recover to their authored start even during assist.
            # Level 12 intentionally keeps an assisting companion at its task.
            for game in (campaign, custom):
                game.puzzle.companion_x, game.puzzle.companion_y = (
                    task_position[0] - 500.0, task_position[1]
                )
            campaign.puzzle.update_companion(0.05, campaign.player)
            custom.puzzle.update_companion(0.05, custom.player)
            assert campaign.puzzle.companion_mode == custom.puzzle.companion_mode == "follow"
            assert custom.puzzle.companion_position == pytest.approx(
           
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
- Message: assert 3 == 0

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
>       assert source.left == platform.left
E       assert 3 == 0
E        +  where 3 = <rect(3, 246, 14, 14)>.left
E        +  and   0 = <rect(0, 480, 760, 80)>.left

tests/test_custom_level.py:5827: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_reverse_tab_cycle_starts_at_last_canvas_object

- Where: `tests.test_custom_level`
- Message: AssertionError: assert ('platforms', 1) == ('puzzle_devices', 1)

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
E       AssertionError: assert ('platforms', 1) == ('puzzle_devices', 1)
E         At index 0 diff: 'platforms' != 'puzzle_devices'
E         Use -v to get more diff

tests/test_custom_level.py:6251: AssertionError
```

## Slowest tests

- 5.01s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 4.97s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.51s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 3.06s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 3.00s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

