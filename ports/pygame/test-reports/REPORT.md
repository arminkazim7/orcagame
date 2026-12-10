# Orca Adventure Pygame port test report

- Generated: 2026-12-10T13:43:09+00:00
- Commit: `c91b319f9a940fda94459d83020867f15f074104` (`main`)
- Commit subject: Merge pull request #121 from testuserforme123777-byte/fix/pygame-persistent-campaign-badges
- Total: 634  ·  passed 615  ·  failed 19  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (19)

### FAILED: tests.test_bonus_runtime :: test_presentation_locks_convergence_until_all_echoes_are_cleared

- Where: `tests.test_bonus_runtime`
- Message: assert None is not None

```
def test_presentation_locks_convergence_until_all_echoes_are_cleared():
        from orca_game.presentation import Presentation
    
        presentation = Presentation()
        presentation.completed_levels = set(range(1, 22))
        presentation.echo_mode = True
        presentation.stage_index = 7
        assert presentation._start_selected_stage() is None
        for stage in range(1, 8):
            game = Game(bonus_stage=stage)
            game.level_complete = True
            presentation.mode = "playing"
            presentation.observe(game)
        assert presentation.echo_cleared == set(range(1, 8))
        game = presentation._start_selected_stage()
>       assert game is not None
E       assert None is not None

tests/test_bonus_runtime.py:304: AssertionError
```

### FAILED: tests.test_level_eleven :: test_level_eleven_runtime_and_f11_selection_are_connected

- Where: `tests.test_level_eleven`
- Message: AssertionError: assert 'Ring the amber, teal and violet spore bells in order, align the crosswind fan, fold the mooncap frond, then command t...e to wake the central bloom. Activate the garden lure to attract the glowfish; hold and release E at the spore anchor.' in ('The glowfish are too far away t

```
def test_level_eleven_runtime_and_f11_selection_are_connected():
        from orca_game.app import LEVEL_KEYS
        from orca_game.game import Game
        import pygame
    
        game = Game(level_number=11)
        assert game.world.number == 11
        assert game.world.world_id == "kelp-forest"
        assert isinstance(game.puzzle, LevelElevenPuzzle)
        assert LEVEL_KEYS[pygame.K_F11] == 11
        assert game.puzzle.progress == (0, 6)
    
        game.input.press_key("c")
        game.update(1 / 60)
>       assert game.status_message in (
            "The glowfish are too far away to hear your whistle.",
            "The glowfish answer your whistle and follow you.",
        )
E       AssertionError: assert 'Ring the amber, teal and violet spore bells in order, align the crosswind fan, fold the mooncap frond, then command t...e to wake the central bloom. Activate the garden lure to attract the glowfish; hold and release E at the spore anchor.' in ('The glowfish are too far away to hear your whistle.', 'The glowfish answer your whistle and follow you.')
E        +  where 'Ring the amber, teal and violet spore bells in order, align the crosswind fan, fold the mooncap frond, then command t...e to wake the central bloom. Activate the garden lure to attract the glowfish; hold and release E at the spore anchor.' = <orca_game.game.Game object at 0x768d5be24740>.status_message

tests/test_level_eleven.py:136: AssertionError
```

### FAILED: tests.test_level_fifteen :: test_completed_vault_sonar_opens_ice_leviathan_weakness_window

- Where: `tests.test_level_fifteen`
- Message: assert False

```
def test_completed_vault_sonar_opens_ice_leviathan_weakness_window():
        puzzle = LevelFifteenPuzzle()
        solve_beacons_and_wheel(puzzle)
        puzzle.sonar(at(4250, 330))
        puzzle.interact(at(4250, 330))
        assert puzzle.completed
    
        puzzle.sonar(at(4480, 330))
>       assert puzzle.is_boss_vulnerable()
E       assert False
E        +  where False = <bound method LevelFifteenPuzzle.is_boss_vulnerable of <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x768d6e041640>>()
E        +    where <bound method LevelFifteenPuzzle.is_boss_vulnerable of <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x768d6e041640>> = <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x768d6e041640>.is_boss_vulnerable

tests/test_level_fifteen.py:64: AssertionError
```

### FAILED: tests.test_level_nineteen :: test_game_records_live_sigil_interaction_and_replays_shade_onto_memory_plate

- Where: `tests.test_level_nineteen`
- Message: assert False is True

```
def test_game_records_live_sigil_interaction_and_replays_shade_onto_memory_plate():
        game = Game(level_number=19)
        try:
            # Reveal the authored sigil through the same Q control used in play.
            game.player.x = 1087
            game.player.y = 223
            game.input.press_key("q")
            game.update(0.05)
            game.input.release_key("q")
            game.update(0.05)
            assert "shade-memory-sigil" in game.puzzle.revealed
    
            assert game.toggle_shade_recording()
            game.input.press_key("e")
            game.update(0.05)
            game.input.release_key("e")
            game.update(0.05)
    
>           assert game.puzzle.states["shade-memory-sigil"] is True
E           assert False is True

tests/test_level_nineteen.py:417: AssertionError
```

### FAILED: tests.test_level_six :: test_magnetic_core_requires_coils_and_moves_continuously_between_cradles

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_magnetic_core_requires_coils_and_moves_continuously_between_cradles():
        puzzle = LevelSixPuzzle()
    
        _interact_at(puzzle, "colossus-magnetic-core")
        assert puzzle.states["colossus-magnetic-core"] == 0
        assert "western coil" in puzzle.last_hint
    
        _interact_at(puzzle, "colossus-attractor")
        start_x = puzzle.core_x
        puzzle.update(1 / 60)
        assert puzzle.core_x < start_x
        _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-west"])
        assert puzzle.states["colossus-magnetic-core"] == 1
    
        _interact_at(puzzle, "colossus-magnetic-core")
        assert "eastern coil" in puzzle.last_hint
        _interact_at(puzzle, "colossus-repeller")
        _interact_at(puzzle, "colossus-repeller")
        west_x = puzzle.core_x
        puzzle.update(1 / 60)
        assert puzzle.core_x > west_x
>       _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])

