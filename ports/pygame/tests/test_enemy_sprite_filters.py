from types import SimpleNamespace

import pygame

from orca_game.enemy_sprites import (
    EnemySpriteSheets,
    _filter_enemy_surface,
    enemy_filter,
)


def test_world_filter_mapping_matches_three_campaign_levels_per_world():
    assert enemy_filter(1) == (0, 1.0, 1.0)
    assert enemy_filter(4) == (1, 1.0, 1.0)
    assert enemy_filter(7) == (2, 1.0, 1.0)
    assert enemy_filter(10) == (3, 0.9, 1.0)
    assert enemy_filter(13) == (4, 1.0, 1.0)
    assert enemy_filter(16) == (5, 1.1, 1.0)
    assert enemy_filter(19) == (6, 1.0, 1.0)
    assert enemy_filter(22) == (7, 1.0, 1.0)


def test_hard_mode_composes_saturation_and_contrast_after_world_filter():
    assert enemy_filter(1, "hard") == (0, 1.35, 1.1)
    assert enemy_filter(10, "hard") == (3, 0.9 * 1.35, 1.1)


def test_enemy_filter_preserves_alpha_and_leaves_first_world_easy_art_unchanged():
    source = pygame.Surface((2, 2), pygame.SRCALPHA)
    source.fill((220, 48, 72, 173))

    unchanged = _filter_enemy_surface(source, 0, 1.0, 1.0)
    tinted = _filter_enemy_surface(source, 1, 1.0, 1.0)

    assert unchanged.get_at((0, 0)) == source.get_at((0, 0))
    assert tinted.get_at((0, 0)) != source.get_at((0, 0))
    assert tinted.get_at((0, 0)).a == 173


def test_hard_mode_changes_sprite_appearance_in_the_same_world():
    source = pygame.Surface((2, 2), pygame.SRCALPHA)
    source.fill((220, 48, 72, 255))

    easy = _filter_enemy_surface(source, 0, 1.0, 1.0)
    hard = _filter_enemy_surface(source, *enemy_filter(1, "hard"))

    assert hard.get_at((0, 0)) != easy.get_at((0, 0))


def test_draw_cache_separates_world_and_difficulty_variants():
    pygame.init()
    sheets = EnemySpriteSheets()
    frame = pygame.Surface((4, 4), pygame.SRCALPHA)
    frame.fill((220, 48, 72, 255))
    sheets._frames["walker"] = tuple(tuple(frame for _ in range(4)) for _ in range(5))
    enemy = SimpleNamespace(
        dead=False, type="walker", t=0.0, w=10.0, h=10.0, dir=1,
        x=20.0, y=20.0, level=1, difficulty_key="easy",
    )

    def render(level, difficulty):
        enemy.level = level
        enemy.difficulty_key = difficulty
        target = pygame.Surface((60, 60), pygame.SRCALPHA)
        assert sheets.draw(target, enemy)
        return target.get_at((30, 30))

    reef = render(1, "easy")
    forest = render(10, "easy")
    hard_reef = render(1, "hard")

    assert reef != forest
    assert reef != hard_reef
    assert len(sheets._scaled) == 3
    pygame.quit()
