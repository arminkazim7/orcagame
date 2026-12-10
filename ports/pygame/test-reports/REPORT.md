# Orca Adventure Pygame port test report

- Generated: 2026-12-10T10:21:29+00:00
- Commit: `fc9119b27372b5f3db9111eca3ce8bb1a1ad7c52` (`main`)
- Commit subject: Merge pull request #115 from testuserforme123777-byte/fix/pygame-test-regressions-batch-1
- Total: 629  ·  passed 579  ·  failed 50  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (50)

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

tests/test_bonus_runtime.py:34: AssertionError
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

tests/test_bonus_runtime.py:80: AssertionError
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
E        +  where False = <orca_game.bonus_runtime.EchoPuzzle object at 0x7daee8e9aae0>.phase_active

tests/test_bonus_runtime.py:203: AssertionError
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
E        +  where False = <orca_game.bonus_runtime.EchoPuzzle object at 0x7daee8e9bd40>.completed

tests/test_bonus_runtime.py:225: AssertionError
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

tests/test_bonus_runtime.py:269: AssertionError
```

### FAILED: tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames

- Where: `tests.test_boss_sprite_loading`
- Message: AssertionError: Could not load coral-warden sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/bosses/coral-warden/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
pygame_surface = None

    def test_original_coral_warden_svg_rasterizes_to_24_frames(pygame_surface):
        sheets = BossSpriteSheets()
>       assert sheets.ready("coral-warden"), sheets.error_for("coral-warden")
E       AssertionError: Could not load coral-warden sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/bosses/coral-warden/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method BossSpriteSheets.ready of <orca_game.boss_sprites.BossSpriteSheets object at 0x7daee8e9d1c0>>('coral-warden')
E        +    where <bound method BossSpriteSheets.ready of <orca_game.boss_sprites.BossSpriteSheets object at 0x7daee8e9d1c0>> = <orca_game.boss_sprites.BossSpriteSheets object at 0x7daee8e9d1c0>.ready

tests/test_boss_sprite_loading.py:28: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[orca]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original orca sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/orca/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'orca', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original orca sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/orca/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8ea02c0>>('orca')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8ea02c0>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8ea02c0>.ready

tests/test_character_sprite_loading.py:30: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[raccoon]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original raccoon sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/raccoon/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'raccoon', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original raccoon sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/raccoon/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e06510>>('raccoon')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e06510>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e06510>.ready

tests/test_character_sprite_loading.py:30: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[octopus]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original octopus sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/octopus/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'octopus', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original octopus sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/octopus/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e9cfb0>>('octopus')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e9cfb0>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e9cfb0>.ready

tests/test_character_sprite_loading.py:30: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[fox]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original fox sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/fox/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'fox', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original fox sprite sheet from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/characters/fox/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8ddc9b0>>('fox')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8ddc9b0>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8ddc9b0>.ready

tests/test_character_sprite_loading.py:30: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels

- Where: `tests.test_character_sprite_loading`
- Message: assert False

```
pygame_surface = None

    def test_all_original_character_sheets_draw_visible_art_pixels(pygame_surface):
        from orca_game.models import Player
    
        sheets = CharacterSpriteSheets()
        for character in SUPPORTED_CHARACTERS:
            target = pygame.Surface((180, 130), pygame.SRCALPHA)
            player = Player(character_type=character)
>           assert sheets.draw(
                target,
                player,
                screen_x=50,
                screen_y=40,
                animation_time=0.25,
            )
E           assert False
E            +  where False = <bound method CharacterSpriteSheets.draw of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e08da0>>(<Surface(180x130x32 SW)>, Player(x=80.0, y=300.0, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, j...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False), screen_x=50, screen_y=40, animation_time=0.25)
E            +    where <bound method CharacterSpriteSheets.draw of <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e08da0>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7daee8e08da0>.draw