tests/test_level_six.py:92: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x768d6cafa6c0>
predicate = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x768d5be374c0>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x768d5be374c0>()

tests/test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_six :: test_colossus_sanctuary_powers_the_prism_and_all_required_systems

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_colossus_sanctuary_powers_the_prism_and_all_required_systems():
        puzzle = LevelSixPuzzle()
    
>       _complete_sanctuary(puzzle)

tests/test_level_six.py:99: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x768d5bd6b170>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x768d5be377e0>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x768d5be377e0>()

tests/test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_six :: test_sonar_only_exposes_the_ruin_colossus_after_puzzle_completion

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_sonar_only_exposes_the_ruin_colossus_after_puzzle_completion():
        puzzle = LevelSixPuzzle()
        player = Player()
    
        assert puzzle.sonar(player) is False
        assert puzzle.is_boss_vulnerable() is False
    
>       _complete_sanctuary(puzzle)

tests/test_level_six.py:126: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x768d5bd6a1e0>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x768d5be37d80>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x768d5be37d80>()

tests/test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_six :: test_completing_level_six_and_entering_arena_spawns_ruin_colossus

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_completing_level_six_and_entering_arena_spawns_ruin_colossus():
        game = Game(level_number=6)
>       _complete_sanctuary(game.puzzle)

tests/test_level_six.py:173: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x768d5bdb5880>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x768d5be37f60>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x768d5be37f60>()

tests/test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_six :: test_game_sonar_opens_ruin_colossus_weak_point_window

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_game_sonar_opens_ruin_colossus_weak_point_window():
        game = Game(level_number=6)
>       _complete_sanctuary(game.puzzle)

tests/test_level_six.py:186: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x768d5be26f60>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x768d6ca904a0>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x768d6ca904a0>()

tests/test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_sixteen :: test_basin_buoyancy_and_sponge_pressure_field_apply_to_player

- Where: `tests.test_level_sixteen`
- Message: assert 1.331381346628268 < 0

```
def test_basin_buoyancy_and_sponge_pressure_field_apply_to_player():
        puzzle = LevelSixteenPuzzle()
        basin_player = Player(x=1000, y=330)
    
        puzzle.interact(at(700, 340))
        advance(puzzle, 0.5, basin_player)
        assert puzzle.water_surface_y < 395
>       assert basin_player.vy < 0
E       assert 1.331381346628268 < 0
E        +  where 1.331381346628268 = Player(x=1066.6134373672282, y=341.20945080008244, base_width=66.0, base_height=43.0, vx=305.1135349664943, vy=1.33138...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).vy

tests/test_level_sixteen.py:96: AssertionError
```

