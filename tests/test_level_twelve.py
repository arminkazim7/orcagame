"""Requirements referenced by this module: OG-L12-001, OG-LIGHT-001."""

from __future__ import annotations

import math

import pytest

from orca_game.level_twelve import (
    CATHEDRAL_ANCHORS,
    CATHEDRAL_CURRENTS,
    LEVEL_TWELVE_REQUIRED,
    LevelTwelvePuzzle,
)
from orca_game.models import Player


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def restore_pillars(puzzle: LevelTwelvePuzzle) -> None:
    puzzle.interact(at(470, 340))
    puzzle.interact(at(1010, 330))
    puzzle.update(0.0)
    assert puzzle.states["tide-receiver"] is True
    puzzle.interact(at(1980, 340))
    puzzle.interact(at(2300, 340))
    puzzle.interact(at(2610, 340))


def test_tide_beam_requires_valve_and_target_deflector_orientation():
    puzzle = LevelTwelvePuzzle()

    puzzle.interact(at(1010, 330))
    assert puzzle.states["tide-deflector"] == 0
    assert puzzle.states["tide-receiver"] is False

    puzzle.interact(at(470, 340))
    puzzle.interact(at(1010, 330))
    puzzle.update(0.0)

    assert puzzle.states["tide-deflector"] == 1
    assert puzzle.states["tide-receiver"] is True
    assert len(puzzle.beam_segments) == 2
    assert puzzle.beam_segments[-1]["to"] == (1580.0, 330.0)


def test_three_root_pillars_must_be_restored_in_order_before_seed_stone():
    puzzle = LevelTwelvePuzzle()

    puzzle.interact(at(2300, 340))
    assert puzzle.sequence_progress == 0
    assert puzzle.states["spore-pillar-b"] is False

    restore_pillars(puzzle)
    assert puzzle.sequence_progress == 3
    assert all(puzzle.states[key] for key in (
        "spore-pillar-a", "spore-pillar-b", "spore-pillar-c"
    ))

    puzzle.interact(at(3190, 350))
    assert puzzle.states["root-seed-stone"] == 1
    assert puzzle.states["root-cradle"] is True
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_TWELVE_REQUIRED), len(LEVEL_TWELVE_REQUIRED))


def test_wrong_pillar_order_resets_the_root_sequence():
    puzzle = LevelTwelvePuzzle()
    restore_pillars(puzzle)
    assert puzzle.sequence_progress == 3

    # A restored pillar is no longer an interaction target; start a fresh puzzle
    # state to exercise the authored out-of-order reset.
    puzzle = LevelTwelvePuzzle()
    puzzle.interact(at(470, 340))
    puzzle.interact(at(1010, 330))
    puzzle.update(0.0)
    puzzle.interact(at(1980, 340))
    puzzle.interact(at(2610, 340))

    assert puzzle.sequence_progress == 0
    assert puzzle.states["spore-pillar-a"] is False
    assert puzzle.states["spore-pillar-c"] is False


def test_companion_assist_opens_the_eastern_seed_stone_current():
    puzzle = LevelTwelvePuzzle()
    player = Player(x=80, y=300)
    puzzle.companion_x, puzzle.companion_y = 3000, 330
    puzzle.companion_mode = "assist"

    puzzle.update_companion(0.1, player)

    assert puzzle.states["root-current-switch"] is True
    assert puzzle.companion_mode == "follow"
    assert "opens the seed-stone current" in puzzle.last_hint


def test_both_conditional_currents_and_anchor_launch_vectors():
    puzzle = LevelTwelvePuzzle()
    player = at(1000, 350)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.states["tide-valve"] = True
    puzzle.update_currents(player)
    assert (player.current_flow_x, player.current_flow_y) == (115, -8)

    west = CATHEDRAL_ANCHORS[0]
    player = at(west.x, west.y)
    assert puzzle.update_anchor(player, True)
    assert puzzle.update_anchor(player, False)
    magnitude = math.hypot(115, -8)
    assert player.vx == pytest.approx(115 / magnitude * west.launch_speed)
    assert player.vy == pytest.approx(-8 / magnitude * west.launch_speed)

    puzzle.states["root-current-switch"] = True
    player = at(3300, 350)
    puzzle.update_currents(player)
    assert (player.current_flow_x, player.current_flow_y) == (68, 0)


def test_level_twelve_layout_runtime_boss_and_f12_selection():
    import pygame

    from orca_game.app import LEVEL_KEYS
    from orca_game.game import Game
    from orca_game.world import create_campaign_level

    level = create_campaign_level(12)
    assert level.id == "level-12"
    assert level.name == "Kelp Forest — Dive 3"
    assert level.world_id == "kelp-forest"
    assert [platform.id for platform in level.platforms] == [
        "grove-entry", "living-bridge", "heart-clearing", "boss-grove"
    ]
    assert [hazard.id for hazard in level.hazards] == ["thorn-a", "spore-a", "thorn-b"]
    assert [(point.x, point.platform_index) for point in level.enemy_spawn_points] == [
        (730, 0), (1300, 1), (2860, 2), (4260, 3)
    ]
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-12-1", "golden-krill-12-2", "bubble-shell-12-3",
        "life-12-4", "checkpoint-12-5", "badge-12"
    }
    assert (items["sea-berry-12-1"].x, items["sea-berry-12-1"].y) == (652, 442)
    assert (items["golden-krill-12-2"].x, items["golden-krill-12-2"].y) == (2062, 442)
    assert (items["checkpoint-12-5"].x, items["checkpoint-12-5"].y) == (2200, 465)
    assert (items["badge-12"].x, items["badge-12"].y) == (2455, 442)
    assert level.boss_id == "kelp-guardian"

    game = Game(level_number=12)
    assert game.world.number == 12
    assert game.world.world_name == "Kelp Forest"
    assert isinstance(game.puzzle, LevelTwelvePuzzle)
    assert game.boss_arena == (3070, 480, 1730, 210)
    assert LEVEL_KEYS[pygame.K_F12] == 12


def test_required_states_and_light_current_gates_do_not_alias_boolean_and_integer_values():
    puzzle = LevelTwelvePuzzle()
    expected = {
        "tide-valve": True,
        "tide-deflector": 1,
        "tide-receiver": True,
        "spore-pillar-a": True,
        "spore-pillar-b": True,
        "spore-pillar-c": True,
        "root-seed-stone": 1,
        "root-cradle": True,
    }
    puzzle.states.update(expected)
    puzzle.sequence_progress = 3
    puzzle.update(0.0)
    assert puzzle.completed
    assert puzzle.progress == (8, 8)

    puzzle.states["tide-deflector"] = True
    puzzle.update(0.0)
    assert not puzzle.completed
    # The tide receiver is derived from the exact integer deflector state.
    assert puzzle.progress == (6, 8)
    assert puzzle.states["tide-receiver"] is False
    assert len(puzzle.beam_segments) == 1
    deflector = puzzle.nearest(at(1010, 330))
    assert deflector is not None and deflector.id == "tide-deflector"
    puzzle.interact(at(1010, 330))
    assert "invalid saved orientation" in puzzle.last_hint.lower()

    puzzle.states.update(expected)
    puzzle.states["root-seed-stone"] = True
    assert not puzzle.completed
    assert puzzle.progress == (7, 8)
    assert puzzle.seed_stone_position == (3190.0, 350.0)
    assert puzzle.nearest(at(3190, 350)).id == "root-seed-stone"

    puzzle.states.update(expected)
    puzzle.states["tide-valve"] = 1
    puzzle.update(0.0)
    assert puzzle.states["tide-receiver"] is False
    player = at(1000, 350)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0.0
