from __future__ import annotations

import math
import pytest

from orca_game.level_ten import (
    LEVEL_TEN_ANCHORS,
    LEVEL_TEN_CURRENTS,
    LEVEL_TEN_FIELDS,
    LEVEL_TEN_REQUIRED,
    LevelTenPuzzle,
)
from orca_game.models import Player


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_level_ten_devices_follow_authored_dependencies_and_sequence():
    puzzle = LevelTenPuzzle()

    player = at(540, 340)
    assert puzzle.interact(player)
    assert puzzle.states["seedling-bud"] is True
    assert puzzle.sequence_progress == 1

    player = at(1370, 330)
    assert puzzle.interact(player)
    assert puzzle.states["kelp-fan"] == 1

    player = at(2350, 340)
    assert puzzle.interact(player)
    assert puzzle.states["side-root-switch"] is True
    assert puzzle.sequence_progress == 2

    assert puzzle.completed is False
    assert puzzle.states["heart-root-gate"] is False
    assert tuple((device_id, value) for device_id, value in LEVEL_TEN_REQUIRED) == (
        ("seedling-bud", True), ("kelp-fan", 1),
        ("side-root-switch", True), ("heart-root-gate", True),
    )


def test_kelp_sprite_cycles_follow_wait_assist_and_opens_heart_root():
    puzzle = LevelTenPuzzle()
    puzzle.states.update({
        "seedling-bud": True, "kelp-fan": 1, "side-root-switch": True,
    })
    puzzle.sequence_progress = 2
    player = at(420, 250)

    assert puzzle.interact(player) == "Kelp sprite: hold position."
    assert puzzle.companion_mode == "wait"
    assert puzzle.interact(player) == "Kelp sprite: assist the heart root gate."
    assert puzzle.companion_mode == "assist"

    for _ in range(220):
        puzzle.update_companion(0.1, player)
        # Keep the player within the authored 1,450px companion recovery radius.
        player.x = max(0.0, puzzle.companion_x - 500 - player.width / 2)
        if puzzle.completed:
            break

    assert puzzle.states["heart-root-gate"] is True
    assert puzzle.companion_task_complete is True
    assert puzzle.companion_mode == "follow"
    assert puzzle.completed is True
    assert puzzle.progress == (4, 4)


def test_heart_root_can_be_interacted_with_when_companion_is_out_of_range():
    puzzle = LevelTenPuzzle()
    puzzle.states.update({
        "seedling-bud": True, "kelp-fan": 1, "side-root-switch": True,
    })
    puzzle.sequence_progress = 2
    player = at(3910, 340)

    assert puzzle.interact(player) == "The heart root gate opens. All three root gates are open."
    assert puzzle.completed is True


def test_kelp_fan_gate_and_side_root_field_grow_and_entangle():
    puzzle = LevelTenPuzzle()
    assert puzzle.fields["fan-root-gate"] == pytest.approx(1.0)
    assert puzzle.gate_blocked()
    puzzle.states["kelp-fan"] = 1

    for _ in range(12):
        puzzle.update(0.1)

    assert puzzle.fields["fan-root-gate"] < 0.94
    assert not puzzle.gate_blocked()

    puzzle.states["side-root-switch"] = True
    puzzle.update(0.1)
    assert puzzle.fields["side-root-tangle"] > 0
    player = at(2590, 410)
    player.vx = 100
    puzzle.update_environment(player, 0.1)
    assert "side-root-tangle" in puzzle.kelp_contacts
    assert player.vx < 100


