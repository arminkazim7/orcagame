"""Requirements referenced by this module: OG-L09-001, OG-ENV-001."""

from orca_game.level_nine import (
    LEVEL_NINE_ECHO_SURFACES,
    LevelNinePuzzle,
)
from orca_game.models import Player


def player_at(center_x: float, center_y: float) -> Player:
    return Player(x=center_x - 33, y=center_y - 21.5)


def activate(puzzle: LevelNinePuzzle, device_id: str, x: float, y: float) -> str:
    return puzzle.interact(player_at(x, y))


def push_crystal_to_relay(puzzle: LevelNinePuzzle, frames: int = 180) -> None:
    pusher = Player()
    for _ in range(frames):
        x, y = puzzle.crystal_position
        pusher.x = x - 23 - pusher.width + 10
        pusher.y = y - pusher.height / 2
        pusher.vx, pusher.vy = 180.0, 150.0
        puzzle.update(1 / 60, (pusher,))
        if puzzle.states["current-anchor"] and puzzle.states["rift-resonant-crystal"] == 1:
            return
    assert puzzle.states["current-anchor"], "crystal did not reach the relay plate"


def test_rift_below_requires_three_anchors_and_resonant_crystal_relay():
    puzzle = LevelNinePuzzle()

    assert puzzle.progress == (0, 4)
    assert not puzzle.completed

    activate(puzzle, "echo-anchor", 900, 335)
    assert puzzle.states["echo-anchor"] is True
    assert puzzle.progress == (1, 4)

    # The hidden current anchor is activated by the resonant crystal relay.
    activate(puzzle, "rift-resonant-crystal", 1800, 335)
    assert puzzle.states["rift-resonant-crystal"] == 0
    push_crystal_to_relay(puzzle)
    assert puzzle.states["rift-resonant-crystal"] == 1
    assert puzzle.states["current-anchor"] is True
    assert "current-anchor" in puzzle.revealed
    assert abs(puzzle.crystal_position[0] - 1920.0) <= 34
    assert abs(puzzle.crystal_position[1] - 455.0) <= 34
    assert puzzle.progress == (3, 4)

    activate(puzzle, "light-anchor", 3700, 335)
    assert puzzle.completed
    assert puzzle.progress == (4, 4)


def test_sonar_reveals_hidden_current_anchor_and_authored_echo_materials():
    puzzle = LevelNinePuzzle()

    revealed = puzzle.sonar(player_at(1500, 350))

    assert "current-anchor" in revealed
    assert {surface.id for surface in LEVEL_NINE_ECHO_SURFACES} == {
        "rift-solid-return", "rift-hollow-return", "rift-sound-wall"
    }
    assert {surface_id for surface_id, _material, _distance in puzzle.last_echoes} == {
        "rift-solid-return", "rift-hollow-return", "rift-sound-wall"
    }
    assert {material for _surface_id, material, _distance in puzzle.last_echoes} == {
        "stone", "hollow", "absorbing"
    }
    assert puzzle.revealed_surfaces == {
        "rift-solid-return", "rift-hollow-return", "rift-sound-wall"
    }


def test_hidden_current_anchor_cannot_be_interacted_with_before_sonar_reveals_it():
    puzzle = LevelNinePuzzle()

    message = activate(puzzle, "current-anchor", 2300, 455)

    assert puzzle.states["current-anchor"] is False
    assert "sonar" in message.lower()


def test_resonant_crystal_is_swimmer_pushed_continuously_to_its_relay():
    puzzle = LevelNinePuzzle()

    assert puzzle.nearest(player_at(1800, 335)).id == "rift-resonant-crystal"
    puzzle.interact(player_at(1800, 335))
    start = puzzle.crystal_position
    assert start == (1800.0, 335.0)
    push_crystal_to_relay(puzzle)

    assert abs(puzzle.crystal_position[0] - 1920.0) <= 34
    assert abs(puzzle.crystal_position[1] - 455.0) <= 34
    assert puzzle.nearest(player_at(1920, 455)) is None


def test_abyss_emperor_weakness_window_requires_completed_puzzle_and_expires():
    puzzle = LevelNinePuzzle()

    puzzle.sonar(player_at(900, 335))
    assert not puzzle.is_boss_vulnerable()

    activate(puzzle, "echo-anchor", 900, 335)
    activate(puzzle, "rift-resonant-crystal", 1800, 335)
    push_crystal_to_relay(puzzle)
    activate(puzzle, "light-anchor", 3700, 335)
    assert puzzle.completed

    puzzle.sonar(player_at(3700, 335))
    assert puzzle.is_boss_vulnerable()

    puzzle.update(1.0)
    assert puzzle.is_boss_vulnerable()
    puzzle.update(0.5)
    assert not puzzle.is_boss_vulnerable()


def test_interaction_outside_rift_devices_does_not_change_puzzle_state():
    puzzle = LevelNinePuzzle()
    before = dict(puzzle.states)

    message = puzzle.interact(player_at(100, 100))

    assert "Swim closer" in message or "Use sonar" in message
    assert puzzle.states == before
    assert puzzle.progress == (0, 4)


def test_required_progress_does_not_alias_boolean_and_integer_states():
    puzzle = LevelNinePuzzle()
    expected = {
        "echo-anchor": True,
        "current-anchor": True,
        "light-anchor": True,
        "rift-resonant-crystal": 1,
    }
    puzzle.states.update(expected)
    assert puzzle.completed
    assert puzzle.progress == (4, 4)

    puzzle.states["rift-resonant-crystal"] = True
    assert not puzzle.completed
    assert puzzle.progress == (3, 4)
    assert puzzle.nearest(player_at(1800, 335)).id == "rift-resonant-crystal"

    puzzle.states.update(expected)
    puzzle.states["echo-anchor"] = 1
    assert not puzzle.completed
    assert puzzle.progress == (3, 4)
