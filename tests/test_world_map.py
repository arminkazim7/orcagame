"""Assertions for campaign atlas geometry, availability and rendering. Requirements: OG-WORLD-MAP-001."""

import pygame

from orca_game.campaign import CAMPAIGN_LEVEL_COUNT, CAMPAIGN_LEVELS, CAMPAIGN_WORLDS, campaign_world_index
from orca_game.world_map import MAP_RECT, WORLDS, atlas_font_sizes, draw_world_map, hit_test_world_map, level_position, node_metrics, unlocked_campaign_levels


def test_campaign_unlocks_follow_completed_progression():
    assert unlocked_campaign_levels(set()) == [1]
    assert unlocked_campaign_levels({1, 2, 3}) == [1, 2, 3, 4]
    assert unlocked_campaign_levels({1, 2, 3, 4, 5, 6, 7}) == list(range(1, 9))
    assert unlocked_campaign_levels(set(range(1, 22))) == list(range(1, 22))


def test_map_hit_testing_includes_locked_nodes_for_feedback():
    size = (1000, 700)
    rect = pygame.Rect(round(size[0] * MAP_RECT[0]), round(size[1] * MAP_RECT[1]),
                       round(size[0] * MAP_RECT[2]), round(size[1] * MAP_RECT[3]))
    first = level_position(1, rect)
    fourth = level_position(4, rect)
    assert hit_test_world_map(first, size, set()) == 1
    assert hit_test_world_map(fourth, size, set()) == 4
    assert hit_test_world_map(fourth, size, {1, 2, 3}) == 4


def test_world_map_positions_cover_all_seven_realms():
    rect = pygame.Rect(80, 120, 840, 420)
    points = [level_position(level, rect) for level in range(1, 22)]
    assert len(set(points)) == 21
    assert points[0][1] < points[3][1] < points[-1][1]
    assert all(rect.left <= x <= rect.right and rect.top <= y <= rect.bottom for x, y in points)


def test_atlas_renders_at_common_desktop_and_browser_sizes():
    pygame.font.init()
    for size in ((640, 480), (960, 540), (1280, 720)):
        surface = pygame.Surface(size)
        draw_world_map(surface, {1, 2, 3, 7, 8}, selected=9)
        assert surface.get_size() == size


def test_atlas_hit_targets_match_rendered_positions_at_multiple_sizes():
    for size in ((640, 480), (960, 540), (1280, 720)):
        rect = pygame.Rect(round(size[0] * MAP_RECT[0]), round(size[1] * MAP_RECT[1]),
                           round(size[0] * MAP_RECT[2]), round(size[1] * MAP_RECT[3]))
        unlocked = {1, 2, 3, 4, 5}
        for level in unlocked:
            assert hit_test_world_map(level_position(level, rect), size, unlocked) == level



def test_atlas_renders_orcalord_unlock_indicator():
    pygame.font.init()
    surface = pygame.Surface((960, 540))
    draw_world_map(surface, set(range(1, 22)), selected=21, orcalord_unlocked=True)
    assert surface.get_size() == (960, 540)
    assert len(set(surface.get_at((x, y))[:3] for x in range(400, 560, 8) for y in range(75, 100, 4))) > 1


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
    def contains_colour(point, colour):
        return any(
            surface.get_at((point[0] + dx, point[1] + dy))[:3] == colour
            for dx in range(-10, 11)
            for dy in range(-10, 11)
            if dx * dx + dy * dy <= 100
        )

    assert contains_colour(explorer_point, (54, 166, 104))
    assert contains_colour(easy_point, (218, 164, 60))
    assert contains_colour(hard_point, (255, 196, 48))


def test_atlas_renders_high_contrast_mode_at_common_sizes():
    pygame.font.init()
    for size in ((640, 480), (960, 540), (1280, 720)):
        surface = pygame.Surface(size)
        draw_world_map(surface, {1, 2, 3, 4, 5, 6}, selected=7,
                       high_contrast=True)
        assert len(set(surface.get_at((x, y))[:3]
                       for x in range(0, size[0], 8)
                       for y in range(0, size[1], 8))) > 12



def test_hit_testing_prefers_nearest_node_for_off_centre_points():
    for size in ((640, 480), (960, 540), (1280, 720)):
        _radius, hit_radius, points = node_metrics(size)
        for level, (x, y) in enumerate(points, start=1):
            offsets = ((0, -15), (0, 15), (-15, 0), (15, 0),
                       (-10, -10), (10, -10), (-10, 10), (10, 10))
            for dx, dy in offsets:
                point = (x + dx, y + dy)
                assert hit_test_world_map(point, size, set(), all_unlocked=True) == level
                assert dx * dx + dy * dy <= hit_radius * hit_radius


