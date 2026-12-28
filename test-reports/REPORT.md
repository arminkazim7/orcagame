# Orca Adventure Pygame port test report

- Generated: 2026-12-28T20:01:00+00:00
- Commit: `33857f91c0180aa87ead8a283c05ac64b153b286` (`main`)
- Commit subject: Merge pull request #325 from arminkazim7/main
- Total: 1929  ·  passed 1881  ·  failed 39  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (39)

### FAILED: tests.test_audio :: test_seasonal_music_overrides_campaign_and_boss_tracks_only_when_enabled

- Where: `tests.test_audio`
- Message: AssertionError: assert False

```
def test_seasonal_music_overrides_campaign_and_boss_tracks_only_when_enabled():
        seasonal = AudioManager(seasonal_theme_enabled=True)
>       assert seasonal.play_music("gameplay")
E       AssertionError: assert False
E        +  where False = play_music('gameplay')
E        +    where play_music = <orca_game.audio.AudioManager object at 0x000001BA86EFCA10>.play_music

tests\test_audio.py:499: AssertionError
```

### FAILED: tests.test_boss_sprite_loading :: test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes[ruin-colossus]

- Where: `tests.test_boss_sprite_loading`
- Message: AssertionError: Could not load ruin-colossus sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\ruin-colossus\Stone Golem Animation Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536

```
boss_id = 'ruin-colossus', pygame_surface = None

    @pytest.mark.parametrize("boss_id", BOSS_IDS)
    def test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes(
        boss_id, pygame_surface
    ):
        sheets = BossSpriteSheets()
        system = BossSystem()
    
        for width, height in ((960, 540), (1280, 720)):
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            arena = (width * 0.2, height * 0.65, width * 0.6, 210)
            boss = system.spawn(boss_id, "easy", arena)
    
>           assert sheets.draw(surface, boss, 0, 0), sheets.error_for(boss_id)
E           AssertionError: Could not load ruin-colossus sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\ruin-colossus\Stone Golem Animation Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536
E           assert False
E            +  where False = draw(<Surface(960x540x32, global_alpha=255)>, Boss(definition=BossDefinition(id='ruin-colossus', name='Ruin Colossus', world=2, width=84, height=100, easy_health=42..., animation_time=0.0, defeated=False, defeat_timer=0.0, defeat_event_sent=False, minions_spawned=0, id='ruin-colossus'), 0, 0)
E            +    where draw = <orca_game.boss_sprites.BossSpriteSheets object at 0x000001BA86341F10>.draw

tests\test_boss_sprite_loading.py:49: AssertionError
```

### FAILED: tests.test_boss_sprite_loading :: test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes[abyss-emperor]

- Where: `tests.test_boss_sprite_loading`
- Message: AssertionError: Could not load abyss-emperor sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\abyss-emperor\Kraken King Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536

```
boss_id = 'abyss-emperor', pygame_surface = None

    @pytest.mark.parametrize("boss_id", BOSS_IDS)
    def test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes(
        boss_id, pygame_surface
    ):
        sheets = BossSpriteSheets()
        system = BossSystem()
    
        for width, height in ((960, 540), (1280, 720)):
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            arena = (width * 0.2, height * 0.65, width * 0.6, 210)
            boss = system.spawn(boss_id, "easy", arena)
    
>           assert sheets.draw(surface, boss, 0, 0), sheets.error_for(boss_id)
E           AssertionError: Could not load abyss-emperor sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\abyss-emperor\Kraken King Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536
E           assert False
E            +  where False = draw(<Surface(960x540x32, global_alpha=255)>, Boss(definition=BossDefinition(id='abyss-emperor', name='Abyss Emperor', world=3, width=110, height=54, easy_health=52..., animation_time=0.0, defeated=False, defeat_timer=0.0, defeat_event_sent=False, minions_spawned=0, id='abyss-emperor'), 0, 0)
E            +    where draw = <orca_game.boss_sprites.BossSpriteSheets object at 0x000001BA83E24A50>.draw

tests\test_boss_sprite_loading.py:49: AssertionError
```

### FAILED: tests.test_boss_sprite_loading :: test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes[frost-jotunn]

- Where: `tests.test_boss_sprite_loading`
- Message: AssertionError: Could not load frost-jotunn sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\frost-jotunn\Frost Giant Boss Animation Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536

```
boss_id = 'frost-jotunn', pygame_surface = None

    @pytest.mark.parametrize("boss_id", BOSS_IDS)
    def test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes(
        boss_id, pygame_surface
    ):
        sheets = BossSpriteSheets()
        system = BossSystem()
    
        for width, height in ((960, 540), (1280, 720)):
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            arena = (width * 0.2, height * 0.65, width * 0.6, 210)
            boss = system.spawn(boss_id, "easy", arena)
    
>           assert sheets.draw(surface, boss, 0, 0), sheets.error_for(boss_id)
E           AssertionError: Could not load frost-jotunn sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\frost-jotunn\Frost Giant Boss Animation Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536
E           assert False
E            +  where False = draw(<Surface(960x540x32, global_alpha=255)>, Boss(definition=BossDefinition(id='frost-jotunn', name='Frost Jötunn', world=7, width=108, height=116, easy_health=96,...0, animation_time=0.0, defeated=False, defeat_timer=0.0, defeat_event_sent=False, minions_spawned=0, id='frost-jotunn'), 0, 0)
E            +    where draw = <orca_game.boss_sprites.BossSpriteSheets object at 0x000001BA807EF350>.draw

tests\test_boss_sprite_loading.py:49: AssertionError
```

