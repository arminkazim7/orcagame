"""Requirements referenced by this module: OG-L17-001, OG-L17-002, OG-L17-003, OG-L17-004, OG-ENV-001."""

from __future__ import annotations

import copy

from orca_game.game import Game
from orca_game.level_seventeen import LEVEL_SEVENTEEN_REQUIRED, LevelSeventeenPuzzle
from orca_game.models import Player
from orca_game.resume_data import restore_game, snapshot_game, validate_resume
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def advance(puzzle: LevelSeventeenPuzzle, seconds: float, player: Player | None = None) -> None:
    remaining = seconds
    while remaining > 1e-9:
        step = min(0.05, remaining)
        puzzle.update(step, player)
        remaining -= step


def test_level_seventeen_matches_authored_hadal_traversal_layout():
    level = create_campaign_level(17)

    assert level.id == "level-17"
    assert level.name == "Hadal Depths — Dive 2"
    assert level.world_id == "hadal-depths"
    assert level.world_name == "Hadal Depths"
    assert [(platform.id, platform.x, platform.width) for platform in level.platforms] == [
        ("midnight-rift", 0, 610),
        ("sponge-garden", 770, 930),
        ("vent-chasm", 1840, 900),
        ("abyss-gate", 2900, 1900),
    ]
    assert [(hazard.id, hazard.x, hazard.kind) for hazard in level.hazards] == [
        ("rift-current", 520, "vent"),
        ("glass-spikes", 1330, "spikes"),
        ("smoker-blast", 2700, "vent"),
    ]
    assert [(point.x, point.y, point.platform_index) for point in level.enemy_spawn_points] == [
        (1200, 330, 1),
        (2000, 255, 2),
        (3200, 265, 3),
        (4550, 300, 3),
    ]
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-17-1", "golden-krill-17-2", "bubble-shell-17-3",
        "life-17-4", "checkpoint-17-5", "badge-17",
    }


def test_level_seventeen_pressure_puzzle_sequence_and_completion():
    puzzle = LevelSeventeenPuzzle()
    player = at(760, 335)

    puzzle.sonar(player)
    assert "hidden-smoker-receiver" in puzzle.revealed
    puzzle.interact(player)
    assert puzzle.states["hidden-smoker-receiver"]

    puzzle.interact(at(1500, 335))
    puzzle.interact(at(1500, 335))
    assert puzzle.states["west-basalt-baffle"] == 2

    burst_player = at(2180, 345)
    puzzle.interact(at(2180, 345))
    assert puzzle.pressure_warning_seconds > 0
    advance(puzzle, 0.35, burst_player)
    assert burst_player.vx > 0
    assert puzzle.core_vx > 0
    advance(puzzle, 3.0, burst_player)
    assert puzzle.states["smoker-core"] == 1
    assert puzzle.states["smoker-cradle"]

    puzzle.interact(at(3600, 335))
    puzzle.interact(at(3600, 335))
    puzzle.interact(at(3600, 335))
    puzzle.interact(at(4250, 330))
    assert puzzle.states["east-basalt-baffle"] == 3
    assert puzzle.states["smoker-regulator"]
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_SEVENTEEN_REQUIRED), len(LEVEL_SEVENTEEN_REQUIRED))


def test_smoker_emitter_is_one_shot_and_rearms_after_toggle_and_cooldown():
    puzzle = LevelSeventeenPuzzle()
    puzzle.sonar(at(760, 335))
    puzzle.interact(at(760, 335))
    puzzle.interact(at(1500, 335))
    puzzle.interact(at(1500, 335))
    puzzle.interact(at(2180, 345))
    advance(puzzle, 0.35)
    assert puzzle.pressure_pulse_seconds > 0

    puzzle.interact(at(2180, 345))
    advance(puzzle, 1.8)
    puzzle.interact(at(2180, 345))
    assert puzzle.pressure_warning_seconds > 0


