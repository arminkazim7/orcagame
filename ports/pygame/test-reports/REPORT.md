# Orca Adventure Pygame port test report

- Generated: 2026-12-10T11:04:24+00:00
- Commit: `27401de5a9f98694183994e40198c1f39e642bc7` (`main`)
- Commit subject: Merge pull request #119 from testuserforme123777-byte/fix/pygame-resume-and-echo-movement
- Total: 629  ·  passed 589  ·  failed 40  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (40)

### FAILED: tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames

- Where: `tests.test_boss_sprite_loading`
- Message: AssertionError: Could not load coral-warden sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/bosses/coral-warden/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
pygame_surface = None

    def test_original_coral_warden_svg_rasterizes_to_24_frames(pygame_surface):
        sheets = BossSpriteSheets()
>       assert sheets.ready("coral-warden"), sheets.error_for("coral-warden")
E       AssertionError: Could not load coral-warden sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/bosses/coral-warden/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method BossSpriteSheets.ready of <orca_game.boss_sprites.BossSpriteSheets object at 0x7e7e012b00b0>>('coral-warden')
E        +    where <bound method BossSpriteSheets.ready of <orca_game.boss_sprites.BossSpriteSheets object at 0x7e7e012b00b0>> = <orca_game.boss_sprites.BossSpriteSheets object at 0x7e7e012b00b0>.ready

tests/test_boss_sprite_loading.py:28: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[orca]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original orca sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/orca/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'orca', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original orca sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/orca/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e0120e1e0>>('orca')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e0120e1e0>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e0120e1e0>.ready

tests/test_character_sprite_loading.py:30: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[raccoon]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original raccoon sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/raccoon/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'raccoon', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original raccoon sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/raccoon/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012b2c90>>('raccoon')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012b2c90>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012b2c90>.ready

tests/test_character_sprite_loading.py:30: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[octopus]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original octopus sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/octopus/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'octopus', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original octopus sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/octopus/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012140e0>>('octopus')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012140e0>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012140e0>.ready

tests/test_character_sprite_loading.py:30: AssertionError
```

### FAILED: tests.test_character_sprite_loading :: test_original_character_svg_can_be_rasterized_and_sliced[fox]

- Where: `tests.test_character_sprite_loading`
- Message: AssertionError: Could not load original fox sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/fox/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
character = 'fox', pygame_surface = None

    @pytest.mark.parametrize("character", SUPPORTED_CHARACTERS)
    def test_original_character_svg_can_be_rasterized_and_sliced(character, pygame_surface):
        sheets = CharacterSpriteSheets()
>       assert sheets.ready(character), sheets.error_for(character)
E       AssertionError: Could not load original fox sprite sheet from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/characters/fox/sheet-classic.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e011f59a0>>('fox')
E        +    where <bound method CharacterSpriteSheets.ready of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e011f59a0>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e011f59a0>.ready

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
E            +  where False = <bound method CharacterSpriteSheets.draw of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012e9670>>(<Surface(180x130x32 SW)>, Player(x=80.0, y=300.0, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, j...0.0, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False), screen_x=50, screen_y=40, animation_time=0.25)
E            +    where <bound method CharacterSpriteSheets.draw of <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012e9670>> = <orca_game.sprites.CharacterSpriteSheets object at 0x7e7e012e9670>.draw

tests/test_character_sprite_loading.py:44: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[walker]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load walker sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/walker/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'walker', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load walker sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/walker/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011fbda0>>('walker')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011fbda0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011fbda0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[flyer]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load flyer sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/flyer/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'flyer', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load flyer sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/flyer/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011f2ae0>>('flyer')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011f2ae0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011f2ae0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[shooter]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load shooter sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/shooter/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'shooter', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load shooter sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/shooter/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011ffb60>>('shooter')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011ffb60>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011ffb60>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[angelfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load angelfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/angelfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'angelfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load angelfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/angelfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b2d80>>('angelfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b2d80>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b2d80>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[clownfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load clownfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/clownfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'clownfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load clownfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/clownfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012e9310>>('clownfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012e9310>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012e9310>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[piranha]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load piranha sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/piranha/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'piranha', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load piranha sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/piranha/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012ba4e0>>('piranha')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012ba4e0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012ba4e0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[swordfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load swordfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/swordfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'swordfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load swordfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/swordfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e0120c290>>('swordfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e0120c290>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e0120c290>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[barracuda]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load barracuda sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/barracuda/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'barracuda', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load barracuda sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/barracuda/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b69c0>>('barracuda')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b69c0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b69c0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[razorfin]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load razorfin sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/razorfin/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'razorfin', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load razorfin sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/razorfin/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012e82f0>>('razorfin')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012e82f0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012e82f0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[lionfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load lionfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/lionfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'lionfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load lionfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/lionfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b92b0>>('lionfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b92b0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b92b0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[lanternfish]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load lanternfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/lanternfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'lanternfish', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load lanternfish sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/lanternfish/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e0120f560>>('lanternfish')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e0120f560>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e0120f560>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[electricRay]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load electricRay sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/electricRay/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'electricRay', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load electricRay sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/electricRay/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b5be0>>('electricRay')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b5be0>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012b5be0>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[undertowEel]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load undertowEel sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/undertowEel/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'undertowEel', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load undertowEel sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/undertowEel/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012bcc80>>('undertowEel')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012bcc80>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e012bcc80>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[bubbleMine]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load bubbleMine sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/bubbleMine/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'bubbleMine', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load bubbleMine sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/bubbleMine/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e01215a00>>('bubbleMine')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e01215a00>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e01215a00>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
```

