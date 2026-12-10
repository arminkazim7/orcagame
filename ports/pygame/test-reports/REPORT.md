# Orca Adventure Pygame port test report

- Generated: 2026-12-10T07:41:44+00:00
- Total: 627  ·  passed 561  ·  failed 66  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (66)

### FAILED: tests.test_audio :: test_legacy_level_seven_acoustic_events_are_consumed_by_audio_manager

- Where: `tests.test_audio`
- Message: KeyError: 'bubble-vent'

```
def test_legacy_level_seven_acoustic_events_are_consumed_by_audio_manager():
        pygame.init()
        try:
>           game = Game(level_number=7)
                   ^^^^^^^^^^^^^^^^^^^^

tests\test_audio.py:110: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEE6EBED0>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.
```

### FAILED: tests.test_bonus :: test_final_convergence_boss_has_complete_runtime

- Where: `tests.test_bonus`
- Message: TypeError: 'NoneType' object is not subscriptable

```
def test_final_convergence_boss_has_complete_runtime():
        final = create_final_level()
        boss = create_boss(final["boss"]["id"], final["boss"]["arena"])
        assert boss.max_health == 260
>       assert boss.bonus["mode"] == "cycle"
               ^^^^^^^^^^^^^^^^^^
E       TypeError: 'NoneType' object is not subscriptable

tests\test_bonus.py:58: TypeError
```

### FAILED: tests.test_bonus_runtime :: test_echo_two_foundry_requires_both_weights_and_prism_route

- Where: `tests.test_bonus_runtime`
- Message: assert 0 == 1

```
def test_echo_two_foundry_requires_both_weights_and_prism_route():
        puzzle = EchoPuzzle(2)
        player = Player(x=700, y=320)
        puzzle.interact(player)
>       assert puzzle.states["foundry-west-weight"] == 1
E       assert 0 == 1

tests\test_bonus_runtime.py:34: AssertionError
```

### FAILED: tests.test_bonus_runtime :: test_echo_three_hidden_signatures_require_sonar_and_sequence

- Where: `tests.test_bonus_runtime`
- Message: assert False is True

```
def test_echo_three_hidden_signatures_require_sonar_and_sequence():
        puzzle = EchoPuzzle(3)
        player = Player(x=680, y=300)
        assert puzzle.nearest(player) is None
        puzzle.sonar(player)
        assert "void-signature-a" in puzzle.revealed
        puzzle.interact(player)
        assert puzzle.states["void-signature-a"] is True
    
        player.x = 2220
        assert puzzle.nearest(player) is None
        puzzle.sonar(player)
        puzzle.interact(player)
        assert puzzle.states["void-signature-b"] is True
    
        player.x = 3650
        puzzle.sonar(player)
        puzzle.interact(player)
>       assert puzzle.states["void-signature-c"] is True
E       assert False is True

tests\test_bonus_runtime.py:80: AssertionError
```

### FAILED: tests.test_bonus_runtime :: test_echo_six_pressure_cycle_and_seal_route

- Where: `tests.test_bonus_runtime`
- Message: assert False

```
def test_echo_six_pressure_cycle_and_seal_route():
        puzzle = EchoPuzzle(6)
        player = Player()
        _interact_device(puzzle, player, "deep-pressure-valve-a")
        _interact_device(puzzle, player, "deep-pressure-valve-b")
        _interact_device(puzzle, player, "deep-pressure-core")
        assert puzzle.states["deep-pressure-cradle"] is True
        for _ in range(2):
            _interact_device(puzzle, player, "pressure-gravity-anchor")
        _interact_device(puzzle, player, "pressure-relief-wheel")
        _interact_device(puzzle, player, "deep-pressure-seal")
        puzzle.update(0.1)
>       assert puzzle.phase_active
E       assert False
E        +  where False = <orca_game.bonus_runtime.EchoPuzzle object at 0x000001ECEE83D5E0>.phase_active

tests\test_bonus_runtime.py:203: AssertionError
```

### FAILED: tests.test_bonus_runtime :: test_echo_seven_hidden_rune_root_and_aurora_seal

- Where: `tests.test_bonus_runtime`
- Message: assert False

```
def test_echo_seven_hidden_rune_root_and_aurora_seal():
        puzzle = EchoPuzzle(7)
        player = Player()
        _interact_device(puzzle, player, "echo-rune-a")
        _interact_device(puzzle, player, "echo-rune-b")
        player.x, player.y = 2517, 314
        puzzle.sonar(player)
        _interact_device(puzzle, player, "echo-rune-c")
        _interact_device(puzzle, player, "echo-root-valve")
        _interact_device(puzzle, player, "echo-root-anchor")
        assert puzzle.states["echo-root-cradle"] is True
        for _ in range(2):
            _interact_device(puzzle, player, "ragnarok-echo-mirror")
        assert puzzle.activate_projectile(4650, 330)
        player.x, player.y = 3867, 309
        puzzle.sonar(player)
        _interact_device(puzzle, player, "hidden-aurora-seal")
>       assert puzzle.completed
E       assert False
E        +  where False = <orca_game.bonus_runtime.EchoPuzzle object at 0x000001ECEE83D6D0>.completed

tests\test_bonus_runtime.py:225: AssertionError
```

### FAILED: tests.test_bonus_runtime :: test_convergence_encounter_uses_primordial_rule_engine

- Where: `tests.test_bonus_runtime`
- Message: KeyError: 'bonusRule'

```
def test_convergence_encounter_uses_primordial_rule_engine():
        encounter = EchoEncounter(8, (3300, 480, 1500, 250))
        assert encounter.boss.id == "primordial-convergence"
        assert encounter.name == "The Primordial Convergence"
>       encounter.update(1 / 60, Player(x=3500, y=400), [], 4800, 840)

tests\test_bonus_runtime.py:258: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\bonus_runtime.py:385: in update
    update_boss(self.boss, dt, api)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

boss = Boss(id='primordial-convergence', defn={'id': 'primordial-convergence', 'world': 8, 'name': 'The Primordial Convergenc...vy=0.0, dir=-1, attack_timer=1.02, dash_state=None, phase=1, defeated=False, defeat_timer=0.0, hit_flash=0, bonus=None)
dt = 0.016666666666666666
api = BossApi(fire_projectile=<function EchoEncounter.update.<locals>.fire at 0x000001ECEEB4C720>, player_bounds={'x': 3500,...h': 250}, rng=<built-in method random of Random object at 0x000001ECEB3072D0>, player_projectiles=[], window_open=True)

    def update_boss(boss: Boss, dt: float, api: BossApi) -> None:
        """One frame of boss logic: defeat timer, patrol/dash movement, rule update, then player-shot hits.
    
        Port of the update loop in src/enemies/index.js. `api.window_open` is the JS `world.bossVulnerable !== false`
        (the sonar weak-point window; keep True if your game has no such window).
        """
        boss.hit_flash = max(0, boss.hit_flash - dt)
        if boss.defeated:
            boss.defeat_timer = max(0, boss.defeat_timer - dt)
            return
        arena = boss.arena
        patrolling = not boss.dash_state and not (boss.bonus and boss.bonus.get("hold"))
        if patrolling:  # echo guardians can stand still (stunned, ringing, exhausted)
            boss.x += boss.defn["walkSpeed"] * boss.dir * dt
            if boss.x <= arena["x"] + 8:
                boss.dir = 1
            if boss.x + boss.w >= arena["x"] + arena["w"] - 8:
                boss.dir = -1
        elif boss.dash_state and boss.dash_state["phase"] == "dashing":
            boss.dash_state["timer"] -= dt
            boss.x += boss.vx * dt
            boss.x = max(arena["x"] + 8, min(boss.x, arena["x"] + arena["w"] -
```

