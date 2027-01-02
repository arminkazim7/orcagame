"""Requirements referenced by this module: OG-L11-001, OG-ECOLOGY-005."""

from __future__ import annotations

import pytest

import orca_game.level_eleven as level_eleven
from orca_game.level_eleven import (
    GARDEN_ANCHORS,
    GARDEN_CURRENT,
    GARDEN_ENTITY_GROUP,
    GARDEN_ENTITY_GROUP_ID,
    LEVEL_ELEVEN_REQUIRED,
    GardenCurrent,
    GardenEntityMember,
    LevelElevenPuzzle,
)
from orca_game.models import Player


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_spore_bells_require_the_authored_order_and_fan_dependencies():
    puzzle = LevelElevenPuzzle()

    assert puzzle.interact(at(3020, 335)) == "Align the crosswind fan to carry the glowfish to the violet bell."
    assert puzzle.states["violet-spore-bell"] is False
    assert puzzle.last_hint == "Align the crosswind fan to carry the glowfish to the violet bell."

    puzzle.interact(at(520, 340))
    assert puzzle.sequence_progress == 1
    puzzle.interact(at(1710, 330))
    assert puzzle.sequence_progress == 2
    puzzle.interact(at(2200, 330))
    assert puzzle.states["crosswind-fan"] == 1
    puzzle.interact(at(3020, 335))
    assert puzzle.sequence_progress == 3
    assert puzzle.states["violet-spore-bell"] is True

    assert tuple((device_id, value) for device_id, value in LEVEL_ELEVEN_REQUIRED) == (
        ("amber-spore-bell", True), ("teal-spore-bell", True),
        ("violet-spore-bell", True), ("crosswind-fan", 1),
        ("mooncap-frond", True), ("central-bloom", True),
    )


def test_wrong_spore_bell_resets_the_three_bell_sequence():
    puzzle = LevelElevenPuzzle()
    puzzle.interact(at(1710, 330))

    assert puzzle.sequence_progress == 0
    assert all(puzzle.states[key] is False for key in (
        "amber-spore-bell", "teal-spore-bell", "violet-spore-bell"
    ))


def test_garden_lure_draws_the_glowfish_school_off_its_route():
    puzzle = LevelElevenPuzzle()
    school_start = puzzle.school_position
    assert puzzle.interact(at(1180, 250)) == "The garden lure glows. The glowfish school turns toward it."
    assert puzzle.states["glowfish-lure"] is True
    for _ in range(60):
        puzzle.update(0.1)
    assert puzzle.school_position != school_start
    assert puzzle.school_lure_satisfied is True


def test_spore_sprite_assists_the_final_bloom_after_bells_and_frond():
    puzzle = LevelElevenPuzzle()
    puzzle.states.update({
        "amber-spore-bell": True, "teal-spore-bell": True,
        "violet-spore-bell": True, "crosswind-fan": 1,
        "mooncap-frond": True,
    })
    puzzle.sequence_progress = 3
    player = at(340, 245)

    assert puzzle.interact(player) == "Spore sprite: hold position."
    assert puzzle.interact(player) == "Spore sprite: assist the Mooncap Bloom."
    for _ in range(230):
        player.x = max(0.0, puzzle.companion_x - 500 - player.width / 2)
        puzzle.update_companion(0.1, player)
        if puzzle.completed:
            break

    assert puzzle.states["central-bloom"] is True
    assert puzzle.companion_mode == "follow"
    assert puzzle.completed is True
    assert puzzle.progress == (6, 6)


def test_crosswind_current_moves_player_and_group_entities_only_when_fan_aligned():
    puzzle = LevelElevenPuzzle()
    player = at(2100, 350)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.states["crosswind-fan"] = 1
    puzzle.update_currents(player)
    assert player.current_flow_x == GARDEN_CURRENT.vx
    assert player.current_flow_y == GARDEN_CURRENT.vy

    puzzle.school_x, puzzle.school_y = 2000, 350
    puzzle.companion_x, puzzle.companion_y = 2050, 350
    old_school = puzzle.school_position
    old_companion = puzzle.companion_position
    puzzle.update_entities_current(0.1)
    assert puzzle.school_x > old_school[0]
    assert puzzle.companion_x > old_companion[0]


def test_spore_anchor_holds_and_launches_at_authored_speed():
    puzzle = LevelElevenPuzzle()
    anchor = GARDEN_ANCHORS[0]
    player = at(anchor.x, anchor.y)

    assert puzzle.update_anchor(player, True)
    assert player.kelp_anchor_id == anchor.id
    assert player.vx == 0
    assert puzzle.update_anchor(player, False)
    assert player.kelp_anchor_id is None
    assert player.vx == pytest.approx(anchor.launch_speed)
    assert player.vy == pytest.approx(0)
    assert player.kelp_anchor_launch_impulse is True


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

    # Whistle calls are a Level 2 mechanic; this test covers Level 11 wiring
    # and the F11 campaign shortcut only.


