"""PP-13 regression guards for source-authored enemy and guardian sprite state selection.

The JavaScript references are src/enemies/EnemySprites.js and BossSprites.js.
These tests deliberately cover transient attack states as well as ordinary
movement, because choosing the wrong sprite row hides gameplay telegraphs.


Requirements referenced by this module: OG-RENDER-001, OG-RENDER-002, OG-RENDER-003, OG-SPRITE-001, OG-SPRITE-005.
"""

from types import SimpleNamespace

import pytest

from orca_game.enemy_sprites import choose_enemy_state, enemy_filter_parameters
from orca_game.boss_sprites import choose_boss_animation
from orca_game.bosses import BossSystem


@pytest.mark.parametrize(
    ("enemy_type", "field", "value", "expected"),
    [
        ("swordfish", "chargeState", "windup", "telegraph"),
        ("swordfish", "chargeState", "charge", "attack"),
        ("barracuda", "chaseState", "windup", "telegraph"),
        ("barracuda", "chaseState", "dash", "attack"),
        ("piranha", "biteState", "bite", "attack"),
        ("undertowEel", "lungeState", "windup", "telegraph"),
        ("undertowEel", "lungeState", "lunge", "attack"),
        ("frostWisp", "blinkState", "vanish", "attack"),
    ],
)
def test_enemy_special_attack_rows_match_source_state_machine(enemy_type, field, value, expected):
    enemy = SimpleNamespace(type=enemy_type, hit_flash=0.0, **{field: value})
    assert choose_enemy_state(enemy) == expected


@pytest.mark.parametrize(
    ("enemy_type", "timer", "remaining", "expected"),
    [
        ("shooter", "fireTimer", 0.2, "telegraph"),
        ("electricRay", "fireTimer", 0.2, "telegraph"),
        ("lionfish", "spineTimer", 0.2, "telegraph"),
        ("lanternfish", "lureTimer", 0.2, "telegraph"),
        ("shooter", "fireTimer", 0.5, "idle"),
        ("bubbleMine", "burstTimer", 0.1, "attack"),
    ],
)
def test_enemy_projectile_telegraphs_and_bursts_select_the_authored_row(
    enemy_type, timer, remaining, expected
):
    enemy = SimpleNamespace(type=enemy_type, hit_flash=0.0, **{timer: remaining})
    assert choose_enemy_state(enemy) == expected


def test_enemy_hurt_row_overrides_attack_state():
    enemy = SimpleNamespace(type="swordfish", hit_flash=0.05, chargeState="charge")
    assert choose_enemy_state(enemy) == "hurt"


def test_world_tint_boundaries_and_hard_filter_match_three_level_world_bands():
    expected_filters = (
        (0.0, 1.0), (45.0, 1.0), (165.0, 1.0), (-35.0, 0.9),
        (205.0, 1.0), (95.0, 1.1), (-65.0, 1.0),
    )
    for world, (hue, saturation) in enumerate(expected_filters):
        first_level = world * 3 + 1
        assert enemy_filter_parameters(first_level, "easy") == (hue, saturation, 1.0)
        assert enemy_filter_parameters(first_level + 2, "easy") == (hue, saturation, 1.0)
        assert enemy_filter_parameters(first_level + 1, "hard") == (hue, saturation * 1.35, 1.1)


def test_guardian_animation_uses_source_attack_window_and_phase_two_interval():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", (3300, 480, 1500, 210))
    interval = boss.definition.attack_interval

    boss.attack_timer = interval - 0.2
    state, local_time = choose_boss_animation(boss)
    assert (state, local_time) == ("attack", pytest.approx(0.2))

    boss.phase = 2
    phase_two_interval = interval * 0.65
    boss.attack_timer = phase_two_interval - 0.2
    state, local_time = choose_boss_animation(boss)
    assert (state, local_time) == ("attack", pytest.approx(0.2))


def test_guardian_hurt_and_defeat_rows_take_priority_over_attack():
    system = BossSystem()
    boss = system.spawn("coral-warden", "easy", (3300, 480, 1500, 210))
    boss.attack_timer = 0.1
    boss.hit_flash = 0.05
    assert choose_boss_animation(boss)[0] == "hurt"

    boss.defeated = True
    boss.defeat_timer = 0.7
    state, local_time = choose_boss_animation(boss)
    assert state == "defeat"
    assert local_time == pytest.approx(0.7)


@pytest.mark.parametrize("boss_id", [
    "coral-warden-ascendant", "ruin-colossus-echo", "abyss-emperor-void",
    "kelp-guardian-thorn", "ice-leviathan-whiteout", "hadal-sovereign-pressure",
    "frost-jotunn-ragnarok", "primordial-convergence",
])
def test_echo_and_convergence_guardians_keep_valid_sprite_identity(boss_id):
    from orca_game.boss_sprites import BOSS_SPRITE_IDS

    assert boss_id in BOSS_SPRITE_IDS


def test_sunken_ruins_levels_include_three_distinct_friendly_fish_species():
    from orca_game.world import create_campaign_level

    expected = {"ruin-fish-gold", "ruin-fish-glass", "ruin-fish-lantern"}
    for level_number in (4, 5, 6):
        level = create_campaign_level(level_number)
        fish = {item.kind for item in level.decorations if item.kind.startswith("ruin-fish-")}
        assert fish == expected
        assert all(0 < item.x < level.width and 0 < item.y < level.height
                   for item in level.decorations if item.kind in expected)


def test_sunken_ruins_friendly_fish_render_without_becoming_enemy_spawns():
    from orca_game.game import Game
    from orca_game.renderer import Renderer
    import pygame

    pygame.init()
    screen = pygame.Surface((960, 540))
    for level_number in (4, 5, 6):
        game = Game(level_number)
        game.elapsed_seconds = 1.25
        Renderer().draw(screen, game)
        assert all(not (spawn.enemy_type or "").startswith("ruin-fish")
                   for spawn in game.world.enemy_spawn_points)
    pygame.quit()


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
        level = create_campaign_level(level_number)
        kinds = {item.kind for item in level.decorations}
        assert expected[level.world_id] <= kinds
        assert all(0 < item.x < level.width and 0 < item.y < level.height
                   for item in level.decorations if item.kind in expected[level.world_id])
        assert all(not (spawn.enemy_type or "").startswith("friendly-")
                   for spawn in level.enemy_spawn_points)


def test_friendly_ambient_creatures_render_in_all_seven_worlds():
    import pygame
    from orca_game.game import Game
    from orca_game.renderer import Renderer

    pygame.init()
    screen = pygame.Surface((960, 540))
    for level_number in range(2, 22):
        game = Game(level_number)
        game.elapsed_seconds = 2.0
        Renderer().draw(screen, game)
    pygame.quit()



def test_coral_coast_level_one_uses_swim_through_bottom_terrain():
    from orca_game.world import create_campaign_level

    level = create_campaign_level(1)
    floors = level.platforms
    assert [platform.id for platform in floors] == [
        "reef-west", "reef-east", "sandbar", "reef-gate",
    ]
    assert [platform.y for platform in floors] == [480, 420, 500, 430]
    assert all(platform.one_way is False for platform in floors)
    assert all(
        left.x + left.width < right.x
        for left, right in zip(floors, floors[1:])
    )
    assert level.start[1] < floors[0].y
    assert level.exit_bounds[1] < floors[-1].y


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
        renderer._draw_bioluminescence(pygame.Surface((960, 540)), game)
        assert len(renderer._glow_cache) <= 128
    finally:
        pygame.quit()
