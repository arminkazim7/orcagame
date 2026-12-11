# Orca Adventure Pygame port test report

- Generated: 2026-12-11T07:18:15+00:00
- Commit: `405b82f089fcf152bc7e95e74f7f80e42576f841` (`main`)
- Commit subject: Document implemented requirements per directory in AGENTS.md (src, audio, engine, input, player, progression, save)
- Total: 755  ·  passed 748  ·  failed 7  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (7)

### FAILED: tests.test_javascript_live_import :: test_echo_stage_identity_mapping[6]

- Where: `tests.test_javascript_live_import`
- Message: AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')

```
stage = 6

    @pytest.mark.parametrize("stage", range(1, 8))
    def test_echo_stage_identity_mapping(stage):
        source = javascript_live_save()
        world = source["gameplayState"]["world"]
        world["level"] = stage * 3
        world["bonusIndex"] = stage
        world.pop("finalStage", None)
        world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
        source.pop("checkpoint", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["bonusCampaignUnlocked"] = True
    
        resume, note = convert_javascript_live_save(source, progress)
    
>       assert validate_resume(resume) == (True, "")
E       AssertionError: assert (False, 'Unsu...me snapshot.') == (True, '')
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_javascript_live_import.py:269: AssertionError
```

### FAILED: tests.test_level_sixteen :: test_basin_buoyancy_and_sponge_pressure_field_apply_to_player

- Where: `tests.test_level_sixteen`
- Message: assert 3.1335553328420707 < 0

```
def test_basin_buoyancy_and_sponge_pressure_field_apply_to_player():
        puzzle = LevelSixteenPuzzle()
        basin_player = Player(x=1000, y=330)
    
        puzzle.interact(at(700, 340))
        advance(puzzle, 0.5, basin_player)
        assert puzzle.water_surface_y < 395
>       assert basin_player.vy < 0
E       assert 3.1335553328420707 < 0
E        +  where 3.1335553328420707 = Player(x=1066.6013274934235, y=341.2052720375107, base_width=66.0, base_height=43.0, vx=304.45563366537715, vy=3.13355...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).vy

tests/test_level_sixteen.py:98: AssertionError
```

### FAILED: tests.test_resume_data :: test_echo_guardian_ai_and_inflight_projectiles_resume_mid_encounter

- Where: `tests.test_resume_data`
- Message: AssertionError: assert (False, 'Inva...esume state.') == (True, '')

```
def test_echo_guardian_ai_and_inflight_projectiles_resume_mid_encounter():
        source = Game(bonus_stage=1)
        encounter = EchoEncounter(1, source.boss_arena, source.difficulty)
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
E         At index 0 diff: False != True
E         Use -v to get more diff

tests/test_resume_data.py:346: AssertionError
```

### FAILED: tests.test_surface :: test_game_keeps_breach_velocity_above_the_legacy_world_ceiling

- Where: `tests.test_surface`
- Message: AttributeError: 'LevelThirteenPuzzle' object has no attribute 'update_currents'. Did you mean: 'update_breath'?

```
def test_game_keeps_breach_velocity_above_the_legacy_world_ceiling():
        game = Game(level_number=13)
        game.player.x = 420
        game.player.y = 29
        game.player.vy = -220
>       game.update(1 / 60)

tests/test_surface.py:87: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:320: in update
    self._step(step)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.game.Game object at 0x79f86025b0e0>, dt = 0.016666666666666666

    def _step(self, dt: float) -> None:
        self.player.invulnerability_seconds = max(0.0, self.player.invulnerability_seconds - dt)
        self.partner_shoot_cooldown = max(0.0, self.partner_shoot_cooldown - dt)
        if self.partner is not None:
            self.partner.invulnerability_seconds = max(0.0, self.partner.invulnerability_seconds - dt)
        pressure_was_active = float(getattr(self.puzzle, "pressure_pulse_seconds", 0.0)) > 0
        if self.is_tide_trial:
            self.puzzle.update(dt, self.player, self.partner)
        elif self.world.number == 2:
            previous_optional_hint = self.puzzle.last_hint
            self.puzzle.update(dt, self.player, self.partner)
            if self.puzzle.last_hint and self.puzzle.last_hint != previous_optional_hint:
                self._set_message(self.puzzle.last_hint)
        elif self.world.number == 21:
            previous_optional_hint = self.puzzle.last_hint
            self.puzzle.update(dt, self.player, self.partner)
            if self.puzzle.last_hint and self.puzzle.last_hint != previous_optional_hint:
                self._set_message(self.puzzle.last_hint)
        elif self.world.number == 4:
            self.puzzle.update(dt, self.player, self.partner)
        elif self.world.number == 5:
            self.puzzle.update(dt, self.player, self.partner)
            if self.puzzle.completed and not getattr(self, "_archive_announced", False):
                self._archive_announced = True
                self._set_message("The archive lift is powered. Swim to the exit.")
        elif self.world.number == 6:
            active_players = (self.player, self.partner) if self.partner is not None else (self.player,)
            self.puzzle.update(dt, active_players)
        elif self.world.number == 9:
            active_players = (self.player, self.pa
```