### FAILED: tests.test_level_sixteen :: test_pressure_core_wall_contact_bounces_and_preserves_vertical_motion

- Where: `tests.test_level_sixteen`
- Message: assert -72.69009412604414 > 0

```
def test_pressure_core_wall_contact_bounces_and_preserves_vertical_motion():
        puzzle = LevelSixteenPuzzle()
        puzzle.core.x = 1001.0
        puzzle.core.y = 330.0
        puzzle.core_vx = -160.0
        puzzle.core_vy = -40.0
    
        puzzle.update(0.05)
    
        assert puzzle.core.x == 1000.0
>       assert puzzle.core_vx > 0
E       assert -72.69009412604414 > 0
E        +  where -72.69009412604414 = <orca_game.level_sixteen.LevelSixteenPuzzle object at 0x768d5bd6a5a0>.core_vx

tests/test_level_sixteen.py:163: AssertionError
```

### FAILED: tests.test_level_twelve :: test_companion_assist_opens_the_eastern_seed_stone_current

- Where: `tests.test_level_twelve`
- Message: assert False is True

```
def test_companion_assist_opens_the_eastern_seed_stone_current():
        puzzle = LevelTwelvePuzzle()
        player = Player(x=80, y=300)
        puzzle.companion_x, puzzle.companion_y = 3000, 330
        puzzle.companion_mode = "assist"
    
        puzzle.update_companion(0.1, player)
    
>       assert puzzle.states["root-current-switch"] is True
E       assert False is True

tests/test_level_twelve.py:94: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_sanctum_dawn_dusk_roles_auto_activate_only_for_assigned_divers

- Where: `tests.test_level_twenty_one`
- Message: assert False is True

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
>       assert puzzle.states["sanctum-duet-cache"] is True
E       assert False is True

tests/test_level_twenty_one.py:139: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_level_twenty_one_runtime_updates_duet_with_both_players

- Where: `tests.test_level_twenty_one`
- Message: assert False is True

```
def test_level_twenty_one_runtime_updates_duet_with_both_players():
        game = Game(level_number=21, coop=True)
        game.player.x, game.player.y = 3750 - 33, 330 - 21.5
        game.partner.x, game.partner.y = 4000 - 33, 330 - 21.5
        game.update(1 / 60)
    
        assert game.puzzle.duet_ready
>       assert game.puzzle.states["sanctum-duet-cache"] is True
E       assert False is True

tests/test_level_twenty_one.py:251: AssertionError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_authored_school_route_crosses_creature_plate_without_player_push

- Where: `tests.test_level_two_gameplay`
- Message: assert False

```
def test_level_two_authored_school_route_crosses_creature_plate_without_player_push():
        game = Game(level_number=2)
        puzzle = game.puzzle
        for device_id in ("blue-anemone", "crosscurrent-anemone", "shell-plate", "hollow-anemone"):
            puzzle.states[device_id] = True
    
        for _ in range(240):
            puzzle.update(0.1)
    
>       assert puzzle.states["garden-ecosystem-plate"]
E       assert False

tests/test_level_two_gameplay.py:148: AssertionError
```

### FAILED: tests.test_presentation :: test_title_to_world_to_stage_starts_campaign

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'atlas' == 'worlds'

```
def test_title_to_world_to_stage_starts_campaign():
        pygame.init()
        ui = Presentation()
        assert ui.mode == "title"
        ui.handle_event(key(pygame.K_RETURN))
>       assert ui.mode == "worlds"
E       AssertionError: assert 'atlas' == 'worlds'
E         - worlds
E         + atlas

tests/test_presentation.py:16: AssertionError
```

### FAILED: tests.test_presentation :: test_echo_realm_switch_selects_echo_stage

- Where: `tests.test_presentation`
- Message: assert (False)

```
def test_echo_realm_switch_selects_echo_stage():
        pygame.init()
        ui = Presentation()
        ui.mode = "worlds"
        ui.handle_event(key(pygame.K_TAB))
        ui.handle_event(key(pygame.K_RETURN))
        game = ui.handle_event(key(pygame.K_RIGHT))
        assert game is None
        game = ui.handle_event(key(pygame.K_RETURN))
        assert game is not None
>       assert game.is_bonus and game.bonus_stage == 2
E       assert (False)
E        +  where False = <orca_game.game.Game object at 0x768d6828e2d0>.is_bonus

tests/test_presentation.py:36: AssertionError
```

