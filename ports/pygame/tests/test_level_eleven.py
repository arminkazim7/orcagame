from __future__ import annotations

import pytest

from orca_game.level_eleven import (
    GARDEN_ANCHORS,
    GARDEN_CURRENT,
    LEVEL_ELEVEN_REQUIRED,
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

    game.input.press_key("c")
    game.update(1 / 60)
    assert game.status_message in (
        "The glowfish are too far away to hear your whistle.",
        "The glowfish answer your whistle and follow you.",
    )



def test_player_two_owns_spore_anchor_without_player_one_releasing_it():
    puzzle = LevelElevenPuzzle()
    anchor = GARDEN_ANCHORS[0]
    player_one = at(anchor.x + 300, anchor.y)
    player_two = at(anchor.x, anchor.y)

    assert puzzle.update_anchor(player_two, True)
    assert puzzle.anchor_owner is player_two
    assert puzzle.update_anchor(player_one, False) is False
    assert puzzle.anchor_held == anchor
    assert puzzle.update_anchor(player_two, True)
    assert puzzle.update_anchor(player_two, False)
    assert puzzle.anchor_held is None
    assert puzzle.anchor_owner is None


def test_local_coop_partner_can_lead_spore_sprite():
    from orca_game.game import Game

    game = Game(level_number=11, coop=True)
    puzzle = game.puzzle
    puzzle.companion_x, puzzle.companion_y = 2000.0, 400.0
    game.player.x, game.player.y = 3500.0, 100.0
    game.partner.x, game.partner.y = 1950.0, 400.0
    game._step(1 / 60)
    assert puzzle.companion_y > 390.0
