# Orca Adventure Pygame port test report

- Generated: 2027-01-02T15:19:53+00:00
- Commit: `65b831e270694b5d0500e0c28a0b16db519d2581` (`main`)
- Commit subject: Merge pull request #746 from arminkazim7/fix/remaining-pytest-collection-errors
- Total: 2175  ·  passed 2096  ·  failed 70  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (70)

### FAILED: tests.test_app_controls :: test_development_shortcuts_require_desktop_opt_in_and_reject_custom_runs

- Where: `tests.test_app_controls`
- Message: AttributeError: module 'pygame' has no attribute 'K_F21'

```
def test_development_shortcuts_require_desktop_opt_in_and_reject_custom_runs():
        from orca_game.app import (
            DEV_SHORTCUTS_ENV,
            _development_shortcuts_enabled,
            _development_shortcut_target,
        )
    
        assert _development_shortcuts_enabled({}, platform="linux") is False
        assert _development_shortcuts_enabled(
            {DEV_SHORTCUTS_ENV: "1"}, platform="linux",
        ) is True
        assert _development_shortcuts_enabled(
            {DEV_SHORTCUTS_ENV: "true"}, platform="emscripten",
        ) is False
    
>       event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F21, mod=0)
                                                       ^^^^^^^^^^^^
E       AttributeError: module 'pygame' has no attribute 'K_F21'

tests\test_app_controls.py:181: AttributeError
```

### FAILED: tests.test_bonus :: test_bonus_boss_public_api_rejects_invalid_arena_damage_and_update_inputs

- Where: `tests.test_bonus`
- Message: AssertionError: Regex pattern did not match.

```
def test_bonus_boss_public_api_rejects_invalid_arena_damage_and_update_inputs():
        from orca_game.bonus.bosses import damage_boss
    
        for boss_id, arena, difficulty in (
            ([], {"x": 0, "y": 480, "w": 1500, "h": 210}, "easy"),
            (BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": float("nan"), "h": 210}, "easy"),
            (BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": 1500, "h": 210}, True),
        ):
            with pytest.raises(ValueError):
                create_boss(boss_id, arena, difficulty)
    
        boss = create_boss(BONUS_BOSS_IDS[0], {"x": 0, "y": 480, "w": 1500, "h": 210})
        for amount in (True, 0, -1, float("nan"), float("inf")):
            with pytest.raises(ValueError, match="finite positive"):
                damage_boss(boss, amount)
    
        api = BossApi(
            lambda *args: None,
            {"x": 100, "y": 300, "w": 24, "h": 24},
            {"x": 0, "y": 480, "w": 1500, "h": 210},
        )
        for delta in (True, -0.1, float("nan"), float("inf")):
>           with pytest.raises(ValueError, match="finite and non-negative"):
E           AssertionError: Regex pattern did not match.
E             Expected regex: 'finite and non-negative'
E             Actual message: 'Bonus boss update requires a Boss and finite non-negative delta.'

tests\test_bonus.py:162: AssertionError
```

### FAILED: tests.test_boss_sprite_loading :: test_each_echo_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes[3-abyss-emperor-void]

- Where: `tests.test_boss_sprite_loading`
- Message: AssertionError: assert 0 > 0

```
stage = 3, boss_id = 'abyss-emperor-void', pygame_surface = None

    @pytest.mark.parametrize("stage,boss_id", enumerate(ECHO_BOSS_IDS, start=1))
    def test_each_echo_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes(
        stage, boss_id, pygame_surface
    ):
        sheets = BossSpriteSheets()
    
        for width, height in ((960, 540), (1280, 720)):
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            encounter = EchoEncounter(stage, (width * 0.2, height * 0.65, width * 0.6, 210))
    
            assert encounter.boss.id == boss_id
            assert sheets.draw(surface, encounter.boss, 0, 0), sheets.error_for(boss_id)
>           assert pygame.mask.from_surface(surface).count() > 0
E           AssertionError: assert 0 > 0
E            +  where 0 = <built-in method count of pygame.mask.Mask object at 0x0000017DFAD3BC10>()
E            +    where <built-in method count of pygame.mask.Mask object at 0x0000017DFAD3BC10> = <Mask(960x540)>.count
E            +      where <Mask(960x540)> = <built-in function from_surface>(<Surface(960x540x32, global_alpha=255)>)
E            +        where <built-in function from_surface> = <module 'pygame.mask' from 'C:\\Users\\Armin\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python311\\site-packages\\pygame\\mask.cp311-win_amd64.pyd'>.from_surface
E            +          where <module 'pygame.mask' from 'C:\\Users\\Armin\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python311\\site-packages\\pygame\\mask.cp311-win_amd64.pyd'> = pygame.mask

tests\test_boss_sprite_loading.py:68: AssertionError
```

### FAILED: tests.test_boss_sprite_loading :: test_coral_warden_ascendant_png_uses_its_six_by_six_template

- Where: `tests.test_boss_sprite_loading`
- Message: assert {170, 171} == {341, 342}

```
pygame_surface = None

    def test_coral_warden_ascendant_png_uses_its_six_by_six_template(pygame_surface):
        sheets = BossSpriteSheets()
        boss_id = "coral-warden-ascendant"
    
        assert sheets.ready(boss_id), sheets.error_for(boss_id)
        assert len(sheets._frames[boss_id]) == 6
        assert all(len(row) == 6 for row in sheets._frames[boss_id])
        # The source atlas is 2048×3072: six columns yield 341/342px cells,
        # not four 512px-wide crops that combine neighboring characters.
>       assert {frame.get_width() for row in sheets._frames[boss_id] for frame in row} == {341, 342}
E       assert {170, 171} == {341, 342}
E         
E         Extra items in the left set:
E         #x1B[0m#x1B[94m170#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m171#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Extra items in the right set:
E         #x1B[0m#x1B[94m341#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m342#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_boss_sprite_loading.py:159: AssertionError
```

### FAILED: tests.test_boss_sprite_loading :: test_ruin_colossus_echo_png_uses_its_six_by_six_template

- Where: `tests.test_boss_sprite_loading`
- Message: assert {170, 171} == {341, 342}

```
pygame_surface = None

    def test_ruin_colossus_echo_png_uses_its_six_by_six_template(pygame_surface):
        sheets = BossSpriteSheets()
        boss_id = "ruin-colossus-echo"
    
        assert sheets.ready(boss_id), sheets.error_for(boss_id)
        assert len(sheets._frames[boss_id]) == 6
        assert all(len(row) == 6 for row in sheets._frames[boss_id])
        # The source atlas is 2048×1536: six columns produce 341/342px
        # cells and six rows produce 256px-tall frames.
>       assert {frame.get_width() for row in sheets._frames[boss_id] for frame in row} == {341, 342}
E       assert {170, 171} == {341, 342}
E         
E         Extra items in the left set:
E         #x1B[0m#x1B[94m170#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m171#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Extra items in the right set:
E         #x1B[0m#x1B[94m341#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m342#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_boss_sprite_loading.py:194: AssertionError
```

### FAILED: tests.test_bosses :: test_boss_projectiles_expire_beyond_left_and_top_world_edges

- Where: `tests.test_bosses`
- Message: assert [BossProjecti..., alive=True)] == []

```
def test_boss_projectiles_expire_beyond_left_and_top_world_edges():
        system = BossSystem()
        system.spawn("coral-warden", "easy", ARENA)
        system.projectiles = [
            BossProjectile(-60, 100, 0, 0, 1, 0, (255, 0, 0)),
            BossProjectile(100, -60, 0, 0, 1, 0, (255, 0, 0)),
        ]
        system.update(0.01, Player(x=100, y=100))
>       assert system.projectiles == []
E       assert [BossProjecti..., alive=True)] == []
E         
E         Left contains one more item: #x1B[0mBossProjectile(x=#x1B[94m100.0#x1B[39;49;00m, y=-#x1B[94m60.0#x1B[39;49;00m, vx=#x1B[94m0#x1B[39;49;00m, vy=#x1B[94m0.0#x1B[39;49;00m, damage=#x1B[94m1#x1B[39;49;00m, gravity=#x1B[94m0#x1B[39;49;00m, colour=(#x1B[94m255#x1B[39;49;00m, #x1B[94m0#x1B[39;49;00m, #x1B[94m0#x1B[39;49;00m), radius=#x1B[94m7.0#x1B[39;49;00m, ttl=#x1B[94m4.99#x1B[39;49;00m, alive=#x1B[94mTrue#x1B[39;49;00m)#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_bosses.py:396: AssertionError
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[20]

- Where: `tests.test_campaign_current_echo_parity`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
level_number = 20

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
>       document = from_campaign_level(create_campaign_level(level_number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign_current_echo_parity.py:95: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = 
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[21]

- Where: `tests.test_campaign_current_echo_parity`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
level_number = 21

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
>       document = from_campaign_level(create_campaign_level(level_number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign_current_echo_parity.py:95: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = 
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[20]

- Where: `tests.test_campaign_current_echo_parity`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
level_number = 20

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
>       document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
                                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign_current_echo_parity.py:128: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if n
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[21]

- Where: `tests.test_campaign_current_echo_parity`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
level_number = 21

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
>       document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
                                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign_current_echo_parity.py:128: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if n
```

