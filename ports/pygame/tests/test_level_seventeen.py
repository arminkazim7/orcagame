from __future__ import annotations

from orca_game.game import Game
from orca_game.level_seventeen import LevelSeventeenPuzzle
from orca_game.world import create_campaign_level


def test_level_seventeen_matches_authored_hadal_traversal_layout():
    level = create_campaign_level(17)

    assert level.id == "level-17"
    assert level.name == "Hadal Depths — Dive 2"
    assert level.world_id == "hadal-depths"
    assert level.world_name == "Hadal Depths"
    assert [(platform.id, platform.x, platform.width) for platform in level.platforms] == [
        ("midnight-rift", 0, 610),
        ("sponge-garden", 770, 930),
        ("vent-chasm", 1840, 900),
        ("abyss-gate", 2900, 1900),
    ]
    assert [(hazard.id, hazard.x, hazard.kind) for hazard in level.hazards] == [
        ("rift-current", 520, "vent"),
        ("glass-spikes", 1330, "spikes"),
        ("smoker-blast", 2700, "vent"),
    ]
    assert [(point.x, point.y, point.platform_index) for point in level.enemy_spawn_points] == [
        (1200, 330, 1),
        (2000, 255, 2),
        (3200, 265, 3),
        (4550, 300, 3),
    ]
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-17-1", "golden-krill-17-2", "bubble-shell-17-3",
        "life-17-4", "checkpoint-17-5", "badge-17",
    }


def test_level_seventeen_uses_no_unrelated_puzzle_and_can_reach_exit():
    game = Game(level_number=17)

    assert game.world.number == 17
    assert isinstance(game.puzzle, LevelSeventeenPuzzle)
    assert game.puzzle.completed
    assert game.puzzle.progress == (0, 0)
    assert game.boss_arena is None