### FAILED: tests.test_bonus_runtime :: test_convergence_puzzle_requires_fragments_light_and_balanced_shard

- Where: `tests.test_bonus_runtime`
- Message: assert True is False

```
def test_convergence_puzzle_requires_fragments_light_and_balanced_shard():
        puzzle = EchoPuzzle(8)
        player = Player()
        for device_id in ("convergence-shard-a", "convergence-shard-b", "convergence-shard-c", "convergence-shard-d"):
            _interact_device(puzzle, player, device_id)
        _interact_device(puzzle, player, "convergence-west-mirror")
        _interact_device(puzzle, player, "convergence-west-prism")
>       assert puzzle.states["convergence-west-prism"] is False
E       assert True is False

tests\test_bonus_runtime.py:269: AssertionError
```

### FAILED: tests.test_boss_sprites :: test_all_seven_original_campaign_boss_sheets_are_packaged

- Where: `tests.test_boss_sprites`
- Message: AssertionError: assert 15 == 16

```
def test_all_seven_original_campaign_boss_sheets_are_packaged():
        root_dir = Path(__file__).parents[1] / "assets" / "bosses"
        assert set(BOSS_IDS) == set(BOSS_DEFINITIONS)
>       assert len(BOSS_SPRITE_IDS) == 16
E       AssertionError: assert 15 == 16
E        +  where 15 = len(('coral-warden', 'ruin-colossus', 'abyss-emperor', 'kelp-guardian', 'ice-leviathan', 'hadal-sovereign', ...))

tests\test_boss_sprites.py:21: AssertionError
```

### FAILED: tests.test_enemy_encounters :: test_flyer_patrols_and_hovers_without_gravity

- Where: `tests.test_enemy_encounters`
- Message: assert 1.5 == 4.5 ± 4.5e-06

```
def test_flyer_patrols_and_hovers_without_gravity():
        system = WalkerSystem(level_number(2), rng=random.Random(7))
        enemy = system.enemies[0]
        player = Player(x=4_000, y=100)
        start_x, start_y = enemy.x, enemy.y
    
        system.update(0.1, player, system.level.platforms)
    
>       assert abs(enemy.x - start_x) == pytest.approx(enemy.speed * 0.1)
E       assert 1.5 == 4.5 ± 4.5e-06
E         
E         comparison failed
E         Obtained: 1.5
E         Expected: 4.5 ± 4.5e-06

tests\test_enemy_encounters.py:105: AssertionError
```

### FAILED: tests.test_enemy_encounters :: test_pressure_stun_suspends_patrol_and_damps_knockback_velocity

- Where: `tests.test_enemy_encounters`
- Message: assert 203.33333333333334 == 210 ± 2.1e-04

```
def test_pressure_stun_suspends_patrol_and_damps_knockback_velocity():
        system, platform, _ = make_enemy_system()
        enemy = system._create_enemy("walker", 901, 200, 300, platform)
        system.enemies = [enemy]
        enemy.pressureStunMs = 200
        enemy.pressureVx = 100
        before_x = enemy.x
        before_y = enemy.y
    
        system.update(0.1, Player(x=1000, y=100), system.level.platforms)
    
>       assert enemy.x == pytest.approx(before_x + 10)
E       assert 203.33333333333334 == 210 ± 2.1e-04
E         
E         comparison failed
E         Obtained: 203.33333333333334
E         Expected: 210 ± 2.1e-04

tests\test_enemy_encounters.py:435: AssertionError
```

### FAILED: tests.test_enemy_encounters :: test_undertow_eel_checks_lunge_range_after_patrol_step

- Where: `tests.test_enemy_encounters`
- Message: AssertionError: assert 'cruise' == 'windup'

```
def test_undertow_eel_checks_lunge_range_after_patrol_step():
        system, platform, _ = make_enemy_system()
        eel = system._create_enemy("undertowEel", 1001, 180, 300, platform)
        eel.direction = 1
        eel.lungeCooldown = 0
        system.enemies = [eel]
        # The diver begins just outside 330 px and moves inside range after eel patrol.
        target = Player(x=498, y=300)
    
        system.update(0.1, target, system.level.platforms)
    
>       assert eel.lungeState == "windup"
E       AssertionError: assert 'cruise' == 'windup'
E         
E         #x1B[0m#x1B[91m- windup#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ cruise#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_enemy_encounters.py:453: AssertionError
```

### FAILED: tests.test_enemy_encounters :: test_old_encounter_snapshots_restore_with_defaults_for_new_enemy_fields

- Where: `tests.test_enemy_encounters`
- Message: AttributeError: 'FixedRandom' object has no attribute 'getstate'

```
def test_old_encounter_snapshots_restore_with_defaults_for_new_enemy_fields():
        system = WalkerSystem(create_campaign_level(1), rng=FixedRandom())
        system.projectiles.append(EnemyProjectile(100, 100, 20, -10))
>       snapshot = system.resume_state()
                   ^^^^^^^^^^^^^^^^^^^^^

tests\test_enemy_encounters.py:490: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.enemies.WalkerSystem object at 0x000001ECEE9207C0>

    def resume_state(self) -> dict[str, object]:
        """Serialize active enemies, their projectiles and the AI RNG state."""
        return {
            "version": 1,
            "level": self.level.number,
            "difficulty": self.difficulty,
            "enemies": [asdict(enemy) for enemy in self.enemies],
            "projectiles": [asdict(projectile) for projectile in self.projectiles],
>           "rng_state": self.rng.getstate(),
                         ^^^^^^^^^^^^^^^^^
        }
E       AttributeError: 'FixedRandom' object has no attribute 'getstate'

orca_game\enemies.py:972: AttributeError
```

### FAILED: tests.test_environment :: test_breath_system_applies_grace_then_damage_and_resets_outside_zone

- Where: `tests.test_environment`
- Message: ValueError: Invalid breath refill or warning threshold