tests/test_character_sprite_loading.py:44: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[walker]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load walker sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/walker/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'walker', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load walker sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/walker/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e98740>>('walker')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e98740>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e98740>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[flyer]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load flyer sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/flyer/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'flyer', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load flyer sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/flyer/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8dfd340>>('flyer')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8dfd340>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8dfd340>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[shooter]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load shooter sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/shooter/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'shooter', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load shooter sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/shooter/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ed3440>>('shooter')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ed3440>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ed3440>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[angelfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load angelfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/angelfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'angelfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load angelfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/angelfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df6d80>>('angelfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df6d80>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df6d80>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[clownfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load clownfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/clownfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'clownfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load clownfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/clownfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e07da0>>('clownfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e07da0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e07da0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[piranha]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load piranha sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/piranha/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'piranha', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load piranha sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/piranha/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e082f0>>('piranha')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e082f0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e082f0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[swordfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load swordfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/swordfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'swordfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load swordfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/swordfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df7ef0>>('swordfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df7ef0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df7ef0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[barracuda]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load barracuda sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/barracuda/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'barracuda', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load barracuda sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/barracuda/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df2690>>('barracuda')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df2690>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df2690>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[razorfin]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load razorfin sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/razorfin/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'razorfin', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load razorfin sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/razorfin/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e07d10>>('razorfin')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e07d10>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e07d10>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[lionfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load lionfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/lionfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'lionfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load lionfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/lionfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e09b20>>('lionfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e09b20>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8e09b20>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[lanternfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load lanternfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/lanternfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'lanternfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load lanternfish sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/lanternfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df63c0>>('lanternfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df63c0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df63c0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[electricRay]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load electricRay sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/electricRay/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'electricRay', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load electricRay sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/electricRay/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df3470>>('electricRay')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df3470>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8df3470>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[undertowEel]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load undertowEel sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/undertowEel/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'undertowEel', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load undertowEel sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/undertowEel/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ea9a60>>('undertowEel')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ea9a60>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ea9a60>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[bubbleMine]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load bubbleMine sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/bubbleMine/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'bubbleMine', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load bubbleMine sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/bubbleMine/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ed0c50>>('bubbleMine')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ed0c50>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8ed0c50>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[frostWisp]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load frostWisp sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/frostWisp/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'frostWisp', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load frostWisp sprites from /home/ubuntu/Downloads/orcagame/ports/pygame/assets/enemies/frostWisp/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8dfedb0>>('frostWisp')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8dfedb0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7daee8dfedb0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_environment :: test_breath_system_applies_grace_then_damage_and_resets_outside_zone

- Where: `tests.test_environment`
- Message: assert True is False

```
def test_breath_system_applies_grace_then_damage_and_resets_outside_zone():
        system = BreathSystem(
            zone=(0, 0, 500, 500),
            pockets=(),
            max_air=4,
            drain_per_second=4,
            grace_seconds=0.1,
            damage_interval_seconds=0.1,
        )
        diver = Player(x=30, y=100)
    
        result = system.update(diver, 1.0)
        assert result["air"] == 0
        assert result["warning_started"] is True
        assert result["damage"] is False
>       assert system.update(diver, 0.1)["damage"] is False
E       assert True is False

tests/test_environment.py:55: AssertionError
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
E        +  where 'Ring the amber, teal and violet spore bells in order, align the crosswind fan, fold the mooncap frond, then command t...e to wake the central bloom. Activate the garden lure to attract the glowfish; hold and release E at the spore anchor.' = <orca_game.game.Game object at 0x7daee8df6930>.status_message

tests/test_level_eleven.py:136: AssertionError
```

### FAILED: tests.test_level_fifteen :: test_ice_leviathan_station_requires_recovery_and_respects_cooldown

- Where: `tests.test_level_fifteen`
- Message: assert not True

```
def test_ice_leviathan_station_requires_recovery_and_respects_cooldown():
        puzzle = LevelFifteenPuzzle()
        solve_beacons_and_wheel(puzzle)
        puzzle.sonar(at(4250, 330))
        puzzle.interact(at(4250, 330))
        station_player = at(4480, 330)
    
        puzzle.sonar(station_player)
>       assert not puzzle.is_boss_vulnerable()
E       assert not True
E        +  where True = <bound method LevelFifteenPuzzle.is_boss_vulnerable of <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x7daee8df6ba0>>()
E        +    where <bound method LevelFifteenPuzzle.is_boss_vulnerable of <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x7daee8df6ba0>> = <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x7daee8df6ba0>.is_boss_vulnerable

tests/test_level_fifteen.py:139: AssertionError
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

tests/test_level_fourteen.py:60: AssertionError
```

### FAILED: tests.test_level_fourteen :: test_floe_physics_and_orientation_survive_resume_snapshot

- Where: `tests.test_level_fourteen`
- Message: AssertionError: assert {'angle': 0.0...vy': 0.0, ...} == {'angle': 0.0...y': -3.0, ...}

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
E       AssertionError: assert {'angle': 0.0...vy': 0.0, ...} == {'angle': 0.0...y': -3.0, ...}
E         Differing items:
E         {'vy': 0.0} != {'vy': -3.0}
E         {'y': 345} != {'y': 350.0}
E         {'angular_velocity': 0.0} != {'angular_velocity': 0.2}
E         {'vx': 0.0} != {'vx': 42.0}
E         {'x': 2200} != {'x': 2380.0}
E         {'angle': 0.0} != {'angle': 0.08}
E         Use -v to get more diff

tests/test_level_fourteen.py:118: AssertionError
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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7daee8dfd130>
predicate = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x7daee8ae84a0>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x7daee8ae84a0>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7daee8e083b0>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ae87c0>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ae87c0>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7daee8dff230>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ec4220>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ec4220>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7daee8d6c620>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ae8cc0>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ae8cc0>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7daee8df6f30>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ae8fe0>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7daee8ae8fe0>()

tests/test_level_six.py:23: AssertionError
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
E        +  where -72.69009412604414 = <orca_game.level_sixteen.LevelSixteenPuzzle object at 0x7daee8ea8b60>.core_vx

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

tests/test_presentation.py:15: AssertionError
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
E        +  where False = <orca_game.game.Game object at 0x7daee8e05880>.is_bonus

tests/test_presentation.py:35: AssertionError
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
E         Extra items in the left set:
E         2
E         3
E         5
E         6
E         Use -v to get more diff

tests/test_presentation.py:85: AssertionError
```

### FAILED: tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character

- Where: `tests.test_presentation`
- Message: AssertionError: each card should contain a drawn sprite, not a flat fill

```
def test_character_screen_draws_a_portrait_for_every_playable_character():
        import os
    
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        pygame.display.set_mode((960, 540))
        ui = Presentation()
        ui.mode = "character"
        background = (5, 37, 67)
        screen = pygame.Surface((960, 540))
        screen.fill(background)
        ui.draw(screen)
        changed = []
        for index in range(len(CHARACTERS)):
            slot = min(190, (960 - 80) // len(CHARACTERS))
            left = (960 - slot * len(CHARACTERS)) // 2
            card = pygame.Rect(left + index * slot + 6, 92, slot - 12, 112)
            pixels = {screen.get_at((x, y))[:3] for x in range(card.left + 8, card.right - 8, 4) for y in range(card.top + 8, card.bottom - 24, 4)}
            changed.append(len(pixels))
>       assert all(count > 3 for count in changed), "each card should contain a drawn sprite, not a flat fill"
E       AssertionError: each card should contain a drawn sprite, not a flat fill
E       assert False
E        +  where False = all(<generator object test_character_screen_draws_a_portrait_for_every_playable_character.<locals>.<genexpr> at 0x7daee8b1adc0>)

tests/test_presentation.py:311: AssertionError
```

### FAILED: tests.test_presentation :: test_player_name_can_be_edited_by_clicking_the_name_field

- Where: `tests.test_presentation`
- Message: NameError: name 'width' is not defined

```
def test_player_name_can_be_edited_by_clicking_the_name_field():
        pygame.init()
        ui = Presentation()
        ui.mode = "character"
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(480, 315))
>       ui.handle_event(click)

tests/test_presentation.py:348: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
orca_game/presentation.py:289: in handle_event
    return self._menu_click(event.pos, game)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <orca_game.presentation.Presentation object at 0x7daee8fab800>
pos = (480, 315), game = None

    def _menu_click(self, pos: tuple[int, int], game: Game | None) -> Game | None:
        x, y = pos
        if self.mode == "touch_layout":
            self._set_touch_position(pos)
        elif self.mode == "title":
            for action, rect in self.title_button_rects():
                if rect.collidepoint(pos):
                    self._activate_title_action(action)
                    break
        elif self.mode == "atlas":
            selected = hit_test_world_map(pos, (WINDOW_WIDTH, WINDOW_HEIGHT), self.completed_levels)
            if selected is not None:
                self.selected_level = selected
                return self.begin(level=selected)
            if y > (WINDOW_WIDTH, WINDOW_HEIGHT)[1] - 58:
                if x < (WINDOW_WIDTH, WINDOW_HEIGHT)[0] // 2:
                    self.journal_realm_index = 0
                    self.journal_scroll = 0
                    self.mode = "journal"
                else:
                    self.mode = "title"
        elif self.mode == "worlds":
            if y > 390:
                self.echo_mode = not self.echo_mode
                self.stage_index = 0
            elif x < 300:
                self.world_index = (self.world_index - 1) % len(WORLDS)
            elif x > 660:
                self.world_index = (self.world_index + 1) % len(WORLDS)
            else:
                # Keep mouse and keyboard navigation on the same atlas flow.
                self.mode = "atlas"
        elif self.mode == "stages":
            if y >= 420:
                self.echo_mode = not self.echo_mode
                self.stage_index = 0
                self.mode = "worlds"
            else:
                return self._start_selected_stage()
        elif self.mode == 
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
E            +  where '\nFox sprite sheet (classic) — 4 columns by 6 rows, 384 by 256 pixels per frame\nTransparent side-facing fox characte...\n        \n        \n        \n        \n        \n        \n        \n        \n        \n      \n      \n    \n  \n' = <built-in method join of str object at 0xb3d3f0>(<_elementtree._element_iterator object at 0x7daee8a5bc90>)
E            +    where <built-in method join of str object at 0xb3d3f0> = ''.join
E            +    and   <_elementtree._element_iterator object at 0x7daee8a5bc90> = <built-in method itertext of xml.etree.ElementTree.Element object at 0x7daee7308720>()
E            +      where <built-in method itertext of xml.etree.ElementTree.Element object at 0x7daee7308720> = <Element '{http://www.w3.org/2000/svg}svg' at 0x7daee7308720>.itertext

tests/test_sprites.py:33: AssertionError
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
E                +    where (323, 153) = level_position(5, <rect(35, 91, 570, 288)>)

tests/test_world_map.py:46: AssertionError
```

## Slowest tests

- 0.48s  tests.test_audio :: test_stage_music_is_selected_for_campaign_echo_and_convergence
- 0.21s  tests.test_audio :: test_gameplay_audio_events_are_transient_and_dispatched
- 0.12s  tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[orca]
- 0.11s  tests.test_audio :: test_legacy_level_seven_acoustic_events_are_consumed_by_audio_manager
- 0.10s  tests.test_audio :: test_audio_event_dispatch_forwards_normalized_spatial_pan