def test_locked_nodes_are_hit_testable_for_feedback():
    size = (640, 480)
    rect = pygame.Rect(round(size[0] * MAP_RECT[0]), round(size[1] * MAP_RECT[1]),
                       round(size[0] * MAP_RECT[2]), round(size[1] * MAP_RECT[3]))
    locked_point = level_position(2, rect)
    assert hit_test_world_map(locked_point, size, set()) == 2


def test_node_metrics_match_drawn_node_radius_and_hit_radius():
    for size in ((640, 480), (960, 540), (1280, 720)):
        radius, hit_radius, points = node_metrics(size)
        assert hit_radius > radius
        assert len(points) == 21
        assert all(hit_radius > radius for _point in points)


def test_repeated_atlas_draw_uses_cached_pixels_and_selection_overlay():
    pygame.font.init()
    surface = pygame.Surface((960, 540))
    draw_world_map(surface, {1, 2, 3}, selected=1)
    first = surface.copy()
    draw_world_map(surface, {1, 2, 3}, selected=2)
    second = surface.copy()
    assert pygame.image.tostring(first, "RGB") != pygame.image.tostring(second, "RGB")
    draw_world_map(surface, {1, 2, 3}, selected=2)
    assert pygame.image.tostring(surface, "RGB") == pygame.image.tostring(second, "RGB")


def test_atlas_font_minimums_and_large_text_are_applied():
    regular = atlas_font_sizes(480)
    large = atlas_font_sizes(480, large_text=True)
    assert regular[3] >= 14
    assert regular[4] >= 12
    assert large[3] > regular[3]
    assert large[4] > regular[4]

    pygame.font.init()
    surface = pygame.Surface((960, 540))
    draw_world_map(surface, set(), selected=1, large_text=True)
    assert surface.get_size() == (960, 540)



def test_map_tracks_the_canonical_campaign_catalogue():
    assert len(WORLDS) == len(CAMPAIGN_WORLDS)
    assert tuple((name, first, last) for name, first, last, *_ in WORLDS) == tuple(
        (name, first, last) for _world_id, name, first, last in CAMPAIGN_WORLDS
    )
    assert CAMPAIGN_LEVEL_COUNT == CAMPAIGN_WORLDS[-1][3]
    assert unlocked_campaign_levels(set(CAMPAIGN_LEVELS)) == list(CAMPAIGN_LEVELS)



def test_campaign_world_lookup_uses_authored_level_ranges():
    for index, (_world_id, _name, first, last) in enumerate(CAMPAIGN_WORLDS):
        assert campaign_world_index(first) == index
        assert campaign_world_index(last) == index


def test_atlas_static_cache_rebuilds_only_when_visual_state_changes(monkeypatch):
    import orca_game.world_map as world_map

    pygame.font.init()
    calls = 0
    original = world_map._render_world_map

    def counted_render(*args, **kwargs):
        nonlocal calls
        calls += 1
        return original(*args, **kwargs)

    monkeypatch.setattr(world_map, "_render_world_map", counted_render)
    monkeypatch.setattr(world_map, "_MAP_CACHE_KEY", None)
    monkeypatch.setattr(world_map, "_MAP_CACHE_SURFACE", None)
    surface = pygame.Surface((960, 540))
    world_map.draw_world_map(surface, {1, 2, 3}, selected=1)
    world_map.draw_world_map(surface, {1, 2, 3}, selected=2)
    world_map.draw_world_map(surface, {1, 2, 3}, selected=3)
    assert calls == 1

    world_map.draw_world_map(surface, {1, 2, 3, 4}, selected=3)
    assert calls == 2



def test_cached_static_atlas_matches_uncached_render(monkeypatch):
    import orca_game.world_map as world_map

    pygame.font.init()
    completed = {1, 2, 3}
    options = {
        "high_contrast": True,
        "large_text": True,
        "orcalord_unlocked": False,
        "all_unlocked": False,
        "easy_completed": {1},
        "hard_completed": {3},
        "explorer_completed": {2},
    }
    monkeypatch.setattr(world_map, "_MAP_CACHE_KEY", None)
    monkeypatch.setattr(world_map, "_MAP_CACHE_SURFACE", None)

    rendered = pygame.Surface((960, 540))
    world_map.draw_world_map(rendered, completed, selected=4, **options)

    uncached = pygame.Surface((960, 540))
    world_map._render_world_map(uncached, completed, selected=0, **options)
    assert world_map._MAP_CACHE_SURFACE is not None
    assert pygame.image.tostring(world_map._MAP_CACHE_SURFACE, "RGB") == (
        pygame.image.tostring(uncached, "RGB")
    )
