from __future__ import annotations

from orca_game.game import Game
from orca_game.level_fifteen import LEVEL_FIFTEEN_REQUIRED, LevelFifteenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def solve_beacons_and_wheel(puzzle: LevelFifteenPuzzle) -> None:
    for x in (760, 2240, 3730):
        puzzle.interact(at(x, 335))
    for _ in range(2):
        puzzle.interact(at(4050, 330))


def test_aurora_beacons_must_be_activated_in_order():
    puzzle = LevelFifteenPuzzle()

    puzzle.interact(at(2240, 335))
    assert not puzzle.states["vault-beacon"]
    assert "low aurora beacon" in puzzle.last_hint.lower()

    puzzle.interact(at(760, 335))
    puzzle.interact(at(3730, 335))
    assert puzzle.states["low-beacon"]
    assert not puzzle.states["crown-beacon"]
    assert "vault aurora beacon" in puzzle.last_hint.lower()

    puzzle.interact(at(2240, 335))
    puzzle.interact(at(3730, 335))
    assert puzzle.sequence_progress == 3
    assert all(puzzle.states[key] for key in ("low-beacon", "vault-beacon", "crown-beacon"))


def test_prism_wheel_routes_both_wavelengths_and_sonar_reveals_archive():
    puzzle = LevelFifteenPuzzle()
    solve_beacons_and_wheel(puzzle)

    assert puzzle.states["prism-wheel"] == 2
    assert puzzle.states["aurora-prism"]
    assert puzzle.states["aurora-ice-prism"]
    assert len(puzzle.beam_segments) == 4

    puzzle.sonar(at(4250, 330))
    assert "hidden-archive-receiver" in puzzle.revealed
    puzzle.interact(at(4250, 330))
    assert puzzle.states["hidden-archive-receiver"]
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_FIFTEEN_REQUIRED), len(LEVEL_FIFTEEN_REQUIRED))


def test_completed_vault_sonar_opens_ice_leviathan_weakness_window():
    puzzle = LevelFifteenPuzzle()
    solve_beacons_and_wheel(puzzle)
    puzzle.sonar(at(4250, 330))
    puzzle.interact(at(4250, 330))
    assert puzzle.completed

    puzzle.sonar(at(3400, 330))
    assert puzzle.is_boss_vulnerable()
    puzzle.update(puzzle.boss_weakness_window_seconds)
    assert not puzzle.is_boss_vulnerable()


def test_vault_frost_pocket_tracks_exposure_and_recovery():
    puzzle = LevelFifteenPuzzle()
    puzzle.states["vault-beacon"] = True
    player = Player(x=2800, y=300)

    puzzle.update_environment(player, 4.0)
    assert puzzle.frost_exposure_seconds == 4.0
    puzzle.update_environment(Player(x=100, y=300), 5.0)
    assert puzzle.frost_exposure_seconds == 4.0
    puzzle.update_environment(Player(x=100, y=300), 5.0)
    assert puzzle.frost_exposure_seconds < 4.0


def test_level_fifteen_authored_layout_and_ice_leviathan_runtime():
    level = create_campaign_level(15)
    game = Game(level_number=15)

    assert level.id == "level-15"
    assert level.name == "Arctic Ice Shelf — Dive 3"
    assert level.world_id == "arctic-ice-shelf"
    assert [platform.id for platform in level.platforms] == [
        "final-shore", "ice-bridge", "frozen-arena", "orcalord-arena"
    ]
    assert [hazard.id for hazard in level.hazards] == [
        "final-spikes-a", "frost-vent", "final-spikes-b"
    ]
    assert level.boss_id == "ice-leviathan"
    assert game.world.number == 15
    assert isinstance(game.puzzle, LevelFifteenPuzzle)
    assert game.boss_arena == (3100, 480, 1700, 210)