def test_conditional_root_currents_only_apply_when_devices_are_aligned():
    puzzle = LevelTenPuzzle()
    player = at(1100, 340)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    assert player.current_flow_y == 0

    puzzle.states["kelp-fan"] = 1
    puzzle.update_currents(player)
    assert player.current_flow_x == 105
    assert player.current_flow_y == -18

    player = at(2500, 340)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.states["side-root-switch"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 92
    assert player.current_flow_y == -6


def test_root_anchors_hold_and_launch_the_player_on_release():
    puzzle = LevelTenPuzzle()
    anchor = LEVEL_TEN_ANCHORS[0]
    player = at(anchor.x, anchor.y)
    player.vx = 80
    player.vy = -30

    assert puzzle.update_anchor(player, True)
    assert puzzle.anchor_held == anchor
    assert player.kelp_anchor_id == anchor.id
    assert player.vx == 0
    assert player.vy == 0

    puzzle.states["kelp-fan"] = 1
    assert puzzle.update_anchor(player, False)
    assert puzzle.anchor_held is None
    assert player.kelp_anchor_id is None
    magnitude = math.hypot(105, -18)
    assert player.vx == pytest.approx(260 * 105 / magnitude)
    assert player.vy == pytest.approx(260 * -18 / magnitude)
    assert player.kelp_anchor_launch_impulse is True


def test_level_ten_runtime_composes_layout_puzzle_and_f10_selection():
    from orca_game.game import Game
    from orca_game.app import LEVEL_KEYS
    import pygame

    game = Game(level_number=10)
    assert game.world.number == 10
    assert game.world.world_id == "kelp-forest"
    assert isinstance(game.puzzle, LevelTenPuzzle)
    assert LEVEL_KEYS[pygame.K_F10] == 10
    assert game.puzzle.progress == (0, 4)
    assert any(platform.id == "kelp-gate-fan-root-gate" for platform in game.active_platforms)

    game.puzzle.states["kelp-fan"] = 1
    for _ in range(12):
        game.update(0.1)
    assert not any(platform.id == "kelp-gate-fan-root-gate" for platform in game.active_platforms)



def test_non_environment_levels_keep_normal_swimming_velocity_during_update():
    from orca_game.game import Game

    game = Game(level_number=2)
    game.input.press_key("right")
    game.update(1 / 60)

    assert game.player.vx > 0



def test_player_two_owns_root_anchor_without_player_one_releasing_it():
    puzzle = LevelTenPuzzle()
    anchor = LEVEL_TEN_ANCHORS[0]
    player_one = at(anchor.x + 300, anchor.y)
    player_two = at(anchor.x, anchor.y)

    assert puzzle.update_anchor(player_two, True)
    assert puzzle.anchor_owner is player_two
    assert puzzle.anchor_held == anchor
    assert puzzle.update_anchor(player_one, False) is False
    assert puzzle.anchor_held == anchor
    assert puzzle.anchor_owner is player_two
    assert puzzle.update_anchor(player_two, True)
    assert puzzle.update_anchor(player_two, False)
    assert puzzle.anchor_held is None
    assert puzzle.anchor_owner is None


def test_local_coop_partner_can_lead_kelp_sprite_and_be_affected_by_kelp():
    from orca_game.game import Game

    game = Game(level_number=10, coop=True)
    puzzle = game.puzzle
    puzzle.companion_x, puzzle.companion_y = 1200.0, 400.0
    game.player.x, game.player.y = 2500.0, 100.0
    game.partner.x, game.partner.y = 1150.0, 400.0
    game._step(1 / 60)
    assert puzzle.companion_y > 390.0

    puzzle.states["side-root-switch"] = True
    puzzle.fields["side-root-tangle"] = 1.0
    game.player.x, game.player.y = 100.0, 100.0
    game.partner.x, game.partner.y = 2520.0, 400.0
    game._step(1 / 60)
    assert "side-root-tangle" in puzzle.kelp_contacts



def test_recovery_clears_player_two_owned_root_anchor():
    from orca_game.game import Game

    game = Game(level_number=10, coop=True)
    anchor = LEVEL_TEN_ANCHORS[0]
    game.partner.x = anchor.x - game.partner.width / 2
    game.partner.y = anchor.y - game.partner.height / 2
    assert game.puzzle.update_anchor(game.partner, True)
    assert game.puzzle.anchor_owner is game.partner

    game.partner.y = 9999
    game._step(1 / 60)

    assert game.puzzle.anchor_held is None
    assert game.puzzle.anchor_owner is None
    assert game.partner.kelp_anchor_id is None