def test_smoker_phase_currents_and_thermal_relay_follow_authored_timing():
    puzzle = LevelSeventeenPuzzle()
    player = Player(x=2500, y=300)

    assert puzzle.phase_active
    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.update(0.05, player)
    assert player.vx > 0
    assert puzzle.states["smoker-thermal-relay"]

    advance(puzzle, 1.8, player)
    assert not puzzle.phase_active
    assert not puzzle.states["smoker-thermal-relay"]


def test_smoker_cooling_field_tracks_thermal_exposure_and_recovery():
    puzzle = LevelSeventeenPuzzle()
    player = Player(x=3000, y=300)
    puzzle.states["smoker-burst-valve"] = True

    advance(puzzle, 11.1, player)
    assert puzzle.thermal_exposure["smoker-cooling-current"] >= 11.0
    assert "smoker-cooling-current" in puzzle.thermal_warned

    advance(puzzle, 5.1, Player(x=3600, y=300))
    assert puzzle.thermal_exposure["smoker-cooling-current"] == 0


def test_level_seventeen_runtime_selects_its_own_puzzle():
    game = Game(level_number=17)

    assert game.world.number == 17
    assert isinstance(game.puzzle, LevelSeventeenPuzzle)
    assert game.puzzle.progress == (0, len(LEVEL_SEVENTEEN_REQUIRED))
    assert game.puzzle.completed is False
    assert game.boss_arena is None


def test_player_two_receives_hadal_currents_pressure_burst_and_thermal_tracking():
    puzzle = LevelSeventeenPuzzle()
    player_one = Player(x=1000, y=300)
    player_two = Player(x=2500, y=300)
    puzzle.states["west-basalt-baffle"] = 2
    puzzle.states["smoker-burst-valve"] = True

    puzzle.update(0.05, (player_one, player_two))
    assert player_two.vx > 0
    assert player_one.vx == 0

    # The delayed pressure burst must push either diver in its authored cone.
    player_one.vx = 0
    player_two.x, player_two.y = 2180 - 33, 345 - 21.5
    puzzle.pressure_warning_seconds = 0.01
    puzzle.update(0.05, (player_one, player_two))
    assert player_two.vx > 0

    # Player 2's thermal exposure is tracked and warned independently.
    puzzle.thermal_exposure["player2:smoker-cooling-current"] = 10.95
    puzzle.states["smoker-burst-valve"] = True
    player_two.x, player_two.y = 3000, 300
    puzzle._update_thermal(0.1, (player_one, player_two))
    assert puzzle.thermal_exposure["player2:smoker-cooling-current"] == 11.0
    assert "player2:smoker-cooling-current" in puzzle.thermal_warned
    assert "PLAYER 2" in puzzle.thermal_warning



def test_level_seventeen_states_require_exact_types_and_fail_closed():
    puzzle = LevelSeventeenPuzzle()
    for key, expected in LEVEL_SEVENTEEN_REQUIRED:
        puzzle.states[key] = expected
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_SEVENTEEN_REQUIRED), len(LEVEL_SEVENTEEN_REQUIRED))

    puzzle.states["smoker-core"] = True
    assert puzzle.completed is False
    assert puzzle.progress == (len(LEVEL_SEVENTEEN_REQUIRED) - 1, len(LEVEL_SEVENTEEN_REQUIRED))
    assert puzzle.nearest(at(2500, 345)).id == "smoker-core"

    puzzle = LevelSeventeenPuzzle()
    puzzle.states["hidden-smoker-receiver"] = 1
    assert puzzle._requirements_met("west-basalt-baffle") is False
    puzzle.sonar(at(760, 335))
    assert "hidden-smoker-receiver" in puzzle.revealed
    puzzle.interact(at(760, 335))
    assert puzzle.states["hidden-smoker-receiver"] is True

    puzzle.states["west-basalt-baffle"] = 2.0
    assert puzzle._requirements_met("smoker-burst-valve") is False
    assert puzzle.nearest(at(1500, 335)).id == "west-basalt-baffle"
    puzzle.interact(at(1500, 335))
    assert puzzle.states["west-basalt-baffle"] == 1

    puzzle = LevelSeventeenPuzzle()
    puzzle.states["smoker-burst-valve"] = 1
    puzzle._update_thermal(0.05, at(3000, 335))
    assert puzzle.thermal_exposure["smoker-cooling-current"] == 0.0
    assert puzzle._matches_state(puzzle.states["smoker-burst-valve"], True) is False

    puzzle = LevelSeventeenPuzzle()
    puzzle.states["west-basalt-baffle"] = 2.0
    west_actor = Player(x=1400, y=300)
    puzzle.update(0.05, west_actor)
    assert west_actor.vx == 0.0
    assert west_actor.vy == 0.0

    puzzle.states["east-basalt-baffle"] = 3.0
    east_actor = Player(x=3400, y=300)
    puzzle.update(0.05, east_actor)
    assert east_actor.vx == 0.0
    assert east_actor.vy == 0.0