### FAILED: tests.test_boss_sprites :: test_uploaded_png_atlases_are_used_for_all_available_campaign_bosses

- Where: `tests.test_boss_sprites`
- Message: AssertionError: Could not load ruin-colossus sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\ruin-colossus\Stone Golem Animation Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536

```
def test_uploaded_png_atlases_are_used_for_all_available_campaign_bosses():
        root_dir = Path(__file__).parents[1] / "assets" / "bosses"
        png_bosses = {
            "coral-warden",
            "ruin-colossus",
            "abyss-emperor",
            "kelp-guardian",
            "ice-leviathan",
            "hadal-sovereign",
            "frost-jotunn",
        }
        sheets = BossSpriteSheets(root_dir)
    
        for boss_id in png_bosses:
            candidates = sorted((root_dir / boss_id).glob("*.png"))
            assert candidates, f"Missing uploaded PNG for {boss_id}"
>           assert sheets.ready(boss_id), sheets.error_for(boss_id)
E           AssertionError: Could not load ruin-colossus sprites from C:\Users\Armin\Downloads\orcagame\assets\bosses\ruin-colossus\Stone Golem Animation Sprite Sheet.png: expected 2048x3072 PNG, got 1024x1536
E           assert False
E            +  where False = ready('ruin-colossus')
E            +    where ready = <orca_game.boss_sprites.BossSpriteSheets object at 0x000001BA808E6850>.ready

tests\test_boss_sprites.py:115: AssertionError
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[18]

- Where: `tests.test_campaign_current_echo_parity`
- Message: orca_game.custom_level.LevelFileError: engine-intake-water.buoyancy must not exceed 2

```
level_number = 18

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
        document = from_campaign_level(create_campaign_level(level_number))
        assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)
    
        if level_number in CURRENT_ZONE_LEVELS:
            return
    
        restored = loads_level(dumps_level(document))
        campaign = Game(level_number=level_number)
        custom = Game(
>           custom_level=to_campaign_level(restored),
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
            custom_objective=restored["objective"],
        )

tests\test_campaign_current_echo_parity.py:102: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Hadal Depths — Dive 3', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: engine-intake-water.buoyancy must not exceed 2

orca_game\custom_level.py:4653: LevelFileError
```

### FAILED: tests.test_campaign_state_cycles :: test_custom_pressure_emitter_waits_for_warning_and_fires_once_per_activation

- Where: `tests.test_campaign_state_cycles`
- Message: ValueError: not enough values to unpack (expected 4, got 3)

```
def test_custom_pressure_emitter_waits_for_warning_and_fires_once_per_activation() -> None:
        game = Game.__new__(Game)
        network = _RecordingPressureNetwork()
        game.player = _actor_at(3000.0, 340.0)
        game.partner = None
        game.puzzle = SimpleNamespace(states={"pressure-coil": False})
        game.custom_pressure_fields = ()
        game.custom_pressure_networks = [("pressure-coil", network, 0.0)]
        game.custom_pressure_network_active = {}
        game.custom_pressure_network_warnings = {}
    
>       Game._apply_custom_pressure_fields(game, 0.1)

tests\test_campaign_state_cycles.py:312: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001BA86FEA410>, dt = 0.1

    def _apply_custom_pressure_fields(self, dt: float) -> None:
        """Apply authored pressure fields and edge-triggered emitter bursts."""
        if not self.custom_pressure_fields and not self.custom_pressure_networks:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        if self.custom_pressure_fields:
            apply_pressure_fields(self.custom_pressure_fields, self.puzzle.states, actors, dt)
        step = max(0.0, float(dt))
        updated_networks = []
>       for device_id, device_value, network, cooldown in self.custom_pressure_networks:
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       ValueError: not enough values to unpack (expected 4, got 3)

orca_game\game.py:862: ValueError
```

### FAILED: tests.test_campaign_state_cycles :: test_custom_pressure_emitter_cancels_pending_burst_when_coil_closes

- Where: `tests.test_campaign_state_cycles`
- Message: ValueError: not enough values to unpack (expected 4, got 3)

```
def test_custom_pressure_emitter_cancels_pending_burst_when_coil_closes() -> None:
        game = Game.__new__(Game)
        network = _RecordingPressureNetwork()
        game.player = _actor_at(3000.0, 340.0)
        game.partner = None
        game.puzzle = SimpleNamespace(states={"pressure-coil": True})
        game.custom_pressure_fields = ()
        game.custom_pressure_networks = [("pressure-coil", network, 0.0)]
        game.custom_pressure_network_active = {}
        game.custom_pressure_network_warnings = {}
    
>       Game._apply_custom_pressure_fields(game, 0.1)

tests\test_campaign_state_cycles.py:339: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001BA80E3FC50>, dt = 0.1

    def _apply_custom_pressure_fields(self, dt: float) -> None:
        """Apply authored pressure fields and edge-triggered emitter bursts."""
        if not self.custom_pressure_fields and not self.custom_pressure_networks:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        if self.custom_pressure_fields:
            apply_pressure_fields(self.custom_pressure_fields, self.puzzle.states, actors, dt)
        step = max(0.0, float(dt))
        updated_networks = []
