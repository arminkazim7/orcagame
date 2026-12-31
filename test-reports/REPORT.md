# Orca Adventure Pygame port test report

- Generated: 2026-12-31T09:24:29+00:00
- Commit: `0d514230a17b6b0c76174f90fd356471a831735c` (`main`)
- Commit subject: Merge pull request #644 from arminkazim7/docs/sync-game-core-review-index-20261230
- Total: 2006  ·  passed 1989  ·  failed 8  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (8)

### FAILED: tests.test_campaign :: test_coop_partner_can_start_boss_encounter_without_player_one_crossing

- Where: `tests.test_campaign`
- Message: AssertionError: assert 'raccoon' == 'octopus'

```
def test_coop_partner_can_start_boss_encounter_without_player_one_crossing() -> None:
        from orca_game.game import Game
    
        game = Game(level_number=3, coop=True)
        assert game.partner is not None
        assert game.boss_arena is not None
        arena_x, _, _, _ = game.boss_arena
        game.puzzle.completed = True
        game.player.x = arena_x - game.player.width - 100
        game.partner.x = arena_x
    
        game._start_boss_if_ready()
    
        assert game.boss_started is True
        assert game.bosses.boss is not None
>       assert game.partner.character_type == "octopus"
E       AssertionError: assert 'raccoon' == 'octopus'
E         
E         #x1B[0m#x1B[91m- octopus#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ raccoon#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_campaign.py:657: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_pressure_emitters_sharing_device_keep_independent_activation_state

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {'emitter-one...807814457e-17} == {}

```
def test_custom_pressure_emitters_sharing_device_keep_independent_activation_state() -> None:
        from types import SimpleNamespace
    
        game = Game(custom_level=to_campaign_level(sample_level()))
        fired: list[str] = []
    
        class RecordingNetwork:
            def __init__(self, emitter_id: str) -> None:
                self.emitter = SimpleNamespace(id=emitter_id, cooldown=1.0)
    
            def fire(self, actors) -> None:
                fired.append(self.emitter.id)
    
        from orca_game.game import CustomPressureNetworkRuntime
    
        game.custom_pressure_networks = [
            CustomPressureNetworkRuntime("shared-controller", 1, RecordingNetwork("emitter-one")),
            CustomPressureNetworkRuntime("shared-controller", 2, RecordingNetwork("emitter-two")),
        ]
        game.puzzle.states["shared-controller"] = 1
    
        for _ in range(7):
            game._apply_custom_pressure_fields(0.05)
    
        assert fired == ["emitter-one"]
        assert game.custom_pressure_network_active == {
            "emitter-one": True,
            "emitter-two": False,
        }