```
def test_breath_system_applies_grace_then_damage_and_resets_outside_zone():
>       system = BreathSystem(
            zone=(0, 0, 500, 500),
            pockets=(),
            max_air=4,
            drain_per_second=4,
            grace_seconds=0.1,
            damage_interval_seconds=0.1,
        )

tests\test_environment.py:41: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.environment.BreathSystem object at 0x000001ECEE6EB610>, zone = (0, 0, 500, 500), pockets = ()
max_air = 4, drain_per_second = 4, refill_per_second = 40.0, warning_at = 30.0, grace_seconds = 0.1
damage_interval_seconds = 0.1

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
        numbers = (*zone, max_air, drain_per_second, refill_per_second, warning_at,
                   grace_seconds, damage_interval_seconds)
        if not all(type(value) in (int, float) and math.isfinite(value) for value in numbers):
            raise ValueError("Breath system values must be finite numbers")
        if zone[2] <= 0 or zone[3] <= 0 or max_air <= 0 or drain_per_second < 0:
            raise ValueError("Breath zone and air capacity must be positive")
        if refill_per_second < 0 or not 0 <= warning_at <= max_air:
>           raise ValueError("Invalid breath refill or warning threshold")
E           ValueError: Invalid breath refill or warning threshold

orca_game\environment.py:56: ValueError
```

### FAILED: tests.test_environment :: test_pressure_system_uses_authored_safe_dome_and_recovers_exposure

- Where: `tests.test_environment`
- Message: assert 16.0 == 8

```
def test_pressure_system_uses_authored_safe_dome_and_recovers_exposure():
        system = PressureDepthSystem(
            (0, 0, 1000, 500),
            (PressureDome("entry", 20, 20, 180, 160),
             PressureDome("powered", 420, 20, 180, 160, "valve", True)),
        )
        diver = Player(x=250, y=200)
    
        exposed = system.update(diver, 3.0, {})
        assert exposed["exposure"] == 48
        assert exposed["protected"] is False
    
        diver.x = 440
        diver.y = 80
        protected = system.update(diver, 1.0, {"valve": True})
        assert protected["protected"] is True
        assert protected["dome_id"] == "powered"
>       assert protected["exposure"] == 8
E       assert 16.0 == 8

tests\test_environment.py:81: AssertionError
```

### FAILED: tests.test_environment :: test_bioluminescence_sources_are_authored_in_trench_worlds

- Where: `tests.test_environment`
- Message: KeyError: 'bubble-vent'

```
def test_bioluminescence_sources_are_authored_in_trench_worlds():
>       game = Game(level_number=7)
               ^^^^^^^^^^^^^^^^^^^^

tests\test_environment.py:137: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48550>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.remove(platform)
            return
        if s
```

### FAILED: tests.test_gameplay :: test_hazard_uses_bubble_protection_before_consuming_a_life

- Where: `tests.test_gameplay`
- Message: AssertionError: assert 1 == 0

```
def test_hazard_uses_bubble_protection_before_consuming_a_life():
        game = Game()
        game.player.x, game.player.y = 690, 430
        game.player.protection_hits = 1
        game.player.active_power_up = "bubble-shell"
    
        game._apply_hazards()
        assert game.lives == 3
>       assert game.player.protection_hits == 0
E       AssertionError: assert 1 == 0
E        +  where 1 = Player(x=690, y=430, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jump...ction_hits=1, active_power_up='bubble-shell', double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).protection_hits
E        +    where Player(x=690, y=430, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jump...ction_hits=1, active_power_up='bubble-shell', double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False) = <orca_game.game.Game object at 0x000001ECEEB48910>.player

tests\test_gameplay.py:47: AssertionError
```

### FAILED: tests.test_gameplay :: test_last_life_recovery_restores_three_lives_at_checkpoint

- Where: `tests.test_gameplay`
- Message: assert 1 == 3

```
def test_last_life_recovery_restores_three_lives_at_checkpoint():
        game = Game()
        game.checkpoint = (2200, 372)
        game.lives = 1
        game.player.active_power_up = "sea-berry"
        game.player.size_scale = 1.4
        game.player.protection_hits = 0
    
        game._take_damage("test hazard")
    
>       assert game.lives == 3
E       assert 1 == 3
E        +  where 1 = <orca_game.game.Game object at 0x000001ECEEB48690>.lives

tests\test_gameplay.py:65: AssertionError
```

### FAILED: tests.test_level_eight :: test_rotatable_baffles_cycle_through_four_positions_and_can_be_corrected

- Where: `tests.test_level_eight`
- Message: AssertionError: assert False

```
def test_rotatable_baffles_cycle_through_four_positions_and_can_be_corrected():
        puzzle = LevelEightPuzzle()
        player = player_at(780, 340)
    
>       assert puzzle.interact(player).endswith("position 1.")
E       AssertionError: assert False
E        +  where False = <built-in method endswith of str object at 0x000001ECEED0C0D0>('position 1.')
E        +    where <built-in method endswith of str object at 0x000001ECEED0C0D0> = 'First basalt baffle aligned.'.endswith
E        +      where 'First basalt baffle aligned.' = interact(Player(x=747, y=318.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ju...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
E        +        where interact = <orca_game.level_eight.LevelEightPuzzle object at 0x000001ECEEB48B90>.interact

tests\test_level_eight.py:43: AssertionError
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
E        +  where 'Ring the amber, teal and violet spore bells in order, align the crosswind fan, fold the mooncap frond, then command t...e to wake the central bloom. Activate the garden lure to attract the glowfish; hold and release E at the spore anchor.' = <orca_game.game.Game object at 0x000001ECEEB48910>.status_message

tests\test_level_eleven.py:136: AssertionError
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
E        +  where False = is_boss_vulnerable()
E        +    where is_boss_vulnerable = <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x000001ECEE864C30>.is_boss_vulnerable

tests\test_level_fifteen.py:64: AssertionError
```

### FAILED: tests.test_level_fifteen :: test_vault_frost_pocket_tracks_exposure_and_recovery

- Where: `tests.test_level_fifteen`
- Message: assert 0.3999999999999999 == 0.4

```
def test_vault_frost_pocket_tracks_exposure_and_recovery():
        puzzle = LevelFifteenPuzzle()
        puzzle.states["vault-beacon"] = True
        player = Player(x=2800, y=300)
    
        puzzle.update_environment(player, 4.0)
        assert puzzle.frost_exposure_seconds == 4.0
        puzzle.update_environment(Player(x=100, y=300), 2.0)
>       assert puzzle.frost_exposure_seconds == 0.4
E       assert 0.3999999999999999 == 0.4
E        +  where 0.3999999999999999 = <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x000001ECEE864B00>.frost_exposure_seconds

tests\test_level_fifteen.py:77: AssertionError
```

### FAILED: tests.test_level_fifteen :: test_frost_exposure_causes_periodic_damage_and_recovery_clears_exposure

- Where: `tests.test_level_fifteen`
- Message: assert 4.440892098500626e-16 == 0.0