### FAILED: tests.test_coral_device_rendering :: test_coral_device_does_not_fall_through_to_generic_device_art

- Where: `tests.test_coral_device_rendering`
- Message: AttributeError: 'types.SimpleNamespace' object has no attribute 'world'

```
def test_coral_device_does_not_fall_through_to_generic_device_art():
        from types import SimpleNamespace
    
        pygame.init()
        renderer = Renderer.__new__(Renderer)
        renderer.width = 160
        renderer.height = 120
        renderer.small_font = pygame.font.Font(None, 20)
    
        # Mark the centre with a distinctive pixel so a later generic gear-like
        # device pass would overwrite it and make this regression detectable.
        def draw_coral(surface, centre, *_args):
            pygame.draw.circle(surface, (1, 2, 3), centre, 3)
    
        renderer._draw_coral_device = draw_coral
        device = SimpleNamespace(
            id="outer-bud", x=80, y=60, hidden=False, shootable=False, label="Outer coral bud"
        )
        puzzle = SimpleNamespace(
            devices=[device],
            states={"outer-bud": False},
            nearby=None,
        )
        camera = SimpleNamespace(world_to_screen=lambda x, y: (x, y))
        game = SimpleNamespace(
            camera=camera,
            puzzle=puzzle,
            elapsed_seconds=0.0,
        )
        surface = pygame.Surface((160, 120), pygame.SRCALPHA)
    
>       renderer._draw_devices(surface, game)

tests\test_coral_device_rendering.py:65: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.renderer.Renderer object at 0x0000017DFFC27D50>, screen = <Surface(160x120x32, global_alpha=255)>
game = namespace(camera=namespace(world_to_screen=<function test_coral_device_does_not_fall_through_to_generic_device_art.<lo...dden=False, shootable=False, label='Outer coral bud')], states={'outer-bud': False}, nearby=None), elapsed_seconds=0.0)

    def _draw_devices(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        active_colours = {
            "outer-bud": (255, 193, 145),
            "bubble-vent": (129, 231, 218),
            "seedshot-bud": (151, 238, 195),
            "shell-organism": (249, 218, 153),
            "nursery-bud": (143, 226, 190),
            "reef-anemone": (208, 170, 255),
            "gate-bud": (255, 165, 143),
            "blue-anemone": (145, 210, 245),
            "crosscurrent-anemone": (135, 225, 203),
            "hollow-anemone": (205, 178, 245),
            "tide-heart": (109, 220, 232),
            "glow-heart": (
```

### FAILED: tests.test_coral_device_rendering :: test_level_two_anemones_do_not_fall_through_to_generic_device_art

- Where: `tests.test_coral_device_rendering`
- Message: AttributeError: 'types.SimpleNamespace' object has no attribute 'world'

```
def test_level_two_anemones_do_not_fall_through_to_generic_device_art():
        from types import SimpleNamespace
    
        pygame.init()
        renderer = Renderer.__new__(Renderer)
        renderer.width = 160
        renderer.height = 120
        renderer.small_font = pygame.font.Font(None, 20)
    
        def draw_anemone(surface, centre, *_args):
            pygame.draw.circle(surface, (1, 2, 3), centre, 3)
    
        renderer._draw_coral_device = draw_anemone
        device = SimpleNamespace(
            id="blue-anemone", x=80, y=60, hidden=False, shootable=False, label="Blue basin anemone"
        )
        puzzle = SimpleNamespace(
            devices=[device],
            states={"blue-anemone": False},
            nearby=None,
        )
        camera = SimpleNamespace(world_to_screen=lambda x, y: (x, y))
        game = SimpleNamespace(camera=camera, puzzle=puzzle, elapsed_seconds=0.0)
        surface = pygame.Surface((160, 120), pygame.SRCALPHA)
    
>       renderer._draw_devices(surface, game)

tests\test_coral_device_rendering.py:117: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.renderer.Renderer object at 0x0000017E01929D90>, screen = <Surface(160x120x32, global_alpha=255)>
game = namespace(camera=namespace(world_to_screen=<function test_level_two_anemones_do_not_fall_through_to_generic_device_art...alse, shootable=False, label='Blue basin anemone')], states={'blue-anemone': False}, nearby=None), elapsed_seconds=0.0)

    def _draw_devices(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        active_colours = {
            "outer-bud": (255, 193, 145),
            "bubble-vent": (129, 231, 218),
            "seedshot-bud": (151, 238, 195),
            "shell-organism": (249, 218, 153),
            "nursery-bud": (143, 226, 190),
            "reef-anemone": (208, 170, 255),
            "gate-bud": (255, 165, 143),
            "blue-anemone": (145, 210, 245),
            "crosscurrent-anemone": (135, 225, 203),
            "hollow-anemone": (205, 178, 245),
            "tide-heart": (109, 220, 232),
            "glow-heart": (255, 208, 126),
            "deep-echo-shell": (191, 176, 255),
            "root-heart": (149, 222, 160),
            "echo-anchor": (190, 174, 255),
            "current-anchor": (104, 
```

### FAILED: tests.test_coral_device_rendering :: test_level_three_reef_devices_do_not_fall_through_to_generic_device_art

- Where: `tests.test_coral_device_rendering`
- Message: AttributeError: 'types.SimpleNamespace' object has no attribute 'world'

```
def test_level_three_reef_devices_do_not_fall_through_to_generic_device_art():
        from types import SimpleNamespace
    
        pygame.init()
        renderer = Renderer.__new__(Renderer)
        renderer.width = 160
        renderer.height = 120
        renderer.small_font = pygame.font.Font(None, 20)
    
        for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
            def draw_reef(surface, centre, *_args):
                pygame.draw.circle(surface, (1, 2, 3), centre, 3)
    
            renderer._draw_coral_device = draw_reef
            device = SimpleNamespace(
                id=device_id, x=80, y=60, hidden=False, shootable=False, label=device_id
            )
            puzzle = SimpleNamespace(
                devices=[device], states={device_id: False}, nearby=None, revealed=set()
            )
            camera = SimpleNamespace(world_to_screen=lambda x, y: (x, y))
            game = SimpleNamespace(camera=camera, puzzle=puzzle, elapsed_seconds=0.0)
            surface = pygame.Surface((160, 120), pygame.SRCALPHA)
    
>           renderer._draw_devices(surface, game)

tests\test_coral_device_rendering.py:169: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.renderer.Renderer object at 0x0000017DFF233F10>, screen = <Surface(160x120x32, global_alpha=255)>
game = namespace(camera=namespace(world_to_screen=<function test_level_three_reef_devices_do_not_fall_through_to_generic_devi...shootable=False, label='tide-heart')], states={'tide-heart': False}, nearby=None, revealed=set()), elapsed_seconds=0.0)

    def _draw_devices(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        active_colours = {
            "outer-bud": (255, 193, 145),
            "bubble-vent": (129, 231, 218),
            "seedshot-bud": (151, 238, 195),
            "shell-organism": (249, 218, 153),
            "nursery-bud": (143, 226, 190),
            "reef-anemone": (208, 170, 255),
            "gate-bud": (255, 165, 143),
            "blue-anemone": (145, 210, 245),
            "crosscurrent-anemone": (135, 225, 203),
            "hollow-anemone": (205, 178, 245),
            "tide-heart": (109, 220, 232),
            "glow-heart": (255, 208, 126),
            "deep-echo-shell": (191, 176, 255),
            "
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[20]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
number = 20

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
>       document = from_campaign_level(authored)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:307: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[21]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
        authored = create_campaign_level(number)
>       document = from_campaign_level(authored)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:307: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[20]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
number = 20

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_extracts_authored_puzzle_inventory(number: int) -> None:
        authored = create_campaign_level(number)
>       document = from_campaign_level(authored)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:1728: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
 
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[21]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_extracts_authored_puzzle_inventory(number: int) -> None:
        authored = create_campaign_level(number)
>       document = from_campaign_level(authored)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:1728: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
 
```

### FAILED: tests.test_custom_level :: test_campaign_current_zones_are_imported_and_validate[20-2]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
number = 20, expected_count = 2

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(1, 4), (2, 1), (3, 1), (5, 4), (6, 2), (8, 3), (10, 3),
         (11, 1), (12, 2), (14, 3), (19, 1), (20, 2), (21, 1)],
    )
    def test_campaign_current_zones_are_imported_and_validate(number: int, expected_count: int) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:4119: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
 