>       assert game.custom_pressure_network_warnings == {}
E       AssertionError: assert {'emitter-one...807814457e-17} == {}
E         
E         Left contains 1 more item:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33memitter-one#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m1.3877787807814457e-17#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:8078: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_layer_panel_scroll_range_includes_native_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: assert 28 == 14

```
def test_layer_panel_scroll_range_includes_native_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.screen = pygame.Surface((1280, 720))
            editor.layer_panel_open = True
            editor.doc["predator_prey"] = {
                "occluders": [
                    {"id": f"occluder-{index}", "x": 100.0 + index * 110.0,
                     "y": 180.0, "w": 70.0, "h": 40.0}
                    for index in range(14)
                ],
            }
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEWHEEL, y=-1,
                pos=(editor.screen.get_width() - INSPECTOR - 110, 150),
            ))
            assert editor.layer_scroll == 1
>           assert sum(
                key == "predator_prey_occluders"
                for key, _index, _item in editor._layer_items()
            ) == 14
E           assert 28 == 14
E            +  where 28 = sum(<generator object test_layer_panel_scroll_range_includes_native_objects.<locals>.<genexpr> at 0x000001CE628345E0>)

tests\test_editor_native_profile_authoring.py:880: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_falls_back_for_unauthored_campaign_predator_prey_state

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert {'species_registry': {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', behavior_tags=fr...='respawn_at_origin', cooldown_seconds=None, puzzle_tags=()),), 'roster': [], 'bounds': (0.0, 0.0, 4800.0, 840.0), ...} is None

```
def test_javascript_live_import_falls_back_for_unauthored_campaign_predator_prey_state():
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = 2
        world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[1]
        game = Game(2)
>       assert game.puzzle.predator_prey_runtime is None
E       AssertionError: assert {'species_registry': {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', behavior_tags=fr...='respawn_at_origin', cooldown_seconds=None, puzzle_tags=()),), 'roster': [], 'bounds': (0.0, 0.0, 4800.0, 840.0), ...} is None
E        +  where {'species_registry': {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', behavior_tags=fr...='respawn_at_origin', cooldown_seconds=None, puzzle_tags=()),), 'roster': [], 'bounds': (0.0, 0.0, 4800.0, 840.0), ...} = <orca_game.puzzle.LevelTwoPuzzle object at 0x000001CE62E189D0>.predator_prey_runtime
E        +    where <orca_game.puzzle.LevelTwoPuzzle object at 0x000001CE62E189D0> = <orca_game.game.Game object at 0x000001CE62E1A3D0>.puzzle

tests\test_javascript_live_import.py:1187: AssertionError
```

### FAILED: tests.test_level_six :: test_level_six_checkpoint_and_campaign_badge_are_on_the_floor

- Where: `tests.test_level_six`
- Message: assert (4510, 442) == (3500, 442)

```
def test_level_six_checkpoint_and_campaign_badge_are_on_the_floor():
        level = create_campaign_level(6)
        items = {item.id: item for item in level.collectibles}
    
        assert len(items) == 6
        assert (items["checkpoint-6-5"].x, items["checkpoint-6-5"].y) == (3000, 465)
>       assert (items["badge-6"].x, items["badge-6"].y) == (3500, 442)
E       assert (4510, 442) == (3500, 442)
E         
E         At index 0 diff: #x1B[0m#x1B[94m4510#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m3500#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_level_six.py:59: AssertionError
```

### FAILED: tests.test_level_thirteen :: test_under_ice_air_drains_refills_and_applies_grace_before_damage

- Where: `tests.test_level_thirteen`
- Message: AttributeError: 'LevelThirteenPuzzle' object has no attribute 'update_breath'

```
def test_under_ice_air_drains_refills_and_applies_grace_before_damage():
        puzzle = LevelThirteenPuzzle()
        submerged = at(100, 400)
        breathing_hole = at(480, 160)
    
>       assert puzzle.update_breath(submerged, 10.0) is False
               ^^^^^^^^^^^^^^^^^^^^
E       AttributeError: 'LevelThirteenPuzzle' object has no attribute 'update_breath'

tests\test_level_thirteen.py:72: AttributeError
```

### FAILED: tests.test_save_data :: test_browser_v11_default_coop_controls_migrate_to_current_key

- Where: `tests.test_save_data`
- Message: assert 15 == 13

```
def test_browser_v11_default_coop_controls_migrate_to_current_key():
        from orca_game.save_data import BROWSER_PROGRESS_KEY, DEFAULT_CONTROL_BINDINGS
    
        storage = FakeLocalStorage()
        legacy = default_save()
        legacy["version"] = 11
        legacy["control_bindings"]["player2"] = {
            "left": "left", "right": "right", "up": "up", "down": "down",
            "shoot": "right ctrl", "interact": "right shift", "sonar": "right alt",
            "call_whistle": "1", "call_pulse": "2", "call_contact": "3",
        }
        storage.items["orca-adventure:pygame:progress:v11"] = json.dumps(legacy)
    
        loaded = SaveDataStore(browser_storage=storage).load()
    
>       assert loaded["version"] == SAVE_VERSION == 13
E       assert 15 == 13

tests\test_save_data.py:540: AssertionError
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'custom_leve...t.py': 4, ...} == {'game.py': 8...r.py': 3, ...}

```
def test_game_level_number_branches_are_fully_audited() -> None:
        """Pin the complete set of number comparisons; a new branch requires an explicit audit."""
        game_source = (Path(__file__).resolve().parents[1] / "orca_game" / "game.py").read_text()
        factory_block = game_source.split("_CAMPAIGN_PUZZLE_FACTORIES = {", 1)[1].split("}", 1)[0]
        factory_levels = {
            int(value) for value in re.findall(r"^\s+(\d+):", factory_block, re.MULTILINE)
        }
        assert factory_levels == set(range(1, 22))
    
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
        # Reviewed 2026-12-20. Custom levels use number 0, so every `== N` below is False for them.
        #   game.py / enemies.py : runtime branches audited earlier (enemies.py handles 0 explicitly).
        #   hud.py (13), renderer.py (18 x3), resume_data.py (19): campaign-only visuals/snapshots, skipped for 0.
        #   custom_level.py (53): all inside _campaign_puzzle_snapshot, which runs at import time on the AUTHORED level number.
        #   javascript_live_import.py (4): campaign-only adapters for Level 2/10/11 school and companion cursors and Level 17 phase; custom number 0 never matches.
        # Adding a new site must be reviewed the same way and recorded here.
>       assert audited_sites == {
            "game.py": 83, "enemies.py": 1, "hud.py": 1, "renderer.py": 3,
            "resume_data.py": 2, "custom_level.py": 53, "javascript_live_import.py": 4,
        }
E       AssertionError: assert {'custom_leve...t.py': 4, ...} == {'game.py': 8...r.py': 3, ...}
E         
E         Omitting 6 identical items, use -vv to show
E         Right contains 1 more item:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mgame.py#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m83#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_wp7_engine_hardening.py:114: AssertionError
```

## Slowest tests

- 5.25s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 5.04s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.84s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.54s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.00s  tests.test_boss_sprites :: test_uploaded_png_atlases_are_used_for_all_available_campaign_bosses

## Skipped (9)

- tests.test_puzzle_data_parity :: test_fixture_is_fresh_from_javascript_source
- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