>       for device_id, device_value, network, cooldown in self.custom_pressure_networks:
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       ValueError: not enough values to unpack (expected 4, got 3)

orca_game\game.py:862: ValueError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[18]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: engine-intake-water.buoyancy must not exceed 2

```
number = 18

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
        document = from_campaign_level(authored)
>       imported = to_campaign_level(document)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:305: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Hadal Depths — Dive 3', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: engine-intake-water.buoyancy must not exceed 2

orca_game\custom_level.py:4653: LevelFileError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_breath_and_pressure_profiles[18]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='engine-intake-water.buoyancy must not exceed 2', object_id='pressure_profile')]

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
>       assert not [issue for issue in validate_level(document) if issue.severity == "error"]
E       AssertionError: assert not [ValidationIssue(severity='error', message='engine-intake-water.buoyancy must not exceed 2', object_id='pressure_profile')]

tests\test_custom_level.py:378: AssertionError
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[18]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='engine-intake-water.buoyancy must not exceed 2', object_id='pressure_profile')]

```
number = 18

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
E       AssertionError: assert not [ValidationIssue(severity='error', message='engine-intake-water.buoyancy must not exceed 2', object_id='pressure_profile')]

tests\test_custom_level.py:1667: AssertionError
```

### FAILED: tests.test_custom_level :: test_rw4_imported_environment_profiles_match_campaign_system[18]

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: engine-intake-water.buoyancy must not exceed 2

```
number = 18

    @pytest.mark.parametrize("number", [13, 18])
    def test_rw4_imported_environment_profiles_match_campaign_system(number: int) -> None:
        """Imported breath/pressure profiles preserve campaign geometry and responses."""
        authored = Game(level_number=number)
        document = from_campaign_level(create_campaign_level(number))
        restored = loads_level(dumps_level(document))
        custom = Game(
>           custom_level=to_campaign_level(restored),
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
            custom_objective=restored["objective"],
            custom_puzzle_devices=tuple(restored["puzzle_devices"]),
        )

tests\test_custom_level.py:3689: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Hadal Depths — Dive 3', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: engine-intake-water.buoyancy must not exceed 2

orca_game\custom_level.py:4653: LevelFileError
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[18-hadal-sovereign]

- Where: `tests.test_custom_level`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='engine-intake-water.buoyancy must not exceed 2', object_id='pressure_profile')]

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

### FAILED: tests.test_custom_level :: test_editor_tab_cycle_includes_nested_and_mechanic_canvas_objects

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {('authored_p...lds', 0), ...} <= {('authored_p...ons', 0), ...}

```
def test_editor_tab_cycle_includes_nested_and_mechanic_canvas_objects() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc.update({
            "puzzle_devices": [{"id": "switch", "x": 180, "y": 120}],
            "moving_platforms": [{"id": "lift", "x": 260, "y": 120, "w": 80, "h": 20}],
            "movable_objects": [{"id": "crate", "x": 340, "y": 150, "w": 40, "h": 40}],
            "movable_fields": [{"id": "magnet", "center": [420, 160], "radius": 40}],
            "ecosystem_fields": [{"id": "ecosystem", "center": [520, 160], "radius": 40}],
            "gravity_fields": [{"id": "gravity", "center": [620, 160], "radius": 40}],
            "current_zones": [{"id": "current", "x": 680, "y": 120, "w": 80, "h": 80}],
            "echo_surfaces": [{"id": "echo", "x": 780, "y": 120, "w": 80, "h": 20}],
            "kelp_fields": [{"id": "kelp", "x": 880, "y": 120, "w": 80, "h": 100}],
            "boss": {"id": "coral-warden"},
            "authored_puzzle": {"devices": [{"id": "source-device", "x": 980, "y": 160}]},
        })
        editor.doc["surface_profile"] = {
            "waterline_y": 100,
            "holes": [{"id": "opening", "x": 1080, "y": 100, "w": 48, "h": 16}],
        }
        editor.doc["predator_prey"] = {
            "roster": [{"id": "prey", "x": 1160, "y": 160, "species_id": "reef-minnow"}],
            "refuges": [{"id": "refuge", "x": 1220, "y": 120, "w": 80, "h": 60}],
        }
        editor.doc["light_network"] = {
            "sources": [{"id": "source", "x": 1340, "y": 160}],
            "mirrors": [{"deviceId": "mirror", "x": 1420, "y": 160, "radius": 20}],
            "receivers": [{"id": "receiver", "x": 1500, "y": 160, "radius": 20}],
        }
        editor.doc["objective"]["boss_station"] = {
            "id": "station", "x": 1580, "y": 160, "radius": 24,
        }
        editor.selected = None
        editor.selected_items.clear()
    
        visited = set()
        first = None
        for _ in range(100):
            editor.cycle_selection()
            if first is None:
                first = editor.selected
            elif editor.selected == first:
                break
            visited.add(editor.selected)
    
        # The first selected item starts the cycle and is not visited again
        # before the loop stops, so include it in the complete
```

### FAILED: tests.test_custom_level :: test_editor_tide_pool_tool_creates_coupled_sluice_pools

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: duplicate pressure_profile.water_volumes id 'tide-pool-1'

