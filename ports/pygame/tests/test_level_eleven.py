"""Level 11 Spore Gardens puzzle and living-entity integration tests."""
from __future__ import annotations

from orca_game.level_eleven import (
    LEVEL_ELEVEN_REQUIRED,
    LEVEL_ELEVEN_SEQUENCE,
    LevelElevenPuzzle,
)
from orca_game.models import Player


def _at(player: Player, x: float, y: float) -> None:
    player.x = x - player.width / 2
    player.y = y - player.height / 2


def _interact_at(puzzle: LevelElevenPuzzle, player: Player, device_id: str) -> str:
    device = next(item for item in puzzle.devices if item.id == device_id)
    _at(player, device.x, device.y)
    return puzzle.interact(player)


def test_spore_bells_require_the_authored_order_and_fan_prerequisite():
    puzzle = LevelElevenPuzzle()
    player = Player()

    _interact_at(puzzle, player, "teal-spore-bell")
    assert puzzle.sequence_progress == 0
    assert not puzzle.states["teal-spore-bell"]

    for device_id in LEVEL_ELEVEN_SEQUENCE[:2]:
        _interact_at(puzzle, player, device_id)
    _interact_at(puzzle, player, "crosswind-fan")
    assert puzzle.states["crosswind-fan"] == 1
    _interact_at(puzzle, player, "violet-spore-bell")

    assert puzzle.sequence_progress == 3
    assert puzzle.states["violet-spore-bell"]


def test_fan_cycles_four_orientations_and_only_one_activates_crosswind():
    puzzle = LevelElevenPuzzle()
    player = Player()
    _interact_at(puzzle, player, "amber-spore-bell")
    _interact_at(puzzle, player, "teal-spore-bell")

    for expected in (1, 2, 3, 0):
        _interact_at(puzzle, player, "crosswind-fan")
        assert puzzle.states["crosswind-fan"] == expected


def test_glowfish_lure_routes_school_toward_authored_lure_position():
    puzzle = LevelElevenPuzzle()
    player = Player()
    _interact_at(puzzle, player, "glowfish-lure")
    before = puzzle.school_position

    puzzle.update_school(0.1)

    assert puzzle.school_following_lure
    assert puzzle.school_position != before
    assert puzzle.school_x > before[0]


def test_crosswind_current_applies_to_player_only_when_fan_is_aligned():
    puzzle = LevelElevenPuzzle()
    player = Player(x=2000, y=320)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.states["crosswind-fan"] = 1
    puzzle.update_currents(player)
    assert player.current_flow_x == 125
    assert player.current_flow_y == 0


def test_spore_sprite_assists_central_bloom_after_all_prerequisites():
    puzzle = LevelElevenPuzzle()
    player = Player()
    for device_id in LEVEL_ELEVEN_SEQUENCE:
        if device_id == "violet-spore-bell":
            puzzle.states["crosswind-fan"] = 1
        _interact_at(puzzle, player, device_id)
    _interact_at(puzzle, player, "mooncap-frond")

    puzzle.companion_x, puzzle.companion_y = 4160, 320
    puzzle.companion_mode = "assist"
    puzzle.update_companion(1 / 60, player)

    assert puzzle.states["central-bloom"]
    assert puzzle.companion_task_complete
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_ELEVEN_REQUIRED), len(LEVEL_ELEVEN_REQUIRED))


def test_companion_follow_wait_assist_commands_cycle_and_wait_position_holds():
    puzzle = LevelElevenPuzzle()
    player = Player(x=500, y=280)
    puzzle.companion_x, puzzle.companion_y = 510, 270

    assert puzzle.interact(player) == "Spore sprite: hold position."
    held = puzzle.companion_position
    puzzle.update_companion(0.1, player)
    assert puzzle.companion_position == held

    assert puzzle.interact(player) == "Spore sprite: assist the central bloom."
    assert puzzle.companion_mode == "assist"
    assert puzzle.interact(player) == "Spore sprite: follow."
    assert puzzle.companion_mode == "follow"


def test_group_crosswind_moves_school_and_spore_sprite_with_distinct_drag():
    puzzle = LevelElevenPuzzle()
    puzzle.states["crosswind-fan"] = 1
    puzzle.states["amber-spore-bell"] = True
    puzzle.states["teal-spore-bell"] = True
    puzzle.sequence_progress = 2
    puzzle.school_x, puzzle.school_y = 2050, 330
    before_school = puzzle.school_x
    puzzle.update_school(1 / 60)
    assert puzzle.school_x > before_school

    puzzle.companion_x, puzzle.companion_y = 2050, 330
    puzzle.companion_mode = "wait"
    puzzle.companion_wait_position = (2050, 330)
    before_companion = puzzle.companion_x
    puzzle.update_companion(1 / 60, Player(x=2040, y=310))
    assert puzzle.companion_x > before_companion