### FAILED: tests.test_surface :: test_surface_camera_lookahead_updates_during_gameplay

- Where: `tests.test_surface`
- Message: AttributeError: 'LevelThirteenPuzzle' object has no attribute 'update_currents'. Did you mean: 'update_breath'?

```
def test_surface_camera_lookahead_updates_during_gameplay():
        game = Game(level_number=13)
        game.player.x, game.player.y = 420, 37
        game.input.press_key("w")
        state = game.surface_system.state_for(0)
        state.spyhop_active = True
        before = game.camera.y
>       game.update(1 / 60)

tests/test_surface.py:101: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/game.py:320: in update
    self._step(step)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.game.Game object at 0x79f86025a210>, dt = 0.016666666666666666

    def _step(self, dt: float) -> None:
        self.player.invulnerability_seconds = max(0.0, self.player.invulnerability_seconds - dt)
        self.partner_shoot_cooldown = max(0.0, self.partner_shoot_cooldown - dt)
        if self.partner is not None:
            self.partner.invulnerability_seconds = max(0.0, self.partner.invulnerability_seconds - dt)
        pressure_was_active = float(getattr(self.puzzle, "pressure_pulse_seconds", 0.0)) > 0
        if self.is_tide_trial:
            self.puzzle.update(dt, self.player, self.partner)
        elif self.world.number == 2:
            previous_optional_hint = self.puzzle.last_hint
            self.puzzle.update(dt, self.player, self.partner)
            if self.puzzle.last_hint and self.puzzle.last_hint != previous_optional_hint:
                self._set_message(self.puzzle.last_hint)
        elif self.world.number == 21:
            previous_optional_hint = self.puzzle.last_hint
            self.puzzle.update(dt, self.player, self.partner)
            if self.puzzle.last_hint and self.puzzle.last_hint != previous_optional_hint:
                self._set_message(self.puzzle.last_hint)
        elif self.world.number == 4:
            self.puzzle.update(dt, self.player, self.partner)
        elif self.world.number == 5:
            self.puzzle.update(dt, self.player, self.partner)
            if self.puzzle.completed and not getattr(self, "_archive_announced", False):
                self._archive_announced = True
                self._set_message("The archive lift is powered. Swim to the exit.")
        elif self.world.number == 6:
            active_players = (self.player, self.partner) if self.partner is not None else (self.player,)
            self.puzzle.update(dt, 
```

### FAILED: tests.test_surface :: test_breath_resume_rejects_excess_air_and_unowned_partner_state

- Where: `tests.test_surface`
- Message: KeyError: '0'

```
def test_breath_resume_rejects_excess_air_and_unowned_partner_state():
        from copy import deepcopy
        from orca_game.resume_data import snapshot_game, validate_resume
    
        game = Game(level_number=13)
        snapshot = snapshot_game(game)
        invalid = deepcopy(snapshot)
>       invalid["breath_state"]["states"]["0"]["air"] = 101.0
E       KeyError: '0'

tests/test_surface.py:167: KeyError
```

### FAILED: tests.test_surface :: test_ballistic_return_cannot_pass_through_solid_ice

- Where: `tests.test_surface`
- Message: assert 17.0 == (70 - 43.0)

```
def test_ballistic_return_cannot_pass_through_solid_ice():
        system = SurfaceSystem(
            SurfaceProfile(70, (("hole", 100, 70, 190, 180),), max_airtime=1.15)
        )
        diver = Player(x=140, y=20, vx=600.0, vy=-190.0)
        system.update_after_swim(diver, InputState(), 1 / 60, 0, previous_bottom=75)
    
        for _ in range(20):
            if not system.state_for(0).airborne:
                break
            system.update_airborne(diver, 0.05, 0)
    
        assert system.state_for(0).airborne is False
        assert diver.x + diver.width / 2 > 290
>       assert diver.y == 70 - diver.height
E       assert 17.0 == (70 - 43.0)
E        +  where 17.0 = Player(x=441.7360633182459, y=17.0, base_width=66.0, base_height=43.0, vx=508.1006913751535, vy=0.0, facing=1, grounde...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).y
E        +  and   43.0 = Player(x=441.7360633182459, y=17.0, base_width=66.0, base_height=43.0, vx=508.1006913751535, vy=0.0, facing=1, grounde...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).height

tests/test_surface.py:207: AssertionError
```

## Slowest tests

- 0.82s  tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels
- 0.78s  tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames
- 0.77s  tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character
- 0.23s  tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[octopus]
- 0.21s  tests.test_audio :: test_stage_music_is_selected_for_campaign_echo_and_convergence