```
make_editor = <function make_editor.<locals>.factory at 0x000001BA85FC1260>

    def test_editor_tide_pool_tool_creates_coupled_sluice_pools(make_editor) -> None:
        from orca_game.editor.app import PALETTE, new_document
        from orca_game.editor import geometry
    
        editor = make_editor()
        editor.doc = new_document()
        try:
            assert ("Tide-memory pool", "tide_pool") in PALETTE
            editor.tool = "tide_pool"
            editor.place_rectangle((200, 200), (500, 380))
            editor.place_rectangle((900, 200), (1200, 380))
    
            pools = editor.doc["pressure_profile"]["water_volumes"]
            assert len(pools) == 2
            assert pools[0]["device_id"] == pools[1]["device_id"] == "tide-memory-sluice"
            assert pools[0]["hold_device_id"] == pools[1]["hold_device_id"] == "tide-memory-bell"
            assert {item["id"] for item in editor.doc["puzzle_devices"]} >= {"tide-memory-sluice", "tide-memory-bell"}
            assert pools[0]["target_y"] < pools[0]["closed_target_y"]
            assert pools[1]["target_y"] > pools[1]["closed_target_y"]
            assert geometry.hit_test(editor.doc, (300, 260)) == ("water_volumes", 0)
            assert geometry.hit_test(editor.doc, (1000, 260)) == ("water_volumes", 1)
            editor.draw()
            saved = loads_level(dumps_level(editor.doc))
            assert saved == editor.doc
>           assert to_campaign_level(editor.doc).pressure_profile["water_volumes"] == pools
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7856: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Untitled Reef', 'author': '', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: duplicate pressure_profile.water_volumes id 'tide-pool-1'

orca_game\custom_level.py:4653: LevelFileError
```

### FAILED: tests.test_custom_level :: test_custom_checkpoint_recovery_restores_moving_platform_and_water_state

- Where: `tests.test_custom_level`
- Message: orca_game.custom_level.LevelFileError: drift-floe.mooring_device must be a non-empty string

```
def test_custom_checkpoint_recovery_restores_moving_platform_and_water_state() -> None:
        document = sample_level()
        document["moving_platforms"] = [{
            "id": "drift-floe", "x": 1200, "y": 360, "w": 180, "h": 24,
            "target_x": 1500, "water": {
                "x": 1100, "y": 250, "w": 500, "h": 220,
                "surface_y": 390, "active_surface_y": 300,
            },
        }]
>       game = Game(custom_level=to_campaign_level(document))
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7994: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

data = {'format': 'orca-level', 'version': 1, 'name': 'Test Reef', 'realm': 'coral-coast', ...}

    def to_campaign_level(data: Mapping[str, Any]) -> CampaignLevel:
        """Convert v1 JSON data into the engine's immutable CampaignLevel model."""
        data = normalize_document(data)
        errors = [issue.message for issue in validate_level(data) if issue.severity == "error"]
        if errors:
>           raise LevelFileError("; ".join(errors))
E           orca_game.custom_level.LevelFileError: drift-floe.mooring_device must be a non-empty string

orca_game\custom_level.py:4653: LevelFileError
```

### FAILED: tests.test_custom_puzzle_state_semantics :: test_complete_devices_progress_and_completion_require_same_state_type

- Where: `tests.test_custom_puzzle_state_semantics`
- Message: KeyError: 'x'

```
def test_complete_devices_progress_and_completion_require_same_state_type():
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices", "required_states": [{"id": "switch", "state": 1}]},
            devices=[{"id": "switch", "initial_state": True}],
        )

tests\test_custom_puzzle_state_semantics.py:9: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_puzzle.py:531: in __init__
    self.devices = tuple(CustomPuzzleDevice(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

.0 = <list_iterator object at 0x000001BA870E6A10>

    self.devices = tuple(CustomPuzzleDevice(
        id=str(device["id"]), label=str(device.get("label", device["id"])),
>       x=float(device["x"]), y=float(device["y"]),
                ^^^^^^^^^^^
        initial_state=device.get("initial_state", False),
        required=bool(device.get("required", True)),
        interaction_radius=float(device.get("interaction_radius", 112)),
        requires=tuple(dict(item) for item in device.get("requires", [])),
        hidden=bool(device.get("hidden", False)),
        shootable=bool(device.get("shootable", False)),
        transitions=tuple(dict(item) for item in device.get("transitions", [])),
        interaction_enabled=bool(device.get("interaction_enabled", True)),
        reveal_requires=tuple(dict(item) for item in device.get("reveal_requires", [])),
        sonar_reveal=bool(device.get("sonar_reveal", True)),
        state_cycle=max(0, int(device.get("state_cycle", 0))),
    ) for device in devices)
E   KeyError: 'x'

orca_game\custom_puzzle.py:533: KeyError
```

### FAILED: tests.test_custom_puzzle_state_semantics :: test_device_transition_from_state_does_not_alias_boolean_and_integer

- Where: `tests.test_custom_puzzle_state_semantics`
- Message: KeyError: 'x'