```

### FAILED: tests.test_custom_level :: test_campaign_current_zones_are_imported_and_validate[21-1]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21, expected_count = 1

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(1, 4), (2, 1), (3, 1), (5, 4), (6, 2), (8, 3), (10, 3),
         (11, 1), (12, 2), (14, 3), (19, 1), (20, 2), (21, 1)],
    )
    def test_campaign_current_zones_are_imported_and_validate(number: int, expected_count: int) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:4119: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
 
```

### FAILED: tests.test_custom_level :: test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window[21]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21

    @pytest.mark.parametrize("number", [1, 3, 9, 21])
    def test_campaign_sonar_boss_station_imports_and_opens_custom_weakness_window(number: int) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:4260: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_ran
```

### FAILED: tests.test_custom_level :: test_campaign_gravity_fields_import_and_obey_gate_and_polarity[20-world-tree-gravity-field]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
number = 20, field_id = 'world-tree-gravity-field'

    @pytest.mark.parametrize(
        ("number", "field_id"),
        [(19, "fjord-gravity-field"), (20, "world-tree-gravity-field"), (21, "ragnarok-gravity-field")],
    )
    def test_campaign_gravity_fields_import_and_obey_gate_and_polarity(
        number: int, field_id: str,
    ) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:4314: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_ty
```

### FAILED: tests.test_custom_level :: test_campaign_gravity_fields_import_and_obey_gate_and_polarity[21-ragnarok-gravity-field]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21, field_id = 'ragnarok-gravity-field'

    @pytest.mark.parametrize(
        ("number", "field_id"),
        [(19, "fjord-gravity-field"), (20, "world-tree-gravity-field"), (21, "ragnarok-gravity-field")],
    )
    def test_campaign_gravity_fields_import_and_obey_gate_and_polarity(
        number: int, field_id: str,
    ) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:4314: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type
```

### FAILED: tests.test_custom_level :: test_level_twenty_one_duet_roles_and_solo_release_match_campaign

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
def test_level_twenty_one_duet_roles_and_solo_release_match_campaign() -> None:
>       document = from_campaign_level(create_campaign_level(21))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:4868: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
        if level_number == 20:
            # Level Twenty's sonar reveal checks use a 90
```

### FAILED: tests.test_custom_level :: test_custom_predator_prey_profile_validates_round_trips_and_runs_bounded_lifecycle

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'safe_zones' where it is not associated with a value

```
def test_custom_predator_prey_profile_validates_round_trips_and_runs_bounded_lifecycle() -> None:
        document = sample_level()
        document["predator_prey"] = _custom_predator_prey_profile()
        assert not [
            issue for issue in validate_level(document)
            if issue.severity == "error"
        ], validate_level(document)
    
        restored = loads_level(dumps_level(document))
        assert restored["predator_prey"] == document["predator_prey"]
        campaign_level = to_campaign_level(restored)
        assert campaign_level.predator_prey == document["predator_prey"]
    
        game = Game(
            custom_level=campaign_level,
            custom_objective=restored["objective"],
        )
        runtime = game.puzzle.predator_prey_runtime
        assert runtime is not None
        assert len(runtime.roster) == 3
        assert runtime.bounds == (0.0, 0.0, 500.0, 300.0)
        for _ in range(10):
>           game.puzzle.update_predator_prey(0.1)

tests\test_custom_level.py:5180: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_puzzle.py:1683: in update_predator_prey
    outcomes = self.predator_prey_runtime.update(
orca_game\predator_prey_runtime.py:397: in update
    frame = step_predator_prey_frame(
orca_game\predator_prey.py:730: in step_predator_prey_frame
    encounters.append(step_owned_hunt(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

predator = {'id': 'hunter-1', 'species_id': 'reef-hunter', 'x': 100.0, 'y': 100.0, ...}
prey = {'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 110.0, 'y': 100.0, ...}
relationship = HuntRelationship(id='reef-hunter-minnow', predator_species='reef-hunter', prey_species='silver-minnow', enabled=True, ...or_count=1, max_active_hunts=1, outcome='consume', prey_recovery='remain_absent', cooldown_seconds=2.0, puzzle_tags=())
ownership = {'predator_id': 'hunter-1', 'relationship_id': 'reef-hunter-minnow', 'target_id': 'minnow-1'}
species_registry = {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', behavior_tags=frozenset({'hunts'}), p..., cooldown_seconds=0.0, group_id='silver-minnow-school', field_response_tags=frozenset({'attractible', 'repellible'}))}
bounds = (0.0, 0.0, 500.0, 300.0)
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[21-frost-jotunn]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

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
>       document = from_campaign_level(create_campaign_level(level_number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:5962: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
 
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[20]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
number = 20

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:6190: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
     
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[21]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:6190: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
     
```

### FAILED: tests.test_custom_level :: test_custom_scatter_capture_moves_school_and_round_trips_live_member_state

- Where: `tests.test_custom_level`
- Message: UnboundLocalError: cannot access local variable 'safe_zones' where it is not associated with a value

```
def test_custom_scatter_capture_moves_school_and_round_trips_live_member_state() -> None:
        from orca_game.custom_puzzle import CustomLevelPuzzle
    
        profile = _custom_predator_prey_profile()
        profile["relationships"][0]["outcome"] = "scatter"
        profile["roster"][1]["group_id"] = "silver-minnow-school"
        objective = {"type": "reach_exit"}
        puzzle = CustomLevelPuzzle(objective, predator_prey=profile)
    
        for _ in range(12):
>           puzzle.update_predator_prey(0.1)

tests\test_custom_level.py:6914: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_puzzle.py:1683: in update_predator_prey
    outcomes = self.predator_prey_runtime.update(
orca_game\predator_prey_runtime.py:397: in update
    frame = step_predator_prey_frame(
orca_game\predator_prey.py:730: in step_predator_prey_frame
    encounters.append(step_owned_hunt(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

predator = {'id': 'hunter-1', 'species_id': 'reef-hunter', 'x': 100.0, 'y': 100.0, ...}
prey = {'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 110.0, 'y': 100.0, ...}
relationship = HuntRelationship(id='reef-hunter-minnow', predator_species='reef-hunter', prey_species='silver-minnow', enabled=True, ...or_count=1, max_active_hunts=1, outcome='scatter', prey_recovery='remain_absent', cooldown_seconds=2.0, puzzle_tags=())
ownership = {'predator_id': 'hunter-1', 'relationship_id': 'reef-hunter-minnow', 'target_id': 'minnow-1'}
species_registry = {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', behavior_tags=frozenset({'hunts'}), p..., cooldown_seconds=0.0, group_id='silver-minnow-school', field_response_tags=frozenset({'attractible', 'repellible'}))}
bounds = (0.0, 0.0, 500.0, 300.0), dt = 0.1
hunt = {'state': 'alert', 'telegraph': True, 'capture_ready': False, 'telegraph_remaining': 2.7755575615628914e-17, ...}
occluders = (), refuges = ((300.0, 160.0, 90.0, 70.0),), ecosystem_fields = (), source_states = {}

    def step_owned_hunt(
        *, predator, prey, relationship, ownership, species_registry, bounds, dt,
        hunt=None, occluders=(), refuges=(), ecosystem_fields=(), source_states=None,
    ):
        """Compose one exclusive encounter tick
```

### FAILED: tests.test_custom_level :: test_imported_level_twenty_uses_two_gated_magnetic_root_objects

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
def test_imported_level_twenty_uses_two_gated_magnetic_root_objects() -> None:
>       document = from_campaign_level(create_campaign_level(20))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7084: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
        if level_number == 20:
            # Level Twenty's sonar reveal checks use a 900
```

### FAILED: tests.test_custom_level :: test_imported_level_twenty_one_root_gravity_is_gated_and_resumes_exact_position

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
def test_imported_level_twenty_one_root_gravity_is_gated_and_resumes_exact_position() -> None:
>       document = from_campaign_level(create_campaign_level(21))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7156: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
        if level_number == 20:
            # Level Twenty's sonar reveal 
```

### FAILED: tests.test_custom_level :: test_campaign_export_includes_executable_root_mechanic_profile[20-world_tree_roots]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
level_number = 20, runtime_kind = 'world_tree_roots'

    @pytest.mark.parametrize(
        ("level_number", "runtime_kind"),
        ((20, "world_tree_roots"), (21, "ragnarok_sanctum")),
    )
    def test_campaign_export_includes_executable_root_mechanic_profile(
        level_number: int, runtime_kind: str,
    ) -> None:
