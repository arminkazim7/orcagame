"""Requirements referenced by this module: OG-L13-001, OG-L13-002, OG-L13-003, OG-LIGHT-001, OG-ENV-001."""

from __future__ import annotations

import pygame

from orca_game.game import Game
from orca_game.level_thirteen import (
    BREATH_HOLES,
    LEVEL_THIRTEEN_REQUIRED,
    LevelThirteenPuzzle,
)
from orca_game.models import Player
from orca_game.world import create_campaign_level
from orca_game.app import LEVEL_KEYS
from orca_game.surface import arctic_surface_profile


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_shore_mirror_splits_the_beam_into_both_authored_wavelengths():
    puzzle = LevelThirteenPuzzle()

    puzzle.interact(at(700, 340))
    puzzle.update(0.0)

    assert puzzle.states["shore-mirror"] == 1
    assert puzzle.states["shore-prism"] is True
    assert puzzle.states["shore-ice-prism"] is True
    assert {(beam["from"], beam["to"]) for beam in puzzle.beam_segments} >= {
        ((1450.0, 340.0), (2100.0, 220.0)),
        ((1450.0, 340.0), (2100.0, 460.0)),
    }
    reflected = puzzle._reflected_direction((520, 115), (-0.107, 0.994))
    assert reflected[0] > 0.99
    assert abs(reflected[1]) < 0.02


def test_blue_and_aurora_mirrors_obey_the_authored_receiver_dependencies():
    puzzle = LevelThirteenPuzzle()

    puzzle.interact(at(2130, 335))
    assert puzzle.states["blue-mirror"] == 0

    puzzle.interact(at(700, 340))
    puzzle.update(0.0)
    for _ in range(3):
        puzzle.interact(at(2130, 335))
    puzzle.update(0.0)
    assert puzzle.states["blue-mirror"] == 3
    assert puzzle.states["frost-prism"] is True

    player = at(2820, 330)
    puzzle.sonar(player)
    assert "hidden-frost-receiver" in puzzle.revealed
    puzzle.interact(player)
    assert puzzle.states["hidden-frost-receiver"] is True

    puzzle.interact(at(3980, 335))
    puzzle.interact(at(3980, 335))
    puzzle.update(0.0)
    assert puzzle.states["aurora-mirror"] == 2
    assert puzzle.states["aurora-prism"] is True
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_THIRTEEN_REQUIRED), len(LEVEL_THIRTEEN_REQUIRED))


def test_under_ice_air_drains_refills_and_applies_grace_before_damage():
    game = Game(13)
    breath_system = game.breath_system
    assert breath_system is not None
    submerged = at(100, 400)
    first_pocket = breath_system.pockets[0]
    breathing_hole = at(
        first_pocket.x + first_pocket.width / 2,
        first_pocket.y + first_pocket.height / 2,
    )

    assert breath_system.update(submerged, 10.0, 0)["damage"] is False
    assert breath_system.state_for(0).air == 60.0
    assert breath_system.update(breathing_hole, 1.0, 0)["damage"] is False
    assert breath_system.state_for(0).air == 100.0

    state = breath_system.state_for(0)
    state.air = 0.0
    state.grace_remaining = 0.1
    state.damage_remaining = 0.1
    assert breath_system.update(submerged, 0.1, 0)["damage"] is False
    assert breath_system.update(submerged, 0.2, 0)["damage"] is True
    assert breath_system.update(breathing_hole, 0.1, 0)["damage"] is False
    assert state.air == 4.0
    assert state.grace_remaining == breath_system.grace_seconds


def test_level_thirteen_authored_layout_runtime_and_f13_shortcut():
    level = create_campaign_level(13)

    assert level.id == "level-13"
    assert level.name == "Arctic Ice Shelf — Dive 1"
    assert level.world_id == "arctic-ice-shelf"
    assert level.world_name == "Arctic Ice Shelf"
    assert level.width == 4_800
    assert [(p.id, p.x, p.width) for p in level.platforms] == [
        ("ice-shore", 0, 700),
        ("floe-one", 860, 850),
        ("floe-two", 1870, 900),
        ("shelf-end", 2930, 1870),
    ]
    assert [(h.id, h.x, h.y, h.width, h.height) for h in level.hazards] == [
        ("ice-spikes-a", 590, 458, 90, 22),
        ("frost-vent", 1430, 420, 80, 60),
        ("ice-spikes-b", 2730, 458, 100, 22),
    ]
    assert [(p.x, p.platform_index) for p in level.enemy_spawn_points] == [
        (970, 1), (1660, 1), (3100, 3), (4300, 3)
    ]
    items = {item.id: item for item in level.collectibles}
    assert (items["sea-berry-13-1"].x, items["sea-berry-13-1"].y) == (872, 442)
    assert (items["checkpoint-13-5"].x, items["checkpoint-13-5"].y) == (2030, 465)
    assert (items["badge-13"].x, items["badge-13"].y) == (2305, 442)

    game = Game(level_number=13)
    assert game.world.number == 13
    assert game.world.boss_id is None
    assert isinstance(game.puzzle, LevelThirteenPuzzle)
    assert len(BREATH_HOLES) == 5
    assert LEVEL_KEYS[pygame.K_F13] == 13



def test_level_thirteen_breath_holes_match_surface_profile_and_keep_diver_budgets_independent():
    profile = arctic_surface_profile()
    assert BREATH_HOLES == tuple((x, y, width, height) for _, x, y, width, height in profile.holes)

    game = Game(level_number=13, coop=True)
    breath_system = game.breath_system
    assert breath_system is not None
    assert tuple(
        (pocket.x, pocket.y, pocket.width, pocket.height)
        for pocket in breath_system.pockets
    ) == BREATH_HOLES
    assert breath_system.zone == (0.0, profile.waterline_y, float(game.world.width),
                                  float(game.world.height) - profile.waterline_y)
    assert (breath_system.max_air, breath_system.drain_per_second,
            breath_system.refill_per_second, breath_system.warning_at,
            breath_system.grace_seconds, breath_system.damage_interval_seconds) == (
                100.0, 4.0, 40.0, 30.0, 5.0, 2.5
            )

    partner = game.partner
    assert partner is not None
    submerged = at(100, 400)
    breathing_hole = at(
        breath_system.pockets[0].x + breath_system.pockets[0].width / 2,
        breath_system.pockets[0].y + breath_system.pockets[0].height / 2,
    )
    breath_system.update(submerged, 5.0, 0)
    breath_system.update(breathing_hole, 1.0, 1)
    assert breath_system.state_for(0).air == 80.0
    assert breath_system.state_for(1).air == 100.0



def test_level_thirteen_rejects_bool_integer_aliases_and_recovers_invalid_mirror_state():
    puzzle = LevelThirteenPuzzle()
    puzzle.states["shore-mirror"] = True

    assert puzzle.progress == (0, len(LEVEL_THIRTEEN_REQUIRED))
    assert puzzle.completed is False
    puzzle.interact(at(700, 340))
    assert puzzle.states["shore-mirror"] == 1

    puzzle.states["shore-prism"] = 1
    puzzle.states["shore-ice-prism"] = True
    assert puzzle._dependencies_met("blue-mirror") is False

    puzzle.states["hidden-frost-receiver"] = 1
    puzzle.states["aurora-mirror"] = 2
    puzzle._refresh_light_network()
    assert puzzle.states["aurora-prism"] is False
    assert puzzle.completed is False