```
def test_device_transition_from_state_does_not_alias_boolean_and_integer():
>       puzzle = CustomLevelPuzzle(
            {"type": "complete_devices", "required_states": []},
            devices=[{
                "id": "switch",
                "initial_state": True,
                "transitions": [{"from_state": 1, "to_state": False, "after_seconds": 0.1}],
            }],
        )

tests\test_custom_puzzle_state_semantics.py:23: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_puzzle.py:531: in __init__
    self.devices = tuple(CustomPuzzleDevice(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

.0 = <list_iterator object at 0x000001BA80CCAEF0>

    self.devices = tuple(CustomPuzzleDevice(
        id=str(device["id"]), label=str(device.get("label", device["id"])),
>       x=float(device["x"]), y=float(device["y"]),
                ^^^^^^^^^^^
        initial_state=device.get("initial_state", False),
        required=bool(device.get("required", True)),
        interaction_radius=float(device.get("interaction_radius", 112)),
        requires=tuple(dict(item) for item in device.get("requires", [])),
        hidden=bool(device.get("hidden", False)),
        shootable=bool(device.get("shootable", False)),
        transitions=tuple(dict(item) for item in device.get("transitions", [])),
        interaction_enabled=bool(device.get("interaction_enabled", True)),
        reveal_requires=tuple(dict(item) for item in device.get("reveal_requires", [])),
        sonar_reveal=bool(device.get("sonar_reveal", True)),
        state_cycle=max(0, int(device.get("state_cycle", 0))),
    ) for device in devices)
E   KeyError: 'x'

orca_game\custom_puzzle.py:533: KeyError
```

### FAILED: tests.test_custom_puzzle_state_semantics :: test_sequence_progress_does_not_treat_boolean_as_integer_state

- Where: `tests.test_custom_puzzle_state_semantics`
- Message: KeyError: 'x'

```
def test_sequence_progress_does_not_treat_boolean_as_integer_state():
>       puzzle = CustomLevelPuzzle(
            {"type": "sequence_devices", "steps": [{"id": "switch", "state": 1}]},
            devices=[{"id": "switch", "initial_state": False}],
        )

tests\test_custom_puzzle_state_semantics.py:44: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_puzzle.py:531: in __init__
    self.devices = tuple(CustomPuzzleDevice(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

.0 = <list_iterator object at 0x000001BA80CAF880>

    self.devices = tuple(CustomPuzzleDevice(
        id=str(device["id"]), label=str(device.get("label", device["id"])),
>       x=float(device["x"]), y=float(device["y"]),
                ^^^^^^^^^^^
        initial_state=device.get("initial_state", False),
        required=bool(device.get("required", True)),
        interaction_radius=float(device.get("interaction_radius", 112)),
        requires=tuple(dict(item) for item in device.get("requires", [])),
        hidden=bool(device.get("hidden", False)),
        shootable=bool(device.get("shootable", False)),
        transitions=tuple(dict(item) for item in device.get("transitions", [])),
        interaction_enabled=bool(device.get("interaction_enabled", True)),
        reveal_requires=tuple(dict(item) for item in device.get("reveal_requires", [])),
        sonar_reveal=bool(device.get("sonar_reveal", True)),
        state_cycle=max(0, int(device.get("state_cycle", 0))),
    ) for device in devices)
E   KeyError: 'x'

orca_game\custom_puzzle.py:533: KeyError
```

### FAILED: tests.test_editor_acceptance :: test_campaign_import_round_trip_remains_valid_and_playable[18]

- Where: `tests.test_editor_acceptance`
- Message: AssertionError: Level 18: ['engine-intake-water.buoyancy must not exceed 2']

```
number = 18

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_round_trip_remains_valid_and_playable(number):
        """Guard the editor's campaign-import path through serialization and runtime startup."""
        document = custom_level.from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in custom_level.validate_level(document)
                  if issue.severity == "error"]
>       assert not errors, f"Level {number}: {errors}"
E       AssertionError: Level 18: ['engine-intake-water.buoyancy must not exceed 2']
E       assert not ['engine-intake-water.buoyancy must not exceed 2']

tests\test_editor_acceptance.py:58: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_layer_panel_scroll_range_includes_native_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert 32 == 14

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
>           assert len(editor._layer_items()) == 14
E           AssertionError: assert 32 == 14
E            +  where 32 = len([('platforms', 0, {'id': 'platform-1', 'x': 0, 'y': 480, 'w': 760, ...}), ('platforms', 1, {'id': 'platform-2', 'x': 4...0, 'w': 70.0, ...}), ('predator_prey_occluders', 3, {'id': 'occluder-3', 'x': 430.0, 'y': 180.0, 'w': 70.0, ...}), ...])
E            +    where [('platforms', 0, {'id': 'platform-1', 'x': 0, 'y': 480, 'w': 760, ...}), ('platforms', 1, {'id': 'platform-2', 'x': 4...0, 'w': 70.0, ...}), ('predator_prey_occluders', 3, {'id': 'occluder-3', 'x': 430.0, 'y': 180.0, 'w': 70.0, ...}), ...] = _layer_items()
E            +      where _layer_items = <orca_game.editor.app.Editor object at 0x000001BA86196310>._layer_items

tests\test_editor_native_profile_authoring.py:880: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_inspector_drag_and_delete_paths

- Where: `tests.test_editor_native_profile_authoring`
- Message: assert (260.0, 200.0) == (264.0, 192.0)

```
def test_light_prism_inspector_drag_and_delete_paths() -> None:
        editor = Editor(create_window=False)
        try:
            prism = {"id": "prism-interactions", "x": 240.0, "y": 180.0,
                     "w": 48.0, "h": 48.0, "orientation": 0}
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [], "prisms": [prism],
            }
            assert editor._item("light_prisms", 0) is prism
            editor.screen = pygame.Surface((1280, 720))
            editor.zoom = 1.0
            editor.camera_x = editor.camera_y = 0.0
            from orca_game.editor.shared import SIDEBAR
            editor.tool = "select"
            start = (SIDEBAR + 240, 42 + 180)
            end = (SIDEBAR + 264, 42 + 192)
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=start,
            ))
            assert editor.selected == ("light_prisms", 0)
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEMOTION, pos=end, rel=(24, 12), buttons=(1, 0, 0),
            ))
            # The editor commits canvas translation on pointer release; exercise
            # the complete down/move/up sequence rather than only down/up.
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONUP, button=1, pos=end,
            ))
