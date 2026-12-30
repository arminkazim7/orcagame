# Orca Adventure Pygame port test report

- Generated: 2026-12-30T19:36:17+00:00
- Commit: `cd6db897625305192a40aa147ed3db594c3feddf` (`main`)
- Commit subject: Merge pull request #640 from arminkazim7/fix/test-report-app-indent-20261230
- Total: 2001  ·  passed 1896  ·  failed 96  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (96)

### FAILED: tests.test_app_controls :: test_level_shortcut_table_covers_every_supported_function_key

- Where: `tests.test_app_controls`
- Message: assert {1, 2, 3, 4, 5, 6, ...} == {1, 2, 3, 4, 5, 6, ...}

```
def test_level_shortcut_table_covers_every_supported_function_key():
        from orca_game.app import LEVEL_KEYS
    
>       assert set(LEVEL_KEYS.values()) == set(range(1, 22))
E       assert {1, 2, 3, 4, 5, 6, ...} == {1, 2, 3, 4, 5, 6, ...}
E         
E         Extra items in the right set:
E         #x1B[0m#x1B[94m16#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m17#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m18#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m19#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m20#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m21#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_app_controls.py:63: AssertionError
```

### FAILED: tests.test_app_controls :: test_solo_character_shortcut_respects_remapped_keys_and_catalogue

- Where: `tests.test_app_controls`
- Message: AssertionError: assert None == 'orca'

```
def test_solo_character_shortcut_respects_remapped_keys_and_catalogue():
        from orca_game.app import solo_character_shortcut
        from orca_game.presentation import CHARACTERS
        from orca_game.controls import InputState
    
        class FakeGame:
            partner = None
            input = InputState()
    
            def __init__(self):
                self.selected = None
    
            def select_character(self, character):
                self.selected = character
    
        game = FakeGame()
        digit = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1, mod=0)
>       assert solo_character_shortcut(digit, game) == CHARACTERS[0]
E       AssertionError: assert None == 'orca'
E        +  where None = <function solo_character_shortcut at 0x000001CCA0E1CEA0>(<Event(768-KeyDown {'key': 49, 'mod': 0})>, <test_app_controls.test_solo_character_shortcut_respects_remapped_keys_and_catalogue.<locals>.FakeGame object at 0x000001CCB9851D90>)

tests\test_app_controls.py:91: AssertionError
```

### FAILED: tests.test_app_resume :: test_campaign_snapshot_builder_restores_game_without_presentation_state

- Where: `tests.test_app_resume`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_campaign_snapshot_builder_restores_game_without_presentation_state():
        import pygame
    
        from orca_game.app import _build_campaign_game
    
        pygame.init()
        source = Presentation()
>       original = source.begin(level=6)
                   ^^^^^^^^^^^^^^^^^^^^^

tests\test_app_resume.py:89: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\presentation.py:190: in begin
    game = Game(level_number=level or 1, difficulty=self.difficulty, bonus_stage=bonus, boss_id=boss_id, boss_sprite_id=boss_sprite_id, coop=self.options["local_coop"])
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PIC
```

### FAILED: tests.test_campaign :: test_light_beam_collision_checks_segment_not_its_bounding_box

- Where: `tests.test_campaign`
- Message: assert False

```
def test_light_beam_collision_checks_segment_not_its_bounding_box():
        from orca_game.game import _segment_intersects_rect
    
        # The rectangle lies in the empty corner of the diagonal's bounding box.
        assert not _segment_intersects_rect(0, 0, 100, 100, 0, 90, 10, 10)
        # A rectangle crossed by the beam must still register a hit.
>       assert _segment_intersects_rect(0, 0, 100, 100, 45, 45, 10, 10)
E       assert False
E        +  where False = <function _segment_intersects_rect at 0x000001CCA0D48720>(0, 0, 100, 100, 45, 45, 10, 10)

tests\test_campaign.py:59: AssertionError
```

### FAILED: tests.test_campaign :: test_every_campaign_number_loads_its_own_layout_without_silent_fallback

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_every_campaign_number_loads_its_own_layout_without_silent_fallback():
        """Regression: level 7 had no dispatch entry and silently returned level 1."""
        from orca_game.world import create_campaign_level
    
        for number in range(1, 22):
>           level = create_campaign_level(number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:370: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR
```

### FAILED: tests.test_campaign :: test_campaign_layouts_use_only_bottom_terrain_and_supported_pickups

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_campaign_layouts_use_only_bottom_terrain_and_supported_pickups():
        """All 21 source layouts retain floor gaps, supported actors, and no static ledges."""
        from orca_game.world import campaign_floors
    
        for number in range(1, 22):
