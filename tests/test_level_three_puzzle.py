"""Requirements referenced by this module: OG-L03-001, OG-PUZZLE-001."""

import pytest

from orca_game.models import Player
from orca_game.puzzle import LevelThreePuzzle


def player_at(x, y):
    return Player(x=x - 33, y=y - 21.5)


def test_level_three_requires_all_four_reef_hearts():
    puzzle = LevelThreePuzzle()

    assert puzzle.progress == (0, 4)
    assert not puzzle.completed

    puzzle.interact(player_at(820, 260))
    puzzle.interact(player_at(2250, 390))

    assert puzzle.progress == (2, 4)
    assert not puzzle.completed


def test_echo_shell_is_hidden_until_sonar_reveals_it_within_range():
    puzzle = LevelThreePuzzle()
    puzzle.states["tide-heart"] = True
    puzzle.states["glow-heart"] = True

    puzzle.interact(player_at(3200, 340))
    assert "deep-echo-shell" not in puzzle.revealed
    assert "deep-echo-shell" not in puzzle.states or not puzzle.states["deep-echo-shell"]

    found = puzzle.sonar(player_at(3000, 340))
    assert found == ("deep-echo-shell",)
    assert "deep-echo-shell" in puzzle.revealed


def test_sonar_does_not_reveal_echo_shell_outside_source_range():
    puzzle = LevelThreePuzzle()

    assert puzzle.sonar(player_at(100, 100)) == ()
    assert "deep-echo-shell" not in puzzle.revealed


def test_echo_shell_requires_tide_and_glow_hearts_and_root_requires_shell():
    puzzle = LevelThreePuzzle()
    puzzle.revealed.add("deep-echo-shell")

    puzzle.interact(player_at(3200, 340))
    assert not puzzle.states["deep-echo-shell"]
    assert "Tide Heart" in puzzle.last_hint or "Tide Heart" in puzzle.last_hint

    puzzle.states["tide-heart"] = True
    puzzle.interact(player_at(3200, 340))
    assert not puzzle.states["deep-echo-shell"]

    puzzle.states["glow-heart"] = True
    puzzle.interact(player_at(3200, 340))
    assert puzzle.states["deep-echo-shell"]

    puzzle.interact(player_at(3650, 265))
    assert puzzle.states["root-heart"]
    assert puzzle.completed


def test_glow_heart_activates_the_source_current_field():
    puzzle = LevelThreePuzzle()
    player = Player(x=2500, y=350)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    assert player.current_surf_multiplier == 1

    puzzle.states["glow-heart"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 105
    assert player.current_flow_y == -12
    assert player.current_surf_multiplier == pytest.approx(1.3)



def test_sonar_exposes_coral_warden_core_for_authored_2_2_seconds():
    puzzle = LevelThreePuzzle()
    for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
        puzzle.states[device_id] = True

    assert not puzzle.is_boss_vulnerable()
    puzzle.sonar(player_at(4500, 340))
    assert puzzle.is_boss_vulnerable()
    assert puzzle.boss_window_seconds == pytest.approx(2.2)
    assert "CORE EXPOSED" in puzzle.last_hint

    puzzle.update(1.0)
    assert puzzle.boss_window_seconds == pytest.approx(1.2)
    assert puzzle.is_boss_vulnerable()

    puzzle.update(1.2)
    assert puzzle.boss_window_seconds == 0.0
    assert not puzzle.is_boss_vulnerable()


def test_incomplete_reef_puzzle_does_not_expose_the_guardian_core():
    puzzle = LevelThreePuzzle()
    puzzle.sonar(player_at(4500, 340))

    assert not puzzle.is_boss_vulnerable()
    assert puzzle.boss_window_seconds == 0.0