>           assert (prism["x"], prism["y"]) == (264.0, 192.0)
E           assert (260.0, 200.0) == (264.0, 192.0)
E             
E             At index 0 diff: #x1B[0m#x1B[94m260.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m264.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:1156: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_obstacles_are_native_canvas_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: assert (308.0, 236.0) == (312.0, 228.0)

```
def test_light_obstacles_are_native_canvas_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.tool = "light_obstacle"
            editor.place((320.0, 240.0))
            obstacles = editor.doc["light_network"]["obstacles"]
            assert len(obstacles) == 1
            obstacle = obstacles[0]
            target = ("light_obstacles", 0)
    
            assert obstacle["id"].startswith("light-obstacle-")
            assert (obstacle["x"], obstacle["y"], obstacle["w"], obstacle["h"]) == (
                288.0, 216.0, 64.0, 48.0,
            )
            assert editor.object_bounds(*target) == pygame.Rect(288, 216, 64, 48)
            assert editor.hit_test((300.0, 230.0)) == target
            assert editor._item(*target) is obstacle
            assert [item[:2] for item in editor._layer_items()].count(target) == 1
    
            editor.select_all()
            assert target in editor.selected_items
    
            editor.screen = pygame.Surface((1280, 720))
            editor.zoom = 1.0
            editor.camera_x = editor.camera_y = 0.0
            from orca_game.editor.shared import SIDEBAR
            editor.tool = "select"
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=(SIDEBAR + 320, 42 + 240),
            ))
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONUP, button=1, pos=(SIDEBAR + 344, 42 + 252),
            ))
            assert editor.selected == target
>           assert (obstacle["x"], obstacle["y"]) == (312.0, 228.0)
E           assert (308.0, 236.0) == (312.0, 228.0)
E             
E             At index 0 diff: #x1B[0m#x1B[94m308.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m312.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:1253: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: AssertionError: ['engine-intake-water.buoyancy must not exceed 2']

```
make_editor = <function make_editor.<locals>.factory at 0x000001BA86ABBE20>, source_kind = 'campaign'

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
E               AssertionError: ['engine-intake-water.buoyancy must not exceed 2']
E               assert not [ValidationIssue(severity='error', message='engine-intake-water.buoyancy must not exceed 2', object_id='pressure_profile')]

tests\test_editor_smoke.py:49: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: tide_pool did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x000001BA861322A0>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-33/test_every_palette_tool_can_be0')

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
            # Campaign runtime kinds are mutually exclusive typed contracts. Test
            # each campaign palette tool from a clean runtime section rather than
            # carrying the previous tool's kind into an unrelated placement.
            if tool.startswith("campaign_"):
                editor.doc.setdefault("objective", {}).pop("campaign_runtime", None)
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
>               assert after != before, f"{tool} did not add or
```

### FAILED: tests.test_gameplay :: test_powerup_pickup_applies_original_sea_berry_effect

- Where: `tests.test_gameplay`
- Message: assert 1.0 == 1.4

```
def test_powerup_pickup_applies_original_sea_berry_effect():
        game = Game()
        game.player.x, game.player.y = 520, 350
    
        game._collect_items()
    
>       assert game.player.size_scale == 1.4
E       assert 1.0 == 1.4
E        +  where 1.0 = Player(x=520, y=350, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jump...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).size_scale
E        +    where Player(x=520, y=350, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jump...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False) = <orca_game.game.Game object at 0x000001BA830E5AD0>.player

tests\test_gameplay.py:21: AssertionError
```

### FAILED: tests.test_gameplay :: test_last_life_recovery_restores_three_lives_at_checkpoint

- Where: `tests.test_gameplay`
- Message: assert (2200, 457.0) == (2200, 387.0)

```
def test_last_life_recovery_restores_three_lives_at_checkpoint():
        game = Game()
        game.checkpoint = (2200, 372)
        game.lives = 1
        game.player.active_power_up = "sea-berry"
        game.player.size_scale = 1.4
        game.player.protection_hits = 0
        game.player.invulnerability_seconds = 0
    
        game._take_damage("test hazard")
    
        assert game.lives == 3
        assert game.deaths == 1