```
def test_frost_exposure_causes_periodic_damage_and_recovery_clears_exposure():
        puzzle = LevelFifteenPuzzle()
        puzzle.states["vault-beacon"] = True
        player = Player(x=2800, y=300)
    
        assert not puzzle.update_environment(player, 8.9)
        assert puzzle.frost_exposure_seconds == 8.9
        assert puzzle.update_environment(player, 0.1)
        assert puzzle.frost_exposure_seconds == 9.0
        assert not puzzle.update_environment(player, 1.0)
    
        outside = Player(x=100, y=300)
        for _ in range(5):
            puzzle.update_environment(outside, 1.0)
>       assert puzzle.frost_exposure_seconds == 0.0
E       assert 4.440892098500626e-16 == 0.0
E        +  where 4.440892098500626e-16 = <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x000001ECEEA4B8A0>.frost_exposure_seconds

tests\test_level_fifteen.py:116: AssertionError
```

### FAILED: tests.test_level_fourteen :: test_player_contact_pushes_floe_and_enabled_current_adds_drift

- Where: `tests.test_level_fourteen`
- Message: assert 1265.0 > 1275.0

```
def test_player_contact_pushes_floe_and_enabled_current_adds_drift():
        puzzle = LevelFourteenPuzzle()
        floe = puzzle.floe_motion["west-floe"]
        floe["x"] = 1275.0
        floe["vx"] = 0.0
        puzzle.states["west-current-valve"] = True
    
        player = Player(x=1180.0, y=333.0, vx=140.0)
        puzzle.update_floes(1 / 30, (player,))
        assert floe["vx"] > 0
>       assert floe["x"] > 1275.0
E       assert 1265.0 > 1275.0

tests\test_level_fourteen.py:60: AssertionError
```

### FAILED: tests.test_level_fourteen :: test_floe_physics_and_orientation_survive_resume_snapshot