>       document = from_campaign_level(create_campaign_level(level_number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7217: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
    
```

### FAILED: tests.test_custom_level :: test_campaign_export_includes_executable_root_mechanic_profile[21-ragnarok_sanctum]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
level_number = 21, runtime_kind = 'ragnarok_sanctum'

    @pytest.mark.parametrize(
        ("level_number", "runtime_kind"),
        ((20, "world_tree_roots"), (21, "ragnarok_sanctum")),
    )
    def test_campaign_export_includes_executable_root_mechanic_profile(
        level_number: int, runtime_kind: str,
    ) -> None:
>       document = from_campaign_level(create_campaign_level(level_number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7217: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
    
```

### FAILED: tests.test_custom_level :: test_campaign_level_twenty_one_export_gates_sonar_reveal_of_hidden_sky_rune

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
def test_campaign_level_twenty_one_export_gates_sonar_reveal_of_hidden_sky_rune() -> None:
>       document = from_campaign_level(create_campaign_level(21))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7222: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
        if level_number == 20:
            # Level Twenty's sonar reveal chec
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_one_sonar_gate_and_revealed_state_survive_resume

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
def test_custom_level_twenty_one_sonar_gate_and_revealed_state_survive_resume() -> None:
>       document = from_campaign_level(create_campaign_level(21))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7232: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
        if level_number == 20:
            # Level Twenty's sonar reveal checks
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_one_duet_cache_is_revealed_only_by_authored_occupancy

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
def test_custom_level_twenty_one_duet_cache_is_revealed_only_by_authored_occupancy() -> None:
>       document = from_campaign_level(create_campaign_level(21))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7260: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
        if level_number == 20:
            # Level Twenty's sonar reveal c
```

### FAILED: tests.test_custom_level :: test_custom_level_twenty_import_preserves_campaign_sonar_range

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
def test_custom_level_twenty_import_preserves_campaign_sonar_range() -> None:
>       document = from_campaign_level(create_campaign_level(20))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7303: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_range", None)
        if level_number == 20:
            # Level Twenty's sonar reveal checks use a 900p
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[20-world_tree_roots-root_weights]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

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
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7510: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzl
```

### FAILED: tests.test_custom_level :: test_ep1_campaign_runtime_imports_typed_editable_sections[21-ragnarok_sanctum-anchors]

- Where: `tests.test_custom_level`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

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
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:7510: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 2
```

### FAILED: tests.test_editor_acceptance :: test_campaign_import_round_trip_remains_valid_and_playable[20]

- Where: `tests.test_editor_acceptance`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
number = 20

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_round_trip_remains_valid_and_playable(number):
        """Guard the editor's campaign-import path through serialization and runtime startup."""
>       document = custom_level.from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_editor_acceptance.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(st
```

### FAILED: tests.test_editor_acceptance :: test_campaign_import_round_trip_remains_valid_and_playable[21]

- Where: `tests.test_editor_acceptance`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_round_trip_remains_valid_and_playable(number):
        """Guard the editor's campaign-import path through serialization and runtime startup."""
>       document = custom_level.from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_editor_acceptance.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(st
```

### FAILED: tests.test_editor_accessibility :: test_import_picker_lists_campaign_levels_and_uses_keyboard_selection

- Where: `tests.test_editor_accessibility`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
make_editor = <function make_editor.<locals>.factory at 0x0000017E01954220>

    def test_import_picker_lists_campaign_levels_and_uses_keyboard_selection(make_editor) -> None:
        editor = make_editor()
        try:
            editor.dialog = "import"
            editor.import_index = 0
>           summaries = editor._campaign_import_summaries()
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_editor_accessibility.py:123: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\dialogs.py:17: in _campaign_import_summaries
    document = from_campaign_level(create_campaign_level(number))
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module 
```

### FAILED: tests.test_editor_school_companion_inspector :: test_campaign_level_21_duet_import_has_stable_role_and_device_records

- Where: `tests.test_editor_school_companion_inspector`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
def test_campaign_level_21_duet_import_has_stable_role_and_device_records():
        from orca_game.custom_level import dumps_level, from_campaign_level, loads_level, validate_level
        from orca_game.world import create_campaign_level
    
>       document = from_campaign_level(create_campaign_level(21))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_editor_school_companion_inspector.py:378: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mappi
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
make_editor = <function make_editor.<locals>.factory at 0x0000017E01AD1EE0>, source_kind = 'campaign'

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
>           documents = [
                from_campaign_level(create_campaign_level(number))
                for number in range(1, 22)
            ]

tests\test_editor_smoke.py:32: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_editor_smoke.py:33: in <listcomp>
    from_campaign_level(create_campaign_level(number))
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPu
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[20]

- Where: `tests.test_import_all_levels_playable`
- Message: ImportError: cannot import name 'WEST_WEIGHT_STOPS' from 'orca_game.level_twenty' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty.py)

```
number = 20

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 20

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_r
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[21]

- Where: `tests.test_import_all_levels_playable`
- Message: ImportError: cannot import name 'ROOT_GRAVITY_FIELD' from 'orca_game.level_twenty_one' (C:\Users\Armin\Downloads\orcagame\orca_game\level_twenty_one.py)

```
number = 21

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_import_all_levels_playable.py:16: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\custom_level.py:4860: in from_campaign_level
    authored_puzzle = _campaign_puzzle_snapshot(level.number)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

level_number = 21

    def _campaign_puzzle_snapshot(level_number: int) -> dict[str, Any]:
        """Instantiate the authored puzzle adapter and capture its declarative inventory.
    
        This is data extraction only: the resulting JSON never contains executable
        code and the custom runtime does not run the campaign puzzle class.
        """
        if not 1 <= level_number <= 21:
            return {}
        from importlib import import_module
    
        module_name = (
            ".puzzle" if level_number <= 4
            else f".level_{_CAMPAIGN_LEVEL_MODULES[level_number - 1]}"
        )
        class_names = {
            1: "LevelOnePuzzle", 2: "LevelTwoPuzzle", 3: "LevelThreePuzzle",
            4: "LevelFourPuzzle", 5: "LevelFivePuzzle", 6: "LevelSixPuzzle",
            7: "LevelSevenPuzzle", 8: "LevelEightPuzzle", 9: "LevelNinePuzzle",
            10: "LevelTenPuzzle", 11: "LevelElevenPuzzle", 12: "LevelTwelvePuzzle",
            13: "LevelThirteenPuzzle", 14: "LevelFourteenPuzzle",
            15: "LevelFifteenPuzzle", 16: "LevelSixteenPuzzle",
            17: "LevelSeventeenPuzzle", 18: "LevelEighteenPuzzle",
            19: "LevelNineteenPuzzle", 20: "LevelTwentyPuzzle",
            21: "LevelTwentyOnePuzzle",
        }
        class_name = class_names[level_number]
        module = import_module(module_name, package=__package__)
        puzzle_type = getattr(module, class_name)
        puzzle = puzzle_type()
        states = getattr(puzzle, "states", {})
        if not isinstance(states, Mapping):
            states = {}
        authored_sonar_range = getattr(puzzle, "sonar_r
```

### FAILED: tests.test_import_transaction :: test_desktop_backup_is_atomic_and_failure_prevents_any_store_mutation

- Where: `tests.test_import_transaction`
- Message: ImportError: import error in orca_game.import_transaction.os: No module named 'orca_game.import_transaction.os'; 'orca_game.import_transaction' is not a package

```
name = 'orca_game.import_transaction.os', package = None

    def import_module(name, package=None):
        """Import a module.
    
        The 'package' argument is required when performing a relative import. It
        specifies the package to use as the anchor point from which to resolve the
        relative import to an absolute import.
    
        """
        level = 0
        if name.startswith('.'):
            if not package:
                msg = ("the 'package' argument is required to perform a relative "
                       "import for {!r}")
                raise TypeError(msg.format(name))
            for character in name:
                if character != '.':
                    break
                level += 1
>       return _bootstrap._gcd_import(name[level:], package, level)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       ModuleNotFoundError: No module named 'orca_game.import_transaction.os'; 'orca_game.import_transaction' is not a package

C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0\Lib\importlib\__init__.py:126: ModuleNotFoundError

The above exception was the direct cause of the following exception:

tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-40/test_desktop_backup_is_atomic_0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x0000017E03E0FED0>

    def test_desktop_backup_is_atomic_and_failure_prevents_any_store_mutation(tmp_path, monkeypatch):
        save = FakeSaveStore({"name": "old"})
        resume = FakeResumeStore({"level": 1})
        source = tmp_path / "profile.json"
        source.write_text('{"name":"old"}', encoding="utf-8")
        save.path = source
    
        def fail_replace(_source, _target):
            raise OSError("injected backup replacement failure")
    
>       monkeypatch.setattr("orca_game.import_transaction.os.replace", fail_replace)

tests\test_import_transaction.py:127: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
..\..\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\LocalCache\local-packages\Python311\site-packages\_pytest\monkeypatch.py:107: in derive_importpath
    target = resolve(module)
             ^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[0.0-True]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 'elapsed_phase_seconds'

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
        world["pressureDepth"] = {"version": 1, "players": []}
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
>       assert resume["puzzle_state"]["elapsed_phase_seconds"] == pytest.approx(phase_ms / 1000.0)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'elapsed_phase_seconds'

tests\test_javascript_live_import.py:1232: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[1799.0-True]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 'elapsed_phase_seconds'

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
        world["pressureDepth"] = {"version": 1, "players": []}
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
>       assert resume["puzzle_state"]["elapsed_phase_seconds"] == pytest.approx(phase_ms / 1000.0)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'elapsed_phase_seconds'

tests\test_javascript_live_import.py:1232: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[1800.0-False]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 'elapsed_phase_seconds'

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
        world["pressureDepth"] = {"version": 1, "players": []}
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
>       assert resume["puzzle_state"]["elapsed_phase_seconds"] == pytest.approx(phase_ms / 1000.0)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'elapsed_phase_seconds'

tests\test_javascript_live_import.py:1232: KeyError
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_maps_level_seventeen_smoker_phase[4199.0-False]

- Where: `tests.test_javascript_live_import`
- Message: KeyError: 'elapsed_phase_seconds'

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
        world["pressureDepth"] = {"version": 1, "players": []}
        source["progression"]["unlockedLevels"] = [17]
        source.pop("checkpoint", None)
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, ""), note
>       assert resume["puzzle_state"]["elapsed_phase_seconds"] == pytest.approx(phase_ms / 1000.0)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'elapsed_phase_seconds'

tests\test_javascript_live_import.py:1232: KeyError
```

### FAILED: tests.test_level_eleven :: test_required_states_and_current_gates_do_not_alias_boolean_and_integer_values

- Where: `tests.test_level_eleven`
- Message: NameError: name 'GLOWFISH_ROUTE' is not defined

```
def test_required_states_and_current_gates_do_not_alias_boolean_and_integer_values():
        puzzle = LevelElevenPuzzle()
        expected = {
            "amber-spore-bell": True,
            "teal-spore-bell": True,
            "violet-spore-bell": True,
            "crosswind-fan": 1,
            "mooncap-frond": True,
            "central-bloom": True,
        }
        puzzle.states.update(expected)
        puzzle.sequence_progress = 3
        assert puzzle.completed
        assert puzzle.progress == (6, 6)
    
        puzzle.states["crosswind-fan"] = True
        assert not puzzle.completed
        assert puzzle.progress == (5, 6)
        assert puzzle._unmet_requirement("violet-spore-bell")
        player = at(2100, 350)
        puzzle.update_currents(player)
        assert player.current_flow_x == 0.0
        before = puzzle.school_position
        puzzle.update_entities_current(0.05)
        assert puzzle.school_position == before
>       assert puzzle._route_target() == GLOWFISH_ROUTE[2]
                                         ^^^^^^^^^^^^^^
E       NameError: name 'GLOWFISH_ROUTE' is not defined

tests\test_level_eleven.py:270: NameError
```

### FAILED: tests.test_level_five :: test_boolean_polarity_is_not_accepted_as_integer_attract_state

- Where: `tests.test_level_five`
- Message: assert 3060 == 3000.0 ± 0.003

```
def test_boolean_polarity_is_not_accepted_as_integer_attract_state():
        puzzle = LevelFivePuzzle()
        puzzle.states["west-current-gate"] = True
        puzzle.states["archive-polarity-control"] = True
        far = Player(x=10.0, y=10.0)
        start_x = puzzle.relic_x
    
        for _ in range(120):
            puzzle.update(1 / 60, far)
    
>       assert puzzle.relic_x == pytest.approx(start_x)
E       assert 3060 == 3000.0 ± 0.003
E         
E         comparison failed
E         Obtained: 3060
E         Expected: 3000.0 ± 0.003

tests\test_level_five.py:374: AssertionError
```

### FAILED: tests.test_level_nineteen :: test_three_fjord_runes_are_ordered_and_gate_prism_complete_the_route

- Where: `tests.test_level_nineteen`
- Message: AttributeError: 'LevelNineteenPuzzle' object has no attribute '_same_typed_state'

```
def test_three_fjord_runes_are_ordered_and_gate_prism_complete_the_route():
        puzzle = LevelNineteenPuzzle()
    
        blocked = puzzle.interact(at(2150, 335))
        assert "shore rune" in blocked
        assert puzzle.states["tide-rune"] is False
    
        puzzle.interact(at(700, 335))
        assert puzzle.states["shore-rune"] is True
        puzzle.interact(at(2150, 335))
        assert puzzle.states["tide-rune"] is True
        assert puzzle.states["fjord-prism"] is False
    
        puzzle.sonar(at(3650, 335))
        assert "sky-rune" in puzzle.revealed
        puzzle.interact(at(3650, 335))
        assert puzzle.states["sky-rune"] is True
    
>       puzzle.interact(at(4250, 330))

tests\test_level_nineteen.py:76: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.level_nineteen.LevelNineteenPuzzle object at 0x0000017E018A40D0>
player = Player(x=4217, y=308.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, j...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)

    def interact(self, player: Player) -> str:
        self.last_interaction_id = None
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Restore the shore, tide and sky runes in order, then align the fjord gate."
            return self.last_hint
        key = device.id
        if not self._requirements_met(key):
            self.last_hint = {
                "shade-memory-sigil": "Restore the shore rune before recording the Norn memory sigil.",
                "shade-secret-switch": "Replay your shade on the memory plate to open the Norn memory cache.",
                SHADE_MEMORY_CACHE: "Open the Norn memory cache switch first.",
                "tide-rune": "Restore the shore rune before activating the tide rune.",
                "sky-rune": "Restore the tide rune before activating the hidden sky rune.",
            }.get(key, "A preceding rune must be restored first.")
            return self.last_hint
    
        if key == "fjord-gravity-anchor":
            current = self.states[key]
            if type(current) is not int or current not in range(3):
                current = 0
            self.states[key] = (current + 1) % 3
```

### FAILED: tests.test_level_nineteen :: test_level_nineteen_rejects_typed_state_aliases_and_recovers_invalid_orientations

- Where: `tests.test_level_nineteen`
- Message: AttributeError: 'LevelNineteenPuzzle' object has no attribute '_same_typed_state'

```
def test_level_nineteen_rejects_typed_state_aliases_and_recovers_invalid_orientations():
        puzzle = LevelNineteenPuzzle()
        puzzle.states.update({
            "shore-rune": 1,
            "tide-rune": 1,
            "sky-rune": 1,
            "fjord-gate": True,
            "fjord-prism": 1,
            "fjord-gravity-anchor": True,
        })
    
        assert puzzle.progress == (0, len(LEVEL_NINETEEN_REQUIRED))
        assert puzzle.completed is False
        shore = next(device for device in puzzle.devices if device.id == "shore-rune")
        gate = next(device for device in puzzle.devices if device.id == "fjord-gate")
        assert puzzle._device_available(shore) is True
        assert puzzle._device_available(gate) is True
        assert puzzle._requirements_met("tide-rune") is False
    
        puzzle.states["shore-rune"] = True
        puzzle.states["tide-rune"] = True
        puzzle.states["sky-rune"] = True
>       puzzle.interact(at(4250, 330))

tests\test_level_nineteen.py:620: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.level_nineteen.LevelNineteenPuzzle object at 0x0000017E042B54D0>
player = Player(x=4217, y=308.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, j...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)

    def interact(self, player: Player) -> str:
        self.last_interaction_id = None
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Restore the shore, tide and sky runes in order, then align the fjord gate."
            return self.last_hint
        key = device.id
        if not self._requirements_met(key):
            self.last_hint = {
                "shade-memory-sigil": "Restore the shore rune before recording the Norn memory sigil.",
                "shade-secret-switch": "Replay your shade on the memory plate to open the Norn memory cache.",
                SHADE_MEMORY_CACHE: "Open the Norn memory cache switch first.",
                "tide-rune": "Restore the shore rune before activating the tide rune.",
                "sky-rune": "Restore the tide rune before activating the hidden sky rune.",
            }.get(key, "A preceding rune must be restored
```

### FAILED: tests.test_level_sixteen :: test_level_sixteen_puzzle_states_reject_boolean_integer_and_float_aliases

- Where: `tests.test_level_sixteen`
- Message: assert 2.0 == 1

```
def test_level_sixteen_puzzle_states_reject_boolean_integer_and_float_aliases():
        puzzle = LevelSixteenPuzzle()
        for key, expected in LEVEL_SIXTEEN_REQUIRED:
            puzzle.states[key] = expected
        assert puzzle.completed
        assert puzzle.progress == (len(LEVEL_SIXTEEN_REQUIRED), len(LEVEL_SIXTEEN_REQUIRED))
    
        puzzle.states["north-pressure-core"] = True
        assert puzzle.completed is False
        assert puzzle.progress == (len(LEVEL_SIXTEEN_REQUIRED) - 1, len(LEVEL_SIXTEEN_REQUIRED))
        assert puzzle.nearest(at(1000, 340)).id == "north-pressure-core"
    
        puzzle = LevelSixteenPuzzle()
        puzzle.states["north-station-valve"] = 1
        puzzle.pressure_warning_seconds = 0.01
        puzzle.update(0.05)
        assert puzzle.pressure_pulse_seconds == 0.0
        assert puzzle._requirements_met("north-pressure-core") is False
        puzzle._update_water_surface(0.05)
        assert puzzle.water_surface_y == 395.0
        puzzle.interact(at(700, 340))
        assert puzzle.states["north-station-valve"] is True
        assert puzzle.pressure_warning_seconds == 0.35
    
        puzzle = LevelSixteenPuzzle()
        puzzle.states["north-station-valve"] = True
        puzzle.states["north-pressure-cradle"] = True
        puzzle.states["north-deflector"] = 2.0
        assert puzzle._requirements_met("hidden-sponge-receiver") is False
        assert puzzle.nearest(at(1450, 335)).id == "north-deflector"
        player = Player(x=900, y=300)
        puzzle.update(0.05, player)
        assert player.vx == 0.0
        assert player.vy == 0.0
        assert puzzle.sonar(at(2500, 330)) == ()
    
        puzzle.interact(at(1450, 335))
>       assert puzzle.states["north-deflector"] == 1
E       assert 2.0 == 1

tests\test_level_sixteen.py:466: AssertionError
```

### FAILED: tests.test_level_twelve :: test_required_states_and_light_current_gates_do_not_alias_boolean_and_integer_values

- Where: `tests.test_level_twelve`
- Message: assert (6, 8) == (7, 8)

```
def test_required_states_and_light_current_gates_do_not_alias_boolean_and_integer_values():
        puzzle = LevelTwelvePuzzle()
        expected = {
            "tide-valve": True,
            "tide-deflector": 1,
            "tide-receiver": True,
            "spore-pillar-a": True,
            "spore-pillar-b": True,
            "spore-pillar-c": True,
            "root-seed-stone": 1,
            "root-cradle": True,
        }
        puzzle.states.update(expected)
        puzzle.sequence_progress = 3
        puzzle.update(0.0)
        assert puzzle.completed
        assert puzzle.progress == (8, 8)
    
        puzzle.states["tide-deflector"] = True
        puzzle.update(0.0)
        assert not puzzle.completed
>       assert puzzle.progress == (7, 8)
E       assert (6, 8) == (7, 8)
E         
E         At index 0 diff: #x1B[0m#x1B[94m6#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m7#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_level_twelve.py:184: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_level_twenty_one_rejects_typed_aliases_and_recovers_invalid_controls

- Where: `tests.test_level_twenty_one`
- Message: NameError: name 'ROOT_ANCHOR_TARGET_X' is not defined

```
def test_level_twenty_one_rejects_typed_aliases_and_recovers_invalid_controls():
        puzzle = LevelTwentyOnePuzzle()
        for key, expected in LEVEL_TWENTY_ONE_REQUIRED:
            puzzle.states[key] = 1 if type(expected) is bool else True
        assert puzzle.progress == (0, len(LEVEL_TWENTY_ONE_REQUIRED))
        assert puzzle.completed is False
    
        player = at(2850, 340)
        puzzle.states["fjord-rune-a"] = True
        puzzle.states["fjord-rune-b"] = True
        puzzle.states["fjord-rune-c"] = True
        puzzle.states["root-valve"] = 1
        puzzle.update_currents(player)
        assert player.current_flow_x == 0
        puzzle.interact(player)
        assert puzzle.states["root-valve"] is True
    
        puzzle.states["ragnarok-gravity-anchor"] = True
        puzzle.root_anchor_x = 3000.0
        before = player.vx
        puzzle.update_environment(player, 0.1)
        assert puzzle.root_anchor_x == 3000.0
        assert player.vx == before
        puzzle.interact(at(2750, 330))
        assert puzzle.states["ragnarok-gravity-anchor"] == 1
        puzzle.update_environment(player, 0.1)
        assert puzzle.root_anchor_x > 3000.0
    
>       puzzle.root_anchor_x = ROOT_ANCHOR_TARGET_X
                               ^^^^^^^^^^^^^^^^^^^^
E       NameError: name 'ROOT_ANCHOR_TARGET_X' is not defined

tests\test_level_twenty_one.py:305: NameError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_update_runs_and_commits_an_authored_predator_prey_frame

- Where: `tests.test_level_two_gameplay`
- Message: UnboundLocalError: cannot access local variable 'safe_zones' where it is not associated with a value

```
def test_level_two_update_runs_and_commits_an_authored_predator_prey_frame():
        predator_prey = {
            "species": [
                {
                    "species_id": "reef-hunter", "ecosystem_role": "predator",
                    "behavior_tags": ("hunts",), "perception_radius": 100,
                    "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                    "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2,
                },
                {
                    "species_id": "silver-minnow", "ecosystem_role": "prey",
                    "behavior_tags": ("evades",), "perception_radius": 100,
                    "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                    "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0,
                },
            ],
            "relationships": [{
                "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
                "prey_species": "silver-minnow", "outcome": "consume",
                "prey_recovery": "remain_absent",
            }],
            "roster": [
                {"id": "hunter-1", "species_id": "reef-hunter", "x": 100, "y": 100, "active": True},
                {"id": "minnow-1", "species_id": "silver-minnow", "x": 110, "y": 100, "active": True},
            ],
            "bounds": (0, 0, 500, 300),
        }
        puzzle = LevelTwoPuzzle(predator_prey=predator_prey)
        for _ in range(10):
>           puzzle.update(0.1)

tests\test_level_two_gameplay.py:109: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\puzzle.py:953: in update
    self._step_predator_prey(dt, collision_rects)
orca_game\puzzle.py:737: in _step_predator_prey
    frame = step_predator_prey_frame(
orca_game\predator_prey.py:730: in step_predator_prey_frame
    encounters.append(step_owned_hunt(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

predator = {'id': 'hunter-1', 'species_id': 'reef-hunter', 'x': 100, 'y': 100, ...}
prey = {'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 110.0, 'y': 100.0, ...}
relationship = HuntRelationship(id='reef-hunter-minnow', predator_species='reef-hunter', prey_species='silver-minnow', enabled=True, ...ount=1, max_active_hunts=None, outcome='
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_scatter_capture_rolls_both_event_ledgers_before_snapshot

- Where: `tests.test_level_two_gameplay`
- Message: UnboundLocalError: cannot access local variable 'safe_zones' where it is not associated with a value

```
def test_level_two_scatter_capture_rolls_both_event_ledgers_before_snapshot():
        predator_prey = {
            "species": [
                {
                    "species_id": "reef-hunter", "ecosystem_role": "predator",
                    "behavior_tags": ("hunts",), "perception_radius": 100,
                    "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                    "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2,
                },
                {
                    "species_id": "silver-minnow", "ecosystem_role": "prey",
                    "behavior_tags": ("evades",), "perception_radius": 100,
                    "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                    "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0,
                },
            ],
            "relationships": [{
                "id": "reef-hunter-minnow",
                "predator_species": "reef-hunter",
                "prey_species": "silver-minnow",
                "outcome": "scatter",
                "prey_recovery": "remain_absent",
            }],
            "roster": [
                {"id": "hunter-1", "species_id": "reef-hunter",
                 "x": 100, "y": 100, "active": True},
                {"id": "minnow-1", "species_id": "silver-minnow",
                 "group_id": "level-two-glowfish",
                 "x": 110, "y": 100, "active": True},
            ],
            "bounds": (0, 0, 500, 300),
        }
        puzzle = LevelTwoPuzzle(predator_prey=predator_prey)
        puzzle.predator_prey_runtime["processed_event_ids"] = tuple(
            f"historic-hunt-{index}" for index in range(512)
        )
        puzzle.school_runtime.processed_event_ids = [
            f"historic-school-{index}" for index in range(512)
        ]
    
        for _ in range(10):
>           puzzle.update(0.1)

tests\test_level_two_gameplay.py:691: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\puzzle.py:953: in update
    self._step_predator_prey(dt, collision_rects)
orca_game\puzzle.py:737: in _step_predator_prey
    frame = step_predator_prey_frame(
orca_game\predator_prey.py:730: in step_predator_prey_frame
    encounters.append(step_owned_hunt(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

### FAILED: tests.test_predator_prey :: test_owned_hunt_tick_composes_visibility_intent_and_movement_without_mutation

- Where: `tests.test_predator_prey`
- Message: UnboundLocalError: cannot access local variable 'safe_zones' where it is not associated with a value

```
def test_owned_hunt_tick_composes_visibility_intent_and_movement_without_mutation():
        registry = species()
        relationship = relationships(registry)[0]
        predator = actor("hunter-1", "reef-hunter", 100, 100)
        prey = actor("minnow-1", "silver-minnow", 300, 100)
        ownership = {
            "predator_id": predator["id"], "relationship_id": relationship.id,
            "target_id": prey["id"],
        }
        first = step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship, ownership=ownership,
            species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
            hunt={"telegraph_seconds": 0.1},
        )
        assert first["target_visible"] is True
        assert first["hunt"]["state"] == "alert"
        assert first["predator_movement"] is None
        # Feed the complete returned state into the next tick, as the runtime does.
        assert first["hunt"]["telegraph"] is True
>       second = step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship, ownership=ownership,
            species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
            hunt=first["hunt"],
        )

tests\test_predator_prey.py:614: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

predator = {'id': 'hunter-1', 'species_id': 'reef-hunter', 'x': 100, 'y': 100, ...}
prey = {'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 300, 'y': 100, ...}
relationship = HuntRelationship(id='reef-hunter-minnow', predator_species='reef-hunter', prey_species='silver-minnow', enabled=True, ...ount=1, max_active_hunts=1, outcome='scatter', prey_recovery='return_to_school', cooldown_seconds=None, puzzle_tags=())
ownership = {'predator_id': 'hunter-1', 'relationship_id': 'reef-hunter-minnow', 'target_id': 'minnow-1'}
species_registry = {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', behavior_tags=frozenset({'hunts'}), p...pe_speed=0.0, turn_rate=1.0, capture_radius=0.0, cooldown_seconds=0.0, group_id=None, field_response_tags=frozenset())}
bounds = (0, 0, 500, 500), dt = 0.1
hunt = {'state': 'alert', 'telegraph': True, 'capture_ready': False, 'telegraph_remaining': 0.1, ...}, occluders = ()
refuges = (), ecosystem_fields = (), source_states = None

    def step_owned_hunt(
        *, preda
```

### FAILED: tests.test_predator_prey :: test_refuge_seeking_prey_uses_nearest_reachable_refuge_and_evades_if_blocked

- Where: `tests.test_predator_prey`
- Message: UnboundLocalError: cannot access local variable 'safe_zones' where it is not associated with a value

```
def test_refuge_seeking_prey_uses_nearest_reachable_refuge_and_evades_if_blocked():
        registry = species()
        relationship = relationships(registry)[0]
        predator = actor("hunter-1", "reef-hunter", 100, 100)
        prey = actor("minnow-1", "silver-minnow", 160, 100)
        ownership = {
            "predator_id": predator["id"], "relationship_id": relationship.id,
            "target_id": prey["id"],
        }
>       safe = step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship, ownership=ownership,
            species_registry=registry, bounds=(0, 0, 500, 300), dt=0.1,
            hunt={"state": "pursuit"}, refuges=((240, 70, 40, 60),),
        )

tests\test_predator_prey.py:743: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

predator = {'id': 'hunter-1', 'species_id': 'reef-hunter', 'x': 100, 'y': 100, ...}
prey = {'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 160, 'y': 100, ...}
relationship = HuntRelationship(id='reef-hunter-minnow', predator_species='reef-hunter', prey_species='silver-minnow', enabled=True, ...ount=1, max_active_hunts=1, outcome='scatter', prey_recovery='return_to_school', cooldown_seconds=None, puzzle_tags=())
ownership = {'predator_id': 'hunter-1', 'relationship_id': 'reef-hunter-minnow', 'target_id': 'minnow-1'}
species_registry = {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', behavior_tags=frozenset({'hunts'}), p...pe_speed=0.0, turn_rate=1.0, capture_radius=0.0, cooldown_seconds=0.0, group_id=None, field_response_tags=frozenset())}
bounds = (0, 0, 500, 300), dt = 0.1, hunt = {'state': 'pursuit'}, occluders = (), refuges = ((240, 70, 40, 60),)
ecosystem_fields = (), source_states = None

    def step_owned_hunt(
        *, predator, prey, relationship, ownership, species_registry, bounds, dt,
        hunt=None, occluders=(), refuges=(), ecosystem_fields=(), source_states=None,
    ):
        """Compose one exclusive encounter tick; return proposals without mutating actors."""
        if (not isinstance(predator, Mapping) or not isinstance(prey, Mapping) or
                not isinstance(relationship, HuntRelationship) or not isinstance(ownership, Mapping) or
                ownership.get("predator_id") != predator.get("id") or
                ownership.get("relationshi
```

### FAILED: tests.test_predator_prey :: test_authored_ecosystem_fields_steer_eligible_hunt_movement

- Where: `tests.test_predator_prey`
- Message: UnboundLocalError: cannot access local variable 'safe_zones' where it is not associated with a value

```
def test_authored_ecosystem_fields_steer_eligible_hunt_movement():
        registry = create_species_registry((
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ("hunts",), "perception_radius": 300,
                "cruise_speed": 70, "pursuit_speed": 130, "escape_speed": 0,
                "turn_rate": 2.4, "capture_radius": 24, "cooldown_seconds": 3,
            },
            {
                "species_id": "silver-minnow", "ecosystem_role": "prey",
                "behavior_tags": ("evades",), "perception_radius": 100,
                "cruise_speed": 55, "pursuit_speed": 0, "escape_speed": 105,
                "turn_rate": 2.8, "capture_radius": 8, "cooldown_seconds": 1,
                "field_response_tags": ("attractible",),
            },
        ))
        links = relationships(registry)
        hunter = actor("hunter-1", "reef-hunter", 100, 100)
        minnow = actor("minnow-1", "silver-minnow", 160, 100)
        ownership = {
            "predator_id": hunter["id"], "relationship_id": links[0].id,
            "target_id": minnow["id"],
        }
        field = FieldSpec.from_mapping({
            "id": "reef-lure", "type": "attract", "center": [160, 0],
            "radius": 220, "strength": 180, "falloff": "linear",
            "targets": ["attractible"],
        })
>       without = step_owned_hunt(
            predator=hunter, prey=minnow, relationship=links[0], ownership=ownership,
            species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
            hunt={"state": "pursuit"},
        )

tests\test_predator_prey.py:999: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

predator = {'id': 'hunter-1', 'species_id': 'reef-hunter', 'x': 100, 'y': 100, ...}
prey = {'id': 'minnow-1', 'species_id': 'silver-minnow', 'x': 160, 'y': 100, ...}
relationship = HuntRelationship(id='reef-hunter-minnow', predator_species='reef-hunter', prey_species='silver-minnow', enabled=True, ...ount=1, max_active_hunts=1, outcome='scatter', prey_recovery='return_to_school', cooldown_seconds=None, puzzle_tags=())
ownership = {'predator_id': 'hunter-1', 'relationship_id': 'reef-hunter-minnow', 'target_id': 'minnow-1'}
species_registry = {'reef-hunter': SpeciesSpec(species_id='reef-hunter', ecosystem_role='predator', b
```

### FAILED: tests.test_predator_prey :: test_predator_prey_runtime_restore_enforces_relationship_hunt_capacity

- Where: `tests.test_predator_prey`
- Message: ValueError: return_to_school requires a recovery target for every prey actor

```
def test_predator_prey_runtime_restore_enforces_relationship_hunt_capacity():
        from copy import deepcopy
        from orca_game.predator_prey_runtime import PredatorPreyRuntime
    
        profile = deepcopy(_runtime_profile())
        profile["species"][0]["perception_radius"] = 300
        profile["relationships"][0]["max_active_hunts"] = 1
        profile["roster"].extend((
            {"id": "hunter-2", "species_id": "reef-hunter", "x": 110, "y": 100, "active": True},
            {"id": "minnow-2", "species_id": "silver-minnow", "x": 170, "y": 100, "active": True},
        ))
>       runtime = PredatorPreyRuntime(profile)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_predator_prey.py:1402: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.predator_prey_runtime.PredatorPreyRuntime object at 0x0000017E04A89290>
definition = {'schema_version': 1, 'bounds': [0, 0, 500, 500], 'species': [{'species_id': 'reef-hunter', 'ecosystem_role': 'predato...f-hunter-minnow', 'predator_species': 'reef-hunter', 'prey_species': 'silver-minnow', 'outcome': 'scatter', ...}], ...}

    def __init__(self, definition: Mapping[str, Any]) -> None:
        if (not isinstance(definition, Mapping) or type(definition.get("schema_version")) is not int
                or definition.get("schema_version") != 1):
            raise ValueError("predator_prey requires schema_version 1")
        self.definition = copy.deepcopy(dict(definition))
        raw_bounds = definition.get("bounds")
        if (
            not isinstance(raw_bounds, (list, tuple))
            or len(raw_bounds) != 4
            or any(type(value) not in (int, float) or not math.isfinite(value) for value in raw_bounds)
            or raw_bounds[2] <= raw_bounds[0]
            or raw_bounds[3] <= raw_bounds[1]
        ):
            raise ValueError("predator_prey.bounds must be finite [min_x,min_y,max_x,max_y]")
        self.bounds = tuple(float(value) for value in raw_bounds)
        species = definition.get("species")
        relationships = definition.get("relationships")
        roster = definition.get("roster")
        if (
            not isinstance(species, (list, tuple))
            or not isinstance(relationships, (list, tuple))
            or not isinstance(roster, (list, tuple))
            or len(ro
```

### FAILED: tests.test_predator_prey :: test_predator_prey_runtime_update_rejects_non_numeric_delta_time

- Where: `tests.test_predator_prey`
- Message: AssertionError: Regex pattern did not match.

```
def test_predator_prey_runtime_update_rejects_non_numeric_delta_time():
        from orca_game.predator_prey_runtime import PredatorPreyRuntime
    
        runtime = PredatorPreyRuntime(_runtime_profile())
>       with pytest.raises(ValueError, match="delta_time"):
E       AssertionError: Regex pattern did not match.
E         Expected regex: 'delta_time'
E         Actual message: 'predator_prey update requires finite non-negative delta and bounded typed inputs'

tests\test_predator_prey.py:1417: AssertionError
```

### FAILED: tests.test_predator_prey :: test_predator_prey_runtime_rejects_unbounded_or_malformed_dynamic_geometry

- Where: `tests.test_predator_prey`
- Message: AssertionError: Regex pattern did not match.

```
def test_predator_prey_runtime_rejects_unbounded_or_malformed_dynamic_geometry():
        from orca_game.predator_prey_runtime import PredatorPreyRuntime
    
        runtime = PredatorPreyRuntime(_runtime_profile())
        for walls in (((0, 0, float("nan"), 10),), ((0, 0, 10),), tuple((0, 0, 1, 1) for _ in range(33))):
>           with pytest.raises(ValueError, match="runtime occluders"):
E           AssertionError: Regex pattern did not match.
E             Expected regex: 'runtime occluders'
E             Actual message: 'predator_prey update requires finite non-negative delta and bounded typed inputs'

tests\test_predator_prey.py:1439: AssertionError
```

### FAILED: tests.test_rendering_parity :: test_bioluminescence_glow_cache_is_bounded_for_many_distinct_sources

- Where: `tests.test_rendering_parity`
- Message: AttributeError: 'types.SimpleNamespace' object has no attribute 'camera'

```
def test_bioluminescence_glow_cache_is_bounded_for_many_distinct_sources():
        import pygame
        from types import SimpleNamespace
        from orca_game.renderer import Renderer
    
        pygame.init()
        try:
            renderer = Renderer()
            sources = [
                (SimpleNamespace(radius=24, intensity=0.5,
                                 colour=(index, (index * 3) % 256, (index * 7) % 256)),
                 float(index), 80.0)
                for index in range(200)
            ]
            game = SimpleNamespace(
                bioluminescence=SimpleNamespace(
                    visible_sources=lambda camera, width, height: sources
                )
            )
>           renderer._draw_bioluminescence(pygame.Surface((960, 540)), game)

tests\test_rendering_parity.py:216: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.renderer.Renderer object at 0x0000017E01F61E10>, screen = <Surface(960x540x32)>
game = namespace(bioluminescence=namespace(visible_sources=<function test_bioluminescence_glow_cache_is_bounded_for_many_distinct_sources.<locals>.<lambda> at 0x0000017E03BFE160>))

    def _draw_bioluminescence(self, screen: pygame.Surface, game: Game) -> None:
        """Render bounded, soft local illumination from authored glow sources."""
>       for source, x, y in game.bioluminescence.visible_sources(game.camera, self.width, self.height):
                                                                 ^^^^^^^^^^^
E       AttributeError: 'types.SimpleNamespace' object has no attribute 'camera'

orca_game\renderer.py:217: AttributeError
```

### FAILED: tests.test_resume_data :: test_enemy_and_guardian_ai_state_round_trips_mid_encounter

- Where: `tests.test_resume_data`
- Message: AssertionError: assert (False, 'Inva...esume state.') == (True, '')

```
def test_enemy_and_guardian_ai_state_round_trips_mid_encounter():
        source = Game(3)
        enemy = source.walkers.enemies[0]
        enemy.x += 37.5
        enemy.hp = 1
        enemy.hit_flash = 0.08
        enemy.fireTimer = 0.37
        source.walkers.projectiles.append(
            EnemyProjectile(410.0, 280.0, -120.0, 45.0, radius=6, ttl=1.7)
        )
        source.walkers.rng.random()
    
        assert source.boss_arena is not None
        boss = source.bosses.spawn("coral-warden", "easy", source.boss_arena)
        boss.health = 13
        boss.phase = 2
        boss.attack_count = 4
        boss.dash_state = {"phase": "telegraph", "timer": 0.21}
        source.bosses.projectiles.append(
            BossProjectile(720.0, 250.0, -90.0, 40.0, 2, 120.0, (255, 112, 67), ttl=2.2)
        )
        source.bosses.rng.random()
        source.boss_started = True
    
        snapshot = snapshot_game(source)
>       assert validate_resume(snapshot) == (True, "")
E       AssertionError: assert (False, 'Inva...esume state.') == (True, '')
E         
E         At index 0 diff: #x1B[0m#x1B[94mFalse#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94mTrue#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_resume_data.py:160: AssertionError
```

### FAILED: tests.test_resume_data :: test_echo_guardian_ai_and_inflight_projectiles_resume_mid_encounter

- Where: `tests.test_resume_data`
- Message: AssertionError: assert (False, 'Inva...esume state.') == (True, '')

```
def test_echo_guardian_ai_and_inflight_projectiles_resume_mid_encounter():
        # Stage 2 uses the Echo Recall rule whose state includes history/markers.
        source = Game(bonus_stage=2)
        encounter = EchoEncounter(2, source.boss_arena, source.difficulty)
        source.bonus_encounter = encounter
        source.boss_started = True
        boss = encounter.boss
        boss.x += 47.5
        boss.health = boss.max_health - 18
        boss.phase = 2
        boss.bonus["mode"] = "recall"
        boss.bonus["t"] = 8.4
        boss.bonus["history"] = [{"x": 410, "y": 260}, {"x": 430, "y": 270}]
        boss.bonus["markers"] = [
            {"x": 410, "y": 260, "born": 8.0, "fireAt": 8.8, "done": False}
        ]
        encounter.projectiles.append(
            BonusProjectile(720.0, 250.0, -135.0, 42.0, 1, 18.0, (255, 112, 67), 7.0, 2.4)
        )
        encounter.rng.random()
    
        snapshot = snapshot_game(source)
>       assert validate_resume(snapshot) == (True, "")
E       AssertionError: assert (False, 'Inva...esume state.') == (True, '')
E         
E         At index 0 diff: #x1B[0m#x1B[94mFalse#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94mTrue#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_resume_data.py:349: AssertionError
```

### FAILED: tests.test_save_data :: test_save_and_portable_envelope_versions_require_exact_integers

- Where: `tests.test_save_data`
- Message: Failed: DID NOT RAISE ValueError

```
def test_save_and_portable_envelope_versions_require_exact_integers():
        import pytest
        from orca_game.save_data import create_portable_save, parse_portable_save
    
        current = default_save()
        for version in (15.0, True, "15"):
            invalid = dict(current, version=version)
            assert validate_save(invalid)[0] is False
>           with pytest.raises(ValueError):
E           Failed: DID NOT RAISE ValueError

tests\test_save_data.py:700: Failed
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'custom_leve...d.py': 1, ...} == {'enemies.py'...a.py': 2, ...}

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
        # Reviewed 2026-12-31. Custom levels use number 0, so every `== N` below is False for them.
        #   game.py centralizes campaign selection and has no direct numeric equality branches.
        #   enemies.py (1): explicit number-zero custom-level handling.
        #   hud.py (1), renderer.py (3), resume_data.py (2): campaign-only visuals/snapshots, skipped for 0.
        #   custom_level.py (53): all inside _campaign_puzzle_snapshot, which runs at import time on the AUTHORED level number.
        #   javascript_live_import.py (4): campaign-only adapters for Level 2/10/11 school and companion cursors and Level 17 phase; custom number 0 never matches.
        # Adding a new site must be reviewed the same way and recorded here.
>       assert audited_sites == {
            "enemies.py": 1, "hud.py": 1, "renderer.py": 3,
            "resume_data.py": 2, "custom_level.py": 53, "javascript_live_import.py": 4,
        }
E       AssertionError: assert {'custom_leve...d.py': 1, ...} == {'enemies.py'...a.py': 2, ...}
E         
E         Omitting 6 identical items, use -vv to show
E         Left contains 1 more item:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mgame.py#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m1#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_wp7_engine_hardening.py:117: AssertionError
```

## Slowest tests

- 4.64s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 1.45s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.42s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.40s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.25s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]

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