>       assert (game.player.x, game.player.y) == (2200, 430 - game.player.height)
E       assert (2200, 457.0) == (2200, 387.0)
E         
E         At index 1 diff: #x1B[0m#x1B[94m457.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m387.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_gameplay.py:71: AssertionError
```

### FAILED: tests.test_gameplay :: test_partner_anchor_interaction_updates_held_edge_state

- Where: `tests.test_gameplay`
- Message: AttributeError: <orca_game.puzzle.LevelOnePuzzle object at 0x000001BA830A2890> has no attribute 'update_anchor'

```
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x000001BA830A3950>

    def test_partner_anchor_interaction_updates_held_edge_state(monkeypatch):
        game = Game(coop=True)
        assert game.partner is not None
        held = {"value": True}
>       monkeypatch.setattr(game.puzzle, "update_anchor", lambda player, is_held: True)
E       AttributeError: <orca_game.puzzle.LevelOnePuzzle object at 0x000001BA830A2890> has no attribute 'update_anchor'

tests\test_gameplay.py:299: AttributeError
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[18]

- Where: `tests.test_import_all_levels_playable`
- Message: AssertionError: (18, ['engine-intake-water.buoyancy must not exceed 2'])

```
number = 18

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
        document = from_campaign_level(create_campaign_level(number))
        errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
>       assert not errors, (number, errors)
E       AssertionError: (18, ['engine-intake-water.buoyancy must not exceed 2'])
E       assert not ['engine-intake-water.buoyancy must not exceed 2']

tests\test_import_all_levels_playable.py:15: AssertionError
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

### FAILED: tests.test_level_three_puzzle :: test_sonar_exposes_coral_warden_core_for_authored_2_2_seconds

- Where: `tests.test_level_three_puzzle`
- Message: assert 2.220446049250313e-16 == 0.0

```
def test_sonar_exposes_coral_warden_core_for_authored_2_2_seconds():
        puzzle = LevelThreePuzzle()
        for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
            puzzle.states[device_id] = True
    
        assert not puzzle.is_boss_vulnerable()
        puzzle.sonar(player_at(4500, 340))
        assert puzzle.is_boss_vulnerable()
        assert puzzle.boss_window_seconds == pytest.approx(2.2)
        assert "CORE EXPOSED" in puzzle.last_hint
    
        puzzle.update(1.0)
        assert puzzle.boss_window_seconds == pytest.approx(1.2)
        assert puzzle.is_boss_vulnerable()
    
        puzzle.update(1.2)
>       assert puzzle.boss_window_seconds == 0.0
E       assert 2.220446049250313e-16 == 0.0
E        +  where 2.220446049250313e-16 = <orca_game.puzzle.LevelThreePuzzle object at 0x000001BA8530D290>.boss_window_seconds

tests\test_level_three_puzzle.py:98: AssertionError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_school_geometry_follows_the_authored_device_table

- Where: `tests.test_level_two_gameplay`
- Message: assert 606.2805125421798 < 520.0

```
def test_level_two_school_geometry_follows_the_authored_device_table():
        puzzle = LevelTwoPuzzle(ecosystem_fields=[])
        puzzle._static_devices = tuple(
            replace(device, x=400.0, y=100.0)
            if device.id == "garden-lantern" else device
            for device in puzzle._static_devices
        )
        puzzle._optional_devices = tuple(
            replace(device, x=520.0, y=100.0)
            if device.id == "garden-ecosystem-plate" else device
            for device in puzzle._optional_devices
        )
        for device_id in ("blue-anemone", "crosscurrent-anemone", "shell-plate",
                          "hollow-anemone"):
            puzzle.states[device_id] = True
        puzzle.school_x, puzzle.school_y = 520.0, 100.0
    
        # The next route step is the lantern, but the unclaimed creature plate
        # takes priority. The school is already at its authored position.
        for _ in range(5):
            puzzle.update(0.1)
    
        assert puzzle.states["garden-ecosystem-plate"] is True
        assert puzzle.garden_ecosystem_plate_position == (520.0, 100.0)
        assert puzzle.school_runtime.bounds == puzzle.school_bounds
    
        # Once the plate is claimed, the route falls through to the authored
        # lantern position. Moving the table entry left must turn the school left.
        puzzle.states["garden-lantern"] = True
        puzzle.update(0.1)
>       assert puzzle.school_x < 520.0
E       assert 606.2805125421798 < 520.0
E        +  where 606.2805125421798 = <orca_game.puzzle.LevelTwoPuzzle object at 0x000001BA85304190>.school_x

tests\test_level_two_gameplay.py:580: AssertionError
```

### FAILED: tests.test_presentation :: test_journal_hotkeys_navigation_and_screen_reader_field_notes

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'Entry 2 of 11' in 'Expedition Journal. 0 of 85 discoveries recorded. Coral Coast. 0 of 14 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

```
def test_journal_hotkeys_navigation_and_screen_reader_field_notes():
        from orca_game.journal import SPECIES_CATALOG
    
        pygame.init()
        ui = Presentation()
    
        # The title screen and atlas both provide a direct Journal entry point.
        ui.handle_event(key(pygame.K_j))
        assert ui.mode == "journal"
        assert "Coral Coast" in ui.narration_text()
        assert "Unknown creature" in ui.narration_text()
        assert "Sideways locomotion" not in ui.narration_text()
    
        # Browsing moves the narrated entry; changing realm resets its scroll.
        ui.handle_event(key(pygame.K_DOWN))
        assert ui.journal_scroll == 1
>       assert "Entry 2 of 11" in ui.narration_text()
E       AssertionError: assert 'Entry 2 of 11' in 'Expedition Journal. 0 of 85 discoveries recorded. Coral Coast. 0 of 14 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'
E        +  where 'Expedition Journal. 0 of 85 discoveries recorded. Coral Coast. 0 of 14 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.' = narration_text()
E        +    where narration_text = <orca_game.presentation.Presentation object at 0x000001BA8309E090>.narration_text

tests\test_presentation.py:29: AssertionError
```

