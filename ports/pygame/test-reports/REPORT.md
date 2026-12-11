# Orca Adventure Pygame port test report

- Generated: 2026-12-11T11:08:13+00:00
- Commit: `65cf4da6f435eaebae9d456973a40e3addd0285f` (`main`)
- Commit subject: Merge pull request #142 from testuserforme123777-byte/fix/pygame-expedition-journal-icons
- Total: 802  ·  passed 801  ·  failed 1  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (1)

### FAILED: tests.test_presentation :: test_expedition_journal_uses_original_creature_and_guardian_sprite_sheets

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'walker' in {}

```
def test_expedition_journal_uses_original_creature_and_guardian_sprite_sheets():
        import os
    
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        screen = pygame.Surface((960, 540))
        screen.fill((5, 37, 67))
        ui = Presentation()
        ui.mode = "journal"
        ui.journal_species.update({"reef-crab", "coral-warden"})
        font = pygame.font.Font(None, 26)
        small = pygame.font.Font(None, 20)
        title = pygame.font.Font(None, 38)
    
        # Reef crab maps to the original walker sheet in the species catalogue.
        ui.journal_scroll = 0
        ui._draw_journal(screen, title, font, small, (225, 240, 245), (90, 220, 195), (130, 155, 170))
        assert ui._journal_enemy_sheets is not None
>       assert "walker" in ui._journal_enemy_sheets._frames
E       AssertionError: assert 'walker' in {}
E        +  where {} = <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7385ce236ba0>._frames
E        +    where <orca_game.enemy_sprites.EnemySpriteSheets object at 0x7385ce236ba0> = <orca_game.presentation.Presentation object at 0x7385ce234c50>._journal_enemy_sheets

tests/test_presentation.py:588: AssertionError
```

## Slowest tests

- 0.83s  tests.test_presentation :: test_character_screen_draws_a_portrait_for_every_playable_character
- 0.82s  tests.test_character_sprite_loading :: test_all_original_character_sheets_draw_visible_art_pixels
- 0.65s  tests.test_boss_sprite_loading :: test_original_coral_warden_svg_rasterizes_to_24_frames
- 0.49s  tests.test_boss_sprite_loading :: test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes[coral-warden]
- 0.44s  tests.test_boss_sprite_loading :: test_each_campaign_guardian_rasterizes_and_draws_at_desktop_and_browser_sizes[frost-jotunn]