- Where: `tests.test_level_fourteen`
- Message: AssertionError: assert {'x': 2200, '...vy': 0.0, ...} == {'x': 2380.0,...y': -3.0, ...}

```
def test_floe_physics_and_orientation_survive_resume_snapshot():
        game = Game(level_number=14)
        game.puzzle.floe_motion["middle-floe"].update(
            {"x": 2380.0, "y": 350.0, "vx": 42.0, "vy": -3.0, "angle": 0.08, "angular_velocity": 0.2}
        )
        snapshot = snapshot_game(game)
        valid, reason = validate_resume(snapshot)
        assert valid, reason
    
        restored = Game(level_number=14)
        restore_game(restored, snapshot)
>       assert restored.puzzle.floe_motion["middle-floe"] == game.puzzle.floe_motion["middle-floe"]
E       AssertionError: assert {'x': 2200, '...vy': 0.0, ...} == {'x': 2380.0,...y': -3.0, ...}
E         
E         Differing items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mvx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m0.0#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m != #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mvx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m42.0#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33my#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m345#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m != #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33my#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m350.0#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2200#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m != #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mx#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2380.0#x1B[3...
E         
E         ...Full output truncated, use '-vv' to show

tests\test_level_fourteen.py:118: AssertionError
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

tests\test_level_nineteen.py:417: AssertionError
```

### FAILED: tests.test_level_seven :: test_level_seven_authored_trench_layout_and_campaign_identity

- Where: `tests.test_level_seven`
- Message: AssertionError: assert 'level-01' == 'level-07'

```
def test_level_seven_authored_trench_layout_and_campaign_identity():
        level = create_campaign_level(7)
    
>       assert level.id == "level-07"
E       AssertionError: assert 'level-01' == 'level-07'
E         
E         #x1B[0m#x1B[91m- level-07#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         ?        ^#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ level-01#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         ?        ^#x1B[90m#x1B[39;49;00m

tests\test_level_seven.py:15: AssertionError
```

### FAILED: tests.test_level_seven :: test_memory_recording_buffer_is_bounded_to_four_pulses

- Where: `tests.test_level_seven`
- Message: assert 2300.0 == 2333 ± 0.002333

```
def test_memory_recording_buffer_is_bounded_to_four_pulses():
        puzzle = LevelSevenPuzzle()
    
        for x in (2100, 2200, 2300, 2400, 2500, 2600):
            puzzle.sonar(player_at(x, 315))
    
        assert puzzle.recording_count == 4
>       assert puzzle.recordings[0]["origin"][0] == pytest.approx(2333)
E       assert 2300.0 == 2333 ± 0.002333
E         
E         comparison failed
E         Obtained: 2300.0
E         Expected: 2333 ± 0.002333

tests\test_level_seven.py:112: AssertionError
```

### FAILED: tests.test_level_seven :: test_game_composes_level_seven_with_the_echo_caverns_puzzle

- Where: `tests.test_level_seven`
- Message: KeyError: 'bubble-vent'

```
def test_game_composes_level_seven_with_the_echo_caverns_puzzle():
        from orca_game.game import Game
    
>       game = Game(level_number=7)
               ^^^^^^^^^^^^^^^^^^^^

tests\test_level_seven.py:119: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48E10>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.re
```

### FAILED: tests.test_level_seven :: test_partner_sonar_is_attributed_as_player_two_in_game_runtime

- Where: `tests.test_level_seven`
- Message: KeyError: 'bubble-vent'

```
def test_partner_sonar_is_attributed_as_player_two_in_game_runtime():
        from orca_game.game import Game
    
>       game = Game(level_number=7, coop=True)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_level_seven.py:175: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48B90>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                   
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

tests\test_level_six.py:92: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x000001ECEEB48910>
predicate = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x000001ECF0B75440>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x000001ECF0B75440>()

tests\test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_six :: test_colossus_sanctuary_powers_the_prism_and_all_required_systems

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_colossus_sanctuary_powers_the_prism_and_all_required_systems():
        puzzle = LevelSixPuzzle()
    
>       _complete_sanctuary(puzzle)

tests\test_level_six.py:99: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x000001ECEEB48A50>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B756C0>, frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B756C0>()

tests\test_level_six.py:23: AssertionError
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

tests\test_level_six.py:126: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x000001ECEE865940>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B75DA0>, frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B75DA0>()

tests\test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_six :: test_campaign_level_seven_is_connected_to_its_authored_runtime

- Where: `tests.test_level_six`
- Message: KeyError: 'bubble-vent'

```
def test_campaign_level_seven_is_connected_to_its_authored_runtime():
        from orca_game.level_seven import LevelSevenPuzzle
    
        level = create_campaign_level(7)
>       game = Game(level_number=7)
               ^^^^^^^^^^^^^^^^^^^^

tests\test_level_six.py:165: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48550>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not bloc
```

### FAILED: tests.test_level_six :: test_completing_level_six_and_entering_arena_spawns_ruin_colossus

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_completing_level_six_and_entering_arena_spawns_ruin_colossus():
        game = Game(level_number=6)
>       _complete_sanctuary(game.puzzle)

tests\test_level_six.py:173: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x000001ECEED7C7C0>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B77C40>, frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B77C40>()

tests\test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_six :: test_game_sonar_opens_ruin_colossus_weak_point_window

- Where: `tests.test_level_six`
- Message: AssertionError: movable core did not reach its cradle

```
def test_game_sonar_opens_ruin_colossus_weak_point_window():
        game = Game(level_number=6)
>       _complete_sanctuary(game.puzzle)

tests\test_level_six.py:186: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
tests\test_level_six.py:32: in _complete_sanctuary
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x000001ECEE721550>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B77D80>, frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x000001ECF0B77D80>()

tests\test_level_six.py:23: AssertionError
```

### FAILED: tests.test_level_sixteen :: test_basin_buoyancy_and_sponge_pressure_field_apply_to_player

- Where: `tests.test_level_sixteen`
- Message: assert 3.1062869857654634 < 0

```
def test_basin_buoyancy_and_sponge_pressure_field_apply_to_player():
        puzzle = LevelSixteenPuzzle()
        basin_player = Player(x=1000, y=330)
    
        puzzle.interact(at(700, 340))
        advance(puzzle, 0.5, basin_player)
        assert puzzle.water_surface_y < 395
>       assert basin_player.vy < 0
E       assert 3.1062869857654634 < 0
E        +  where 3.1062869857654634 = Player(x=1066.6134975921325, y=341.20963242602625, base_width=66.0, base_height=43.0, vx=304.6536796959221, vy=3.10628...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).vy

tests\test_level_sixteen.py:96: AssertionError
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
E        +  where -72.69009412604414 = <orca_game.level_sixteen.LevelSixteenPuzzle object at 0x000001ECEEA4B790>.core_vx

tests\test_level_sixteen.py:163: AssertionError
```

### FAILED: tests.test_level_three_gameplay :: test_coral_warden_projectile_uses_lives_and_bubble_protection

- Where: `tests.test_level_three_gameplay`
- Message: AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

```
def test_coral_warden_projectile_uses_lives_and_bubble_protection():
        game = Game(level_number=3)
        for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
            game.puzzle.states[device_id] = True
    
        game.player.invulnerability_seconds = 0
        game.player.protection_hits = 1
        game.player.active_power_up = "bubble-shell"
        game.bosses.spawn("coral-warden", "easy", game.boss_arena)
        game.bosses.projectiles.append(
            BossProjectile(
                x=game.player.center_x,
                y=game.player.center_y,
                vx=0,
                vy=0,
                damage=2,
                gravity=0,
                colour=(255, 112, 67),
            )
        )
    
>       game.update(1 / 60)

tests\test_level_three_gameplay.py:123: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:302: in update
    self._step(step)
orca_game\game.py:349: in _step
    self.puzzle.update(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.puzzle.LevelThreePuzzle object at 0x000001ECEE8648A0>, delta_time = 0.016666666666666666

    def update(self, delta_time: float) -> None:
>       self.boss_window_ms = max(0.0, self.boss_window_ms - max(0.0, delta_time) * 1000.0)
                                       ^^^^^^^^^^^^^^^^^^^
E       AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

orca_game\puzzle.py:474: AttributeError
```

### FAILED: tests.test_level_three_gameplay :: test_game_requires_sonar_exposure_before_coral_warden_takes_seedshot_damage

- Where: `tests.test_level_three_gameplay`
- Message: AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

```
def test_game_requires_sonar_exposure_before_coral_warden_takes_seedshot_damage():
        game = Game(level_number=3)
        for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
            game.puzzle.states[device_id] = True
        game.player.x = 3_300
        game._start_boss_if_ready()
        boss = game.bosses.boss
        assert boss is not None
    
        blocked_shot = Projectile(boss.center_x, boss.center_y, 0)
        game.projectiles.append(blocked_shot)
>       game._step(1 / 60)

tests\test_level_three_gameplay.py:143: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:349: in _step
    self.puzzle.update(dt)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.puzzle.LevelThreePuzzle object at 0x000001ECEE7CA690>, delta_time = 0.016666666666666666

    def update(self, delta_time: float) -> None:
>       self.boss_window_ms = max(0.0, self.boss_window_ms - max(0.0, delta_time) * 1000.0)
                                       ^^^^^^^^^^^^^^^^^^^
E       AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

orca_game\puzzle.py:474: AttributeError
```

### FAILED: tests.test_level_three_puzzle :: test_sonar_exposes_coral_warden_core_for_authored_2200_milliseconds

- Where: `tests.test_level_three_puzzle`
- Message: AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

```
def test_sonar_exposes_coral_warden_core_for_authored_2200_milliseconds():
        puzzle = LevelThreePuzzle()
        for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
            puzzle.states[device_id] = True
    
>       assert not puzzle.is_boss_vulnerable()
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_level_three_puzzle.py:87: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.puzzle.LevelThreePuzzle object at 0x000001ECEE7C95B0>

    def is_boss_vulnerable(self) -> bool:
>       return self.boss_window_ms > 0.0
               ^^^^^^^^^^^^^^^^^^^
E       AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

orca_game\puzzle.py:477: AttributeError
```

### FAILED: tests.test_level_three_puzzle :: test_incomplete_reef_puzzle_does_not_expose_the_guardian_core

- Where: `tests.test_level_three_puzzle`
- Message: AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

```
def test_incomplete_reef_puzzle_does_not_expose_the_guardian_core():
        puzzle = LevelThreePuzzle()
        puzzle.sonar(player_at(4500, 340))
    
>       assert not puzzle.is_boss_vulnerable()
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_level_three_puzzle.py:106: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.puzzle.LevelThreePuzzle object at 0x000001ECEE7CBBF0>

    def is_boss_vulnerable(self) -> bool:
>       return self.boss_window_ms > 0.0
               ^^^^^^^^^^^^^^^^^^^
E       AttributeError: 'LevelThreePuzzle' object has no attribute 'boss_window_ms'

orca_game\puzzle.py:477: AttributeError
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

tests\test_level_twelve.py:94: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_ragnarok_puzzle_orders_runes_root_anchor_wheel_and_aurora_seal

- Where: `tests.test_level_twenty_one`
- Message: IndexError: tuple index out of range

```
def test_ragnarok_puzzle_orders_runes_root_anchor_wheel_and_aurora_seal():
        puzzle = LevelTwentyOnePuzzle()
        assert puzzle.progress == (0, len(LEVEL_TWENTY_ONE_REQUIRED))
    
        puzzle.interact(at(700, 335))
        puzzle.interact(at(1500, 335))
        assert puzzle.states["fjord-rune-a"] is True
        assert puzzle.states["fjord-rune-b"] is True
        assert "fjord-rune-c" not in puzzle.revealed
    
        puzzle.sonar(at(2500, 335))
        assert "fjord-rune-c" in puzzle.revealed
        puzzle.interact(at(2500, 335))
        puzzle.interact(at(2750, 330))
        puzzle.interact(at(2850, 340))
        assert puzzle.states["fjord-rune-c"] is True
        assert puzzle.states["ragnarok-gravity-anchor"] == 1
        assert puzzle.states["root-valve"] is True
    
        for _ in range(20):
>           puzzle.update_environment(at(3150, 345), 0.1)

tests\test_level_twenty_one.py:64: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.level_twenty_one.LevelTwentyOnePuzzle object at 0x000001ECEED806E0>
player = Player(x=3117, y=323.5, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, j...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)
delta_time = 0.1

    def update_environment(self, player: Player | tuple[Player, ...], delta_time: float) -> None:
        if not self.states["root-valve"]:
            return
        actors = player if isinstance(player, (tuple, list)) else (player,)
        dt = max(0.0, min(float(delta_time), 0.1))
        # The movable World Root is shared puzzle state and advances once.
        if self.states["ragnarok-gravity-anchor"] == 1:
            self.root_anchor_x = min(
                ROOT_ANCHOR_TARGET_X,
>               self.root_anchor_x + ROOT_GRAVITY_FIELD[4] * dt,
                                     ^^^^^^^^^^^^^^^^^^^^^
            )
E           IndexError: tuple index out of range

orca_game\level_twenty_one.py:305: IndexError
```

### FAILED: tests.test_level_twenty_one :: test_sanctum_current_gravity_beam_and_frost_jotunn_weakness_window

- Where: `tests.test_level_twenty_one`
- Message: IndexError: tuple index out of range

```
def test_sanctum_current_gravity_beam_and_frost_jotunn_weakness_window():
        puzzle = LevelTwentyOnePuzzle()
        player = Player(x=3000, y=300)
        puzzle.update_currents(player)
        assert player.current_flow_x == 0
    
        puzzle.states["root-valve"] = True
        puzzle.update_currents(player)
        assert player.current_flow_x == 105
    
        gravity_player = Player(x=3000, y=300)
        puzzle.states["ragnarok-gravity-anchor"] = 1
        before = gravity_player.vx
>       puzzle.update_environment(gravity_player, 0.1)

tests\test_level_twenty_one.py:93: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.level_twenty_one.LevelTwentyOnePuzzle object at 0x000001ECEE6EB610>
player = Player(x=3000, y=300, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jum...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False)
delta_time = 0.1

    def update_environment(self, player: Player | tuple[Player, ...], delta_time: float) -> None:
        if not self.states["root-valve"]:
            return
        actors = player if isinstance(player, (tuple, list)) else (player,)
        dt = max(0.0, min(float(delta_time), 0.1))
        # The movable World Root is shared puzzle state and advances once.
        if self.states["ragnarok-gravity-anchor"] == 1:
            self.root_anchor_x = min(
                ROOT_ANCHOR_TARGET_X,
>               self.root_anchor_x + ROOT_GRAVITY_FIELD[4] * dt,
                                     ^^^^^^^^^^^^^^^^^^^^^
            )
E           IndexError: tuple index out of range

orca_game\level_twenty_one.py:305: IndexError
```

### FAILED: tests.test_level_twenty_one :: test_solo_fallback_is_ignored_in_coop_and_activates_when_only_one_slot_remains

- Where: `tests.test_level_twenty_one`
- Message: assert True is False

```
def test_solo_fallback_is_ignored_in_coop_and_activates_when_only_one_slot_remains():
        puzzle = LevelTwentyOnePuzzle()
        coop_player = at(3750, 330)
        partner = at(4000, 330)
        puzzle.update(1 / 60, coop_player, partner)
    
        puzzle.interact(at(3875, 245))
        assert puzzle.solo_release_used
>       assert puzzle.states["sanctum-duet-cache"] is False
E       assert True is False

tests\test_level_twenty_one.py:155: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_coop_fallback_waits_for_the_first_active_slot_count

- Where: `tests.test_level_twenty_one`
- Message: assert True is False

```
def test_coop_fallback_waits_for_the_first_active_slot_count():
        puzzle = LevelTwentyOnePuzzle()
        puzzle.interact(at(3875, 245))
    
        assert puzzle.solo_release_used
        assert puzzle.states["sanctum-duet-cache"] is False
    
        dawn_diver = at(3750, 330)
        dusk_diver = at(4000, 330)
        puzzle.update(1 / 60, dawn_diver, dusk_diver)
>       assert puzzle.states["sanctum-duet-cache"] is False
E       assert True is False

tests\test_level_twenty_one.py:196: AssertionError
```

### FAILED: tests.test_level_twenty_one :: test_ragnarok_gravity_affects_both_divers_but_advances_world_root_once

- Where: `tests.test_level_twenty_one`
- Message: IndexError: tuple index out of range

```
def test_ragnarok_gravity_affects_both_divers_but_advances_world_root_once():
        puzzle = LevelTwentyOnePuzzle()
        puzzle.states["root-valve"] = True
        puzzle.states["ragnarok-gravity-anchor"] = 1
        player_one = Player(x=3000, y=300)
        player_two = Player(x=3000, y=300)
        before_root = puzzle.root_anchor_x
    
>       puzzle.update_environment((player_one, player_two), 0.1)

tests\test_level_twenty_one.py:263: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.level_twenty_one.LevelTwentyOnePuzzle object at 0x000001ECEECAAC10>
player = (Player(x=3000, y=300, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, ju....0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False))
delta_time = 0.1

    def update_environment(self, player: Player | tuple[Player, ...], delta_time: float) -> None:
        if not self.states["root-valve"]:
            return
        actors = player if isinstance(player, (tuple, list)) else (player,)
        dt = max(0.0, min(float(delta_time), 0.1))
        # The movable World Root is shared puzzle state and advances once.
        if self.states["ragnarok-gravity-anchor"] == 1:
            self.root_anchor_x = min(
                ROOT_ANCHOR_TARGET_X,
>               self.root_anchor_x + ROOT_GRAVITY_FIELD[4] * dt,
                                     ^^^^^^^^^^^^^^^^^^^^^
            )
E           IndexError: tuple index out of range

orca_game\level_twenty_one.py:305: IndexError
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

tests\test_level_two_gameplay.py:148: AssertionError
```

### FAILED: tests.test_physics :: test_one_way_platform_stops_downward_swimming

- Where: `tests.test_physics`
- Message: assert 671.0000000000002 == 390 ± 3.9e-04

```
def test_one_way_platform_stops_downward_swimming():
        player = Player(x=100, y=300)
        platform = Platform(80, 390, 180, 18, one_way=True)
        physics = SwimPhysics()
        controls = Controls({"down"})
    
        for _ in range(90):
            physics.update(player, 1 / 60, controls)
    
>       assert player.y + player.height == pytest.approx(platform.y)
E       assert 671.0000000000002 == 390 ± 3.9e-04
E         
E         comparison failed
E         Obtained: 671.0000000000002
E         Expected: 390 ± 3.9e-04

tests\test_physics.py:67: AssertionError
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
E         
E         #x1B[0m#x1B[91m- worlds#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ atlas#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_presentation.py:15: AssertionError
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
E        +  where False = <orca_game.game.Game object at 0x000001ECEEB48550>.is_bonus

tests\test_presentation.py:35: AssertionError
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
>       assert target.echo_cleared == {1, 4, 7}
E       assert {1, 2, 3, 4, 5, 6, ...} == {1, 4, 7}
E         
E         Extra items in the left set:
E         #x1B[0m#x1B[94m2#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m3#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m5#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[0m#x1B[94m6#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_presentation.py:85: AssertionError
```

### FAILED: tests.test_presentation :: test_tide_trial_menu_starts_a_generated_realm_challenge

- Where: `tests.test_presentation`
- Message: KeyError: 'level'

```
def test_tide_trial_menu_starts_a_generated_realm_challenge():
        pygame.init()
        ui = Presentation()
        ui.mode = "title"
        ui.handle_event(key(pygame.K_t))
        assert ui.mode == "tides"
>       game = ui.handle_event(key(pygame.K_RETURN))
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_presentation.py:129: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\presentation.py:431: in handle_event
    return self._start_tide_trial()
           ^^^^^^^^^^^^^^^^^^^^^^^^
orca_game\presentation.py:234: in _start_tide_trial
    game = Game(tide_trial=trial, difficulty=self.difficulty, coop=self.options["local_coop"])
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB496D0>, level_number = 1, difficulty = 'easy', bonus_stage = None
coop = False, tide_trial = {'id': 'tide-1hv3rb9-E', 'date': '2026-12-10', 'seed': 3256950789, 'tier': 'easy', ...}

    def __init__(self, level_number: int = 1, difficulty: str = "easy", *, bonus_stage: int | None = None, coop: bool = False, tide_trial: dict | None = None) -> None:
        self.is_tide_trial = tide_trial is not None
        self.tide_trial = dict(tide_trial) if tide_trial is not None else None
        if tide_trial is not None:
>           level_number = int(tide_trial["realm"]["level"])
                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E           KeyError: 'level'

orca_game\game.py:55: KeyError
```

### FAILED: tests.test_presentation :: test_tide_trial_victory_records_best_time

- Where: `tests.test_presentation`
- Message: KeyError: 'level'

```
def test_tide_trial_victory_records_best_time():
        pygame.init()
        ui = Presentation()
>       game = ui._start_tide_trial()
               ^^^^^^^^^^^^^^^^^^^^^^

tests\test_presentation.py:141: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\presentation.py:234: in _start_tide_trial
    game = Game(tide_trial=trial, difficulty=self.difficulty, coop=self.options["local_coop"])
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48A50>, level_number = 1, difficulty = 'easy', bonus_stage = None
coop = False, tide_trial = {'id': 'tide-1hv3rb9-E', 'date': '2026-12-10', 'seed': 3256950789, 'tier': 'easy', ...}

    def __init__(self, level_number: int = 1, difficulty: str = "easy", *, bonus_stage: int | None = None, coop: bool = False, tide_trial: dict | None = None) -> None:
        self.is_tide_trial = tide_trial is not None
        self.tide_trial = dict(tide_trial) if tide_trial is not None else None
        if tide_trial is not None:
>           level_number = int(tide_trial["realm"]["level"])
                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E           KeyError: 'level'

orca_game\game.py:55: KeyError
```

### FAILED: tests.test_puzzle :: test_level_two_pearl_shell_cannot_move_until_crosscurrent_is_awake

- Where: `tests.test_puzzle`
- Message: assert 0 == 1

```
def test_level_two_pearl_shell_cannot_move_until_crosscurrent_is_awake():
        from orca_game.puzzle import LevelTwoPuzzle
    
        puzzle = LevelTwoPuzzle()
        player = Player(x=2870 - 33, y=430 - 21)
    
        blocked = puzzle.nearest(player)
        assert blocked is not None
        assert blocked.id == "garden-shell-weight"
        assert "crosscurrent anemone" in puzzle.interact(player).lower()
        assert puzzle.shell_position == 0
    
        puzzle.states["crosscurrent-anemone"] = True
        puzzle.sequence_index = 2
        device = puzzle.nearest(player)
        assert device is not None
        assert device.id == "garden-shell-weight"
    
        puzzle.interact(player)
>       assert puzzle.shell_position == 1
E       assert 0 == 1
E        +  where 0 = <orca_game.puzzle.LevelTwoPuzzle object at 0x000001ECEE83DD60>.shell_position

tests\test_puzzle.py:128: AssertionError
```

### FAILED: tests.test_resume_data :: test_level_seven_acoustic_recordings_and_inflight_playback_resume

- Where: `tests.test_resume_data`
- Message: KeyError: 'bubble-vent'

```
def test_level_seven_acoustic_recordings_and_inflight_playback_resume():
>       source = Game(7)
                 ^^^^^^^

tests\test_resume_data.py:83: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB491D0>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.remove(platform)
            return
        if self.world.number
```

### FAILED: tests.test_resume_data :: test_level_seven_acoustic_resume_rejects_invalid_recording_data

- Where: `tests.test_resume_data`
- Message: KeyError: 'bubble-vent'

```
def test_level_seven_acoustic_resume_rejects_invalid_recording_data():
>       snapshot = snapshot_game(Game(7))
                                 ^^^^^^^

tests\test_resume_data.py:117: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48550>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.remove(platform)
            ret
```

### FAILED: tests.test_resume_data :: test_guardian_resume_rejects_boss_for_different_campaign_level

- Where: `tests.test_resume_data`
- Message: AssertionError: assert 'campaign level' in 'invalid guardian resume state.'

```
def test_guardian_resume_rejects_boss_for_different_campaign_level():
        source = Game(3)
        source.bosses.spawn("coral-warden", "easy", source.boss_arena)
        source.boss_started = True
        snapshot = snapshot_game(source)
        snapshot["encounters"]["bosses"]["boss"]["id"] = "ruin-colossus"
    
        valid, reason = validate_resume(snapshot)
    
        assert not valid
>       assert "campaign level" in reason.lower()
E       AssertionError: assert 'campaign level' in 'invalid guardian resume state.'
E        +  where 'invalid guardian resume state.' = <built-in method lower of str object at 0x000001ECEE709020>()
E        +    where <built-in method lower of str object at 0x000001ECEE709020> = 'Invalid guardian resume state.'.lower

tests\test_resume_data.py:251: AssertionError
```

### FAILED: tests.test_resume_data :: test_level_seven_cache_reveal_countdown_round_trips_and_audio_is_not_replayed

- Where: `tests.test_resume_data`
- Message: KeyError: 'bubble-vent'

```
def test_level_seven_cache_reveal_countdown_round_trips_and_audio_is_not_replayed():
>       source = Game(7)
                 ^^^^^^^

tests\test_resume_data.py:256: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB49810>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.remove(platform)
            return
        if self
```

### FAILED: tests.test_resume_data :: test_level_seven_resume_rejects_malformed_nested_wave_and_echo_trace

- Where: `tests.test_resume_data`
- Message: KeyError: 'bubble-vent'

```
def test_level_seven_resume_rejects_malformed_nested_wave_and_echo_trace():
>       source = Game(7)
                 ^^^^^^^

tests\test_resume_data.py:287: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48A50>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.remove(platform)
            return
        if self.world.nu
```

### FAILED: tests.test_resume_data :: test_level_seven_resume_payload_is_detached_from_live_nested_mutations

- Where: `tests.test_resume_data`
- Message: KeyError: 'bubble-vent'

```
def test_level_seven_resume_payload_is_detached_from_live_nested_mutations():
>       source = Game(7)
                 ^^^^^^^

tests\test_resume_data.py:311: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\game.py:236: in __init__
    self._sync_puzzle_geometry()
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48190>

    def _sync_puzzle_geometry(self) -> None:
        if self.is_bonus:
            return
        if self.world.number == 14:
            for floe in FLOES:
                old_platform = self._ice_floe_platforms[floe.id]
                if old_platform in self.active_platforms:
                    self.active_platforms.remove(old_platform)
                x, y, angle = self.puzzle.floe_transform(floe.id)
                surface_x = x - math.sin(angle) * floe.height / 2
                surface_y = y + math.cos(angle) * floe.height / 2
                platform = Platform(
                    surface_x - floe.width / 2,
                    surface_y,
                    floe.width,
                    16,
                    True,
                    "platform-" + floe.id,
                    angle=angle,
                )
                self._ice_floe_platforms[floe.id] = platform
                self.active_platforms.append(platform)
            return
        if self.world.number == 19:
            gate_present = self._norns_gate in self.active_platforms
            gate_blocked = not self.puzzle.states["shade-memory-plate"]
            if gate_blocked and not gate_present:
                self.active_platforms.append(self._norns_gate)
            elif not gate_blocked and gate_present:
                self.active_platforms.remove(self._norns_gate)
            return
        if self.world.number == 10:
            for field_id, platform in self._kelp_gate_platforms.items():
                blocked = self.puzzle.gate_blocked(field_id)
                present = platform in self.active_platforms
                if blocked and not present:
                    self.active_platforms.append(platform)
                elif not blocked and present:
                    self.active_platforms.remove(platform)
            return
        if self.world.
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
E            +  where '\nFox sprite sheet (classic) — 4 columns by 6 rows, 384 by 256 pixels per frame\nTransparent side-facing fox characte...\n        \n        \n        \n        \n        \n        \n        \n        \n        \n      \n      \n    \n  \n' = <built-in method join of str object at 0x00007FFFB8B5C6C0>(<_elementtree._element_iterator object at 0x000001ECF0BD7470>)
E            +    where <built-in method join of str object at 0x00007FFFB8B5C6C0> = ''.join
E            +    and   <_elementtree._element_iterator object at 0x000001ECF0BD7470> = <built-in method itertext of xml.etree.ElementTree.Element object at 0x000001ECF0EF4540>()
E            +      where <built-in method itertext of xml.etree.ElementTree.Element object at 0x000001ECF0EF4540> = <Element '{http://www.w3.org/2000/svg}svg' at 0x000001ECF0EF4540>.itertext

tests\test_sprites.py:33: AssertionError
```

### FAILED: tests.test_tide_trials :: test_generated_trials_are_solver_valid_and_runtime_executable_for_many_seeds[hard]

- Where: `tests.test_tide_trials`
- Message: AssertionError: assert 4 in (3, 9)

```
tier = 'hard'

    @pytest.mark.parametrize("tier", TIERS)
    def test_generated_trials_are_solver_valid_and_runtime_executable_for_many_seeds(tier):
        for seed in range(64):
            trial = generate_tide_trial(tier, seed=seed)
            assert validate_tide_trial(trial) == (True, "")
            puzzle = TideTrialPuzzle(trial, 1000)
            by_id = {device.id: device for device in puzzle.devices}
            actions = solve_tide_trial(trial)
            for action in actions:
                if action["type"] == "push":
                    push_core_to(puzzle, action["targetState"])
                else:
                    device = by_id[action["deviceId"]]
                    puzzle.interact(diver_at(device.x, device.y))
            assert puzzle.completed, (tier, seed, puzzle.states)
            replay = replay_tide_trial_solution(trial, actions)
            assert replay["solved"], (tier, seed, replay["states"])
            assert trial["solution"]["verified"] is True
            assert trial["solution"]["replayed"] is True
            assert trial["solution"]["length"] == len(actions)
>           assert len(actions) in ((2, 5) if tier == "easy" else (3, 7) if tier == "medium" else (3, 9))
E           AssertionError: assert 4 in (3, 9)
E            +  where 4 = len([{'type': 'push', 'deviceId': 'echo-core', 'targetState': 1}, {'type': 'push', 'deviceId': 'echo-core', 'targetState': 2}, {'type': 'interact', 'deviceId': 'echo-switch'}, {'type': 'interact', 'deviceId': 'echo-gate'}])

tests\test_tide_trials.py:130: AssertionError
```

### FAILED: tests.test_tide_trials :: test_playable_trial_uses_source_arena_and_scaled_device_coordinates

- Where: `tests.test_tide_trials`
- Message: KeyError: 'level'

```
def test_playable_trial_uses_source_arena_and_scaled_device_coordinates():
        trial = generate_tide_trial("hard", seed=20261209)
>       game = Game(tide_trial=trial)
               ^^^^^^^^^^^^^^^^^^^^^^

tests\test_tide_trials.py:236: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.game.Game object at 0x000001ECEEB48CD0>, level_number = 1, difficulty = 'easy', bonus_stage = None
coop = False, tide_trial = {'id': 'tide-c29nd-H', 'date': None, 'seed': 20261209, 'tier': 'hard', ...}

    def __init__(self, level_number: int = 1, difficulty: str = "easy", *, bonus_stage: int | None = None, coop: bool = False, tide_trial: dict | None = None) -> None:
        self.is_tide_trial = tide_trial is not None
        self.tide_trial = dict(tide_trial) if tide_trial is not None else None
        if tide_trial is not None:
>           level_number = int(tide_trial["realm"]["level"])
                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E           KeyError: 'level'

orca_game\game.py:55: KeyError
```

### FAILED: tests.test_world_map :: test_atlas_hit_targets_match_rendered_positions_at_multiple_sizes

- Where: `tests.test_world_map`
- Message: assert None == 5

```
def test_atlas_hit_targets_match_rendered_positions_at_multiple_sizes():
        for size in ((640, 480), (960, 540), (1280, 720)):
            rect = pygame.Rect(round(size[0] * MAP_RECT[0]), round(size[1] * MAP_RECT[1]),
                               round(size[0] * MAP_RECT[2]), round(size[1] * MAP_RECT[3]))
            unlocked = {1, 2, 3, 4, 5}
            for level in unlocked:
>               assert hit_test_world_map(level_position(level, rect), size, {1, 2, 3}) == level
E               assert None == 5
E                +  where None = hit_test_world_map((323, 153), (640, 480), {1, 2, 3})
E                +    where (323, 153) = level_position(5, Rect(35, 91, 570, 288))

tests\test_world_map.py:46: AssertionError
```

## Slowest tests

- 0.97s  tests.test_audio :: test_stage_music_is_selected_for_campaign_echo_and_convergence
- 0.45s  tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames
- 0.42s  tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character
- 0.35s  tests.test_presentation :: test_new_game_receives_saved_player_specific_keyboard_maps
- 0.35s  tests.test_presentation :: test_victory_effects_render_and_reduced_motion_skips_them