def test_level_seventeen_resume_preserves_core_position_and_phase_only():
    game = Game(level_number=17)
    puzzle = game.puzzle
    puzzle.core.x, puzzle.core.y = 2710.0, 360.0
    puzzle.core_vx, puzzle.core_vy = 130.0, -25.0
    puzzle.elapsed_phase_seconds = 2.3
    puzzle.phase_active = False
    puzzle.pressure_warning_seconds = 0.2
    puzzle.pressure_pulse_seconds = 0.1
    puzzle.pressure_cooldown_seconds = 1.0
    puzzle.thermal_exposure["smoker-hot-plume"] = 5.0
    puzzle.thermal_warned.add("smoker-hot-plume")
    puzzle.revealed.add("hidden-smoker-receiver")

    snapshot = snapshot_game(game)
    assert validate_resume(snapshot) == (True, "")
    assert "puzzle_resume" in snapshot
    for transient in (
        "elapsed_phase_seconds", "phase_active", "core_vx", "core_vy",
        "pressure_warning_seconds", "pressure_pulse_seconds",
        "pressure_cooldown_seconds", "thermal_exposure", "thermal_warned",
        "thermal_warning", "revealed",
    ):
        assert transient not in snapshot["puzzle_state"]

    restored = Game(level_number=17)
    restore_game(restored, snapshot)
    target = restored.puzzle
    assert (target.core.x, target.core.y) == (2710.0, 360.0)
    assert target.elapsed_phase_seconds == 2.3
    assert target.phase_active is False
    assert (target.core_vx, target.core_vy) == (0.0, 0.0)
    assert target.pressure_warning_seconds == 0.0
    assert target.pressure_pulse_seconds == 0.0
    assert target.pressure_cooldown_seconds == 0.0
    assert target.thermal_exposure["smoker-hot-plume"] == 0.0
    assert target.thermal_warned == set()
    assert target.revealed == set()

    malformed = copy.deepcopy(snapshot)
    malformed["puzzle_resume"]["core_position"][0] = 9000.0
    assert validate_resume(malformed)[0] is False

    malformed = copy.deepcopy(snapshot)
    malformed["puzzle_resume"]["elapsed_phase_seconds"] = 4.2
    assert validate_resume(malformed)[0] is False

    malformed = copy.deepcopy(snapshot)
    malformed["puzzle_state"]["states"]["smoker-burst-valve"] = 1
    assert validate_resume(malformed)[0] is False

    legacy = copy.deepcopy(snapshot)
    del legacy["puzzle_resume"]
    legacy["puzzle_state"]["elapsed_phase_seconds"] = 3.0
    legacy["puzzle_state"]["phase_active"] = False
    legacy["puzzle_state"]["core_vx"] = 100.0
    legacy_restored = Game(level_number=17)
    restore_game(legacy_restored, legacy)
    assert (legacy_restored.puzzle.core.x, legacy_restored.puzzle.core.y) == (2500.0, 345.0)
    assert legacy_restored.puzzle.elapsed_phase_seconds == 0.0
    assert legacy_restored.puzzle.phase_active is True
    assert (legacy_restored.puzzle.core_vx, legacy_restored.puzzle.core_vy) == (0.0, 0.0)