def test_entity_group_matches_authored_level_eleven_members_and_physics():
    assert GARDEN_ENTITY_GROUP_ID == "spore-garden-living-school"
    assert [(member.type, member.id, member.mass, member.drag) for member in GARDEN_ENTITY_GROUP] == [
        ("school", "spore-glowfish", 1.6, 0.5),
        ("companion", "spore-sprite", 2.2, 1.1),
    ]
    assert GARDEN_CURRENT.entity_max_speed == 145
    assert GARDEN_CURRENT.exclusion_zones == ((2180.0, 300.0, 95.0, 90.0),)


def test_group_current_applies_distinct_mass_and_drag_to_each_member():
    puzzle = LevelElevenPuzzle()
    puzzle.states["crosswind-fan"] = 1
    puzzle.school_x, puzzle.school_y = 2000, 350
    puzzle.companion_x, puzzle.companion_y = 2050, 350

    puzzle.update_entities_current(0.05)

    assert puzzle.school_x == pytest.approx(2000 + 125 / (1.6 * 1.5) * 0.05)
    assert puzzle.companion_x == pytest.approx(2050 + 125 / (2.2 * 2.1) * 0.05)


def test_group_current_clamps_at_member_bounds_without_recovery_teleport():
    puzzle = LevelElevenPuzzle()
    puzzle.states["crosswind-fan"] = 1
    puzzle.school_bounds = (240.0, 2001.0, 180.0, 470.0)
    puzzle.school_x, puzzle.school_y = 2000.0, 350.0

    puzzle.update_entities_current(0.05)

    assert puzzle.school_position == (2001.0, 350.0)


def test_group_current_recovers_only_a_member_already_outside_its_bounds():
    puzzle = LevelElevenPuzzle()
    puzzle.states["crosswind-fan"] = 1
    puzzle.school_bounds = (240.0, 2000.0, 180.0, 470.0)
    puzzle.school_x, puzzle.school_y = 2001.0, 350.0
    puzzle.school_lure_satisfied = True

    puzzle.update_entities_current(0.05)

    assert puzzle.school_position == puzzle.school_recovery
    assert puzzle.school_lure_satisfied is False


def test_group_current_respects_exclusion_zone_and_is_disabled_until_fan_aligned():
    puzzle = LevelElevenPuzzle()
    puzzle.school_x, puzzle.school_y = 2200.0, 350.0
    before = puzzle.school_position

    puzzle.update_entities_current(0.05)
    assert puzzle.school_position == before

    puzzle.states["crosswind-fan"] = 1
    puzzle.update_entities_current(0.05)
    assert puzzle.school_position == before


def test_group_current_applies_authored_speed_cap_to_each_member(monkeypatch):
    puzzle = LevelElevenPuzzle()
    puzzle.states["crosswind-fan"] = 1
    puzzle.school_x, puzzle.school_y = 2000.0, 350.0
    puzzle.companion_x, puzzle.companion_y = 2050.0, 350.0
    monkeypatch.setattr(
        level_eleven,
        "GARDEN_ENTITY_GROUP",
        (
            GardenEntityMember("school", "spore-glowfish", 0.25, 0.0),
            GardenEntityMember("companion", "spore-sprite", 0.25, 0.0),
        ),
    )
    monkeypatch.setattr(
        level_eleven,
        "GARDEN_CURRENT",
        GardenCurrent(1900, 270, 800, 190, 320, 0, (), 145),
    )

    puzzle.update_entities_current(0.05)

    assert puzzle.school_x == pytest.approx(2000 + 145 * 0.05)
    assert puzzle.companion_x == pytest.approx(2050 + 145 * 0.05)


def test_group_current_does_not_push_the_school_through_its_authored_obstacle(monkeypatch):
    puzzle = LevelElevenPuzzle()
    puzzle.states["crosswind-fan"] = 1
    puzzle.school_x, puzzle.school_y = 1374.0, 330.0
    before = puzzle.school_position
    monkeypatch.setattr(
        level_eleven,
        "GARDEN_CURRENT",
        GardenCurrent(1300, 270, 800, 190, 125, 0, (), 145),
    )

    puzzle.update_entities_current(0.05)

    assert puzzle.school_position == before


def test_required_states_and_current_gates_do_not_alias_boolean_and_integer_values():
    puzzle = LevelElevenPuzzle()
    expected = {
        "amber-spore-bell": True,
        "teal-spore-bell": True,
        "violet-spore-bell": True,
        "crosswind-fan": 1,
        "mooncap-frond": True,
        "central-bloom": True,
    }
    puzzle.states.update(expected)
    puzzle.sequence_progress = 3
    assert puzzle.completed
    assert puzzle.progress == (6, 6)

    puzzle.states["crosswind-fan"] = True
    assert not puzzle.completed
    assert puzzle.progress == (5, 6)
    assert puzzle._unmet_requirement("violet-spore-bell")
    player = at(2100, 350)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0.0
    before = puzzle.school_position
    puzzle.update_entities_current(0.05)
    assert puzzle.school_position == before
    assert puzzle._route_target() == level_eleven.GLOWFISH_ROUTE[2]
    puzzle.interact(at(2200, 330))
    assert "invalid saved orientation" in puzzle.last_hint.lower()

    puzzle.states.update(expected)
    puzzle.states["teal-spore-bell"] = 1
    assert not puzzle.completed
    assert puzzle.progress == (5, 6)
    assert puzzle._unmet_requirement("crosswind-fan")