>           level = create_campaign_level(number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:389: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_S
```

### FAILED: tests.test_campaign :: test_campaign_builder_table_covers_exactly_the_supported_levels

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_campaign_builder_table_covers_exactly_the_supported_levels():
        from orca_game.world import _LEVEL_BUILDERS
    
        assert set(_LEVEL_BUILDERS) == set(range(1, 22))
>       assert all(_LEVEL_BUILDERS[number]().number == number for number in _LEVEL_BUILDERS)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:467: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_campaign.py:467: in <genexpr>
    assert all(_LEVEL_BUILDERS[number]().number == number for number in _LEVEL_BUILDERS)
               ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
            
```

### FAILED: tests.test_campaign :: test_level_six_expanded_world_width_is_an_intentional_runtime_contract

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_level_six_expanded_world_width_is_an_intentional_runtime_contract():
>       level = create_campaign_level(6)
                ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:481: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
                    if (
                        platform.y -
```

### FAILED: tests.test_campaign :: test_every_non_pearl_pickup_has_minimum_hazard_clearance

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_every_non_pearl_pickup_has_minimum_hazard_clearance():
        from orca_game.world import MIN_PICKUP_HAZARD_CLEARANCE
    
        for number in range(1, 22):
>           level = create_campaign_level(number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:493: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
 
```

### FAILED: tests.test_campaign :: test_campaign_validator_accepts_all_authored_levels_and_rejects_broken_records

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_campaign_validator_accepts_all_authored_levels_and_rejects_broken_records():
        from dataclasses import replace
        from orca_game.world import validate_campaign_level
    
        for number in range(1, 22):
>           validate_campaign_level(create_campaign_level(number))
                                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:518: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEAR
```

### FAILED: tests.test_campaign :: test_coop_partner_can_start_boss_encounter_without_player_one_crossing

- Where: `tests.test_campaign`
- Message: AttributeError: property 'completed' of 'LevelThreePuzzle' object has no setter

```
def test_coop_partner_can_start_boss_encounter_without_player_one_crossing() -> None:
        from orca_game.game import Game
    
        game = Game(level_number=3, coop=True)
        assert game.partner is not None
        assert game.boss_arena is not None
        arena_x, _, _, _ = game.boss_arena
>       game.puzzle.completed = True
        ^^^^^^^^^^^^^^^^^^^^^
E       AttributeError: property 'completed' of 'LevelThreePuzzle' object has no setter

tests\test_campaign.py:649: AttributeError
```

### FAILED: tests.test_campaign :: test_every_campaign_puzzle_factory_has_an_explicit_update_contract

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_every_campaign_puzzle_factory_has_an_explicit_update_contract():
        from orca_game.game import (
            _CAMPAIGN_PUZZLE_FACTORIES,
            _PUZZLE_DEFAULT_UPDATE_TYPES,
            _PUZZLE_UPDATE_ADAPTERS,
            _create_campaign_puzzle,
            _puzzle_update_adapter,
        )
    
>       campaign_types = {
            type(_create_campaign_puzzle(create_campaign_level(number)))
            for number in _CAMPAIGN_PUZZLE_FACTORIES
        }

tests\test_campaign.py:695: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_campaign.py:696: in <setcomp>
    type(_create_campaign_puzzle(create_campaign_level(number)))
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_
```

### FAILED: tests.test_campaign :: test_level_fourteen_puzzle_owns_floe_runtime_and_coop_riders

- Where: `tests.test_campaign`
- Message: NameError: name 'update_currents' is not defined

```
def test_level_fourteen_puzzle_owns_floe_runtime_and_coop_riders():
        from orca_game.game import Game
    
        game = Game(level_number=14, coop=True)
        observed = []
        game.puzzle.update_floes = lambda dt, players: observed.append((dt, players))
    
>       game._step(1 / 60)

tests\test_campaign.py:834: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBC02AC10>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_campaign :: test_campaign_initial_objectives_cover_every_puzzle_runtime

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_campaign_initial_objectives_cover_every_puzzle_runtime():
        from orca_game.campaign_objectives import initial_campaign_objective
        from orca_game.game import _CAMPAIGN_PUZZLE_FACTORIES
        from orca_game.world import create_campaign_level
    
        for level_number in _CAMPAIGN_PUZZLE_FACTORIES:
>           puzzle = _CAMPAIGN_PUZZLE_FACTORIES[level_number](create_campaign_level(level_number))
                                                              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:896: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [prefer
```

### FAILED: tests.test_campaign :: test_campaign_completion_messages_are_dispatched_by_puzzle_runtime

- Where: `tests.test_campaign`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_campaign_completion_messages_are_dispatched_by_puzzle_runtime():
        from orca_game.campaign_objectives import campaign_completion_message
        from orca_game.game import _CAMPAIGN_PUZZLE_FACTORIES
        from orca_game.world import create_campaign_level
    
        for level_number, factory in _CAMPAIGN_PUZZLE_FACTORIES.items():
>           puzzle = factory(create_campaign_level(level_number))
                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign.py:906: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
 
```

### FAILED: tests.test_campaign_current_echo_parity :: test_current_import_inventory_covers_all_campaign_levels[6]

- Where: `tests.test_campaign_current_echo_parity`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
level_number = 6

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
>       document = from_campaign_level(create_campaign_level(level_number))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign_current_echo_parity.py:93: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
       
```

### FAILED: tests.test_campaign_current_echo_parity :: test_every_imported_current_gate_and_boundary_matches_campaign[6]

- Where: `tests.test_campaign_current_echo_parity`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
level_number = 6

    @pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
    def test_every_imported_current_gate_and_boundary_matches_campaign(
        level_number: int,
    ) -> None:
>       document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
                                                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_campaign_current_echo_parity.py:126: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
              
```

### FAILED: tests.test_campaign_state_cycles :: test_custom_pressure_emitter_waits_for_warning_and_fires_once_per_activation

- Where: `tests.test_campaign_state_cycles`
- Message: AttributeError: 'tuple' object has no attribute 'cooldown'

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

self = <orca_game.game.Game object at 0x000001CCBC095FD0>, dt = 0.1

    def _apply_custom_pressure_fields(self, dt: float) -> None:
        """Apply authored pressure fields and queue emitter bursts through cooldowns."""
        if not self.custom_pressure_fields and not self.custom_pressure_networks:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        if self.custom_pressure_fields:
            apply_pressure_fields(self.custom_pressure_fields, self.puzzle.states, actors, dt)
        step = max(0.0, float(dt))
        for runtime in self.custom_pressure_networks:
>           runtime.cooldown = max(0.0, runtime.cooldown - step)
                                        ^^^^^^^^^^^^^^^^
E           AttributeError: 'tuple' object has no attribute 'cooldown'

orca_game\game.py:1134: AttributeError
```

### FAILED: tests.test_campaign_state_cycles :: test_custom_pressure_emitter_cancels_pending_burst_when_coil_closes

- Where: `tests.test_campaign_state_cycles`
- Message: AttributeError: 'tuple' object has no attribute 'cooldown'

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

self = <orca_game.game.Game object at 0x000001CCB9B07F10>, dt = 0.1

    def _apply_custom_pressure_fields(self, dt: float) -> None:
        """Apply authored pressure fields and queue emitter bursts through cooldowns."""
        if not self.custom_pressure_fields and not self.custom_pressure_networks:
            return
        actors = (self.player, self.partner) if self.partner is not None else (self.player,)
        if self.custom_pressure_fields:
            apply_pressure_fields(self.custom_pressure_fields, self.puzzle.states, actors, dt)
        step = max(0.0, float(dt))
        for runtime in self.custom_pressure_networks:
>           runtime.cooldown = max(0.0, runtime.cooldown - step)
                                        ^^^^^^^^^^^^^^^^
E           AttributeError: 'tuple' object has no attribute 'cooldown'

orca_game\game.py:1134: AttributeError
```

### FAILED: tests.test_controls :: test_custom_bindings_remap_actions_and_reject_duplicate_keys

- Where: `tests.test_controls`
- Message: ValueError: Bindings must define every supported action.

```
def test_custom_bindings_remap_actions_and_reject_duplicate_keys():
        controls = InputState()
>       controls.configure_bindings({
            "left": "j", "right": "l", "up": "i", "down": "k",
            "shoot": "u", "interact": "o", "sonar": "p",
            "call_whistle": "h", "call_pulse": "n", "call_contact": "m",
        })

tests\test_controls.py:37: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = InputState(held_keys=set(), bindings={'left': 'a', 'right': 'd', 'up': 'w', 'down': 's', 'shoot': 'x', 'interact': 'e', 'sonar': 'q', 'call_whistle': 'c', 'call_pulse': 'v', 'call_contact': 'b', 'shade_record': 'r', 'shade_play': 't'})
bindings = {'left': 'j', 'right': 'l', 'up': 'i', 'down': 'k', ...}

    def configure_bindings(self, bindings: dict[str, str]) -> None:
        if set(bindings) != set(DEFAULT_ACTION_BINDINGS):
>           raise ValueError("Bindings must define every supported action.")
E           ValueError: Bindings must define every supported action.

orca_game\controls.py:62: ValueError
```

### FAILED: tests.test_controls :: test_two_players_can_use_independent_bindings

- Where: `tests.test_controls`
- Message: ValueError: Bindings must define every supported action.

```
def test_two_players_can_use_independent_bindings():
        player_one = InputState()
        player_two = InputState()
>       player_one.configure_bindings({"left": "a", "right": "d", "up": "w", "down": "s", "shoot": "x", "interact": "e", "sonar": "q", "call_whistle": "c", "call_pulse": "v", "call_contact": "b"})

tests\test_controls.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = InputState(held_keys=set(), bindings={'left': 'a', 'right': 'd', 'up': 'w', 'down': 's', 'shoot': 'x', 'interact': 'e', 'sonar': 'q', 'call_whistle': 'c', 'call_pulse': 'v', 'call_contact': 'b', 'shade_record': 'r', 'shade_play': 't'})
bindings = {'left': 'a', 'right': 'd', 'up': 'w', 'down': 's', ...}

    def configure_bindings(self, bindings: dict[str, str]) -> None:
        if set(bindings) != set(DEFAULT_ACTION_BINDINGS):
>           raise ValueError("Bindings must define every supported action.")
E           ValueError: Bindings must define every supported action.

orca_game\controls.py:62: ValueError
```

### FAILED: tests.test_controls :: test_player_two_keypad_aliases_are_normalized_consistently

- Where: `tests.test_controls`
- Message: ValueError: Bindings must define every supported action.

```
def test_player_two_keypad_aliases_are_normalized_consistently():
        player_two = InputState()
>       player_two.configure_bindings({
            "left": "left", "right": "right", "up": "up", "down": "down",
            "shoot": "enter", "interact": "keypad 0", "sonar": "keypad decimal",
            "call_whistle": "keypad multiply", "call_pulse": "keypad add",
            "call_contact": "keypad subtract",
        })

tests\test_controls.py:111: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = InputState(held_keys=set(), bindings={'left': 'a', 'right': 'd', 'up': 'w', 'down': 's', 'shoot': 'x', 'interact': 'e', 'sonar': 'q', 'call_whistle': 'c', 'call_pulse': 'v', 'call_contact': 'b', 'shade_record': 'r', 'shade_play': 't'})
bindings = {'left': 'left', 'right': 'right', 'up': 'up', 'down': 'down', ...}

    def configure_bindings(self, bindings: dict[str, str]) -> None:
        if set(bindings) != set(DEFAULT_ACTION_BINDINGS):
>           raise ValueError("Bindings must define every supported action.")
E           ValueError: Bindings must define every supported action.

orca_game\controls.py:62: ValueError
```

### FAILED: tests.test_coop :: test_local_coop_is_opt_in_and_creates_second_diver

- Where: `tests.test_coop`
- Message: AssertionError: assert 'octopus' == 'raccoon'

```
def test_local_coop_is_opt_in_and_creates_second_diver():
        solo = Game(level_number=1)
        assert solo.partner is None
    
        coop = Game(level_number=1, coop=True)
        assert coop.coop_enabled
        assert coop.partner is not None
>       assert coop.partner.character_type == "raccoon"
E       AssertionError: assert 'octopus' == 'raccoon'
E         
E         #x1B[0m#x1B[91m- raccoon#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ octopus#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_coop.py:17: AssertionError
```

### FAILED: tests.test_coop :: test_second_diver_moves_and_can_fire_independently

- Where: `tests.test_coop`
- Message: NameError: name 'update_currents' is not defined

```
def test_second_diver_moves_and_can_fire_independently():
        game = Game(level_number=1, coop=True)
        partner = game.partner
        assert partner is not None
        start_x = partner.x
        game.partner_input.press_key("right")
>       game.update(1 / 30)

tests\test_coop.py:47: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1445: in update
    self._step(step)
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCB9B53350>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_coop :: test_contact_call_is_edge_triggered_and_partner_hears_response

- Where: `tests.test_coop`
- Message: KeyError: 'pitch'

```
def test_contact_call_is_edge_triggered_and_partner_hears_response():
        game = Game(level_number=2, coop=True)
        partner = game.partner
        assert partner is not None
    
        game.player.x, game.player.y = 500.0, 250.0
        partner.x, partner.y = 700.0, 250.0
        game.input.press_key("b")
        game._try_calls()
    
        assert game.puzzle.call_waves_seconds[0][2] == "contact"
        assert game.puzzle.call_waves_seconds[1][2] == "contact-response"
        assert game.puzzle.call_waves_seconds[0][-1] == pytest.approx(0.72)
        assert game.puzzle.call_waves_seconds[1][-1] == pytest.approx(0.62)
        call_events = [details for name, details in game.audio_events if name == "call"]
        assert call_events[0]["call"] == "contact"
        assert call_events[1]["call"] == "contact"
>       assert call_events[1]["pitch"] == pytest.approx(0.92)
               ^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'pitch'

tests\test_coop.py:374: KeyError
```

### FAILED: tests.test_custom_level :: test_authored_campaign_level_simple_fields_can_be_imported[6]

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
number = 6

    @pytest.mark.parametrize("number", range(1, 22))
    def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
>       authored = create_campaign_level(number)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:304: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
              
```

### FAILED: tests.test_custom_level :: test_authored_campaign_spawn_points_keep_implicit_enemy_type

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_authored_campaign_spawn_points_keep_implicit_enemy_type() -> None:
        for number in range(1, 22):
>           level = create_campaign_level(number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:699: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
     
```

### FAILED: tests.test_custom_level :: test_campaign_import_extracts_authored_puzzle_inventory[6]

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
number = 6

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_extracts_authored_puzzle_inventory(number: int) -> None:
>       authored = create_campaign_level(number)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:1649: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                
```

### FAILED: tests.test_custom_level :: test_level_six_ecosystem_fields_import_and_run_in_custom_runtime

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_level_six_ecosystem_fields_import_and_run_in_custom_runtime() -> None:
>       authored = create_campaign_level(6)
                   ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:1965: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
                    if (
                       
```

### FAILED: tests.test_custom_level :: test_ecosystem_field_validation_rejects_unknown_response_tags

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_ecosystem_field_validation_rejects_unknown_response_tags() -> None:
>       document = from_campaign_level(create_campaign_level(6))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:1991: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
          
```

### FAILED: tests.test_custom_level :: test_ecosystem_field_validation_rejects_missing_sources_and_unmatched_targets

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_ecosystem_field_validation_rejects_missing_sources_and_unmatched_targets() -> None:
>       document = from_campaign_level(create_campaign_level(6))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:1999: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in ha
```

### FAILED: tests.test_custom_level :: test_level_six_current_zones_are_extracted_and_state_gated

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_level_six_current_zones_are_extracted_and_state_gated() -> None:
>       authored = create_campaign_level(6)
                   ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:2008: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
                    if (
                        platf
```

### FAILED: tests.test_custom_level :: test_current_zone_validation_rejects_missing_valve_device

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_current_zone_validation_rejects_missing_valve_device() -> None:
>       document = from_campaign_level(create_campaign_level(6))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:2032: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
              
```

### FAILED: tests.test_custom_level :: test_current_zone_validation_rejects_non_device_state_types

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_current_zone_validation_rejects_non_device_state_types() -> None:
>       document = from_campaign_level(create_campaign_level(6))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:2102: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
            
```

### FAILED: tests.test_custom_level :: test_current_zone_validation_rejects_duplicate_requirements

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_current_zone_validation_rejects_duplicate_requirements() -> None:
>       document = from_campaign_level(create_campaign_level(6))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:2112: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
            
```

### FAILED: tests.test_custom_level :: test_ecosystem_field_validation_rejects_float_device_state_references

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_ecosystem_field_validation_rejects_float_device_state_references() -> None:
>       document = from_campaign_level(create_campaign_level(6))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:2123: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
  
```

### FAILED: tests.test_custom_level :: test_coop_game_loop_recovers_companion_beside_partner_owner

- Where: `tests.test_custom_level`
- Message: NameError: name 'update_currents' is not defined

```
def test_coop_game_loop_recovers_companion_beside_partner_owner() -> None:
        objective = {
            "type": "reach_exit",
            "companion": {
                "enabled": True,
                "start": {"x": 100, "y": 100},
                "bounds": [0, 4700, 0, 500],
                "command_radius": 118,
                "follow_distance": 98,
                "recover_distance": 200,
                "speed": 195,
            },
        }
        game = _custom_companion_game(objective, coop=True)
        assert game.partner is not None
        game.player.x = 700.0
        game.partner.x = 120.0
        game.partner.y = 100.0
    
        # The partner takes ownership through the same interaction path as play.
        game.partner_input.press_key("e")
        for _ in range(3):
            game._try_interact(game.partner, game.partner_input, was_held=False)
        assert game.puzzle.companion_owner is game.partner
        assert game.puzzle.companion_mode == "follow"
    
        # A long separation should recover the companion beside P2, not at the
        # authored start where it could remain stranded for the rest of the level.
        game.partner.x = 3000.0
>       game._step(1 / 60)

tests\test_custom_level.py:3419: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBC06C310>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom
```

### FAILED: tests.test_custom_level :: test_custom_coop_game_loop_updates_live_diver_occupancy_plates

- Where: `tests.test_custom_level`
- Message: NameError: name 'update_currents' is not defined

```
def test_custom_coop_game_loop_updates_live_diver_occupancy_plates() -> None:
        objective = {
            "type": "complete_devices",
            "required_states": [{"id": "companion-signal", "state": True}],
            "diver_plates": [{
                "device_id": "companion-signal", "x": 80, "y": 80, "w": 60, "h": 60,
            }],
        }
        game = _custom_companion_game(objective, coop=True)
        assert game.partner is not None
        game.player.x = 700.0
        game.partner.x = 100.0
        game.partner.y = 100.0
    
>       game._step(1 / 60)

tests\test_custom_level.py:3465: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCB9DD5390>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_custom_level :: test_campaign_current_zones_are_imported_and_validate[6-2]

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
number = 6, expected_count = 2

    @pytest.mark.parametrize(
        ("number", "expected_count"),
        [(1, 4), (2, 1), (3, 1), (5, 4), (6, 2), (8, 3), (10, 3),
         (11, 1), (12, 2), (14, 3), (19, 1), (20, 2), (21, 1)],
    )
    def test_campaign_current_zones_are_imported_and_validate(number: int, expected_count: int) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:4019: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum
```

### FAILED: tests.test_custom_level :: test_each_campaign_guardian_imports_and_matches_boss_station_vulnerability[6-ruin-colossus]

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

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
>       document = from_campaign_level(create_campaign_level(level_number))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:5862: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_in
```

### FAILED: tests.test_custom_level :: test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels[6]

- Where: `tests.test_custom_level`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
number = 6

    @pytest.mark.parametrize(
        "number",
        [1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21],
    )
    def test_campaign_current_zone_vectors_match_custom_runtime_across_imported_levels(
        number: int,
    ) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_custom_level.py:6090: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
        
```

### FAILED: tests.test_custom_level :: test_custom_pressure_emitters_sharing_device_keep_independent_activation_state

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {} == {'emitter-one...r-two': False}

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
>       assert game.custom_pressure_network_active == {
            "emitter-one": True,
            "emitter-two": False,
        }
E       AssertionError: assert {} == {'emitter-one...r-two': False}
E         
E         Right contains 2 more items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33memitter-one#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94mTrue#x1B[39;49;00m, #x1B[33m'#x1B[39;49;00m#x1B[33memitter-two#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94mFalse#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:8074: AssertionError
```

### FAILED: tests.test_custom_level :: test_custom_pressure_emitter_activation_waits_for_cooldown_then_fires

- Where: `tests.test_custom_level`
- Message: assert 0.95 == 1.0 ± 1.0e-06

```
def test_custom_pressure_emitter_activation_waits_for_cooldown_then_fires() -> None:
        from types import SimpleNamespace
        from orca_game.game import CustomPressureNetworkRuntime
    
        game = Game(custom_level=to_campaign_level(sample_level()))
        fired: list[str] = []
    
        class RecordingNetwork:
            def __init__(self) -> None:
                self.emitter = SimpleNamespace(id="queued-emitter", cooldown=1.0)
    
            def fire(self, actors) -> None:
                fired.append(self.emitter.id)
    
        runtime = CustomPressureNetworkRuntime(
            "pressure-switch", True, RecordingNetwork(), cooldown=0.5,
        )
        game.custom_pressure_networks = [runtime]
        game.puzzle.states["pressure-switch"] = True
    
        for _ in range(7):
            game._apply_custom_pressure_fields(0.05)
    
        assert fired == []
        assert runtime.pending_burst is True
        assert runtime.warning == pytest.approx(0.0)
    
        for _ in range(5):
            game._apply_custom_pressure_fields(0.05)
    
        assert fired == ["queued-emitter"]
        assert runtime.pending_burst is False
>       assert runtime.cooldown == pytest.approx(1.0)
E       assert 0.95 == 1.0 ± 1.0e-06
E         
E         comparison failed
E         Obtained: 0.95
E         Expected: 1.0 ± 1.0e-06

tests\test_custom_level.py:8114: AssertionError
```

### FAILED: tests.test_editor_acceptance :: test_campaign_import_round_trip_remains_valid_and_playable[6]

- Where: `tests.test_editor_acceptance`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
number = 6

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_import_round_trip_remains_valid_and_playable(number):
        """Guard the editor's campaign-import path through serialization and runtime startup."""
>       document = custom_level.from_campaign_level(create_campaign_level(number))
                                                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_editor_acceptance.py:55: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.appe
```

### FAILED: tests.test_editor_accessibility :: test_import_picker_lists_campaign_levels_and_uses_keyboard_selection

- Where: `tests.test_editor_accessibility`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
make_editor = <function make_editor.<locals>.factory at 0x000001CCBBF9C180>

    def test_import_picker_lists_campaign_levels_and_uses_keyboard_selection(make_editor) -> None:
        editor = make_editor()
        try:
            editor.dialog = "import"
            editor.import_index = 0
>           summaries = editor._campaign_import_summaries()
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_editor_accessibility.py:121: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\dialogs.py:14: in _campaign_import_summaries
    document = from_campaign_level(create_campaign_level(number))
                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
    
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
E            +      where _layer_items = <orca_game.editor.app.Editor object at 0x000001CCBBB10550>._layer_items

tests\test_editor_native_profile_authoring.py:880: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_inspector_drag_and_delete_paths

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert not [ValidationIssue(severity='error', message='prism-interactions must have 1 to 8 outputs', object_id='prism-interactions')]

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
            assert (prism["x"], prism["y"]) == (264.0, 192.0)
>           assert not [issue for issue in validate_level(editor.doc) if issue.severity == "error"]
E           AssertionError: assert not [ValidationIssue(severity='error', message='prism-interactions must have 1 to 8 outputs', object_id='prism-interactions')]

tests\test_editor_native_profile_authoring.py:1157: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_obstacles_are_native_canvas_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert 'light-obstacle-1' != 'light-obstacle-1'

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
            assert (obstacle["x"], obstacle["y"]) == (312.0, 228.0)
    
            editor.selected = target
            editor.selected_items = {target}
            editor.nudge_selection(16.0, 8.0)
            assert (obstacle["x"], obstacle["y"]) == (328.0, 236.0)
    
            bounds = editor.object_bounds(*target)
            handle_pos = (SIDEBAR + bounds.right, 42 + bounds.centery)
            assert editor.resize_handle_at(handle_pos) == "e"
            editor.resize_state = (target, "e", bounds.copy(), (bounds.right, bounds.centery))
            editor.resize_snapshotted = False
            editor._apply_resize((bounds.right + 20.0, bounds.centery))
            assert obstacle["w"] == 84.0
    
            editor.copy_selection()
            editor.paste_selection()
            assert len(obstacles) == 2
>           assert obstacles[1]
```

### FAILED: tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]

- Where: `tests.test_editor_smoke`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
make_editor = <function make_editor.<locals>.factory at 0x000001CCBBFC7D80>, source_kind = 'campaign'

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

tests\test_editor_smoke.py:30: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_editor_smoke.py:31: in <listcomp>
    from_campaign_level(create_campaign_level(number))
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
   
```

### FAILED: tests.test_editor_smoke :: test_background_flora_are_placeable_editable_and_visible_in_editor

- Where: `tests.test_editor_smoke`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
make_editor = <function make_editor.<locals>.factory at 0x000001CCBBFC5580>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-35/test_background_flora_are_plac0')

    def test_background_flora_are_placeable_editable_and_visible_in_editor(make_editor, tmp_path) -> None:
        """All 21 realm flora tools can be placed, adjusted, selected and saved."""
        from orca_game.editor.app import PALETTE, new_document
        from orca_game.custom_level import load_level
    
        expected = {
            "flora-fan-coral", "flora-sea-anemone", "flora-reef-sponge",
            "flora-temple-kelp", "flora-stone-anemone", "flora-ruin-sponge",
            "flora-abyss-vine", "flora-ghost-coral", "flora-void-sponge",
            "flora-giant-kelp", "flora-ribbon-grass", "flora-kelp-bloom",
            "flora-ice-algae", "flora-frost-kelp", "flora-snow-anemone",
            "flora-vent-tubeweed", "flora-sulfur-fan", "flora-thermal-moss",
            "flora-rune-kelp", "flora-aurora-reed", "flora-fjord-bloom",
            "flora-sea-fan", "flora-tube-sponge", "flora-pearl-anemone",
            "flora-urn-kelp", "flora-relic-fan", "flora-mosaic-coral",
            "flora-abyssal-ribbon", "flora-ghost-tube-coral", "flora-lantern-sponge",
            "flora-spiral-kelp", "flora-bladderwrack", "flora-seagrass-plume",
            "flora-brinicle-algae", "flora-glacier-ribbon", "flora-frost-star",
            "flora-vent-plume", "flora-sulfur-lace", "flora-glass-tubeweed",
            "flora-rune-fan", "flora-aurora-lily", "flora-fjord-sea-lace",
        }
        from orca_game.world import create_campaign_level
    
        for level_number in range(1, 22):
            level_flora = {
>               item.kind for item in create_campaign_level(level_number).decorations
                                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                if item.kind.startswith("flora-")
            }

tests\test_editor_smoke.py:140: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_l
```

### FAILED: tests.test_environment :: test_game_step_updates_coop_breath_state_for_each_diver_independently

- Where: `tests.test_environment`
- Message: NameError: name 'update_currents' is not defined

```
def test_game_step_updates_coop_breath_state_for_each_diver_independently():
        game = Game(level_number=13, coop=True)
        game.player.x, game.player.y = 80.0, 250.0
        game.partner.x, game.partner.y = 450.0, 80.0
        player_air = game.breath_system.state_for(0)
        partner_air = game.breath_system.state_for(1)
        player_air.air = 40.0
        partner_air.air = 65.0
    
>       game._step(0.05)

tests\test_environment.py:396: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBBAFED10>, dt = 0.05

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_environment :: test_game_step_updates_coop_pressure_exposure_independently

- Where: `tests.test_environment`
- Message: NameError: name 'update_currents' is not defined

```
def test_game_step_updates_coop_pressure_exposure_independently():
        game = Game(level_number=18, coop=True)
        assert game.pressure_depth is not None
        assert game.pressure_depth_partner is not None
        game.player.x, game.player.y = 1000.0, 120.0  # Outside every authored safe dome.
        game.partner.x, game.partner.y = 150.0, 260.0  # Inside the entry dome.
        game.pressure_depth.exposure = 50.0
        game.pressure_depth_partner.exposure = 50.0
    
>       game._step(0.05)

tests\test_environment.py:412: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBBF8E010>, dt = 0.05

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_environment :: test_game_passes_authored_trench_lights_from_campaign_level_data

- Where: `tests.test_environment`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_game_passes_authored_trench_lights_from_campaign_level_data():
        for level_number in (7, 8, 9):
            game = Game(level_number=level_number)
            assert game.trench_lighting.authored_sources == tuple(
                TrenchLightingSystem(game.world.trench_lights).authored_sources
            )
        for level_number in (6, 10, 13):
>           game = Game(level_number=level_number)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_environment.py:605: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform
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
E        +    where Player(x=520, y=350, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jump...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False) = <orca_game.game.Game object at 0x000001CCBBF65C10>.player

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

### FAILED: tests.test_gameplay :: test_every_campaign_level_uses_a_registered_puzzle_update_adapter[6]

- Where: `tests.test_gameplay`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
level_number = 6

    @pytest.mark.parametrize("level_number", range(1, 22))
    def test_every_campaign_level_uses_a_registered_puzzle_update_adapter(level_number):
>       game = Game(level_number=level_number)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_gameplay.py:235: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            pos
```

### FAILED: tests.test_hud :: test_air_hud_reads_breath_system_without_mutating_puzzle_attributes

- Where: `tests.test_hud`
- Message: AssertionError: assert not True

```
def test_air_hud_reads_breath_system_without_mutating_puzzle_attributes():
        game = Game(13, coop=True)
        assert game.partner is not None
        assert game.breath_system is not None
    
        chips = build_hud_chips(game)
    
        assert ("air", f"{round(game.breath_system.state_for(0).air)}%", "Air") in chips
        assert (
            "air",
            f"P2 {round(game.breath_system.state_for(1).air)}%",
            "Partner air",
        ) in chips
>       assert not hasattr(game.puzzle, "air")
E       AssertionError: assert not True
E        +  where True = hasattr(<orca_game.level_thirteen.LevelThirteenPuzzle object at 0x000001CCBBC01910>, 'air')
E        +    where <orca_game.level_thirteen.LevelThirteenPuzzle object at 0x000001CCBBC01910> = <orca_game.game.Game object at 0x000001CCBBC57510>.puzzle

tests\test_hud.py:174: AssertionError
```

### FAILED: tests.test_import_all_levels_playable :: test_campaign_level_imports_validates_and_runs_in_custom_runtime[6]

- Where: `tests.test_import_all_levels_playable`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
number = 6

    @pytest.mark.parametrize("number", range(1, 22))
    def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
>       document = from_campaign_level(create_campaign_level(number))
                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_import_all_levels_playable.py:13: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
```

### FAILED: tests.test_javascript_live_import :: test_javascript_live_import_recreates_and_aligns_unsaved_source_coop_partner

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert 'octopus' == 'raccoon'

```
def test_javascript_live_import_recreates_and_aligns_unsaved_source_coop_partner():
        source = javascript_live_save()
        source["gameplayState"]["playerCount"] = 2
    
        resume, note = convert_javascript_live_save(source, default_save())
    
        assert validate_resume(resume) == (True, "")
        assert resume["coop"] is True
>       assert resume["partner"]["character_type"] == "raccoon"
E       AssertionError: assert 'octopus' == 'raccoon'
E         
E         #x1B[0m#x1B[91m- raccoon#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ octopus#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_javascript_live_import.py:253: AssertionError
```

### FAILED: tests.test_javascript_live_import :: test_campaign_stage_identity_mapping[6]

- Where: `tests.test_javascript_live_import`
- Message: ValueError: Campaign level has no solid bottom-floor support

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
>       target_game = Game(level_number=level, difficulty="hard")
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_javascript_live_import.py:524: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x +
```

### FAILED: tests.test_journal :: test_friendly_ambient_creatures_have_stable_journal_entries_in_every_realm

- Where: `tests.test_journal`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_friendly_ambient_creatures_have_stable_journal_entries_in_every_realm():
        from orca_game.journal import SPECIES_BY_TYPE
        from orca_game.world import create_campaign_level
    
        expected = {
            "coral-coast": {"friendly-reef-seahorse", "friendly-bubble-ray"},
            "sunken-ruins": {"friendly-ruin-shrimp", "friendly-ruin-turtle"},
            "deep-sea-trench": {"friendly-abyss-jelly", "friendly-echo-squid"},
            "kelp-forest": {"friendly-kelp-seahorse", "friendly-leaf-ray"},
            "arctic-ice-shelf": {"friendly-ice-seal", "friendly-snow-jelly"},
            "hadal-depths": {"friendly-vent-crab", "friendly-glow-squid"},
            "nordic-realms": {"friendly-rune-fox", "friendly-aurora-ray"},
        }
        for level_number in range(2, 22):
>           level = create_campaign_level(level_number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_journal.py:122: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else P
```

### FAILED: tests.test_journal :: test_extra_friendly_creatures_are_spread_across_world_levels

- Where: `tests.test_journal`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_extra_friendly_creatures_are_spread_across_world_levels():
        from orca_game.journal import SPECIES_BY_TYPE
        from orca_game.world import create_campaign_level
    
        expected = {
            2: "friendly-reef-octopus",
            4: "friendly-ruin-seahorse",
            7: "friendly-glass-eel",
            10: "friendly-kelp-otter",
            13: "friendly-ice-penguin",
            16: "friendly-vent-shrimp",
            19: "friendly-fjord-whale",
        }
        for level_number, kind in expected.items():
            level = create_campaign_level(level_number)
            assert kind in {item.kind for item in level.decorations}
            entry = SPECIES_BY_TYPE[kind]
            assert entry[2] == level.world_name and entry[3] == "creature"
    
        for level_number in set(range(1, 22)) - set(expected):
>           level = create_campaign_level(level_number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_journal.py:165: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset =
```

### FAILED: tests.test_journal :: test_each_realm_has_six_background_flora_species_and_journal_entries

- Where: `tests.test_journal`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_each_realm_has_six_background_flora_species_and_journal_entries():
        from orca_game.journal import SPECIES_BY_TYPE
        from orca_game.world import create_campaign_level
    
        expected = {
            "coral-coast": (
                ("flora-fan-coral", "flora-sea-anemone", "flora-reef-sponge"),
                ("flora-sea-fan", "flora-tube-sponge", "flora-pearl-anemone"),
            ),
            "sunken-ruins": (
                ("flora-temple-kelp", "flora-stone-anemone", "flora-ruin-sponge"),
                ("flora-urn-kelp", "flora-relic-fan", "flora-mosaic-coral"),
            ),
            "deep-sea-trench": (
                ("flora-abyss-vine", "flora-ghost-coral", "flora-void-sponge"),
                ("flora-abyssal-ribbon", "flora-ghost-tube-coral", "flora-lantern-sponge"),
            ),
            "kelp-forest": (
                ("flora-giant-kelp", "flora-ribbon-grass", "flora-kelp-bloom"),
                ("flora-spiral-kelp", "flora-bladderwrack", "flora-seagrass-plume"),
            ),
            "arctic-ice-shelf": (
                ("flora-ice-algae", "flora-frost-kelp", "flora-snow-anemone"),
                ("flora-brinicle-algae", "flora-glacier-ribbon", "flora-frost-star"),
            ),
            "hadal-depths": (
                ("flora-vent-tubeweed", "flora-sulfur-fan", "flora-thermal-moss"),
                ("flora-vent-plume", "flora-sulfur-lace", "flora-glass-tubeweed"),
            ),
            "nordic-realms": (
                ("flora-rune-kelp", "flora-aurora-reed", "flora-fjord-bloom"),
                ("flora-rune-fan", "flora-aurora-lily", "flora-fjord-sea-lace"),
            ),
        }
        seen_by_world = {world_id: set() for world_id in expected}
        for level_number in range(1, 22):
>           level = create_campaign_level(level_number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_journal.py:207: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoi
```

### FAILED: tests.test_journal :: test_runtime_enemy_guardian_and_campaign_flora_types_have_journal_entries

- Where: `tests.test_journal`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_runtime_enemy_guardian_and_campaign_flora_types_have_journal_entries():
        from orca_game.bosses import BOSS_DEFINITIONS
        from orca_game.enemies import ENEMY_PALETTES
        from orca_game.journal import SPECIES_BY_GUARDIAN, SPECIES_BY_TYPE
        from orca_game.world import create_campaign_level
    
        enemy_types = set(ENEMY_PALETTES)
        missing_enemies = enemy_types - set(SPECIES_BY_TYPE)
        assert not missing_enemies, f"Enemy types missing Journal entries: {sorted(missing_enemies)}"
    
        guardian_ids = set(BOSS_DEFINITIONS)
        missing_guardians = guardian_ids - set(SPECIES_BY_GUARDIAN)
        assert not missing_guardians, f"Guardian IDs missing Journal entries: {sorted(missing_guardians)}"
    
>       campaign_flora = {
            decoration.kind
            for level_number in range(1, 22)
            for decoration in create_campaign_level(level_number).decorations
            if decoration.kind.startswith("flora-")
        }

tests\test_journal.py:288: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_journal.py:291: in <setcomp>
    for decoration in create_campaign_level(level_number).decorations
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) 
```

### FAILED: tests.test_level_eighteen :: test_game_step_advances_level_eighteen_water_surface_for_active_divers

- Where: `tests.test_level_eighteen`
- Message: NameError: name 'update_currents' is not defined

```
def test_game_step_advances_level_eighteen_water_surface_for_active_divers():
        game = Game(level_number=18, coop=True)
        game.player.x = 2300.0
        game.player.y = 400.0
        game.player.vy = -30.0
        game.partner.x = 2400.0
        game.partner.y = 400.0
        game.partner.vy = -30.0
        game.puzzle.states["pressure-coil"] = True
    
>       game.update(1 / 60)

tests\test_level_eighteen.py:200: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1445: in update
    self._step(step)
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBBCCEF50>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_level_four :: test_game_applies_damage_when_player_crosses_the_authored_harmful_beam

- Where: `tests.test_level_four`
- Message: assert 3 == 2

```
def test_game_applies_damage_when_player_crosses_the_authored_harmful_beam():
        game = Game(level_number=4)
        game.player.x = 2990
        game.player.y = 250
        game.player.invulnerability_seconds = 0.0
    
        game._apply_light_hazards()
    
>       assert game.lives == 2
E       assert 3 == 2
E        +  where 3 = <orca_game.game.Game object at 0x000001CCBBAD3A10>.lives

tests\test_level_four.py:158: AssertionError
```

### FAILED: tests.test_level_nineteen :: test_norns_shade_traces_round_trip_and_resume_as_independent_playbacks

- Where: `tests.test_level_nineteen`
- Message: NameError: name 'update_currents' is not defined

```
def test_norns_shade_traces_round_trip_and_resume_as_independent_playbacks():
        source = Game(level_number=19, coop=True)
        try:
            assert source.partner is not None
            assert source.shades[0].start_recording(source.player)
            assert source.shades[1].start_recording(source.partner)
            for _ in range(4):
                source.shades[0].record(0.05, source.player)
                source.shades[1].record(0.05, source.partner)
            source.shades[0].record_interaction("shade-memory-sigil")
            source.shades[0].record(0.05, source.player)
            source.shades[1].record(0.05, source.partner)
            assert source.shades[0].stop_recording()
            assert source.shades[1].stop_recording()
    
            source.puzzle.states.update({
                "shore-rune": True,
                "tide-rune": True,
                "sky-rune": True,
                "fjord-gate": 1,
            })
            source.puzzle.update(0.0)
            assert source.puzzle.states["fjord-prism"] is True
    
            snapshot = snapshot_game(source)
            assert "beam_segments" not in snapshot["puzzle_state"]
            assert "light_obstacles" not in snapshot["puzzle_state"]
            valid, reason = validate_resume(snapshot)
            assert valid, reason
            assert len(snapshot["shade_traces"]) == 2
            assert snapshot["shade_traces"][0] is not None
            assert snapshot["shade_traces"][1] is not None
    
            target = Game(level_number=19, coop=True)
            try:
                restore_game(target, snapshot)
                assert target.shades[0].is_playing
                assert target.shades[1].is_playing
                assert target.shades[0].frames == source.shades[0].frames
                assert target.shades[1].frames == source.shades[1].frames
                assert target.puzzle.states["fjord-prism"] is True
                assert target.puzzle.beam_segments[-1]["hit_type"] == "receiver"
>               target.update(0.05)

tests\test_level_nineteen.py:351: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1445: in update
    self._step(step)
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

### FAILED: tests.test_level_seven :: test_partner_sonar_is_attributed_as_player_two_in_game_runtime

- Where: `tests.test_level_seven`
- Message: NameError: name 'update_currents' is not defined

```
def test_partner_sonar_is_attributed_as_player_two_in_game_runtime():
        from orca_game.game import Game
    
        game = Game(level_number=7, coop=True)
        game.player.x, game.player.y = 2150 - 33, 315 - 21.5
        game.partner.x, game.partner.y = 2580 - 33, 315 - 21.5
        game.input.press_key("q")
        game.partner_input.press_key("right alt")
>       game.update(1 / 60)

tests\test_level_seven.py:181: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1445: in update
    self._step(step)
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBC176B90>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_level_six :: test_sunken_ruins_level_six_has_authored_colossus_arena

- Where: `tests.test_level_six`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_sunken_ruins_level_six_has_authored_colossus_arena():
>       level = create_campaign_level(6)
                ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_level_six.py:40: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
                    if (
                        platform.y - pickup_vertica
```

### FAILED: tests.test_level_six :: test_level_six_checkpoint_and_campaign_badge_are_on_the_floor

- Where: `tests.test_level_six`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_level_six_checkpoint_and_campaign_badge_are_on_the_floor():
>       level = create_campaign_level(6)
                ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_level_six.py:54: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
                    if (
                        platform.y - pickup_v
```

### FAILED: tests.test_level_six :: test_game_connects_the_ruin_colossus_boss_to_level_six

- Where: `tests.test_level_six`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_game_connects_the_ruin_colossus_boss_to_level_six():
>       game = Game(level_number=6)
               ^^^^^^^^^^^^^^^^^^^^

tests\test_level_six.py:64: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position
```

### FAILED: tests.test_level_six :: test_completing_level_six_and_entering_arena_spawns_ruin_colossus

- Where: `tests.test_level_six`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_completing_level_six_and_entering_arena_spawns_ruin_colossus():
>       game = Game(level_number=6)
               ^^^^^^^^^^^^^^^^^^^^

tests\test_level_six.py:172: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
            
```

### FAILED: tests.test_level_six :: test_game_sonar_opens_ruin_colossus_weak_point_window

- Where: `tests.test_level_six`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_game_sonar_opens_ruin_colossus_weak_point_window():
>       game = Game(level_number=6)
               ^^^^^^^^^^^^^^^^^^^^

tests\test_level_six.py:185: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position
```

### FAILED: tests.test_level_six :: test_level_six_expanded_floor_sections_cover_the_longer_route

- Where: `tests.test_level_six`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_level_six_expanded_floor_sections_cover_the_longer_route():
>       level = create_campaign_level(6)
                ^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_level_six.py:229: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                position += FLOOR_SEARCH_STEP
    
            for x in positions:
                overlapping_hazards = tuple(
                    hazard for hazard in hazards
                    if (
                        platform.y - pickup_
```

### FAILED: tests.test_level_sixteen :: test_game_routes_level_sixteen_physics_to_both_coop_divers

- Where: `tests.test_level_sixteen`
- Message: NameError: name 'update_currents' is not defined

```
def test_game_routes_level_sixteen_physics_to_both_coop_divers():
        game = Game(level_number=16, coop=True)
        assert game.partner is not None
        called: dict[str, Player | None] = {}
        original_update = game.puzzle.update
    
        def track_update(
            delta_time: float,
            player: Player | None = None,
            partner: Player | None = None,
        ) -> None:
            called["player"] = player
            called["partner"] = partner
            original_update(delta_time, player, partner)
    
        game.puzzle.update = track_update
>       game.update(1.0 / 60.0)

tests\test_level_sixteen.py:369: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1445: in update
    self._step(step)
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBCA2DB90>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
```

### FAILED: tests.test_level_twelve :: test_level_twelve_layout_runtime_boss_and_f12_selection

- Where: `tests.test_level_twelve`
- Message: assert (2062, 442) == (2042, 442)

```
def test_level_twelve_layout_runtime_boss_and_f12_selection():
        import pygame
    
        from orca_game.app import LEVEL_KEYS
        from orca_game.game import Game
        from orca_game.world import create_campaign_level
    
        level = create_campaign_level(12)
        assert level.id == "level-12"
        assert level.name == "Kelp Forest — Dive 3"
        assert level.world_id == "kelp-forest"
        assert [platform.id for platform in level.platforms] == [
            "grove-entry", "living-bridge", "heart-clearing", "boss-grove"
        ]
        assert [hazard.id for hazard in level.hazards] == ["thorn-a", "spore-a", "thorn-b"]
        assert [(point.x, point.platform_index) for point in level.enemy_spawn_points] == [
            (730, 0), (1300, 1), (2860, 2), (4260, 3)
        ]
        items = {item.id: item for item in level.collectibles}
        assert set(items) == {
            "sea-berry-12-1", "golden-krill-12-2", "bubble-shell-12-3",
            "life-12-4", "checkpoint-12-5", "badge-12"
        }
        assert (items["sea-berry-12-1"].x, items["sea-berry-12-1"].y) == (652, 442)
>       assert (items["golden-krill-12-2"].x, items["golden-krill-12-2"].y) == (2042, 442)
E       assert (2062, 442) == (2042, 442)
E         
E         At index 0 diff: #x1B[0m#x1B[94m2062#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m2042#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_level_twelve.py:148: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_level_twenty_one_runtime_updates_duet_with_both_players

- Where: `tests.test_level_twenty_one`
- Message: NameError: name 'update_currents' is not defined

```
def test_level_twenty_one_runtime_updates_duet_with_both_players():
        game = Game(level_number=21, coop=True)
        game.player.x, game.player.y = 3750 - 33, 330 - 21.5
        game.partner.x, game.partner.y = 4000 - 33, 330 - 21.5
>       game.update(1 / 60)

tests\test_level_twenty_one.py:249: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:1445: in update
    self._step(step)
orca_game\game.py:1602: in _step
    self._step_player_movement(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001CCBCA26B90>, dt = 0.016666666666666666

    def _step_player_movement(self, dt: float) -> None:
        if self.freeze_seconds <= 0:
            was_surfing = self.player.is_surfing_current
            player_airborne = bool(self.surface_system and self.surface_system.state_for(0).airborne)
            if player_airborne:
                self.surface_system.update_airborne(self.player, dt, 0)
            else:
                previous_top = self.player.y
                previous_bottom = self.player.y + self.player.height
                self.physics.update(self.player, dt, self.input, self.active_platforms)
                if self.surface_system:
                    self.surface_system.update_after_swim(
                        self.player, self.input, dt, 0, previous_bottom, previous_top=previous_top
                    )
            if not was_surfing and self.player.is_surfing_current:
                self._emit_audio_event("currentSurf")
            if self.partner is not None:
                partner_was_surfing = self.partner.is_surfing_current
>               if callable(update_currents):
                            ^^^^^^^^^^^^^^^
E               NameError: name 'update_currents' is not defined

orca_game\game.py:1674: NameError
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
E        +  where 606.2805125421798 = <orca_game.puzzle.LevelTwoPuzzle object at 0x000001CCBCADE150>.school_x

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
E        +    where narration_text = <orca_game.presentation.Presentation object at 0x000001CCBCA9DFD0>.narration_text

tests\test_presentation.py:29: AssertionError
```

### FAILED: tests.test_presentation :: test_title_menu_buttons_are_evenly_spaced_and_fit_the_canvas

- Where: `tests.test_presentation`
- Message: assert 8 == 7

```
def test_title_menu_buttons_are_evenly_spaced_and_fit_the_canvas():
        for large_text in (False, True):
            for resume in (False, True):
                ui = Presentation()
                ui.options["large_text"] = large_text
                ui.resume_available = resume
                rects = [rect for _action, rect in ui.title_button_rects()]
>               assert len(rects) == (8 if resume else 7)
E               assert 8 == 7
E                +  where 8 = len([Rect(250, 160, 460, 34), Rect(250, 197, 460, 34), Rect(250, 234, 460, 34), Rect(250, 271, 460, 34), Rect(250, 308, 460, 34), Rect(250, 345, 460, 34), ...])

tests\test_presentation.py:455: AssertionError
```

### FAILED: tests.test_presentation :: test_title_menu_buttons_respond_to_clicks_arrows_and_hotkeys

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'custom_levels' == 'journal'

```
def test_title_menu_buttons_respond_to_clicks_arrows_and_hotkeys():
        ui = Presentation()
        actions = dict(ui.title_button_rects())
        ui.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=actions["options"].center))
        assert ui.mode == "options"
        ui.mode = "title"
        ui.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=actions["tides"].center))
        assert ui.mode == "tides"
        ui.mode = "title"
        ui.handle_event(key(pygame.K_DOWN))
        ui.handle_event(key(pygame.K_DOWN))
        ui.handle_event(key(pygame.K_RETURN))
>       assert ui.mode == "journal"
E       AssertionError: assert 'custom_levels' == 'journal'
E         
E         #x1B[0m#x1B[91m- journal#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ custom_levels#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_presentation.py:472: AssertionError
```

### FAILED: tests.test_rendering_parity :: test_sunken_ruins_levels_include_three_distinct_friendly_fish_species

- Where: `tests.test_rendering_parity`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_sunken_ruins_levels_include_three_distinct_friendly_fish_species():
        from orca_game.world import create_campaign_level
    
        expected = {"ruin-fish-gold", "ruin-fish-glass", "ruin-fish-lantern"}
        for level_number in (4, 5, 6):
>           level = create_campaign_level(level_number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_rendering_parity.py:116: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
            preferred_x = max(minimum_x, min(maximum_x, authored_x))
            positions = [preferred_x]
            position = minimum_x
            while position <= maximum_x:
                positions.append(position)
                posit
```

### FAILED: tests.test_rendering_parity :: test_sunken_ruins_friendly_fish_render_without_becoming_enemy_spawns

- Where: `tests.test_rendering_parity`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_sunken_ruins_friendly_fish_render_without_becoming_enemy_spawns():
        from orca_game.game import Game
        from orca_game.renderer import Renderer
        import pygame
    
        pygame.init()
        screen = pygame.Surface((960, 540))
        for level_number in (4, 5, 6):
>           game = Game(level_number)
                   ^^^^^^^^^^^^^^^^^^

tests\test_rendering_parity.py:131: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
  
```

### FAILED: tests.test_rendering_parity :: test_every_campaign_world_has_two_additional_friendly_ambient_encounters

- Where: `tests.test_rendering_parity`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_every_campaign_world_has_two_additional_friendly_ambient_encounters():
        from orca_game.world import create_campaign_level
    
        expected = {
            "coral-coast": {"friendly-reef-seahorse", "friendly-bubble-ray"},
            "sunken-ruins": {"friendly-ruin-shrimp", "friendly-ruin-turtle"},
            "deep-sea-trench": {"friendly-abyss-jelly", "friendly-echo-squid"},
            "kelp-forest": {"friendly-kelp-seahorse", "friendly-leaf-ray"},
            "arctic-ice-shelf": {"friendly-ice-seal", "friendly-snow-jelly"},
            "hadal-depths": {"friendly-vent-crab", "friendly-glow-squid"},
            "nordic-realms": {"friendly-rune-fox", "friendly-aurora-ray"},
        }
        for level_number in range(2, 22):
>           level = create_campaign_level(level_number)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_rendering_parity.py:152: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[t
```

### FAILED: tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds

- Where: `tests.test_rendering_parity`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_friendly_ambient_creatures_render_in_all_seven_worlds():
        import pygame
        from orca_game.game import Game
        from orca_game.renderer import Renderer
    
        pygame.init()
        screen = pygame.Surface((960, 540))
        for level_number in range(2, 22):
>           game = Game(level_number)
                   ^^^^^^^^^^^^^^^^^^

tests\test_rendering_parity.py:169: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:336: in __init__
    self._initialize_world(level_number, custom_level)
orca_game\game.py:449: in _initialize_world
    self.world = create_campaign_level(level_number)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: in create_campaign_level
    _create_campaign_level_without_flora(number)
orca_game\world.py:1736: in _create_campaign_level_without_flora
    return _LEVEL_BUILDERS[number]();
           ^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:754: in _create_sunken_ruins_level_six
    checkpoint_x, checkpoint_y = _checkpoint_position(3_000, 420, platforms)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:372: in _checkpoint_position
    support, supported_x = _nearest_floor_support(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

authored_x = 3000, floors = (), hazards = (), enemy_spawn = False, avoid_hazards = False, pickup_vertical_offset = 38

    def _nearest_floor_support(
        authored_x: float,
        floors: tuple[Platform, ...],
        hazards: tuple[Hazard, ...] = (),
        *,
        enemy_spawn: bool = False,
        avoid_hazards: bool = False,
        pickup_vertical_offset: float = PICKUP_VERTICAL_OFFSET,
    ) -> tuple[Platform, float]:
        """Choose the closest supported point using the source campaign floor margins."""
        inset = SPAWN_INSET if enemy_spawn else PICKUP_INSET
        trailing_inset = SPAWN_TRAILING_INSET if enemy_spawn else PICKUP_TRAILING_INSET
        candidates: list[tuple[Platform, float, float, float]] = []
    
        for platform in floors:
            minimum_x = platform.x + inset
            maximum_x = platform.x + platform.width - trailing_inset
            if maximum_x < minimum_x:
                continue
         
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
- Message: assert 15 == 13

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
E       assert 15 == 13

tests\test_save_data.py:511: AssertionError
```

### FAILED: tests.test_save_data :: test_browser_v11_default_coop_controls_migrate_to_v13_key

- Where: `tests.test_save_data`
- Message: assert 15 == 13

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
E       assert 15 == 13

tests\test_save_data.py:540: AssertionError
```

### FAILED: tests.test_save_transfer :: test_desktop_export_replaces_file_with_complete_text

- Where: `tests.test_save_transfer`
- Message: ValueError: illegal newline value: \n

```
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-35/test_desktop_export_replaces_f0')

    def test_desktop_export_replaces_file_with_complete_text(tmp_path: Path) -> None:
        destination = tmp_path / "save.json"
        destination.write_text("old save", encoding="utf-8")
    
>       save_transfer.write_desktop_export(destination, '{"score": 42}\\n')

tests\test_save_transfer.py:12: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\save_transfer.py:44: in write_desktop_export
    with tempfile.NamedTemporaryFile(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

mode = 'w', buffering = -1, encoding = 'utf-8', newline = '\\n', suffix = '.tmp', prefix = '.save.json.'
dir = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-35/test_desktop_export_replaces_f0')
delete = False, errors = None

    def NamedTemporaryFile(mode='w+b', buffering=-1, encoding=None,
                           newline=None, suffix=None, prefix=None,
                           dir=None, delete=True, *, errors=None):
        """Create and return a temporary file.
        Arguments:
        'prefix', 'suffix', 'dir' -- as for mkstemp.
        'mode' -- the mode argument to io.open (default "w+b").
        'buffering' -- the buffer size argument to io.open (default -1).
        'encoding' -- the encoding argument to io.open (default None)
        'newline' -- the newline argument to io.open (default None)
        'delete' -- whether the file is deleted on close (default True).
        'errors' -- the errors argument to io.open (default None)
        The file is created as mkstemp() would do it.
    
        Returns an object with a file-like interface; the name of the file
        is accessible as its 'name' attribute.  The file will be automatically
        deleted when it is closed unless the 'delete' argument is set to False.
    
        On POSIX, NamedTemporaryFiles cannot be automatically deleted if
        the creating process is terminated abruptly with a SIGKILL signal.
        Windows can delete the file even in this case.
        """
    
        prefix, suffix, dir, output_type = _sanitize_params(prefix, suffix, dir)
    
        flags = _bin_openflags
    
        # Settin
```

### FAILED: tests.test_save_transfer :: test_desktop_export_preserves_original_when_replace_fails

- Where: `tests.test_save_transfer`
- Message: ValueError: illegal newline value: \n

```
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-35/test_desktop_export_preserves_0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x000001CCBCA02850>

    def test_desktop_export_preserves_original_when_replace_fails(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        destination = tmp_path / "save.json"
        destination.write_text("previous valid save", encoding="utf-8")
    
        def fail_replace(source, target):
            raise OSError("injected replace failure")
    
        monkeypatch.setattr(save_transfer.os, "replace", fail_replace)
    
        with pytest.raises(OSError, match="injected replace failure"):
>           save_transfer.write_desktop_export(destination, "new save")

tests\test_save_transfer.py:30: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\save_transfer.py:44: in write_desktop_export
    with tempfile.NamedTemporaryFile(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

mode = 'w', buffering = -1, encoding = 'utf-8', newline = '\\n', suffix = '.tmp', prefix = '.save.json.'
dir = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-35/test_desktop_export_preserves_0')
delete = False, errors = None

    def NamedTemporaryFile(mode='w+b', buffering=-1, encoding=None,
                           newline=None, suffix=None, prefix=None,
                           dir=None, delete=True, *, errors=None):
        """Create and return a temporary file.
        Arguments:
        'prefix', 'suffix', 'dir' -- as for mkstemp.
        'mode' -- the mode argument to io.open (default "w+b").
        'buffering' -- the buffer size argument to io.open (default -1).
        'encoding' -- the encoding argument to io.open (default None)
        'newline' -- the newline argument to io.open (default None)
        'delete' -- whether the file is deleted on close (default True).
        'errors' -- the errors argument to io.open (default None)
        The file is created as mkstemp() would do it.
    
        Returns an object with a file-like interface; the name of the file
        is accessible as its 'name' attribute.  The file will be automatically
        deleted when it is closed unless the 'delete' argu
```

### FAILED: tests.test_tide_trials :: test_tide_trial_realm_eighteen_does_not_create_campaign_pressure_depth

- Where: `tests.test_tide_trials`
- Message: ImportError: cannot import name 'TIDE_TRIALS' from 'orca_game.tide_trials' (C:\Users\Armin\Downloads\orcagame\orca_game\tide_trials.py)

```
def test_tide_trial_realm_eighteen_does_not_create_campaign_pressure_depth():
        from orca_game.game import Game
>       from orca_game.tide_trials import TIDE_TRIALS
E       ImportError: cannot import name 'TIDE_TRIALS' from 'orca_game.tide_trials' (C:\Users\Armin\Downloads\orcagame\orca_game\tide_trials.py)

tests\test_tide_trials.py:255: ImportError
```

### FAILED: tests.test_tide_trials :: test_tide_trial_does_not_dispatch_campaign_calls_when_world_number_is_two

- Where: `tests.test_tide_trials`
- Message: AssertionError: assert [((Player(x=1...act', 0), {})] == []

```
def test_tide_trial_does_not_dispatch_campaign_calls_when_world_number_is_two():
        from dataclasses import replace
    
        trial = generate_tide_trial("easy", trial_date="2026-12-09")
        game = Game(tide_trial=trial)
        game.world = replace(game.world, number=2)
        dispatched = []
        game.puzzle.emit_call = lambda *args, **kwargs: dispatched.append((args, kwargs))
    
        game.input.press_key("b")
        game._try_calls()
    
>       assert dispatched == []
E       AssertionError: assert [((Player(x=1...act', 0), {})] == []
E         
E         Left contains one more item: #x1B[0m((Player(x=#x1B[94m135.0#x1B[39;49;00m, y=#x1B[94m420.0#x1B[39;49;00m, base_width=#x1B[94m66.0#x1B[39;49;00m, base_height=#x1B[94m43.0#x1B[39;49;00m, vx=#x1B[94m0.0#x1B[39;49;00m, vy=#x1B[94m0.0#x1B[39;49;00m, facing=#x1B[94m1#x1B[39;49;00m, grounded=#x1B[94mFalse#x1B[39;49;00m, size_scale=#x1B[94m1.0#x1B[39;49;00m...=#x1B[94m0#x1B[39;49;00m, active_power_up=#x1B[94mNone#x1B[39;49;00m, double_shot=#x1B[94mFalse#x1B[39;49;00m, kelp_anchor_id=#x1B[94mNone#x1B[39;49;00m, kelp_anchor_launch_impulse=#x1B[94mFalse#x1B[39;49;00m), #x1B[33m'#x1B[39;49;00m#x1B[33mcontact#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m, #x1B[94m0#x1B[39;49;00m), {})#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_tide_trials.py:276: AssertionError
```

### FAILED: tests.test_tide_trials :: test_game_tide_trial_isolated_from_campaign_level_runtime[arctic-ice-shelf]

- Where: `tests.test_tide_trials`
- Message: ValueError: Invalid breathing-pocket definition

```
realm = {'id': 'arctic-ice-shelf', 'name': 'Arctic Ice Shelf', 'level': 13, 'accent': '#a8e8f4'}

    @pytest.mark.parametrize("realm", REALMS, ids=lambda realm: realm["id"])
    def test_game_tide_trial_isolated_from_campaign_level_runtime(realm):
        seed = next(
            candidate for candidate in range(10_000)
            if generate_tide_trial("easy", seed=candidate)["realm"]["id"] == realm["id"]
        )
        trial = generate_tide_trial("easy", seed=seed)
>       game = Game(tide_trial=trial)
               ^^^^^^^^^^^^^^^^^^^^^^

tests\test_tide_trials.py:288: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:349: in __init__
    self._initialize_breath_system()
orca_game\game.py:752: in _initialize_breath_system
    self.breath_system = BreathSystem(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.environment.BreathSystem object at 0x000001CCBE57BD10>, zone = (0.0, 70.0, 1800.0, 770.0)
pockets = (BreathPocket(id='arctic-surface-hole-1', x=385.0, y=70.0, width=190.0, height=180.0), BreathPocket(id='arctic-surface...0.0, width=190.0, height=180.0), BreathPocket(id='arctic-surface-hole-5', x=4375.0, y=70.0, width=190.0, height=180.0))
max_air = 100.0, drain_per_second = 4.0, refill_per_second = 40.0, warning_at = 30.0, grace_seconds = 5.0
damage_interval_seconds = 2.5

    def __init__(
        self,
        *,
        zone: tuple[float, float, float, float],
        pockets: Sequence[BreathPocket],
        max_air: float = 100.0,
        drain_per_second: float = 4.0,
        refill_per_second: float = 40.0,
        warning_at: float = 30.0,
        grace_seconds: float = 5.0,
        damage_interval_seconds: float = 2.5,
    ) -> None:
        _validate_finite_survival_values(
            zone, max_air, drain_per_second, refill_per_second, warning_at,
            grace_seconds, damage_interval_seconds, label="Breath",
        )
        zx, zy, zw, zh = zone
        if zw <= 0 or zh <= 0 or max_air <= 0 or drain_per_second < 0:
            raise ValueError("Breath zone and air capacity must be positive")
        if refill_per_second <= 0:
            raise ValueError("Invalid breath survival settings")
        _validate_survival_thresholds(
            max_air, war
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

### FAILED: tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit

- Where: `tests.test_wp7_engine_hardening`
- Message: ValueError: Campaign level has no solid bottom-floor support

```
def test_campaign_spawn_snapshot_matches_pre_editor_commit() -> None:
        """Compare every campaign spawn against the reviewed authored-campaign baseline."""
        root = Path(__file__).resolve().parents[1]
        env = os.environ.copy()
        env.setdefault("SDL_VIDEODRIVER", "dummy")
        env.setdefault("SDL_AUDIODRIVER", "dummy")
        script = r"""
    import json
    from orca_game.enemies import WalkerSystem
    from orca_game.world import create_campaign_level
    result = {}
    for difficulty in ("easy", "hard"):
        for number in range(1, 22):
            system = WalkerSystem(create_campaign_level(number), difficulty=difficulty)
            result[f"{number}:{difficulty}"] = [
                {
                    "type": enemy.type,
                    "x": round(enemy.x, 6),
                    "y": round(enemy.y, 6),
                    "patrol_min": round(enemy.patrol_min, 6),
                    "patrol_max": round(enemy.patrol_max, 6),
                }
                for enemy in system.enemies
            ]
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    """
        with tempfile.TemporaryDirectory(prefix="orca-pre-editor-") as directory:
            baseline = Path(directory) / "baseline"
            subprocess.run(
                ["git", "worktree", "add", "--detach", str(baseline), PRE_EDITOR_COMMIT],
                cwd=root, check=True, capture_output=True, text=True,
            )
            try:
                completed = subprocess.run(
                    [sys.executable, "-c", script],
                    cwd=baseline,
                    env=env, check=True, capture_output=True, text=True,
                )
            finally:
                subprocess.run(
                    ["git", "worktree", "remove", "--force", str(baseline)],
                    cwd=root, check=False, capture_output=True, text=True,
                )
>       assert json.loads(completed.stdout) == _spawn_snapshot()
                                               ^^^^^^^^^^^^^^^^^

tests\test_wp7_engine_hardening.py:86: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_wp7_engine_hardening.py:28: in _spawn_snapshot
    create_campaign_level(number), difficulty=difficulty
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\world.py:1798: 
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {} == {'level_numbe...r==4': 2, ...}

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
E       AssertionError: assert {} == {'level_numbe...r==4': 2, ...}
E         
E         Right contains 41 more items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==1#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==10#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==11#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         #x1B[0m{#x1B[33m'#x1B[39
```

## Slowest tests

- 1.91s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.52s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.08s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 0.89s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 0.80s  tests.test_boss_sprites :: test_uploaded_png_atlases_are_used_for_all_available_campaign_bosses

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

