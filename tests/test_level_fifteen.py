"""Requirements referenced by this module: OG-L15-001, OG-L15-002, OG-ENV-001."""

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

    station_player = at(4480, 330)
    puzzle.update_environment(station_player, puzzle.boss_station_min_safe_seconds)
    puzzle.sonar(station_player)
    assert puzzle.is_boss_vulnerable()
    puzzle.update(puzzle.boss_weakness_window_seconds)
    assert not puzzle.is_boss_vulnerable()


def test_vault_frost_pocket_tracks_exposure_and_recovery():
    puzzle = LevelFifteenPuzzle()
    puzzle.states["vault-beacon"] = True
    player = Player(x=2800, y=300)

    puzzle.update_environment(player, 4.0)
    assert puzzle.frost_exposure_seconds == 4.0
    puzzle.update_environment(Player(x=100, y=300), 2.0)
    assert puzzle.frost_exposure_seconds == 0.4
    puzzle.update_environment(Player(x=100, y=300), 3.0)
    assert puzzle.frost_exposure_seconds == 0.0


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



def test_frost_exposure_causes_periodic_damage_and_recovery_clears_exposure():
    puzzle = LevelFifteenPuzzle()
    puzzle.states["vault-beacon"] = True
    player = Player(x=2800, y=300)

    assert not puzzle.update_environment(player, 8.9)
    assert puzzle.frost_exposure_seconds == 8.9
    assert puzzle.update_environment(player, 0.1)
    assert puzzle.frost_exposure_seconds == 9.0
    assert not puzzle.update_environment(player, 1.0)

    outside = Player(x=100, y=300)
    for _ in range(5):
        puzzle.update_environment(outside, 1.0)
    assert puzzle.frost_exposure_seconds == 0.0
    assert puzzle.boss_station_safe_seconds >= puzzle.boss_station_min_safe_seconds


def test_vault_frost_relay_uses_source_activation_and_release_thresholds():
    puzzle = LevelFifteenPuzzle()
    puzzle.interact(at(3000, 335))

    assert puzzle.states["vault-frost-relay"]
    assert puzzle.frost_control_active
    puzzle.frost_temperature = -19.0
    puzzle.update_environment(Player(x=100, y=300), 0.1)
    assert not puzzle.frost_control_active


def test_ice_leviathan_station_requires_recovery_and_respects_cooldown():
    puzzle = LevelFifteenPuzzle()
    solve_beacons_and_wheel(puzzle)
    puzzle.sonar(at(4250, 330))
    puzzle.interact(at(4250, 330))
    station_player = at(4480, 330)

    puzzle.sonar(station_player)
    assert not puzzle.is_boss_vulnerable()
    assert "recover" in puzzle.last_hint.lower()

    for _ in range(6):
        puzzle.update_environment(Player(x=100, y=300), 1.0)
    puzzle.sonar(station_player)
    assert puzzle.is_boss_vulnerable()

    puzzle.update(puzzle.boss_weakness_window_seconds)
    puzzle.sonar(station_player)
    assert not puzzle.is_boss_vulnerable()
    assert "recharging" in puzzle.last_hint.lower()

    for _ in range(4):
        puzzle.update(1.0)
    puzzle.update_environment(Player(x=100, y=300), 0.5)
    puzzle.sonar(station_player)
    assert puzzle.is_boss_vulnerable()



def test_frost_exposure_and_station_recovery_are_independent_per_diver():
    puzzle = LevelFifteenPuzzle()
    puzzle.states["vault-beacon"] = True
    player_one = Player(x=2800, y=300)
    player_two = Player(x=100, y=300)

    damage = puzzle.update_environment((player_one, player_two), 9.0)
    assert damage == (player_one,)
    assert puzzle.frost_exposure_by_player == [9.0, 0.0]
    assert puzzle.frost_damage_cooldown_by_player[0] == puzzle.frost_damage_interval_seconds
    assert puzzle.boss_station_safe_seconds_by_player[1] == 9.0

    puzzle.update_environment((Player(x=100, y=300), player_two), 5.0)
    assert puzzle.frost_exposure_by_player == [0.0, 0.0]
    assert puzzle.boss_station_safe_seconds_by_player[0] == 5.0
    assert puzzle.boss_station_safe_seconds_by_player[1] == 14.0


def test_boss_station_uses_invoking_divers_safe_recovery_and_shared_cooldown():
    puzzle = LevelFifteenPuzzle()
    solve_beacons_and_wheel(puzzle)
    puzzle.sonar(at(4250, 330))
    puzzle.interact(at(4250, 330))
    station = at(*puzzle.boss_station_position)
    outside = Player(x=100, y=300)

    puzzle.update_environment((outside, outside), puzzle.boss_station_min_safe_seconds)
    puzzle.sonar(station, player_index=1)
    assert puzzle.is_boss_vulnerable()
    assert puzzle.boss_station_safe_seconds_by_player[0] == puzzle.boss_station_min_safe_seconds
    assert puzzle.boss_station_safe_seconds_by_player[1] == 0.0

    puzzle.update(puzzle.boss_weakness_window_seconds)
    puzzle.sonar(station, player_index=0)
    assert not puzzle.is_boss_vulnerable()
    assert "recharging" in puzzle.last_hint.lower()


def test_objective_and_derived_prism_states_require_exact_types():
    puzzle = LevelFifteenPuzzle()
    for key, expected in LEVEL_FIFTEEN_REQUIRED:
        puzzle.states[key] = expected
    puzzle._refresh_light_network()
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_FIFTEEN_REQUIRED), len(LEVEL_FIFTEEN_REQUIRED))

    puzzle.states["low-beacon"] = 1
    assert puzzle.completed is False
    assert puzzle.progress == (len(LEVEL_FIFTEEN_REQUIRED) - 1, len(LEVEL_FIFTEEN_REQUIRED))
    assert puzzle.nearest(at(760, 335)).id == "low-beacon"

    puzzle = LevelFifteenPuzzle()
    puzzle.states["crown-beacon"] = 1
    puzzle.sequence_progress = 3
    puzzle.interact(at(4050, 330))
    assert puzzle.states["prism-wheel"] == 0
    assert "restore all three" in puzzle.last_hint.lower()

    puzzle = LevelFifteenPuzzle()
    puzzle.states["crown-beacon"] = True
    puzzle.states["prism-wheel"] = 2.0
    puzzle._refresh_light_network()
    assert puzzle.states["aurora-prism"] is False
    assert puzzle.states["aurora-ice-prism"] is False
    assert puzzle.nearest(at(4050, 330)).id == "prism-wheel"
    puzzle.interact(at(4050, 330))
    assert puzzle.states["prism-wheel"] == 1

    puzzle = LevelFifteenPuzzle()
    puzzle.states["vault-beacon"] = 1
    puzzle.states["vault-frost-relay"] = 1
    puzzle.update_environment(Player(x=2800, y=300), 1.0)
    assert puzzle.frost_exposure_by_player[0] == 0.0
    assert puzzle.frost_control_active is False
    assert puzzle.nearest(at(3000, 335)).id == "vault-frost-relay"