### FAILED: tests.test_puzzle :: test_level_one_guardian_weakness_window_uses_seconds

- Where: `tests.test_puzzle`
- Message: assert 2.220446049250313e-16 == 0.0

```
def test_level_one_guardian_weakness_window_uses_seconds():
        puzzle = LevelOnePuzzle()
        for device_id in ("outer-bud", "bubble-vent", "shell-organism",
                          "nursery-bud", "reef-anemone", "gate-bud"):
            puzzle.states[device_id] = True
    
        puzzle.sonar(Player())
        assert puzzle.boss_window_seconds == pytest.approx(2.2)
        assert puzzle.is_boss_vulnerable()
    
        puzzle.update(1.0)
        assert puzzle.boss_window_seconds == pytest.approx(1.2)
        puzzle.update(1.2)
>       assert puzzle.boss_window_seconds == 0.0
E       assert 2.220446049250313e-16 == 0.0
E        +  where 2.220446049250313e-16 = <orca_game.puzzle.LevelOnePuzzle object at 0x000001BA86A4D550>.boss_window_seconds

tests\test_puzzle.py:286: AssertionError
```

### FAILED: tests.test_resume_data :: test_level_two_predator_prey_checkpoint_is_fully_validated_before_restore

- Where: `tests.test_resume_data`
- Message: KeyError: 'predator_prey'

```
def test_level_two_predator_prey_checkpoint_is_fully_validated_before_restore():
        import pytest
    
        snapshot = snapshot_game(Game(2))
>       predator_state = snapshot["ecosystem_resume"]["predator_prey"]
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'predator_prey'

tests\test_resume_data.py:760: KeyError
```

### FAILED: tests.test_save_data :: test_v11_default_coop_controls_migrate_to_javascript_layout

- Where: `tests.test_save_data`
- Message: assert 14 == 13

```
def test_v11_default_coop_controls_migrate_to_javascript_layout():
        from orca_game.save_data import DEFAULT_CONTROL_BINDINGS
    
        legacy = default_save()
        legacy["version"] = 11
        legacy["control_bindings"]["player2"] = {
            "left": "left", "right": "right", "up": "up", "down": "down",
            "shoot": "right ctrl", "interact": "right shift", "sonar": "right alt",
            "call_whistle": "1", "call_pulse": "2", "call_contact": "3",
        }
        migrated = migrate_save(legacy)
>       assert migrated["version"] == SAVE_VERSION == 13
E       assert 14 == 13

tests\test_save_data.py:511: AssertionError
```

### FAILED: tests.test_save_data :: test_browser_v11_default_coop_controls_migrate_to_v13_key

- Where: `tests.test_save_data`
- Message: assert 14 == 13

```
def test_browser_v11_default_coop_controls_migrate_to_v13_key():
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
E       assert 14 == 13

tests\test_save_data.py:540: AssertionError
```

### FAILED: tests.test_world_map :: test_completion_colours_distinguish_explorer_easy_and_hard_clears

- Where: `tests.test_world_map`
- Message: assert (113, 62, 75) == (54, 166, 104)

```
def test_completion_colours_distinguish_explorer_easy_and_hard_clears():
        pygame.font.init()
        surface = pygame.Surface((960, 540))
        draw_world_map(
            surface, {1, 2, 3}, selected=4,
            explorer_completed={1}, easy_completed={2}, hard_completed={3},
        )
        rect = pygame.Rect(round(960 * MAP_RECT[0]), round(540 * MAP_RECT[1]),
                           round(960 * MAP_RECT[2]), round(540 * MAP_RECT[3]))
        explorer_point = level_position(1, rect)
        easy_point = level_position(2, rect)
        hard_point = level_position(3, rect)
        explorer = surface.get_at((explorer_point[0] + 9, explorer_point[1] + 8))[:3]
        easy = surface.get_at((easy_point[0] + 9, easy_point[1] + 8))[:3]
        hard = surface.get_at((hard_point[0] + 9, hard_point[1] + 8))[:3]
>       assert explorer == (54, 166, 104)
E       assert (113, 62, 75) == (54, 166, 104)
E         
E         At index 0 diff: #x1B[0m#x1B[94m113#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m54#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_world_map.py:73: AssertionError
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'level_numbe...r==2': 1, ...} == {'level_numbe...r==4': 2, ...}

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
>       assert actual == expected
E       AssertionError: assert {'level_numbe...r==2': 1, ...} == {'level_numbe...r==4': 2, ...}
E         
E         Omitting 13 identical items, use -vv to show
E         Differing items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==4#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m1#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m != #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==4#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==14#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m1#x1B[39;49
```

## Slowest tests

- 7.65s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 2.47s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.09s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.89s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.70s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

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