### FAILED: tests.test_enemy_sprite_loading :: test_original_enemy_svg_rasterizes_to_twenty_frames[frostWisp]

- Where: `tests.test_enemy_sprite_loading`
- Message: AssertionError: Could not load frostWisp sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/frostWisp/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'

```
enemy_type = 'frostWisp', pygame_surface = None

    @pytest.mark.parametrize("enemy_type", ENEMY_TYPES)
    def test_original_enemy_svg_rasterizes_to_twenty_frames(enemy_type, pygame_surface):
        sheets = EnemySpriteSheets()
>       assert sheets.ready(enemy_type), sheets.error_for(enemy_type)
E       AssertionError: Could not load frostWisp sprites from /mnt/hgfs/sharecopilot/orcagame/ports/pygame/assets/enemies/frostWisp/sheet.svg: Could not rasterize SVG sprite frame: No module named 'cairosvg'
E       assert False
E        +  where False = <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011ff260>>('frostWisp')
E        +    where <bound method EnemySpriteSheets.ready of <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011ff260>> = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7e7e011ff260>.ready

tests/test_enemy_sprite_loading.py:29: AssertionError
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
E        +  where 'Ring the amber, teal and violet spore bells in order, align the crosswind fan, fold the mooncap frond, then command t...e to wake the central bloom. Activate the garden lure to attract the glowfish; hold and release E at the spore anchor.' = <orca_game.game.Game object at 0x7e7e01217320>.status_message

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
E        +  where False = <bound method LevelFifteenPuzzle.is_boss_vulnerable of <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x7e7e01215c10>>()
E        +    where <bound method LevelFifteenPuzzle.is_boss_vulnerable of <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x7e7e01215c10>> = <orca_game.level_fifteen.LevelFifteenPuzzle object at 0x7e7e01215c10>.is_boss_vulnerable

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7e7e011f07d0>
predicate = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x7e7e01247c40>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function test_magnetic_core_requires_coils_and_moves_continuously_between_cradles.<locals>.<lambda> at 0x7e7e01247c40>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7e7e011f3d70>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eec040>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eec040>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7e7e011f1220>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eec400>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eec400>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7e7e0121fcb0>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eeca40>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eeca40>()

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

puzzle = <orca_game.level_six.LevelSixPuzzle object at 0x7e7e0121ce90>
predicate = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eecd60>
frames = 900

    def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
        for _ in range(frames):
            puzzle.update(1 / 60)
            if predicate():
                return
>       assert predicate(), "movable core did not reach its cradle"
E       AssertionError: movable core did not reach its cradle
E       assert False
E        +  where False = <function _complete_sanctuary.<locals>.<lambda> at 0x7e7e00eecd60>()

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
E        +  where -72.69009412604414 = <orca_game.level_sixteen.LevelSixteenPuzzle object at 0x7e7e012b8320>.core_vx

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
E        +  where False = <orca_game.game.Game object at 0x7e7e01223500>.is_bonus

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
E        +  where False = all(<generator object test_character_screen_draws_a_portrait_for_every_playable_character.<locals>.<genexpr> at 0x7e7e00fbd560>)

tests/test_presentation.py:311: AssertionError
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
E            +  where '\nFox sprite sheet (classic) — 4 columns by 6 rows, 384 by 256 pixels per frame\nTransparent side-facing fox characte...\n        \n        \n        \n        \n        \n        \n        \n        \n        \n      \n      \n    \n  \n' = <built-in method join of str object at 0xb3d3f0>(<_elementtree._element_iterator object at 0x7e7e00db5530>)
E            +    where <built-in method join of str object at 0xb3d3f0> = ''.join
E            +    and   <_elementtree._element_iterator object at 0x7e7e00db5530> = <built-in method itertext of xml.etree.ElementTree.Element object at 0x7e7e00db5580>()
E            +      where <built-in method itertext of xml.etree.ElementTree.Element object at 0x7e7e00db5580> = <Element '{http://www.w3.org/2000/svg}svg' at 0x7e7e00db5580>.itertext

tests/test_sprites.py:33: AssertionError
```

## Slowest tests

- 0.10s  tests.test_audio :: test_stage_music_is_selected_for_campaign_echo_and_convergence
- 0.10s  tests.test_presentation :: test_player_two_touch_controls_route_to_partner_input
- 0.10s  tests.test_presentation :: test_victory_effects_render_and_reduced_motion_skips_them
- 0.10s  tests.test_presentation :: test_profile_customization_round_trips_palette_and_title
- 0.10s  tests.test_presentation :: test_tide_trial_menu_starts_a_generated_realm_challenge