### FAILED: tests.test_presentation :: test_presentation_progress_round_trips_profile_options_and_unlocks

- Where: `tests.test_presentation`
- Message: assert {1, 2, 3, 4, 5, 6, ...} == {1, 4, 7}

```
def test_presentation_progress_round_trips_profile_options_and_unlocks():
        pygame.init()
        source = Presentation()
        source.profile_name = "Reef Pilot"
        source.character_index = 3
        source.difficulty_index = 1
        source.options["high_contrast"] = True
        source.completed_levels.update({1, 2, 21})
        source.badges.update({1, 2, 21})
        source.echo_cleared.update(range(1, 8))
        source.convergence_complete = True
        source.records["21"] = {"best_score": 9000, "completions": 1}
    
        target = Presentation()
        target.restore_progress(source.export_progress())
        assert target.profile_name == "Reef Pilot"
        assert target.character == "fox"
        assert target.difficulty == "hard"
        assert target.options["high_contrast"] is True
        assert target.completed_levels == {1, 2, 21}
        assert target.badges == {1, 2, 21}
>       assert target.echo_cleared == {1, 4, 7}
E       assert {1, 2, 3, 4, 5, 6, ...} == {1, 4, 7}
E         Extra items in the left set:
E         2
E         3
E         5
E         6
E         Use -v to get more diff

tests/test_presentation.py:88: AssertionError
```

### FAILED: tests.test_sprites :: test_all_four_original_playable_character_sheets_are_packaged

- Where: `tests.test_sprites`
- Message: AssertionError: assert 'idle, swim, jump, fall, attack, hurt' in '\nFox sprite sheet (classic) — 4 columns by 6 rows, 384 by 256 pixels per frame\nTransparent side-facing fox characte...\n        \n        \n        \n        \n        \n        \n        \n        \n        \n      \n      \n    \n

```
def test_all_four_original_playable_character_sheets_are_packaged():
        root_dir = Path(__file__).parents[1] / "assets" / "characters"
        expected = {
            "orca": (1792, 28, "idle, swim, swimUp, swimDown, attack, hurt, victory"),
            "raccoon": (1536, 24, "idle, swim, jump, fall, attack, hurt"),
            "octopus": (1536, 24, "idle, swim, jump, fall, attack, hurt"),
            "fox": (1536, 24, "idle, swim, jump, fall, attack, hurt"),
        }
    
        for character, (height, frame_count, states) in expected.items():
            path = root_dir / character / "sheet-classic.svg"
            assert path.is_file(), f"Missing original {character} sprite sheet"
            root = ET.parse(path).getroot()
            assert root.attrib["width"] == "1536"
            assert root.attrib["height"] == str(height)
            frames = [child for child in root if child.tag.endswith("svg")]
            assert len(frames) == frame_count
>           assert states in "".join(root.itertext())
E           AssertionError: assert 'idle, swim, jump, fall, attack, hurt' in '\nFox sprite sheet (classic) — 4 columns by 6 rows, 384 by 256 pixels per frame\nTransparent side-facing fox characte...\n        \n        \n        \n        \n        \n        \n        \n        \n        \n      \n      \n    \n  \n'
E            +  where '\nFox sprite sheet (classic) — 4 columns by 6 rows, 384 by 256 pixels per frame\nTransparent side-facing fox characte...\n        \n        \n        \n        \n        \n        \n        \n        \n        \n      \n      \n    \n  \n' = <built-in method join of str object at 0xb3d3f0>(<_elementtree._element_iterator object at 0x768d6dcc9fd0>)
E            +    where <built-in method join of str object at 0xb3d3f0> = ''.join
E            +    and   <_elementtree._element_iterator object at 0x768d6dcc9fd0> = <built-in method itertext of xml.etree.ElementTree.Element object at 0x768d6ca2e340>()
E            +      where <built-in method itertext of xml.etree.ElementTree.Element object at 0x768d6ca2e340> = <Element '{http://www.w3.org/2000/svg}svg' at 0x768d6ca2e340>.itertext

tests/test_sprites.py:33: AssertionError
```

## Slowest tests

- 0.84s  tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels
- 0.83s  tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character
- 0.76s  tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames
- 0.24s  tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[octopus]
- 0.21s  tests.test_audio :: test_gameplay_audio_events_are_transient_and_dispatched

